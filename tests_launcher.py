import contextlib
import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('launcher', HERE/'skill'/'ai-starter'/'launcher.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
HAS_GIT = shutil.which('git') is not None


def read(path):
    return path.read_text(encoding='utf-8')


def quiet(function, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        result = function(*args)
    return result, out.getvalue(), err.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def snapshot(self, folder):
        return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob('*') if p.is_file()}


class CreateTests(Base):
    def test_every_profile_agent_and_autonomy(self):
        for profile in m.PROFILES:
            for agent in m.AGENTS:
                for autonomy in m.AUTONOMY:
                    with self.subTest(profile=profile, agent=agent, autonomy=autonomy):
                        project = m.create(self.dir/f'{profile}-{agent}-{autonomy}', profile, agent, autonomy, False)
                        config = json.loads(read(project/'starter.project.json'))
                        self.assertEqual((config['profile'], config['agent'], config['autonomy']), (profile, agent, autonomy))
                        self.assertEqual(config['starter_version'], m.VERSION)
                        active = read(project/'docs/engineering/active-profile.md')
                        self.assertIn(m.PROFILES[profile]['policy'], active)
                        self.assertIn(m.AUTONOMY[autonomy]['policy'], active)

    def test_unknown_choices_are_refused(self):
        for choice in (('total', 'claude', 'guided'), ('light', 'autre', 'guided'), ('light', 'claude', 'total')):
            with self.subTest(choice=choice), self.assertRaises(ValueError):
                m.create(self.dir/'app', *choice, False)
        self.assertFalse((self.dir/'app').exists())

    def test_existing_folder_is_never_touched(self):
        target = self.dir/'app'
        target.mkdir()
        (target/'sentinel').write_text('keep', encoding='utf-8')
        with self.assertRaises(ValueError):
            m.create(target, 'enterprise', 'codex', 'guided', False)
        self.assertEqual(read(target/'sentinel'), 'keep')
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ['app'])

    @unittest.skipUnless(HAS_GIT, 'Git absent')
    def test_new_repository_on_main(self):
        project = m.create(self.dir/'app', 'production')
        self.assertEqual(read(project/'.git/HEAD').strip(), 'ref: refs/heads/main')

    @unittest.skipUnless(HAS_GIT, 'Git absent')
    def test_empty_clone_is_filled_and_keeps_its_history(self):
        target = self.dir/'clone'
        subprocess.run(['git', 'init', '-q', '-b', 'travail', str(target)], check=True)
        project = m.create(target, 'light')
        self.assertEqual(read(project/'.git/HEAD').strip(), 'ref: refs/heads/travail')
        self.assertTrue((project/'AGENTS.md').is_file())
        with self.assertRaises(ValueError):
            m.create(target, 'light')

    def test_working_files_of_the_kit_never_reach_a_project(self):
        template = self.dir/'template'
        shutil.copytree(m.TEMPLATE, template)
        for name in ('.local/outil/outil', 'scripts/__pycache__/x.pyc'):
            (template/name).parent.mkdir(parents=True, exist_ok=True)
            (template/name).write_text('x', encoding='utf-8')
        with patch.object(m, 'TEMPLATE', template):
            self.assertEqual(m.fingerprints(template), m.read_manifest(m.MANIFESTS/f'{m.VERSION}.sha256'))
            project = m.create(self.dir/'app', 'light', init_git=False)
        self.assertFalse((project/'.local').exists())
        self.assertEqual(list(project.rglob('*.pyc')), [])

    def test_guided_choices(self):
        with patch('builtins.input', side_effect=['9', 'x', '2']):
            self.assertEqual(quiet(m.choose_profile)[0], 'production')
        for choose, default in ((m.choose_profile, 'enterprise'), (m.choose_agent, 'claude'), (m.choose_autonomy, 'autonomous')):
            with patch('builtins.input', return_value=''):
                self.assertEqual(quiet(choose)[0], default)

    def test_command_line(self):
        code, out, _ = quiet(m.main, ['new', '--profile', 'light', '--agent', 'claude', '--path', str(self.dir/'app'), '--no-git'])
        self.assertEqual(code, 0)
        self.assertIn('Autonome', out)
        self.assertEqual(json.loads(read(self.dir/'app/starter.project.json'))['autonomy'], 'autonomous')
        code, _, err = quiet(m.main, ['new', '--profile', 'light', '--agent', 'claude', '--path', str(self.dir/'app'), '--no-git'])
        self.assertEqual(code, 1)
        self.assertIn('existe déjà', err)


class InstallTests(Base):
    def test_install_twice_then_refuse_any_difference(self):
        quiet(m.install_skill, 'both', self.dir)
        _, out, _ = quiet(m.install_skill, 'both', self.dir)
        self.assertEqual(out.count('identique'), 2)
        for name in ('SKILL.md', 'autonomy.json', 'template/AGENTS.md', 'manifests/0.2.1.sha256'):
            file = self.dir/'.claude/skills/ai-starter'/name
            before = file.read_bytes()
            file.write_text('custom', encoding='utf-8')
            with self.subTest(name=name), self.assertRaises(ValueError):
                quiet(m.install_skill, 'claude', self.dir)
            self.assertEqual(read(file), 'custom')
            file.write_bytes(before)

    def test_installed_skill_creates_and_compares(self):
        quiet(m.install_skill, 'claude', self.dir)
        installed = self.dir/'.claude/skills/ai-starter/launcher.py'
        other = importlib.util.spec_from_file_location('installed', installed)
        module = importlib.util.module_from_spec(other)
        other.loader.exec_module(module)
        self.assertEqual(module.source(), m.source())
        project = module.create(self.dir/'app', 'light', init_git=False)
        self.assertEqual(json.loads(read(project/'starter.project.json'))['starter_commit'], m.source()['commit'])
        self.assertEqual(module.compare(project)[1]['merge'], [])


class CompareTests(Base):
    """Un projet né de la version précédente, avec tous les cas qu'une mise à jour doit distinguer."""
    def setUp(self):
        super().setUp()
        self.kit = self.dir/'kit'
        self.old = {'same.md': 'a', 'changed.md': 'v1', 'both.md': 'v1', 'local.md': 'a', 'gone.md': 'a', 'gone-local.md': 'a', 'erased.md': 'v1', 'erased-same.md': 'a'}
        new = {'same.md': 'a', 'changed.md': 'v2', 'both.md': 'v2', 'local.md': 'a', 'erased.md': 'v2', 'erased-same.md': 'a', 'new.md': 'a', 'caught-up.md': 'a'}
        for name, text in new.items():
            self.write('kit/template', name, text)
        (self.kit/'manifests').mkdir()
        (self.kit/'manifests/0.1.0.sha256').write_text(''.join(f'{m.digest(text.encode())}  {name}\n' for name, text in self.old.items()), encoding='utf-8')
        for name, text in {'same.md': 'a', 'changed.md': 'v1', 'both.md': 'projet', 'local.md': 'projet', 'gone.md': 'a', 'gone-local.md': 'projet', 'caught-up.md': 'a', 'own.md': 'x',
                           'starter.project.json': '{"starter_version": "0.1.0"}'}.items():
            self.write('projet', name, text)
        for attribute, value in (('TEMPLATE', self.kit/'template'), ('MANIFESTS', self.kit/'manifests')):
            patcher = patch.object(m, attribute, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def write(self, folder, name, text):
        path = self.dir/folder/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def test_each_file_goes_to_one_group_and_nothing_is_written(self):
        before = self.snapshot(self.dir/'projet')
        version, groups = m.compare(self.dir/'projet')
        self.assertEqual(version, '0.1.0')
        self.assertEqual(groups, {'add': ['new.md'], 'replace': ['changed.md'], 'merge': ['both.md'], 'retired': ['gone.md'],
                                  'deleted': ['erased-same.md', 'erased.md'], 'kept': ['gone-local.md', 'local.md'], 'current': ['caught-up.md', 'same.md']})
        code, out, _ = quiet(m.main, ['compare', '--path', str(self.dir/'projet')])
        self.assertEqual(code, 0)
        self.assertIn('Lecture seule', out)
        self.assertNotIn('own.md', out)
        self.assertEqual(self.snapshot(self.dir/'projet'), before)

    def test_windows_line_endings_are_not_a_change(self):
        (self.kit/'template/same.md').write_bytes(b'a\nb\n')
        (self.dir/'projet/same.md').write_bytes(b'a\r\nb\r\n')
        self.assertIn('same.md', m.compare(self.dir/'projet')[1]['current'])

    def test_unknown_origin_is_refused(self):
        for text in ('{"starter_version": "9.9.9"}', '{"starter_version": "../0.1.0"}', '{}'):
            self.write('projet', 'starter.project.json', text)
            with self.subTest(text=text), self.assertRaises(ValueError):
                m.compare(self.dir/'projet')
        with self.assertRaises(ValueError):
            m.compare(self.dir)


class ReleaseTests(unittest.TestCase):
    """Ce qu'une publication oublie facilement."""
    def test_manifest_matches_the_template(self):
        manifest = m.MANIFESTS/f'{m.VERSION}.sha256'
        self.assertTrue(manifest.is_file(), 'lancer : python3 starter.py manifest')
        self.assertEqual(m.read_manifest(manifest), m.fingerprints(m.TEMPLATE),
                         'modèle modifié : changer starter_version si la version est déjà publiée, puis lancer « python3 starter.py manifest »')

    @unittest.skipUnless(HAS_GIT, 'Git absent')
    def test_published_manifest_is_never_rewritten(self):
        with tempfile.TemporaryDirectory() as name:
            kit = Path(name)
            for command in (('init', '-q'), ('-c', 'user.name=Essai', '-c', 'user.email=essai@example.invalid', 'commit', '-q', '--allow-empty', '-m', 'x')):
                subprocess.run(['git', *command], cwd=kit, check=True)
            with patch.object(m, 'ROOT', kit), patch.object(m, 'MANIFESTS', kit/'manifests'), patch.object(m, 'fingerprints', return_value={'a.md': '1'}) as found:
                manifest = m.write_manifest()
                found.return_value = {'a.md': '2'}
                m.write_manifest()  # pas encore publiée
                subprocess.run(['git', 'tag', f'v{m.VERSION}'], cwd=kit, check=True)
                m.write_manifest()  # publiée, mais identique
                found.return_value = {'a.md': '3'}
                with self.assertRaises(ValueError):
                    m.write_manifest()
                self.assertEqual(m.read_manifest(manifest), {'a.md': '2'})

    def test_changelog_starts_with_this_version(self):
        titles = re.findall(r'^## (\d+\.\d+\.\d+) — ', read(HERE/'CHANGELOG.md'), re.M)
        self.assertEqual(titles[0], m.VERSION)
        self.assertEqual(titles, sorted(titles, key=lambda v: tuple(map(int, v.split('.'))), reverse=True))

    def test_version_is_written_in_one_place(self):
        for path in [HERE/'README.md', HERE/'skill/ai-starter/SKILL.md', *m.TEMPLATE.rglob('*.md')]:
            self.assertNotRegex(read(path), r'(socle|starter|kit|bundle) (: )?\d+\.\d+\.\d+', path.name)

    def test_template_cites_only_files_it_ships(self):
        shipped = set(m.fingerprints(m.TEMPLATE))
        for path in m.TEMPLATE.rglob('*.md'):
            for cited in re.findall(r'`((?:docs|scripts|templates|specs|\.claude|\.githooks)/[\w./-]+\.\w+)`', read(path)):
                if cited not in LATER:
                    self.assertIn(cited, shipped, f'{path.relative_to(m.TEMPLATE)} cite {cited}')

    def test_shell_scripts_are_executable(self):
        if not HAS_GIT or not (HERE/'.git').exists():
            self.skipTest('hors dépôt Git')
        listing = subprocess.run(['git', 'ls-files', '--stage', '--', 'skill'], cwd=HERE, capture_output=True, encoding='utf-8', check=True).stdout
        modes = {line.split('\t')[1]: line[:6] for line in listing.splitlines()}
        for name in ('.githooks/pre-push', 'scripts/agent/prepare.sh', 'scripts/agent/secrets.sh'):
            self.assertEqual(modes.get(f'skill/ai-starter/template/{name}'), '100755', name)


# Fichiers que le projet crée lui-même plus tard.
LATER = {'scripts/agent/prepare-project.sh', 'docs/plans/lots/NN-nom.md', 'docs/archive/decisions-AAAA-MM.md'}

if __name__ == '__main__':
    unittest.main()

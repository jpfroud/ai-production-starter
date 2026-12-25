"""Essaie les outils du modèle dans des projets jetables, avec un dossier personnel vide.

Réseau nécessaire une fois, pour télécharger gitleaks. GStack et Spec Kit sont remplacés par des doublures :
ces tests portent sur ce que fait le kit autour d'eux (version, commit, réglages, reprise), pas sur eux.
"""
import importlib.util
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('launcher', HERE/'skill'/'ai-starter'/'launcher.py')
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


def find_bash():
    if os.name != 'nt':
        return '/bin/bash'  # la 3.2 sous macOS
    # Sous Windows, « bash » désigne souvent WSL : prendre celui de Git, qui lance aussi les hooks.
    return next(str(folder/'bin/bash.exe') for folder in Path(shutil.which('git')).resolve().parents if (folder/'bin/bash.exe').is_file())


BASH = find_bash()
# Sans Spec Kit, même s'il est installé sur le poste.
PATH = os.pathsep.join(folder for folder in os.environ['PATH'].split(os.pathsep) if not list(Path(folder or '.').glob('specify*')))


class Project(unittest.TestCase):
    profile, agent = 'light', 'claude'

    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name).resolve()
        self.home = self.dir/'home'
        self.home.mkdir()
        (self.home/'.gitconfig').write_text('[user]\n\tname = Essai\n\temail = essai@example.invalid\n[init]\n\tdefaultBranch = main\n', encoding='utf-8')
        self.env = {**os.environ, 'PATH': PATH, 'HOME': str(self.home), 'USERPROFILE': str(self.home), 'GIT_CONFIG_GLOBAL': str(self.home/'.gitconfig')}
        for name in ('CLAUDE_CODE_REMOTE', 'CLAUDE_CONFIG_DIR', 'GITLEAKS'):
            self.env.pop(name, None)
        self.app = launcher.create(self.dir/'mon projet', self.profile, self.agent)
        self.git('add', '-A')
        self.git('commit', '-qm', 'Depart')

    def run_in(self, folder, *command, code=0):
        result = subprocess.run(command, cwd=folder, env=self.env, stdin=subprocess.DEVNULL, capture_output=True, encoding='utf-8', errors='replace', timeout=300)
        output = result.stdout + result.stderr
        if code is not None:
            self.assertEqual(result.returncode, code, output)
        return output

    def git(self, *arguments, code=0, folder=None):
        return self.run_in(folder or self.app, 'git', *arguments, code=code)

    def script(self, name, *arguments, code=0):
        return self.run_in(self.app, BASH, f'scripts/agent/{name}.sh', *arguments, code=code)

    def write(self, path, text, executable=False):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8', newline='\n')
        if executable:
            path.chmod(0o755)

    def line_to_add(self, file):
        """La ligne que « prepare » demande d'ajouter à ce fichier, quand d'autres hooks sont en place."""
        output = self.script('prepare')
        self.assertIn(f"NON ACTIVÉ : d'autres hooks Git sont en place. Rendre {file} exécutable (chmod +x) et y ajouter, sous la ligne « #! » : ", output)
        return output.split('« #! » : ')[1].splitlines()[0]

    def commit(self, name, text):
        self.write(self.app/name, text)
        self.git('add', '-A')
        self.git('commit', '-qm', name)
        return self.git('rev-parse', 'HEAD').strip()


class GeneratedProjectTests(Project):
    def test_every_profile_and_agent_passes_its_own_checks(self):
        python = sys.executable
        for profile in launcher.PROFILES:
            for agent in launcher.AGENTS:
                with self.subTest(profile=profile, agent=agent):
                    app = launcher.create(self.dir/f'{profile}-{agent}', profile, agent)
                    for command in ((python, 'scripts/check_starter.py'), (python, 'scripts/check_project_docs.py', '--release'),
                                    (python, 'scripts/check_exceptions.py'), (python, '-m', 'unittest', 'discover', '-s', 'tests/starter'),
                                    ('node', 'scripts/test_hook.cjs')):
                        self.run_in(app, *command)


class PrepareTests(Project):
    def serve(self, source, url):
        """Répond avec ce dépôt local aux demandes faites à cette adresse ; rend son dernier commit."""
        with (self.home/'.gitconfig').open('a', encoding='utf-8') as config:
            config.write(f'[url "{source.as_uri()}"]\n\tinsteadOf = {url}\n')
        return self.git('rev-parse', 'HEAD', folder=source).strip()

    def fake_gstack(self, **files):
        """Ses commandes notent ce qu'on leur demande."""
        source = self.dir/'gstack'
        record = 'echo "$(basename "$0") $*" >>"$HOME/gstack.log"\n'
        self.write(source/'VERSION', '9.9.9\n')
        self.write(source/'.gitattributes', '* -text\n')
        self.write(source/'bin/gstack-config', '#!/usr/bin/env bash\n' + record)
        self.write(source/'setup', files.get('setup') or '#!/usr/bin/env bash\ncase $* in --help) echo "--pack --yes"; exit ;; esac\n' + record)
        for command in (('init', '-q'), ('add', '-A'), ('update-index', '--chmod=+x', 'setup', 'bin/gstack-config'), ('commit', '-qm', 'x'), ('tag', '-am', 'x', 'v9.9.9')):
            self.git(*command, folder=source)
        return self.serve(source, 'https://github.com/garrytan/gstack.git')

    def pin(self, **tools):
        path = self.app/'starter.project.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        data['tools'].update(tools)
        path.write_text(json.dumps(data), encoding='utf-8')

    def log(self):
        path = self.home/'gstack.log'
        return path.read_text(encoding='utf-8').splitlines() if path.is_file() else []

    @property
    def installed(self):
        return self.home/'.claude/skills/gstack'

    def test_new_project_then_again(self):
        first = self.script('prepare')
        self.assertIn('Historique Git : complet', first)
        self.assertIn('aucun verrou', first)
        self.assertIn('poussée : activé', first)
        self.assertIn('poussée : actif', self.script('prepare'))
        self.assertEqual(self.git('status', '--porcelain'), '')
        self.assertEqual([path.name for path in self.home.iterdir()], ['.gitconfig'])

    def test_other_git_hooks_are_kept(self):
        hook = self.app/'.git/hooks/pre-push'
        self.write(hook, '#!/bin/sh\n# personnel, sans .githooks/pre-push\n', executable=True)  # le citer ne suffit pas
        line = self.line_to_add('.git/hooks/pre-push')
        self.assertIn('personnel', hook.read_text(encoding='utf-8'))
        self.write(hook, f'#!/bin/sh\n{line}\n')
        self.assertIn('poussée : actif', self.script('prepare'))
        if os.name != 'nt':  # Git ignore un hook qui n'est pas exécutable
            hook.chmod(0o644)
            self.line_to_add('.git/hooks/pre-push')
        hook.unlink()
        self.git('config', 'core.hooksPath', 'ailleurs')
        self.line_to_add('ailleurs/pre-push')
        self.assertFalse(hook.exists() or (self.app/'ailleurs').exists())

    def test_husky_file_to_edit_is_the_one_it_keeps(self):
        for folder in ('.husky', 'web/.husky'):
            with self.subTest(folder=folder):
                self.git('config', 'core.hooksPath', f'{folder}/_')
                self.write(self.app/folder/'_/pre-push', '#!/bin/sh\n', executable=True)
                self.write(self.app/folder/'pre-push', self.line_to_add(f'{folder}/pre-push') + '\n')
                self.assertIn('poussée : actif', self.script('prepare'))

    def test_opening_a_branch_runs_none_of_its_hooks(self):
        self.script('prepare')
        self.git('switch', '-qc', 'inconnue')
        self.write(self.app/'.githooks/post-checkout', '#!/bin/sh\n: >"$HOME/execute"\n', executable=True)
        self.git('add', '-A')
        self.git('commit', '-qm', 'Hook ajoute')
        self.git('switch', '-q', 'main')
        self.git('switch', '-q', 'inconnue')
        self.assertFalse((self.home/'execute').exists())

    def test_shallow_clone_is_completed(self):
        self.commit('a.txt', 'a')
        self.git('clone', '-q', '--depth', '1', self.app.as_uri(), 'court', folder=self.dir)
        self.app = self.dir/'court'
        self.assertIn('Historique Git : complété', self.script('prepare'))
        self.assertEqual(self.git('rev-list', '--count', 'HEAD').strip(), '2')

    def test_failure_is_reported_without_hiding_the_rest(self):
        self.write(self.app/'package-lock.json', '{')
        self.write(self.app/'package.json', '{}')
        self.write(self.app/'scripts/agent/prepare-project.sh', 'echo étape lancée\n')
        output = self.script('prepare', code=1)
        self.assertIn('Dépendances : ÉCHEC, journal .local/logs/dependencies.log', output)
        self.assertIn('Historique Git : complet', output)
        self.assertIn('Étape du projet : prêt', output)
        self.write(self.app/'scripts/agent/prepare-project.sh', 'exit 3\n')
        self.assertIn('Étape du projet : ÉCHEC', self.script('prepare', code=1))

    def test_tools_wait_for_a_pinned_version(self):
        output = self.script('prepare', '--tools')
        self.assertEqual(output.count('version non fixée'), 2)
        self.assertFalse((self.home/'.claude').exists())

    def test_gstack_is_installed_once_at_the_pinned_commit(self):
        commit = self.fake_gstack()
        self.pin(gstack={'tag': 'v9.9.9', 'commit': commit})
        self.assertIn('GStack : v9.9.9 prêt', self.script('prepare', '--tools'))
        self.assertEqual(self.log(), ['gstack-config set telemetry off', 'gstack-config set cross_project_learnings false', 'gstack-config set proactive core',
                                      'gstack-config set skill_contracts on', 'setup --no-browser --quiet --pack design --add-include qa-only --yes'])
        self.assertIn('GStack : v9.9.9 prêt', self.script('prepare', '--tools'))
        self.assertEqual(len(self.log()), 5)
        self.pin(gstack={'tag': 'v9.9.10', 'commit': 'a' * 40})
        self.assertIn('déjà installé en 9.9.9, différent de v9.9.10', self.script('prepare', '--tools'))
        self.assertEqual(self.git('rev-parse', 'HEAD', folder=self.installed).strip(), commit)

    def test_moved_tag_installs_nothing(self):
        self.fake_gstack()
        self.pin(gstack={'tag': 'v9.9.9', 'commit': 'a' * 40})
        self.assertIn("rien n'est installé", self.script('prepare', '--tools', code=1))
        self.assertFalse(self.installed.exists())
        self.assertEqual(self.log(), [])

    def test_interrupted_installation_is_finished_next_time(self):
        commit = self.fake_gstack(setup='#!/usr/bin/env bash\necho "setup $*" >>"$HOME/gstack.log"\n[ -f "$HOME/ok" ]\n')
        self.pin(gstack={'tag': 'v9.9.9', 'commit': commit})
        self.assertIn('GStack : ÉCHEC', self.script('prepare', '--tools', code=1))
        self.write(self.home/'ok', '')
        self.assertIn('GStack : v9.9.9 prêt', self.script('prepare', '--tools'))
        self.assertEqual(self.log()[-1], 'setup --no-browser --quiet')

    def test_a_person_s_own_gstack_is_left_alone(self):
        commit = self.fake_gstack()
        self.git('clone', '-q', 'https://github.com/garrytan/gstack.git', str(self.installed), folder=self.dir)
        self.pin(gstack={'tag': 'v9.9.9', 'commit': commit})
        self.assertIn('GStack : v9.9.9 prêt', self.script('prepare', '--tools'))
        self.assertEqual(self.log(), [])

    def test_odd_versions_are_refused(self):
        for pinned in ({'tag': '--upload-pack=x', 'commit': 'a' * 40}, {'tag': 'v1.0', 'commit': 'main'}):
            with self.subTest(pinned=pinned):
                self.pin(gstack=pinned)
                self.assertIn('ne désigne pas une version', self.script('prepare', '--tools', code=1))
        self.assertFalse((self.home/'.claude').exists())

    def test_spec_kit_is_installed_at_the_pinned_commit(self):
        tools = self.home/'.local/bin'
        self.write(tools/'uv', '#!/usr/bin/env bash\necho "uv $*" >>"$HOME/uv.log"\ncase $* in\n'
                   '  *install*) printf "#!/bin/sh\\n" >"$HOME/.local/bin/specify"; chmod +x "$HOME/.local/bin/specify" ;;\n'
                   '  "tool list") echo "specify-cli v8.8.8" ;;\nesac\n', executable=True)
        self.git('tag', 'v8.8.8')
        self.git('tag', '-am', 'x', 'v8.8.7')
        commit = self.serve(self.app, 'https://github.com/github/spec-kit.git')
        self.pin(spec_kit={'tag': 'v8.8.8', 'commit': 'b' * 40})  # un commit que l'étiquette ne désigne pas
        self.assertIn("rien n'est installé", self.script('prepare', '--tools', code=1))
        self.assertFalse((self.home/'uv.log').exists())
        self.pin(spec_kit={'tag': 'v8.8.7', 'commit': commit})  # étiquette annotée, puis simple
        self.assertIn('autre version que v8.8.7', self.script('prepare', '--tools'))
        (tools/'specify').unlink()
        (self.home/'uv.log').unlink()
        self.pin(spec_kit={'tag': 'v8.8.8', 'commit': commit})
        for _ in range(2):
            self.assertIn('Spec Kit : v8.8.8 prêt', self.script('prepare', '--tools'))
        calls = (self.home/'uv.log').read_text(encoding='utf-8').splitlines()
        self.assertEqual([call for call in calls if 'install' in call],
                         ['uv tool install --quiet specify-cli --from git+https://github.com/github/spec-kit.git@' + commit])
        self.pin(spec_kit={'tag': 'v8.8.9', 'commit': commit})
        self.assertIn('autre version que v8.8.9', self.script('prepare', '--tools'))

    def test_cloud_session_gets_the_report_even_after_a_failure(self):
        self.write(self.app/'package-lock.json', '{')
        self.env['CLAUDE_CODE_REMOTE'] = 'true'
        output = json.loads(self.run_in(self.home, 'node', str(self.app/'.claude/hooks/session-start.cjs')))['hookSpecificOutput']
        self.assertEqual((output['hookEventName'], output['reloadSkills']), ('SessionStart', True))
        self.assertIn('Dépendances : ÉCHEC', output['additionalContext'])
        self.assertIn('Historique Git : complet', output['additionalContext'])


class CodexPrepareTests(Project):
    agent = 'codex'

    def test_gstack_for_claude_is_not_installed(self):
        self.assertIn('GStack : projet Codex', self.script('prepare', '--tools'))
        self.assertFalse((self.home/'.claude').exists())


class SecretTests(Project):
    tool = None

    def setUp(self):
        super().setUp()
        if SecretTests.tool is None:  # une seule fois : téléchargement et contrôle de l'empreinte
            self.script('secrets')
            found = next((self.app/'.local').glob('gitleaks-*/gitleaks' + ('.exe' if os.name == 'nt' else '')))
            keep = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
            self.addClassCleanup(keep.cleanup)
            SecretTests.tool = shutil.copy2(found, keep.name)
        self.env['GITLEAKS'] = Path(SecretTests.tool).as_posix()
        self.script('prepare')
        self.git('init', '-q', '--bare', 'distant.git', folder=self.dir)
        self.git('remote', 'add', 'origin', (self.dir/'distant.git').as_uri())
        self.git('push', '-q', 'origin', 'main')

    def remote(self, branch='main'):
        return self.git('ls-remote', 'origin', branch).split('\t')[0]

    def secret(self):
        return 'ghp_' + ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789') for _ in range(36))

    def test_push_with_a_secret_is_refused_without_showing_it(self):
        before, value = self.remote(), self.secret()
        self.commit('essai.txt', f'token = "{value}"\n')
        output = self.git('push', 'origin', 'main', code=1)
        self.assertIn('Secret probable', output)
        self.assertNotIn(value, output)
        self.commit('essai.txt', 'plus rien\n')  # l'effacer ensuite ne suffit pas : il reste dans l'historique
        self.git('push', 'origin', 'main', code=1)
        self.assertEqual(self.remote(), before)
        self.git('reset', '-q', '--hard', before)
        clean = self.commit('propre.txt', 'rien\n')
        self.git('push', 'origin', 'main')
        self.assertEqual(self.remote(), clean)

    def test_only_new_commits_are_checked_before_a_push_and_all_of_them_in_ci(self):
        self.commit('essai.txt', f'token = "{self.secret()}"\n')
        self.git('push', '--no-verify', '-q', 'origin', 'main')
        self.commit('propre.txt', 'rien\n')
        self.script('secrets')
        self.script('secrets', '--all', code=1)
        self.git('push', 'origin', 'main')
        self.script('secrets', 'HEAD', (self.dir/'absent.git').as_uri(), code=1)  # dépôt distant muet : tout est relu
        self.git('checkout', '-q', '--orphan', 'neuve')  # le résultat ne dépend pas des autres branches
        (self.app/'essai.txt').unlink()
        self.git('add', '-A')
        self.git('commit', '-qm', 'Neuve')
        self.script('secrets', '--all')

    def test_what_another_remote_already_has_is_checked_again(self):
        self.commit('essai.txt', f'token = "{self.secret()}"\n')
        self.git('push', '--no-verify', '-q', 'origin', 'main')  # connu du dépôt privé
        self.git('init', '-q', '--bare', 'public.git', folder=self.dir)
        public = (self.dir/'public.git').as_uri()
        self.git('push', public, 'main', code=1)
        self.git('remote', 'add', 'public', public)
        self.git('push', 'public', 'main', code=1)
        self.git('remote', 'set-url', 'origin', public)  # même nom, autre dépôt
        self.git('push', 'origin', 'main', code=1)
        self.assertEqual(self.git('ls-remote', public), '')

    def test_secret_added_while_merging_is_seen(self):
        start = self.remote()
        for name in ('un', 'deux'):
            self.git('switch', '-qc', name, start)
            self.commit(f'{name}.txt', name)
        for file, *others in (('un.txt', 'un'), ('trois.txt', 'un', 'deux')):  # un conflit, puis une fusion à trois
            with self.subTest(others=others):
                self.git('switch', '-qC', 'main', start)
                self.commit(file, 'main')
                self.git('merge', '-q', '--no-commit', *others, code=None)
                self.commit(file, f'token = "{self.secret()}"\n')
                self.assertEqual(self.git('log', '-1', '--format=%P').count(' '), len(others))
                self.git('push', 'origin', 'main', code=1)
                self.script('secrets', '--all', code=1)

    def test_usual_ways_to_silence_the_tool_do_not_work(self):
        self.commit('essai.txt', f'token = "{self.secret()}"  # gitleaks:allow\n')
        self.script('secrets', code=1)
        rules, attributes = '[extend]\nuseDefault = true\n[[allowlists]]\npaths = ["essai.txt"]\n', self.app/'.git/info/attributes'
        self.write(self.dir/'regles.toml', rules)
        for name, value in (('GITLEAKS_CONFIG', str(self.dir/'regles.toml')), ('GITLEAKS_CONFIG_TOML', rules)):
            self.env[name] = value
            self.script('secrets', code=1)
            del self.env[name]
        self.git('config', 'color.ui', 'always')  # réglage courant, qui aveuglait l'outil
        self.script('secrets', code=1)
        self.write(attributes, 'essai.txt -diff\n')  # souvent posé pour alléger l'affichage
        self.script('secrets', code=1)
        self.write(attributes, 'essai.txt diff=essai\n')
        self.git('config', 'diff.essai.textconv', 'echo rien #')
        self.script('secrets', code=1)
        self.git('checkout', '-q', '--orphan', 'racine')
        self.git('commit', '-qm', 'Racine')
        self.git('config', 'log.showRoot', 'false')  # cacherait le premier commit
        self.script('secrets', code=1)
        self.write(self.app/'.gitleaks.toml', rules)
        self.assertIn('.gitleaks.toml', self.script('secrets', code=2))

    def test_another_hook_may_read_the_list_too(self):
        hook, before = self.app/'.git/hooks/pre-push', self.remote()
        self.write(hook, '#!/bin/sh\n', executable=True)
        line = self.line_to_add('.git/hooks/pre-push')
        reader = 'cat >"$HOME/liste"'  # comme Git LFS, lit la liste entière de ce qui part
        for body in ((line, reader), (reader, line)):
            with self.subTest(body=body):
                self.write(hook, '\n'.join(('#!/bin/sh', *body, '')), executable=True)
                self.commit('essai.txt', f'token = "{self.secret()}"\n')
                self.git('push', 'origin', 'main', code=1)
                self.assertEqual(self.remote(), before)
                self.git('reset', '-q', '--hard', before)
                before = self.commit('propre.txt', f'{before}\n')
                self.git('push', 'origin', 'main')
                self.assertEqual(self.remote(), before)
                self.assertIn('refs/heads/main', (self.home/'liste').read_text(encoding='utf-8'))
        self.write(hook, f'#!/bin/sh\n{line}\n', executable=True)
        self.git('switch', '-qc', 'autre')
        self.commit('essai.txt', f'token = "{self.secret()}"\n')
        self.git('switch', '-q', 'main')
        self.git('push', 'origin', 'autre', code=1)  # c'est ce qui part qui compte, pas la branche ouverte

    def test_branch_without_the_check_says_so(self):
        self.git('rm', '-q', '.githooks/pre-push')
        self.git('commit', '-qm', 'Sans controle')
        self.assertIn('Branche sans contrôle des secrets', self.git('push', 'origin', 'main'))

    def test_branch_deletion_passes(self):
        self.git('push', '-q', 'origin', 'main:essai')
        self.git('push', 'origin', '--delete', 'essai')
        self.assertEqual(self.remote('essai'), '')

    def test_false_alarm_needs_a_dated_entry(self):
        commit = self.commit('a/essai.txt', f'token = "{self.secret()}"\n')
        entry = f'{commit}:a/essai.txt:github-pat:1'
        self.assertIn(entry, self.script('secrets', code=1))
        self.write(self.app/'.gitleaksignore', entry + '\n')
        self.git('config', 'diff.noprefix', 'true')  # retirerait un dossier de l'empreinte
        self.script('secrets')
        self.assertIn(entry, self.run_in(self.app, sys.executable, 'scripts/check_exceptions.py', code=1))

    def test_doubt_never_passes(self):
        self.script('secrets', 'inconnu', code=2)
        self.commit('a.txt', 'a')
        self.git('push', '-q', 'origin', 'main')
        self.git('clone', '-q', '--depth', '1', (self.dir/'distant.git').as_uri(), 'court', folder=self.dir)
        self.assertIn('Historique incomplet', self.run_in(self.dir/'court', BASH, 'scripts/agent/secrets.sh', '--all', code=2))
        self.env['GITLEAKS'] = str(self.dir/'absent')
        self.assertIn('ne pas conclure', self.script('secrets', code=2))
        self.commit('propre.txt', 'rien\n')
        self.git('push', 'origin', 'main', code=1)
        (self.app/'.git').rename(self.dir/'ailleurs')
        self.script('secrets', code=128)


if __name__ == '__main__':
    unittest.main()

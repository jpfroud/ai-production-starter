import importlib.util, tempfile, unittest, json, shutil
from pathlib import Path
from unittest.mock import patch
p=Path(__file__).parent/'skill'/'ai-starter'/'launcher.py'
spec=importlib.util.spec_from_file_location('launcher',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class LauncherTests(unittest.TestCase):
    def test_all_profiles_and_hosts(self):
        with tempfile.TemporaryDirectory() as d:
            for profile in m.PROFILES:
                for agent in ('codex','claude'):
                    t=m.create(Path(d)/(profile+'-'+agent),profile,agent,False)
                    cfg=json.loads((t/'starter.project.json').read_text())
                    self.assertEqual((cfg['profile'],cfg['agent']),(profile,agent))
                    self.assertIn(m.PROFILES[profile]['policy'],(t/'docs/engineering/active-profile.md').read_text())
                    self.assertTrue((t/'.agents/skills/starter-bootstrap/SKILL.md').is_file())
    def test_refuses_existing(self):
        with tempfile.TemporaryDirectory() as d:
            t=Path(d)/'app';t.mkdir();(t/'sentinel').write_text('keep')
            with self.assertRaises(ValueError): m.create(t,'enterprise','codex',False)
            self.assertEqual((t/'sentinel').read_text(),'keep')
    def test_git(self):
        if not shutil.which('git'): self.skipTest('Git missing')
        with tempfile.TemporaryDirectory() as d:
            t=m.create(Path(d)/'app','production','codex')
            self.assertTrue((t/'.git/HEAD').is_file())
    def test_install_idempotence_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            m.install_skill('both',d);m.install_skill('both',d)
            f=Path(d)/'.agents/skills/ai-starter/SKILL.md';f.write_text('custom')
            with self.assertRaises(ValueError): m.install_skill('codex',d)
            self.assertEqual(f.read_text(),'custom')
    def test_installed_template_detects_changes(self):
        with tempfile.TemporaryDirectory() as d:
            m.install_skill('codex',d)
            f=Path(d)/'.agents/skills/ai-starter/template/AGENTS.md'
            f.write_text('custom')
            with self.assertRaises(ValueError): m.install_skill('codex',d)
            self.assertEqual(f.read_text(),'custom')
    def test_guided_choice(self):
        with patch('builtins.input',side_effect=['9','2']): self.assertEqual(m.choose_profile(),'production')
if __name__=='__main__':unittest.main()

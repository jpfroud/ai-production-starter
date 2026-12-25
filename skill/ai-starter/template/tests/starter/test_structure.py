import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

root = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('starter', root/'scripts/check_starter.py')
starter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(starter)


def copy(folder):
    project = Path(folder)/'project'
    shutil.copytree(root, project, ignore=shutil.ignore_patterns('.git', '__pycache__', '.local', 'node_modules', '.venv'))
    return project


def change(path, update):
    data = json.loads(path.read_text(encoding='utf-8'))
    update(data)
    path.write_text(json.dumps(data), encoding='utf-8')


class StructureTests(unittest.TestCase):
    def test_pack(self):
        self.assertEqual(starter.check(root), [])

    def test_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(starter.check(Path(folder)))

    def test_removed_hooks_and_unsafe_mode(self):
        with tempfile.TemporaryDirectory() as folder:
            project = copy(folder)
            change(project/'.claude/settings.json', lambda data: data.update(hooks={}, permissions={'defaultMode': 'bypassPermissions'}))
            errors = starter.check(project)
            self.assertIn('Invalid UserPromptSubmit hook config', errors)
            self.assertIn('Invalid SessionStart hook config', errors)
            self.assertIn('Unsafe permission mode', errors)

    def test_profile_mismatch(self):
        with tempfile.TemporaryDirectory() as folder:
            project = copy(folder)
            change(project/'starter.project.json', lambda data: data.update(profile='enterprise' if data['profile'] == 'light' else 'light'))
            self.assertIn('Profile mismatch', starter.check(project))

    def test_autonomy_must_be_chosen(self):
        for value in (None, 'total'):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as folder:
                project = copy(folder)
                change(project/'starter.project.json', lambda data: data.update(autonomy=value))
                self.assertTrue(any('Unknown autonomy' in error for error in starter.check(project)))

    def test_skill_copies_stay_identical(self):
        with tempfile.TemporaryDirectory() as folder:
            project = copy(folder)
            (project/'.agents/skills/starter-resume/SKILL.md').write_text('autre', encoding='utf-8')
            self.assertIn('starter-resume: .claude and .agents copies differ', starter.check(project))

    def test_preflight_has_no_uncaught_error(self):
        for agent in ('codex', 'claude'):
            result = subprocess.run([sys.executable, str(root/'scripts/preflight.py'), '--agent', agent], capture_output=True, encoding='utf-8', errors='replace', timeout=90)
            self.assertIn(result.returncode, (0, 1), result.stderr)
            self.assertNotIn('Traceback', result.stderr)
            self.assertIn('diagnostic', result.stdout)

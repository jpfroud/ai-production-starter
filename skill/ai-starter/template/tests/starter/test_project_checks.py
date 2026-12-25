from datetime import date
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

root = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, root/f'scripts/{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


docs, exceptions = load('check_project_docs'), load('check_exceptions')
TODAY = date(2030, 6, 15)


class Folder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def write(self, name, text):
        path = self.root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8', newline='')


class DocumentTests(Folder):
    def test_project_is_within_limits(self):
        self.assertEqual(docs.sizes(root), [])

    def test_size_counts_bytes_and_ignores_windows_line_endings(self):
        limit = docs.LIMITS['docs/plans/current.md']
        self.write('docs/plans/current.md', 'é\r\n' * (limit // 3))
        self.assertEqual(docs.sizes(self.root), [])
        self.write('docs/plans/current.md', 'é\n' * (limit // 3 + 1))
        self.assertEqual(len(docs.sizes(self.root)), 1)

    def test_every_lot_file_is_measured(self):
        self.write('docs/plans/lots/01-court.md', 'court')
        self.write('docs/plans/lots/02-long.md', 'x' * 15_001)
        self.assertEqual(len(docs.sizes(self.root)), 1)
        self.assertIn('02-long.md', docs.sizes(self.root)[0])

    def corrections(self, *statuses):
        rows = ''.join(f'| C-{n} | écran \\| geste | x | {status} | | |\n' for n, status in enumerate(statuses, 1))
        self.write(docs.CORRECTIONS, '# Corrections\n\n| ID | Constat | Par | Statut | Commit | Rejoué |\n|---|---|---|---|---|---|\n' + rows)
        return docs.open_corrections(self.root)

    def test_release_accepts_only_replayed_or_refused_corrections(self):
        self.assertEqual(self.corrections(), [])
        self.assertEqual(self.corrections('rejoué', '`refusé`', 'Rejoué'), [])
        self.assertEqual(len(self.corrections('à corriger', 'corrigé', 'rejoué', '', 'bientôt')), 4)

    def test_release_refuses_an_unreadable_register(self):
        self.assertTrue(docs.open_corrections(self.root))
        self.write(docs.CORRECTIONS, 'rien')
        self.assertTrue(docs.open_corrections(self.root))


class ExceptionTests(Folder):
    def item(self, **changes):
        item = {'id': 'EXC-01', 'tool': 'gitleaks', 'entries': ['abc:essai.js:generic:1'], 'reason': 'valeur publique', 'mitigation': 'aucune donnée derrière',
                'approved_by': 'responsable', 'approved_on': '2030-06-01', 'expires_on': '2030-06-15'}
        item.update(changes)
        return item

    def check(self, *items):
        self.write(exceptions.REGISTRY, json.dumps({'exceptions': list(items)}))
        return exceptions.check(self.root, TODAY)

    def test_project_registry_is_valid(self):
        self.assertEqual(exceptions.check(root), [])

    def test_valid_until_its_last_day(self):
        self.assertEqual(self.check(self.item()), [])
        self.assertIn('expirée', self.check(self.item(expires_on='2030-06-14'))[0])

    def test_incomplete_or_malformed(self):
        for change in ({'approved_by': ' '}, {'entries': []}, {'entries': 'abc'}, {'reason': None}, {'expires_on': 'bientôt'}, {'approved_on': '2030-06-16'}, {'expires_on': '2031-06-03'}):
            with self.subTest(change=change):
                self.assertEqual(len(self.check(self.item(**change))), 1)
        self.assertEqual(len(self.check(self.item(), self.item())), 1)
        self.assertEqual(len(self.check('texte')), 1)

    def test_unreadable_registry_fails(self):
        self.assertTrue(exceptions.check(self.root, TODAY))
        for text in ('{', '[]', '{"exceptions": {}}'):
            self.write(exceptions.REGISTRY, text)
            self.assertTrue(exceptions.check(self.root, TODAY))

    def test_every_ignored_line_is_registered_for_its_tool(self):
        self.write('.gitleaksignore', '# commentaire\n\nabc:essai.js:generic:1\n')
        self.assertEqual(self.check(self.item()), [])
        self.write('.trivyignore', '# commentaire\nCVE-2030-0001 exp:2031-01-01\n')
        self.assertIn('CVE-2030-0001', self.check(self.item())[0])
        self.assertEqual(self.check(self.item(), self.item(id='EXC-02', tool='Trivy', entries=['CVE-2030-0001'])), [])
        self.assertTrue(self.check(self.item(tool='trivy', entries=['CVE-2030-0001'])))

    def test_ignored_path_may_contain_spaces(self):
        entry = 'abc:mon guide #1.md:generic:1'
        self.write('.gitleaksignore', entry + '\n')
        self.assertIn(entry, self.check(self.item())[0])
        self.assertEqual(self.check(self.item(entries=[entry])), [])

    def test_unread_format_fails(self):
        self.write('.trivyignore.yaml', 'vulnerabilities: []')
        self.assertTrue(self.check(self.item()))


if __name__ == '__main__':
    unittest.main()

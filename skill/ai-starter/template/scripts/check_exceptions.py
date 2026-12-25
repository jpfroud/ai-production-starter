#!/usr/bin/env python3
"""Refuse une exception de sécurité incomplète, expirée ou absente du registre docs/security/exceptions.json."""
import argparse
from datetime import date
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = 'docs/security/exceptions.json'
FIELDS = ('id', 'tool', 'reason', 'mitigation', 'approved_by', 'approved_on', 'expires_on')
MAX_DAYS = 366  # une exception se réexamine au moins une fois par an
# Fichiers d'exceptions lus directement par les outils : chaque ligne doit être dans le registre.
IGNORE_FILES = {'.gitleaksignore': 'gitleaks', '.trivyignore': 'trivy'}
UNREADABLE = ('.trivyignore.yaml', '.trivyignore.yml')


def load(root):
    data = json.loads((root / REGISTRY).read_text(encoding='utf-8'))
    if not isinstance(data, dict) or not isinstance(data.get('exceptions'), list):
        raise ValueError(f'{REGISTRY} : liste « exceptions » attendue')
    return data['exceptions']


def check(root, today=None):
    today = today or date.today()
    try:
        exceptions = load(root)
    except (OSError, ValueError) as error:
        return [f'{REGISTRY} illisible : {error}']
    errors, covered, seen = [], {}, set()
    for position, item in enumerate(exceptions, 1):
        if not isinstance(item, dict):
            errors.append(f'Exception n° {position} : objet attendu.')
            continue
        name = item.get('id') or f'n° {position}'
        missing = [field for field in FIELDS if not isinstance(item.get(field), str) or not item[field].strip()]
        entries = item.get('entries')
        if not isinstance(entries, list) or not entries or not all(isinstance(entry, str) and entry.strip() for entry in entries):
            missing.append('entries')
        if missing:
            errors.append(f'{name} : champs à remplir : {", ".join(missing)}.')
            continue
        if name in seen:
            errors.append(f'{name} : identifiant utilisé deux fois.')
        seen.add(name)
        try:
            approved, expires = date.fromisoformat(item['approved_on']), date.fromisoformat(item['expires_on'])
        except ValueError:
            errors.append(f'{name} : dates attendues au format AAAA-MM-JJ.')
            continue
        if approved > today:
            errors.append(f'{name} : accord daté du futur ({approved}).')
        if expires < today:
            errors.append(f'{name} : expirée depuis le {expires}. Corriger, ou faire réexaminer par la personne responsable.')
        if (expires - approved).days > MAX_DAYS:
            errors.append(f'{name} : plus d\'un an entre accord et échéance.')
        covered.setdefault(item['tool'].strip().lower(), set()).update(entry.strip() for entry in entries)
    for file, tool in IGNORE_FILES.items():
        path = root / file
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines() if path.is_file() else [], 1):
            # Une empreinte gitleaks contient un chemin, donc parfois des espaces ; une ligne trivy porte des options.
            entry = line.strip() if tool == 'gitleaks' else ' '.join(line.split()[:1])
            if entry and not entry.startswith('#') and entry not in covered.get(tool, set()):
                errors.append(f'{file}:{number} : {entry} absent de {REGISTRY}.')
    for file in UNREADABLE:
        if (root / file).exists():
            errors.append(f'{file} n\'est pas lu par ce contrôle : utiliser .trivyignore, ou adapter le script.')
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', metavar='OUTIL', help='après contrôle, écrit les entrées de cet outil, une par ligne')
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors='replace')
    errors = check(ROOT)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    exceptions = load(ROOT)
    if args.list:
        for item in exceptions:
            if item['tool'].strip().lower() == args.list.lower():
                print('\n'.join(item['entries']))
    else:
        print(f'Exceptions de sécurité : {len(exceptions)}, toutes complètes, valides et enregistrées.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

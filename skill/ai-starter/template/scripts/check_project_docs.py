#!/usr/bin/env python3
"""Garde courts les documents relus à chaque session ; avec --release, refuse une correction laissée en plan."""
import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
# Tailles maximales en octets. Dépassement : archiver ce qui est clos (docs/engineering/sessions.md).
LIMITS = {
    'AGENTS.md': 12_000,
    'CLAUDE.md': 4_000,
    'docs/plans/current.md': 8_000,
    'docs/project/brief.md': 12_000,
    'docs/project/decisions.md': 30_000,
    'docs/plans/lots/*.md': 15_000,
}
CORRECTIONS = 'docs/quality/corrections.md'
OPEN, CLOSED = {'à corriger', 'corrigé'}, {'rejoué', 'refusé'}


def sizes(root):
    errors = []
    for pattern, limit in LIMITS.items():
        for path in sorted(root.glob(pattern)):
            size = len(path.read_bytes().replace(b'\r\n', b'\n'))
            if size > limit:
                errors.append(f'{path.relative_to(root).as_posix()} : {size} octets, maximum {limit}. Archiver ce qui est clos dans docs/archive/.')
    return errors


def open_corrections(root):
    path = root / CORRECTIONS
    if not path.is_file():
        return [f'{CORRECTIONS} absent : impossible de savoir si les corrections demandées sont faites.']
    column, errors = None, []
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if not line.lstrip().startswith('|'):
            continue
        cells = [cell.strip().strip('`').lower() for cell in re.split(r'(?<!\\)\|', line.strip())[1:-1]]
        if 'statut' in cells:
            column = cells.index('statut')
        elif column is not None and not all(re.fullmatch(r':?-+:?', cell) for cell in cells):
            status = cells[column] if column < len(cells) else ''
            if status not in CLOSED:
                note = 'pas encore rejoué sur la version livrée' if status in OPEN else 'statut inconnu'
                errors.append(f'{CORRECTIONS}:{number} : {cells[0] or "sans identifiant"}, « {status} », {note}.')
    if column is None:
        errors.append(f'{CORRECTIONS} : tableau avec une colonne « Statut » introuvable.')
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', action='store_true', help='avant une livraison : exige aussi que chaque correction soit rejouée ou refusée')
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors='replace')
    errors = sizes(ROOT) + (open_corrections(ROOT) if args.release else [])
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('Documents de pilotage dans les limites.' + (' Corrections toutes rejouées ou refusées.' if args.release else ''))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

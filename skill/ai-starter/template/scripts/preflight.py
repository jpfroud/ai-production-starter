#!/usr/bin/env python3
"""Read-only local prerequisite diagnostic; no install, network, or secrets."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


def version(cmd):
    # Use shell=False and a bounded timeout; .cmd launchers on Windows may require
    # an actual shell. Report this as unverified rather than invoking arbitrary shell.
    try:
        # Tools print UTF-8 whatever the console code page is.
        r = subprocess.run(cmd, capture_output=True, encoding='utf-8', errors='replace', timeout=8, check=False)
        output = (r.stdout or r.stderr).strip()
        # Spec Kit prints a banner first and its version further down.
        banner = re.search(r'CLI Version\s+(\S+)', output)
        return r.returncode == 0, [banner.group(1)] if banner else output.splitlines()[:1]
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, [type(exc).__name__]


def main():
    parser = argparse.ArgumentParser()
    project = json.loads((Path(__file__).resolve().parents[1]/"starter.project.json").read_text(encoding="utf-8"))
    parser.add_argument("--agent", choices=["codex","claude"], default=project.get("agent", "claude"))
    args = parser.parse_args()
    sys.stdout.reconfigure(errors='replace')

    def expected(tool):
        pinned = (project.get('tools') or {}).get(tool)
        tag = pinned.get('tag') if isinstance(pinned, dict) else pinned
        return f'project expects {tag}' if tag else 'no version pinned in starter.project.json'

    ok = sys.version_info >= (3, 11)
    print(f"Python: {sys.version.split()[0]} ({'OK' if ok else 'REQUIRED >= 3.11'})")
    for tool, version_args in [('git',['--version']),('node',['--version']),('bun',['--version']),('uv',['--version']),(args.agent,['--version'])]:
        binary = shutil.which(tool)
        if binary:
            passed, info = version([binary,*version_args])
            print(f"{tool}: {' '.join(info)} ({'OK' if passed else 'UNVERIFIED'})")
        else:
            passed = False
            print(f"{tool}: MISSING")
        ok = ok and passed
    config = Path(os.environ.get('CLAUDE_CONFIG_DIR',str(Path.home()/'.claude')))
    if args.agent == 'claude':
        version_file = config/'skills/gstack/VERSION'
        found = version_file.read_text(encoding='utf-8').strip() if version_file.is_file() else 'not found (check configured path)'
        print(f"GStack: {found} ({expected('gstack')})")
    else:
        print('GStack Codex: inspect official setup status and actual skill catalogue; not verified by this script')
    binary = shutil.which('specify')
    if binary:
        passed, info = version([binary,'version'])
        print(f"Spec Kit: {' '.join(info) if passed else 'UNVERIFIED'} ({expected('spec_kit')})")
    else:
        print('Spec Kit: not found (bootstrap required)')
    print('This diagnostic does not validate installed versions, provenance, runtime hooks, permissions, or remote CI.')
    return 0 if ok else 1

if __name__ == '__main__':
    raise SystemExit(main())

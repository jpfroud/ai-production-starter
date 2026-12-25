#!/usr/bin/env python3
"""Structural checks for the starter, not proof of product readiness."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    '.agents/skills/starter-bootstrap/SKILL.md','.agents/skills/starter-resume/SKILL.md',
    '.claude/skills/starter-bootstrap/SKILL.md','.claude/skills/starter-resume/SKILL.md',
    'docs/engineering/active-profile.md','docs/engineering/codex.md','docs/engineering/autonomy.md',
    'docs/engineering/sessions.md','docs/engineering/delivery.md',
    'README.md','START-HERE.md','FIRST-PROMPT.md','AGENTS.md','CLAUDE.md',
    'starter.project.json','.claude/settings.json','.claude/hooks/enterprise-context.cjs',
    '.claude/hooks/session-start.cjs','.githooks/pre-push','.gitattributes',
    'scripts/agent/prepare.sh','scripts/agent/secrets.sh','scripts/check_project_docs.py','scripts/check_exceptions.py',
    '.claude/skills/enterprise-bootstrap/SKILL.md','.claude/skills/enterprise-resume/SKILL.md',
    '.claude/agents/enterprise-reviewer.md','.claude/agents/enterprise-security-reviewer.md',
    'docs/engineering/constitution.md','docs/engineering/bootstrap.md','docs/engineering/workflow.md',
    'docs/engineering/ci-contract.md','docs/engineering/profiles.md','docs/engineering/reuse.md',
    'docs/project/brief.md','docs/project/reference.md','docs/project/decisions.md','docs/project/lessons.md',
    'docs/architecture/overview.md','docs/adr/0000-template.md',
    'docs/security/policy.md','docs/security/threat-model.md','docs/security/controls.md','docs/security/exceptions.json',
    'docs/operations/runbook.md','docs/operations/install.md',
    'docs/quality/definition-of-done.md','docs/quality/release-checklist.md',
    'docs/quality/usage-checklist.md','docs/quality/corrections.md',
    'docs/quality/bootstrap-report.md','docs/plans/current.md','docs/plans/lot-template.md','specs/README.md','docs/references.md',
    '.github/workflows/starter-checks.yml','.github/dependabot.yml','scripts/check_ci_gate.py',
    'templates/ci-gate.yml','templates/acceptance-scenarios.md','templates/publish-preview.yml','templates/release-notes.md',
    'scripts/test_hook.cjs',
]
# Hooks à garder : évènement et fichier lancé.
HOOKS = {'UserPromptSubmit': 'enterprise-context.cjs', 'SessionStart': 'session-start.cjs'}

def check(root=ROOT):
    errors = [f'Missing or empty: {name}' for name in REQUIRED if not (root/name).is_file() or (root/name).stat().st_size == 0]
    if errors:
        return errors
    try:
        config = json.loads((root/'starter.project.json').read_text(encoding='utf-8'))
        settings = json.loads((root/'.claude/settings.json').read_text(encoding='utf-8'))
    except (ValueError, OSError) as exc:
        return [f'Invalid JSON: {exc}']
    if config.get('profile') not in ('light','production','enterprise'):
        errors.append('Unknown profile')
    if config.get('agent') not in ('codex','claude'):
        errors.append('Unknown agent')
    if config.get('autonomy') not in ('guided','autonomous','autonomous-merge'):
        errors.append('Unknown autonomy: guided, autonomous or autonomous-merge, chosen by the person')
    expected = {'light':'Léger','production':'Production','enterprise':'Entreprise'}.get(config.get('profile'))
    if expected and not (root/'docs/engineering/active-profile.md').read_text(encoding='utf-8').startswith('# Profil actif : '+expected+'\n'):
        errors.append('Profile mismatch')
    if '@AGENTS.md' not in (root/'CLAUDE.md').read_text(encoding='utf-8'):
        errors.append('Missing CLAUDE.md import')
    for event, script in HOOKS.items():
        try:
            groups = settings['hooks'][event]
            if not any(h.get('type') == 'command' and script in h.get('command','') for group in groups for h in group['hooks']):
                errors.append(f'Missing {script} hook')
        except (KeyError, TypeError, AttributeError):
            errors.append(f'Invalid {event} hook config')
    for name in ('starter-bootstrap','starter-resume'):
        texts = {(root/folder/'skills'/name/'SKILL.md').read_text(encoding='utf-8') for folder in ('.claude','.agents')}
        if len(texts) != 1:
            errors.append(f'{name}: .claude and .agents copies differ')
    if settings.get('permissions',{}).get('defaultMode') == 'bypassPermissions':
        errors.append('Unsafe permission mode')
    if settings.get('disableAllHooks') is True:
        errors.append('Hooks disabled')
    return errors

if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')  # a console without this character must not fail the check
    issues = check()
    if issues:
        print('\n'.join(issues))
        raise SystemExit(1)
    print('Starter structure OK — NOT a product CI, installed-tool or security certification.')

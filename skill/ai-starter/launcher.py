#!/usr/bin/env python3
"""Offline project generator. No package install, no network, no remote writes."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "template"
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".git")

def template_files(directory):
    return {p.relative_to(directory).as_posix(): p.read_bytes() for p in directory.rglob("*") if p.is_file() and not p.is_symlink() and "__pycache__" not in p.parts and ".git" not in p.parts and p.suffix != ".pyc"}

PROFILES = json.loads((ROOT/'profiles.json').read_text(encoding='utf-8'))


def choose_profile():
    print('1. Léger — petit outil à faible risque\n2. Production — application utilisée réellement\n3. Entreprise — logiciel sensible ou métier complexe')
    while True:
        value = input('Profil [1/2/3] (3 par défaut) : ').strip() or '3'
        if value in ('1','2','3'):
            return list(PROFILES)[int(value)-1]
        print('Choisis 1, 2 ou 3.')


def create(target, profile, agent, init_git=True):
    target = target.expanduser().absolute()
    if target.exists() or target.is_symlink():
        raise ValueError(f'Le dossier existe déjà : {target}. Choisir un nouveau dossier.')
    if not target.parent.is_dir():
        raise ValueError(f'Le dossier parent doit exister : {target.parent}')
    if profile not in PROFILES or agent not in ('codex','claude'):
        raise ValueError('Profil ou agent inconnu.')
    if init_git and not shutil.which('git'):
        raise ValueError('Git absent. Installe-le ou utilise --no-git.')
    # Stage in a temporary sibling; no writes to the selected destination until checks pass.
    with tempfile.TemporaryDirectory(prefix='.ai-starter-',dir=target.parent) as tmp:
        staging = Path(tmp)/'project'; staging.mkdir()
        if not TEMPLATE.is_dir() or any(p.is_symlink() for p in TEMPLATE.rglob('*')):
            raise ValueError('Template absent ou lien symbolique interdit')
        shutil.copytree(TEMPLATE, staging, dirs_exist_ok=True, ignore=IGNORE)
        f=staging/'starter.project.json'; data=json.loads(f.read_text(encoding='utf-8'))
        data.update(project_name=target.name,profile=profile,agent=agent)
        f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        policy=PROFILES[profile]
        (staging/'docs/engineering/active-profile.md').write_text('# Profil actif : '+policy['label']+'\n\n'+policy['policy']+'\n\nNe jamais abaisser les exigences de sécurité requises par le risque. Voir profiles.md.\n',encoding='utf-8')
        subprocess.run([sys.executable,'scripts/check_starter.py'],cwd=staging,check=True)
        if init_git:
            subprocess.run(['git','init','-b','main'],cwd=staging,check=True)
        # Reserve destination atomically; refuse even if created since initial check.
        target.mkdir()
        try:
            for entry in staging.iterdir():
                shutil.move(str(entry),str(target/entry.name))
        except Exception:
            print(f'Copie interrompue ; vérifier le dossier partiel {target}. Aucun effacement automatique.',file=sys.stderr)
            raise
    return target


def install_skill(agent, home=None):
    home = Path.home() if home is None else Path(home)
    agents = ['codex','claude'] if agent=='both' else [agent]
    for a in agents:
        dest = home / ('.agents' if a=='codex' else '.claude') / 'skills' / 'ai-starter'
        if dest.exists() or dest.is_symlink():
            if dest.is_dir() and not dest.is_symlink() and all((dest/n).is_file() and not (dest/n).is_symlink() and (dest/n).read_bytes()==(ROOT/n).read_bytes() for n in ('SKILL.md','launcher.py','profiles.json')) and (dest/'template').is_dir() and not any(p.is_symlink() for p in (dest/'template').rglob('*')) and template_files(dest/'template') == template_files(TEMPLATE):
                print(f'Déjà installé, identique : {dest}'); continue
            raise ValueError(f'{dest} existe déjà et diffère. Sauvegarder et déplacer ce skill manuellement avant de relancer. Aucun écrasement.')
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.mkdir()
        for n in ('SKILL.md','launcher.py','profiles.json'):
            shutil.copy2(ROOT/n,dest/n)
        shutil.copytree(TEMPLATE,dest/'template',ignore=IGNORE)
        print(f'Skill installé : {dest}')


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest='command',required=True)
    new=commands.add_parser('new',help='Créer un projet neuf (choix guidé si options omises)')
    new.add_argument('--path',type=Path);new.add_argument('--profile',choices=PROFILES);new.add_argument('--agent',choices=['codex','claude']);new.add_argument('--no-git',action='store_true');new.add_argument('--launch',action='store_true',help='Ouvrir une vraie session CLI interactive sur ce projet')
    install=commands.add_parser('install',help='Installer le skill utilisateur sans écraser un skill existant')
    install.add_argument('--agent',choices=['codex','claude','both'],default='codex')
    args=p.parse_args(argv)
    try:
        if args.command=='install':
            install_skill(args.agent); return 0
        profile=args.profile or choose_profile()
        agent=args.agent
        while not agent:
            candidate=input('Agent [1=Codex / 2=Claude Code] (1 par défaut) : ').strip() or '1'
            agent={'1':'codex','2':'claude'}.get(candidate)
        path=args.path
        while not path:
            raw=input('Chemin du nouveau projet (ex. ./mon-app) : ').strip()
            if raw: path=Path(raw)
        target=create(path,profile,agent,not args.no_git)
        print(f'Projet prêt : {target} | {PROFILES[profile]["label"]} | {agent}')
        prompt='Lis FIRST-PROMPT.md et applique-le. Initialise le starter pour ce projet, puis demande-moi de décrire mon application.'
        print('Prompt de départ : '+prompt)
        if args.launch:
            binary=shutil.which(agent)
            if not binary:
                print(f'{agent} CLI absent : projet créé, session non ouverte. Installe/connecte le CLI puis ouvre le dossier dans ton agent.',file=sys.stderr);return 2
            if sys.platform=='win32' and binary.lower().endswith(('.cmd','.bat')):
                print('Projet créé. Pour lancer le wrapper Windows, ouvre le dossier dans le terminal et lance le CLI manuellement, ou utilise WSL.',file=sys.stderr);return 2
            return subprocess.call([binary,prompt],cwd=target)
        return 0
    except (ValueError,OSError,subprocess.CalledProcessError) as e:
        print(f'Erreur : {e}',file=sys.stderr);return 1
    except (KeyboardInterrupt,EOFError):
        print('Annulé.',file=sys.stderr);return 130

if __name__=='__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Générateur de projets hors ligne : aucune installation, aucun accès réseau, aucune écriture distante."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

if sys.version_info < (3, 11):
    raise SystemExit(f'Python 3.11 ou plus récent est nécessaire ; celui-ci est en {sys.version.split()[0]}. L\'installer depuis python.org, puis relancer.')

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / 'template'
MANIFESTS = ROOT / 'manifests'
BUNDLE = ('SKILL.md', 'launcher.py', 'profiles.json', 'autonomy.json')
# Traces de travail dans le dossier du kit : jamais copiées dans un projet ni comptées dans une empreinte.
WORKING = {'__pycache__', '.git', '.local'}
IGNORE = shutil.ignore_patterns(*WORKING, '*.pyc')
# Écrits par le lanceur pour chaque projet : les comparer au modèle n'aurait pas de sens.
GENERATED = {'starter.project.json', 'docs/engineering/active-profile.md'}
AGENTS = ('claude', 'codex')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_text(path, text):
    path.write_text(text, encoding='utf-8', newline='\n')


def digest(data):
    """Empreinte d'un fichier, sans tenir compte des fins de ligne du poste."""
    return hashlib.sha256(data.replace(b'\r\n', b'\n')).hexdigest()


def fingerprints(directory):
    found = {}
    for path in sorted(directory.rglob('*')):
        parts = path.relative_to(directory).parts
        if path.is_file() and not path.is_symlink() and path.suffix != '.pyc' and not WORKING & set(parts):
            found['/'.join(parts)] = digest(path.read_bytes())
    return found


PROFILES = read_json(ROOT / 'profiles.json')
AUTONOMY = read_json(ROOT / 'autonomy.json')
VERSION = read_json(TEMPLATE / 'starter.project.json')['starter_version']


def source():
    """Version et commit du kit. Le commit reste vide quand la provenance n'est pas établie."""
    record = ROOT / 'source.json'
    if record.is_file():
        return read_json(record)
    info = {'version': VERSION, 'commit': None}
    repository = ROOT.parents[1]
    if not ((repository / '.git').exists() and (repository / 'starter.py').is_file() and shutil.which('git')):
        return info

    def git(*args):
        return subprocess.run(['git', '-C', str(repository), *args], capture_output=True, encoding='utf-8', errors='replace', check=False)

    head = git('rev-parse', 'HEAD')
    if head.returncode == 0:
        changed = git('status', '--porcelain', '--', 'skill').stdout.strip()
        info['commit'] = head.stdout.strip() + (' (modifié localement)' if changed else '')
    return info


def choose(title, options, default):
    """Menu numéroté ; Entrée prend la valeur par défaut."""
    keys = list(options)
    for number, key in enumerate(keys, 1):
        print(f'{number}. {options[key]}')
    preset = str(keys.index(default) + 1)
    while True:
        value = input(f'{title} [{"/".join(str(n + 1) for n in range(len(keys)))}] ({preset} par défaut) : ').strip() or preset
        if value.isdigit() and 1 <= int(value) <= len(keys):
            return keys[int(value) - 1]
        print(f'Choisir un nombre de 1 à {len(keys)}.')


def choose_profile():
    return choose('Profil', {
        'light': 'Léger — petit outil à faible risque',
        'production': 'Production — application utilisée réellement',
        'enterprise': 'Entreprise — logiciel sensible ou métier complexe',
    }, 'enterprise')


def choose_autonomy():
    return choose('Autonomie', {
        'guided': 'Guidée — vous validez chaque plan et chaque fusion',
        'autonomous': 'Autonome — l\'agent décide et note ; vous fusionnez',
        'autonomous-merge': 'Autonome avec fusion — il fusionne aussi ce qui est vert, relu et sans risque particulier',
    }, 'autonomous')


def choose_agent():
    return choose('Agent', {'claude': 'Claude Code', 'codex': 'Codex'}, 'claude')


def empty_repository(path):
    """Dépôt Git cloné et encore vide : le seul dossier existant accepté."""
    return path.is_dir() and not path.is_symlink() and [p.name for p in path.iterdir()] == ['.git']


def create(target, profile, agent='claude', autonomy='autonomous', init_git=True):
    target = target.expanduser().absolute()
    cloned = empty_repository(target)
    if (target.exists() or target.is_symlink()) and not cloned:
        raise ValueError(f'Le dossier existe déjà : {target}. Choisir un nouveau dossier, ou un dépôt Git encore vide.')
    if not target.parent.is_dir():
        raise ValueError(f'Le dossier parent doit exister : {target.parent}')
    if profile not in PROFILES or agent not in AGENTS or autonomy not in AUTONOMY:
        raise ValueError('Profil, agent ou niveau d\'autonomie inconnu.')
    init_git = init_git and not cloned
    if init_git and not shutil.which('git'):
        raise ValueError('Git absent. L\'installer ou utiliser --no-git.')
    # Préparation dans un dossier voisin : rien n'est écrit à destination avant la fin des contrôles.
    with tempfile.TemporaryDirectory(prefix='.ai-starter-', dir=target.parent) as tmp:
        staging = Path(tmp) / 'project'
        staging.mkdir()
        if not TEMPLATE.is_dir() or any(p.is_symlink() for p in TEMPLATE.rglob('*')):
            raise ValueError('Modèle absent ou lien symbolique interdit')
        shutil.copytree(TEMPLATE, staging, dirs_exist_ok=True, ignore=IGNORE)
        config = staging / 'starter.project.json'
        data = read_json(config)
        data.update(project_name=target.name, profile=profile, agent=agent, autonomy=autonomy, starter_commit=source()['commit'])
        write_text(config, json.dumps(data, ensure_ascii=False, indent=2) + '\n')
        write_text(staging / 'docs/engineering/active-profile.md', (
            f'# Profil actif : {PROFILES[profile]["label"]}\n\n{PROFILES[profile]["policy"]}\n\n'
            f'## Autonomie : {AUTONOMY[autonomy]["label"]}\n\n{AUTONOMY[autonomy]["policy"]}\n\n'
            'Ne jamais abaisser les exigences de sécurité requises par le risque. Voir profiles.md et autonomy.md.\n'))
        subprocess.run([sys.executable, 'scripts/check_starter.py'], cwd=staging, check=True)
        if init_git:
            subprocess.run(['git', 'init', '-q', '-b', 'main'], cwd=staging, check=True)
        # Réserver la destination d'un seul geste ; refuser si elle a changé entre-temps.
        if not cloned:
            target.mkdir()
        elif not empty_repository(target):
            raise ValueError(f'Le dépôt {target} a reçu des fichiers entre-temps. Rien n\'y a été écrit.')
        try:
            for entry in staging.iterdir():
                shutil.move(str(entry), str(target / entry.name))
        except Exception:
            print(f'Copie interrompue ; vérifier le dossier partiel {target}. Aucun effacement automatique.', file=sys.stderr)
            raise
    return target


def compare(project):
    """Classe les fichiers d'un projet existant face à ce modèle. Lecture seule."""
    project = project.expanduser().absolute()
    config = project / 'starter.project.json'
    if not config.is_file():
        raise ValueError(f'{project} ne vient pas de ce kit : starter.project.json absent.')
    version = str(read_json(config).get('starter_version'))
    manifest = MANIFESTS / f'{version}.sha256'
    if not re.fullmatch(r'\d+\.\d+\.\d+', version) or not manifest.is_file():
        known = ', '.join(sorted(p.stem for p in MANIFESTS.glob('*.sha256')))
        raise ValueError(f'Version d\'origine inconnue : {version}. Versions comparables : {known}.')
    before, after = read_manifest(manifest), fingerprints(TEMPLATE)
    result = {key: [] for key in ('add', 'replace', 'merge', 'retired', 'deleted', 'kept', 'current')}
    for name in sorted((before.keys() | after.keys()) - GENERATED):
        path = project / name
        here = digest(path.read_bytes()) if path.is_file() else None
        old, new = before.get(name), after.get(name)
        if new is None:
            group = ('retired' if here == old else 'kept') if here else None
        elif here == new:
            group = 'current'
        elif here is None:
            group = 'deleted' if old else 'add'
        elif here == old:
            group = 'replace'
        else:
            group = 'kept' if old == new else 'merge'
        if group:
            result[group].append(name)
    return version, result


COMPARE_TITLES = {
    'add': 'À ajouter (nouveaux dans le modèle)',
    'replace': 'À remplacer tels quels (jamais modifiés par le projet)',
    'merge': 'À fusionner à la main (modifiés des deux côtés)',
    'retired': 'Retirés du modèle (à supprimer si le projet ne s\'en sert plus)',
    'deleted': 'Supprimés par le projet (à remettre seulement si utile)',
}


def print_comparison(project):
    version, result = compare(project)
    print(f'Projet généré en {version}, modèle en {VERSION}. Lecture seule : rien n\'est modifié.')
    for key, title in COMPARE_TITLES.items():
        if result[key]:
            print(f'\n{title} : {len(result[key])}')
            for name in result[key]:
                print(f'  {name}')
    print(f'\nDéjà à jour : {len(result["current"])}. Adaptés par le projet, rien de neuf dans le modèle : {len(result["kept"])}.')
    print('Champs de starter.project.json et docs/engineering/active-profile.md : voir docs/engineering/reuse.md.')


def read_manifest(path):
    """Même format que sha256sum : une empreinte et un chemin par ligne."""
    lines = (line.split('  ', 1) for line in path.read_text(encoding='utf-8').splitlines())
    return {name: value for value, name in lines}


def write_manifest():
    """Mainteneurs du kit : fige l'empreinte du modèle pour la version courante."""
    MANIFESTS.mkdir(exist_ok=True)
    target, found = MANIFESTS / f'{VERSION}.sha256', fingerprints(TEMPLATE)
    tag = ['git', '-C', str(ROOT), 'rev-parse', '--verify', '--quiet', f'refs/tags/v{VERSION}']
    if target.is_file() and read_manifest(target) != found and subprocess.run(tag, capture_output=True, check=False).returncode == 0:
        raise ValueError(f'v{VERSION} est déjà publiée : changer starter_version avant de figer un modèle modifié.')
    write_text(target, ''.join(f'{value}  {name}\n' for name, value in found.items()))
    return target


def bundle(directory):
    """Contenu installable du kit, hors relevé de provenance."""
    content = {name: digest((directory / name).read_bytes()) for name in BUNDLE if (directory / name).is_file()}
    for folder in ('manifests', 'template'):
        content.update({f'{folder}/{name}': value for name, value in fingerprints(directory / folder).items()})
    return content


def install_skill(agent, home=None):
    home = Path.home() if home is None else Path(home)
    for name in AGENTS if agent == 'both' else (agent,):
        dest = home / ('.agents' if name == 'codex' else '.claude') / 'skills' / 'ai-starter'
        if dest.exists() or dest.is_symlink():
            if dest.is_dir() and not dest.is_symlink() and not any(p.is_symlink() for p in dest.rglob('*')) and bundle(dest) == bundle(ROOT):
                print(f'Déjà installé, identique : {dest}')
                continue
            raise ValueError(f'{dest} existe déjà et diffère. Sauvegarder et déplacer ce skill manuellement avant de relancer. Aucun écrasement.')
        dest.mkdir(parents=True)
        for file in BUNDLE:
            shutil.copy2(ROOT / file, dest / file)
        for folder in (TEMPLATE, MANIFESTS):
            shutil.copytree(folder, dest / folder.name, ignore=IGNORE)
        write_text(dest / 'source.json', json.dumps(source(), ensure_ascii=False, indent=2) + '\n')
        print(f'Skill installé : {dest}')


def launch(agent, target, prompt):
    binary = shutil.which(agent)
    if not binary:
        print(f'{agent} CLI absent : projet créé, session non ouverte. Installer et connecter le CLI, ou ouvrir le dossier dans l\'application.', file=sys.stderr)
        return 2
    if sys.platform == 'win32' and binary.lower().endswith(('.cmd', '.bat')):
        print('Projet créé. Sous Windows, ouvrir le dossier dans le terminal et lancer le CLI à la main, ou utiliser WSL.', file=sys.stderr)
        return 2
    return subprocess.call([binary, prompt], cwd=target)


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='command', required=True)
    new = commands.add_parser('new', help='Créer un projet neuf (choix guidé si des options manquent)')
    new.add_argument('--path', type=Path)
    new.add_argument('--profile', choices=PROFILES)
    new.add_argument('--agent', choices=AGENTS)
    new.add_argument('--autonomy', choices=AUTONOMY)
    new.add_argument('--no-git', action='store_true')
    new.add_argument('--launch', action='store_true', help='Ouvrir une vraie session CLI sur ce projet')
    install = commands.add_parser('install', help='Installer le skill utilisateur sans écraser un skill existant')
    install.add_argument('--agent', choices=(*AGENTS, 'both'), default='claude')
    check = commands.add_parser('compare', help='Lister ce qu\'un projet existant peut reprendre du modèle, sans rien modifier')
    check.add_argument('--path', type=Path, required=True)
    commands.add_parser('manifest', help='Mainteneurs : figer l\'empreinte du modèle pour la version courante')
    return p


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        # Une console qui ne connaît pas un caractère ne doit pas faire échouer la commande.
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='replace')
    args = parser().parse_args(argv)
    try:
        if args.command == 'install':
            install_skill(args.agent)
            return 0
        if args.command == 'compare':
            print_comparison(args.path)
            return 0
        if args.command == 'manifest':
            print(f'Empreinte écrite : {write_manifest()}')
            return 0
        asked = not (args.profile and args.agent and args.path)
        profile = args.profile or choose_profile()
        agent = args.agent or choose_agent()
        autonomy = args.autonomy or (choose_autonomy() if asked else 'autonomous')
        path = args.path
        while not path:
            raw = input('Chemin du nouveau projet (ex. ../mon-app) : ').strip()
            if raw:
                path = Path(raw)
        target = create(path, profile, agent, autonomy, not args.no_git)
        print(f'Projet prêt : {target} | {PROFILES[profile]["label"]} | {AUTONOMY[autonomy]["label"]} | {agent}')
        prompt = 'Lis FIRST-PROMPT.md et applique-le. Initialise le starter pour ce projet, puis demande-moi de décrire mon application.'
        print('Prompt de départ : ' + prompt)
        return launch(agent, target, prompt) if args.launch else 0
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        print(f'Erreur : {e}', file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print('Annulé.', file=sys.stderr)
        return 130


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env bash
# Prépare une session de travail. Relançable : ce qui est en place est passé. Journaux dans .local/logs/.
#   bash scripts/agent/prepare.sh           historique, dépendances verrouillées, contrôle des secrets avant poussée
#   bash scripts/agent/prepare.sh --tools   en plus, GStack et Spec Kit aux versions de starter.project.json
# Étape propre au projet (autre gestionnaire de paquets, compilation, navigateurs de test, base éphémère) :
# scripts/agent/prepare-project.sh, lancé à la fin s'il existe.
# shellcheck disable=SC2317,SC2329 # les étapes sont lancées par leur nom, voir « run »
set -uo pipefail
cd "$(dirname "$0")/../.." || exit 1
logs=.local/logs
mkdir -p "$logs"
export PATH="$HOME/.local/bin:$HOME/.bun/bin:$PATH"

full_history() {
  if [ "$(git rev-parse --is-shallow-repository)" = true ]; then
    git fetch --quiet --unshallow && echo "complété"
  else
    git rev-parse --git-dir >/dev/null && echo "complet"
  fi
}

install_from() { # un fichier de verrouillage ; npm et pnpm n'exécutent pas les scripts d'installation des paquets
  local file state
  file=$(basename "$1")
  cd "$(dirname "$1")" || return 1
  case $file in
    pnpm-lock.yaml) pnpm install --frozen-lockfile --ignore-scripts ;;
    uv.lock) uv sync --frozen ;;
    requirements.txt)
      [ -f uv.lock ] && return 0
      [ -d .venv ] || uv venv .venv || return 1
      uv pip install --requirement requirements.txt
      ;;
    package-lock.json)
      # npm ci efface et réinstalle tout : inutile tant que le verrou n'a pas changé.
      state=$(git hash-object package-lock.json)
      [ "$(cat node_modules/.prepare-lock 2>/dev/null)" = "$state" ] && return 0
      npm ci --ignore-scripts --no-audit --no-fund && echo "$state" >node_modules/.prepare-lock
      ;;
  esac
}

dependencies() { # verrous à la racine ou un dossier plus bas
  local lock bad=0 count=0
  while IFS= read -r lock; do
    count=$((count + 1))
    echo "== $lock"
    (install_from "$lock") </dev/null || { echo "$lock : échec"; bad=1; }
  done < <(git -c core.quotepath=off ls-files --cached --others --exclude-standard |
    grep -E '^([^/]+/)?(pnpm-lock\.yaml|package-lock\.json|uv\.lock|requirements\.txt)$')
  [ "$bad" = 0 ] || return 1
  if [ "$count" = 0 ]; then echo "aucun verrou npm, pnpm, uv ou pip"; else echo "$count fichier(s) de verrouillage à jour"; fi
}

push_check() {
  local hook file line
  # Git donne au hook la liste de ce qui part : la garder, puis la rendre aux commandes suivantes, comme Git LFS.
  # shellcheck disable=SC2016 # à écrire tel quel
  line='[ ! -f .githooks/pre-push ] || { f=$(mktemp) && cat >"$f" && bash .githooks/pre-push "$@" <"$f" && exec <"$f" && rm -f "$f"; } || exit 1'
  hook=$(git rev-parse --git-path hooks)/pre-push || return 1
  file=$hook
  case $hook in *.husky/_/pre-push) file=${hook%_/pre-push}pre-push ;; esac # Husky régénère l'autre
  if [ ! -e "$hook" ] && [ -z "$(git config core.hooksPath)" ]; then
    # Un seul hook, posé hors du dépôt : avec core.hooksPath, ouvrir la branche d'un inconnu activerait tous les siens.
    mkdir -p "$(dirname "$hook")" && printf '%s\n' '#!/bin/sh' \
      '[ -f .githooks/pre-push ] || echo "Branche sans contrôle des secrets : poussée non vérifiée." >&2' \
      "$line" >"$hook" && chmod +x "$hook" && echo "activé"
  elif [ -x "$hook" ] && grep -qsxF "$line" "$file"; then
    echo "actif"
  else
    echo "NON ACTIVÉ : d'autres hooks Git sont en place. Rendre $file exécutable (chmod +x) et y ajouter, sous la ligne « #! » : $line"
  fi
}

pin() { # outil, champ : tag ou commit fixé dans starter.project.json, vide si absent
  node - "$1" "$2" <<'JS'
const [tool, field] = process.argv.slice(2);
const pinned = (JSON.parse(require('fs').readFileSync('starter.project.json', 'utf8')).tools || {})[tool];
const value = String((pinned && pinned[field]) || '');
if (value && !(field === 'commit' ? /^[0-9a-f]{40}$/ : /^v?\d[\w.-]*$/).test(value)) {
  console.error(`${tool}.${field} : « ${value} » ne désigne pas une version ou un commit complet`);
  process.exit(1);
}
console.log(value);
JS
}

gstack() {
  local tag commit root stamp work help
  if [ "$(node -p 'require("./starter.project.json").agent')" = codex ]; then
    echo "projet Codex : suivre docs/engineering/codex.md"
    return 0
  fi
  tag=$(pin gstack tag) && commit=$(pin gstack commit) || return 1
  if [ -z "$tag" ] || [ -z "$commit" ]; then
    echo "version non fixée dans starter.project.json, passé"
    return 0
  fi
  root=${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/gstack
  stamp=$root/.git/starter-setup # n'existe que si ce script a fait l'installation
  if [ ! -e "$root" ]; then
    # Vérifier le commit avant de placer le dossier : Claude charge tout ce qui est dans skills/.
    work=$(mktemp -d) || return 1
    git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$tag" https://github.com/garrytan/gstack.git "$work/gstack" || return 1
    if [ "$(git -C "$work/gstack" rev-parse HEAD)" != "$commit" ]; then
      echo "la version $tag ne correspond pas au commit $commit : rien n'est installé"
      return 1
    fi
    echo "à finir" >"$work/gstack/.git/starter-setup"
    mkdir -p "$(dirname "$root")" && mv "$work/gstack" "$root" || return 1
  fi
  if [ "$(git -C "$root" rev-parse HEAD)" != "$commit" ]; then
    echo "déjà installé en $(cat "$root/VERSION"), différent de $tag : laissé tel quel"
    return 0
  fi
  if [ "$(cat "$stamp" 2>/dev/null)" = "à finir" ]; then
    "$root/bin/gstack-config" set telemetry off &&
      "$root/bin/gstack-config" set cross_project_learnings false &&
      "$root/bin/gstack-config" set proactive core &&
      "$root/bin/gstack-config" set skill_contracts on || return 1
    help=$(cd "$root" && ./setup --help 2>/dev/null)
    set -- --no-browser --quiet
    # Les versions récentes n'installent que dix skills par défaut : ajouter ceux que cite AGENTS.md.
    case $help in *--pack*) set -- "$@" --pack design --add-include qa-only ;; esac
    case $help in *--yes*) set -- "$@" --yes ;; esac
    (cd "$root" && ./setup "$@" </dev/null) && echo "fini" >"$stamp" || return 1
  fi
  echo "$tag prêt"
}

spec_kit() {
  local tag commit url
  tag=$(pin spec_kit tag) && commit=$(pin spec_kit commit) || return 1
  if [ -z "$tag" ] || [ -z "$commit" ]; then
    echo "version non fixée dans starter.project.json, passé"
    return 0
  fi
  if ! command -v specify >/dev/null; then
    # GitHub sert aussi, sous la même adresse, les commits des copies faites par d'autres : exiger celui de l'étiquette.
    url=https://github.com/github/spec-kit.git
    if ! grep -q "^$commit" <<<"$(git ls-remote "$url" "refs/tags/$tag" "refs/tags/$tag^{}")"; then
      echo "la version $tag ne correspond pas au commit $commit : rien n'est installé"
      return 1
    fi
    uv tool install --quiet specify-cli --from "git+$url@$commit" || return 1
  fi
  if grep -qxF "specify-cli v${tag#v}" <<<"$(uv tool list 2>/dev/null)"; then
    echo "$tag prêt"
  else
    echo "déjà installé dans une autre version que $tag : laissé tel quel"
  fi
}

project() { bash scripts/agent/prepare-project.sh && echo "prêt"; }

run() { ("$1" >"$logs/$1.log" 2>&1; echo $? >"$logs/$1.status") & }

failed=0
report() { # libellé, étape
  if [ "$(cat "$logs/$2.status")" = 0 ]; then
    echo "- $1 : $(tail -n 1 "$logs/$2.log")"
  else
    failed=1
    echo "- $1 : ÉCHEC, journal $logs/$2.log"
    tail -n 5 "$logs/$2.log" | sed 's/^/    /'
  fi
}

run full_history
run dependencies
run push_check
if [ "${1:-}" = --tools ]; then
  run gstack
  run spec_kit
fi
wait
report "Historique Git" full_history
report "Dépendances" dependencies
report "Contrôle des secrets avant poussée" push_check
if [ "${1:-}" = --tools ]; then
  report "GStack" gstack
  report "Spec Kit" spec_kit
fi
if [ -f scripts/agent/prepare-project.sh ]; then
  run project
  wait
  report "Étape du projet" project
fi
exit "$failed"

#!/usr/bin/env bash
# Cherche des secrets dans les commits absents de tout dépôt distant : après « git commit », avant « git push ».
#   bash scripts/agent/secrets.sh                   la branche courante
#   bash scripts/agent/secrets.sh COMMIT DISTANT    ce qu'une poussée de ce commit apprendrait à ce dépôt distant
#   bash scripts/agent/secrets.sh --all             tout l'historique de la branche courante, comme en CI
# Outil : gitleaks, version fixée et empreinte vérifiée. Autre exécutable : GITLEAKS=/chemin/gitleaks.
set -euo pipefail
cd "$(dirname "$0")/../.."
version=8.30.1
folder=.local/gitleaks-$version

digest() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d ' ' -f 1; }

download() {
  local file sum url="https://github.com/gitleaks/gitleaks/releases/download/v$version"
  case "$(uname -s)-$(uname -m)" in
    Linux-x86_64) file=linux_x64.tar.gz sum=551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb ;;
    Linux-aarch64 | Linux-arm64) file=linux_arm64.tar.gz sum=e4a487ee7ccd7d3a7f7ec08657610aa3606637dab924210b3aee62570fb4b080 ;;
    Darwin-arm64) file=darwin_arm64.tar.gz sum=b40ab0ae55c505963e365f271a8d3846efbc170aa17f2607f13df610a9aeb6a5 ;;
    Darwin-x86_64) file=darwin_x64.tar.gz sum=dfe101a4db2255fc85120ac7f3d25e4342c3c20cf749f2c20a18081af1952709 ;;
    MINGW*-x86_64 | MSYS*-x86_64) file=windows_x64.zip sum=d29144deff3a68aa93ced33dddf84b7fdc26070add4aa0f4513094c8332afc4e ;;
    *)
      echo "Système non prévu : installer gitleaks $version, puis relancer avec GITLEAKS=/chemin/gitleaks." >&2
      return 1
      ;;
  esac
  mkdir -p "$folder" || return 1
  curl --fail --silent --show-error --location --retry 4 --output "$folder/$file" "$url/gitleaks_${version}_$file" || return 1
  if [ "$(digest "$folder/$file")" != "$sum" ]; then
    echo "Empreinte inattendue pour gitleaks $version : archive non ouverte." >&2
    return 1
  fi
  case $file in
    # Git Bash n'a pas toujours unzip ; le tar de Windows, lui, ouvre les .zip.
    *.zip) "$(cygpath -S)/tar.exe" -xOf "$folder/$file" gitleaks.exe >"$folder/part" && mv "$folder/part" "$folder/gitleaks.exe" ;;
    *) tar -xzOf "$folder/$file" gitleaks >"$folder/part" && chmod +x "$folder/part" && mv "$folder/part" "$folder/gitleaks" ;;
  esac
}

git rev-parse --git-dir >/dev/null
if [ -e .gitleaks.toml ]; then
  echo "Un .gitleaks.toml peut taire une alerte sans accord : le retirer, et suivre docs/security/controls.md." >&2
  exit 2
fi
if [ "${1:-}" = --all ]; then
  if [ "$(git rev-parse --is-shallow-repository)" = true ]; then
    echo "Historique incomplet : « git fetch --unshallow », ou « fetch-depth: 0 » en CI." >&2
    exit 2
  fi
  range=$(git rev-parse --verify HEAD)
elif commit=$(git rev-parse --verify --quiet "${1:-HEAD}^{commit}"); then
  range="$commit --not --remotes"
  if [ $# -gt 1 ]; then
    # Ce qu'un autre dépôt connaît déjà ne compte pas : celui-ci peut être public. Adresse sans nom : tout relire.
    if [ -n "$(git config "remote.$2.url")" ]; then range="$range=$2"; else range=$commit; fi
  fi
elif [ $# = 0 ]; then
  echo "Aucun commit à contrôler."
  exit 0
else
  echo "Commit inconnu : $1" >&2
  exit 2
fi

tool=${GITLEAKS:-$folder/gitleaks}
if [ -z "${GITLEAKS:-}" ] && [ ! -x "$tool" ] && [ ! -x "$tool.exe" ]; then
  download || {
    echo "Contrôle des secrets impossible : ne pas conclure qu'il n'y en a pas." >&2
    exit 2
  }
fi

# Git ne montre rien d'une fusion par défaut : un secret ajouté en la résolvant passerait inaperçu.
merges=--remerge-diff
git log -0 $merges >/dev/null 2>&1 || merges=-m # Git antérieur à 2.36

# --no-color : avec « color.ui = always », gitleaks ne reconnaît plus rien et annonce un succès.
status=0
"$tool" git --redact --verbose --no-banner --exit-code 10 --ignore-gitleaks-allow --log-opts="--no-color $merges $range" . || status=$?
if [ "$status" = 10 ]; then
  cat >&2 <<'AIDE'
Secret probable dans un commit. Ne pas pousser : l'historique partagé le garderait.
- Vrai secret : le révoquer d'abord, puis le retirer du commit.
- Valeur d'essai : la tirer au sort à l'exécution au lieu de l'écrire.
- Faux positif : empreinte dans .gitleaksignore et entrée datée dans docs/security/exceptions.json.
AIDE
  exit 1
elif [ "$status" != 0 ]; then
  echo "Contrôle des secrets en erreur : ne pas conclure qu'il n'y en a pas." >&2
  exit 2
fi

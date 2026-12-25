# Entretenir le kit

Ce dépôt est public. Ni nom de projet, de personne ou d'entreprise, ni donnée, ni citation, ni détail d'infrastructure ou de facturation, y compris dans les commits et les PR.

## Changer quelque chose

1. Une branche, puis une PR. Une règle nouvelle répond à un problème constaté ; un test ou un contrôle vaut mieux qu'une consigne ; une ligne ajoutée à `AGENTS.md` se paie à chaque échange de chaque projet.
2. Dès que `skill/ai-starter/template/` change, le numéro change : `starter_version` dans `template/starter.project.json`, section en tête de `CHANGELOG.md`, puis `python3 starter.py manifest`. Les tests refusent un modèle qui ne correspond pas à son empreinte.
3. Contrôler : `python3 -m unittest -v tests_launcher tests_template`. La CI rejoue le tout sous Linux, Windows et macOS, et les contrôles d'un projet généré pour chaque profil et chaque agent.
4. Mettre `TEST-REPORT.md` à jour avec ce qui a été réellement exécuté, et ce qui ne l'a pas été.
5. Relecture indépendante, CI verte, fusion, puis étiquette `vX.Y.Z` sur le commit fusionné.

L'empreinte d'une version étiquetée (`skill/ai-starter/manifests/X.Y.Z.sha256`) ne change plus, et la commande le refuse dès que le clone connaît l'étiquette (`git fetch --tags`) : c'est elle qui permet à `compare` de reconnaître un fichier resté d'origine dans un projet.

## Faire arriver un changement dans les projets

Le kit ne se propage pas tout seul. Après chaque version, lancer `compare` sur chaque projet actif et ouvrir une PR dans ce projet, avec l'accord de la personne. Sans cela, un défaut corrigé ici reste présent là-bas.

## Récolter

À chaque jalon d'un projet (préversion, livraison, incident), lire son `docs/project/lessons.md` et n'en garder que ce qui servirait à un autre projet, rendu générique.

## Chaque mois

- Versions de GStack et de Spec Kit : skills ajoutés, renommés ou retirés, réglages dont la valeur par défaut a changé. Chercher leur nom dans le modèle. Rejouer `scripts/agent/prepare.sh --tools` dans un conteneur neuf et noter les versions essayées dans `bootstrap.md`.
- Empreintes de gitleaks dans `scripts/agent/secrets.sh`, actions épinglées, documentation des hooks et des sessions cloud.

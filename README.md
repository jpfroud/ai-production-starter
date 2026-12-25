# AI Production Starter

Un point de départ pour créer de vraies applications avec un agent de code : règles, outils, contrôles et questions du premier jour, sans produit ni technologie imposés. Pour Claude Code et Codex. Python 3.11 ou plus, Git ; aucune dépendance, aucun accès réseau pendant la génération.

## Créer un projet

Le plus simple est de le demander à l'agent :

> Récupère https://github.com/jpfroud/ai-production-starter à sa dernière version étiquetée. Lis son README et le skill ai-starter, demande-moi en une fois le profil, l'autonomie et le dossier du nouveau projet, crée-le, puis guide-moi jusqu'au cadrage. Ne modifie aucun projet existant.

À la main, avec un menu :

```sh
git clone https://github.com/jpfroud/ai-production-starter.git
cd ai-production-starter
python3 starter.py new
```

Sans menu :

```sh
python3 starter.py new --profile enterprise --autonomy autonomous --agent claude --path ../mon-projet
```

Sous Windows, écrire `py -3` au lieu de `python3`. L'option `--launch` ouvre ensuite une session de l'agent dans le projet, si son CLI est installé. Le générateur n'installe ni GStack ni Spec Kit : c'est la première étape du projet, après votre accord.

Depuis une session cloud : créer d'abord un dépôt vide, ouvrir la session dessus, puis viser son dossier avec `--path`. C'est le seul cas où le dossier peut déjà exister.

## Deux choix

| Profil | Pour |
|---|---|
| Léger | Un petit outil à faible risque |
| Production | Une application utilisée pour de vrai |
| Entreprise | Un métier complexe, des données sensibles, des contraintes d'organisation |

Les trois gardent CI, tests, mises à jour, sécurité minimale, GStack et Spec Kit.

| Autonomie | Qui décide |
|---|---|
| Guidée | Vous validez chaque plan et chaque fusion |
| Autonome (par défaut) | L'agent décide et note ; vous fusionnez |
| Autonome avec fusion | Il fusionne aussi, si la CI est verte et la relecture propre, sauf les changements risqués |

À tous les niveaux, votre accord écrit reste nécessaire pour la production, une dépense, des données réelles, une action irréversible ou publique, et toute protection affaiblie.

## Ce que contient un projet généré

- Les questions qui coûtent cher quand elles arrivent tard, posées en une fois avec une réponse proposée.
- Une seule liste « Attendu de vous », et des documents de pilotage dont la CI limite la taille.
- La préparation automatique des sessions cloud, le contrôle des secrets avant chaque poussée, un registre d'exceptions qui expirent.
- Le contrat de CI, un exemple de bouton de préversion, les listes de contrôle de l'usage réel et de la mise en production.
- Deux relecteurs indépendants, en lecture seule : qualité et sécurité.

## Installer le skill

```sh
python3 starter.py install --agent both
```

Il se place dans `~/.claude/skills/ai-starter/` et `~/.agents/skills/ai-starter/`. Ensuite : `/ai-starter` dans Claude Code, `$ai-starter` dans Codex. Une version différente déjà installée n'est jamais écrasée : la déplacer d'abord.

## Mettre à jour un projet existant

```sh
python3 starter.py compare --path ../mon-projet
```

La commande ne modifie rien. Elle liste les fichiers à ajouter, à remplacer tels quels, à fusionner à la main, et ceux que le modèle a retirés. La suite est décrite dans [reuse.md](skill/ai-starter/template/docs/engineering/reuse.md).

## Limites

Le kit ne garantit ni zéro défaut ni zéro vulnérabilité. Ses contrôles portent sur le socle ; ceux de l'application se construisent après le choix de la technologie. Ce qui a été réellement essayé est dans [TEST-REPORT.md](TEST-REPORT.md), l'historique dans [CHANGELOG.md](CHANGELOG.md), l'entretien dans [MAINTAINING.md](MAINTAINING.md).

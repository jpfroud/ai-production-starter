# Sessions, quota et documents

À chaque échange, une session relit tout son contexte. Une longue session unique est la façon la plus chère de travailler, et la moins fiable.

## Qui fait quoi

- **Pilotage** : une session courte. Elle lit `docs/plans/current.md`, découpe, lance, contrôle, rend compte. Elle n'écrit pas de code.
- **Lot** : une session par lot, avec sa branche, sa fiche (`docs/plans/lot-template.md`) et sa zone de fichiers. Elle s'arrête à la fin du lot.
- **Relecture** : un agent en lecture seule ou une session neuve. Il reçoit la spec, le diff et les preuves, pas l'historique du développeur.

Un petit projet se passe de pilotage : une session par lot, l'une après l'autre.

## Réglages proposés

Valeurs de départ du kit, à ajuster avec la personne. Ce ne sont pas des limites qu'elle a fixées.

| Réglage | Départ |
|---|---|
| Effort | Moyen (`effortLevel` dans `.claude/settings.json`) ; plus haut le temps d'un problème difficile |
| Lots en parallèle | 3 au plus, sur des zones de fichiers distinctes |
| Relecture | Une par PR ; après une correction, ne relire que la correction |
| Passage de relais | Fin du lot, ou vers 150 000 jetons de contexte |
| Pause | Vers 95 % du quota de la période |

## Dépenser moins à résultat égal

- Donner à une session le but, la fiche, les chemins et les commandes, pas toute l'histoire.
- Suivre les étapes d'un skill sans en ajouter : pas de relecteur de plus, pas de second tour « pour être sûr ».
- Lire une partie d'un fichier plutôt que le fichier ; garder la fin d'un journal, pas le journal.
- Un sous-agent pour une recherche large dont seule la conclusion compte ; une recherche dont on connaît la cible se fait soi-même.
- Grouper les essais longs : la suite complète à la fin du lot, les tests ciblés pendant.

## Deux lots en parallèle

Interfaces figées avant de commencer, une zone de fichiers par lot, un seul écrivain par fichier, une branche par lot. Les fichiers communs (dépendances, migrations, traductions) ont un seul lot propriétaire. Pendant ce temps, seul le pilotage écrit `current.md` : chaque lot note son état et ses questions dans sa fiche, et le pilotage les y reporte. Intégrer un lot à la fois, avec les tests.

## Pause avant la limite

1. Ne plus rien lancer ; laisser finir ce qui s'achève en quelques minutes.
2. Enregistrer et pousser la branche de travail si l'autonomie le permet, même inachevée, en le disant dans le message.
3. Écrire dans la fiche l'état réel, les tests en échec et la prochaine action exacte ; mettre à jour `current.md`, sauf si d'autres lots sont ouverts.
4. Reprendre dans une session neuve, à partir de ces deux fichiers.

## Fin de lot

Branche poussée, contrôles passés, fiche complète, `current.md` à jour (par le pilotage si d'autres lots sont ouverts), décisions closes déplacées dans `docs/archive/decisions-AAAA-MM.md`, ressources d'essai arrêtées, session archivée.

`python3 scripts/check_project_docs.py` refuse un document de pilotage trop long. La réponse est d'archiver, pas de relever la limite.

## Sessions cloud de Claude Code

Au démarrage, `.claude/hooks/session-start.cjs` lance `scripts/agent/prepare.sh --tools` : historique, dépendances, GStack et Spec Kit aux versions fixées. Rien ne s'exécute sur un poste de travail. Le hook ne se déclenche pas dans une session ouverte sur plusieurs dépôts ni dans un fil de projet : lancer la commande à la main, ou la mettre dans le script de configuration de l'environnement. Le conteneur est jetable : ce qui n'est pas poussé est perdu.

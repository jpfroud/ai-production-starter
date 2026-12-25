---
name: starter-resume
description: Reprend un projet AI Production Starter existant depuis son plan court, la fiche du lot en cours et l'état réel de Git et de la CI.
---
1. Lire AGENTS.md, starter.project.json, docs/plans/current.md, puis la seule fiche du lot en cours. Brief, décisions, specs et archives : à la demande, pour la partie utile.
2. Regarder `git status`, la branche, les derniers commits et l'état de la PR. Ne pas écraser de modification humaine. Si un document contredit Git ou la CI, corriger le document.
3. Lancer `bash scripts/agent/prepare.sh` : un nouveau clone n'a ni dépendances ni contrôle des secrets avant poussée. Vérifier que l'agent et le bootstrap sont en place. Rappeler en quelques lignes l'objectif, le dernier état vérifié et ce qui attend la personne, puis reprendre à la « prochaine action exacte ».
4. Suivre docs/engineering/sessions.md : un lot par session. Ne jamais utiliser l'historique d'une conversation comme preuve.

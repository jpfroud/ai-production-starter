# Mettre à jour le socle, et lui rendre ce qu'on apprend

Le socle (règles, scripts, modèles, tests) vient du kit ; les choix d'application (specs, ADR, code, risques) restent au projet. `starter.project.json` garde la version du kit et son commit.

## Reprendre une nouvelle version du kit

Le kit ne se propage pas tout seul : une correction n'arrive dans un projet que par une PR de ce projet. La faire à chaque jalon, et sans attendre si le kit corrige un défaut de sécurité.

1. Depuis une copie du kit à une version étiquetée : `python3 starter.py compare --path CHEMIN_DU_PROJET`. La commande ne modifie rien. Elle classe chaque fichier : à ajouter, à remplacer tel quel, à fusionner à la main, retiré du modèle.
2. Dans le projet, sur une branche dédiée : ajouter et remplacer les deux premières listes ; fusionner la troisième en gardant les adaptations du projet et, en cas de doute, la protection la plus stricte ; un document rempli par le projet (brief, décisions, plan, rapport) garde son contenu et ne reprend que les rubriques nouvelles ; supprimer les fichiers retirés que le projet n'utilise pas.
3. Dans `starter.project.json`, mettre à jour `starter_version` et `starter_commit`, ajouter les champs nouveaux. Dans `active-profile.md`, compléter l'autonomie. Un champ `autonomy` absent vaut `guided` : c'est à la personne de choisir plus.
4. Rejouer `check_starter.py`, les tests du socle et la CI du projet, puis ouvrir la PR en disant ce qui change pour la personne.

## Rendre au kit ce qu'on apprend

À chaque jalon, remplir `docs/project/lessons.md` : trois lignes au plus, chacune avec le garde-fou qui aurait évité le problème. Une leçon utile à d'autres projets devient une PR vers le kit, avec l'accord de la personne, sans nom, donnée ni citation. Un test ou un contrôle vaut mieux qu'une consigne ; tester aussi l'échec voulu. Ne pas partager la mémoire GStack entre projets.

## Chaque mois

Vérifier les versions de GStack, Spec Kit, de l'agent et des actions de CI : provenance, permissions, hooks, skills ajoutés ou retirés. Changer tag et commit ensemble dans `starter.project.json`, sur une branche, puis rejouer les contrôles. Aucune mise à jour automatique d'un outil agentique dans un environnement soumis à validation sans accord.

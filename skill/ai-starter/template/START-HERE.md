# Démarrer le projet

Version du socle, profil, agent et autonomie : `starter.project.json`.

1. Ouvrir ce dossier dans Claude Code, ou dans Codex si c'est l'agent choisi.
2. Lancer `/starter-bootstrap` (Claude Code) ou `$starter-bootstrap` (Codex). Si le skill ne s'affiche pas, envoyer « Lis FIRST-PROMPT.md et applique-le ».
3. Donner un accord unique pour l'installation des outils, puis décrire l'application et répondre aux questions du brief. L'agent propose une réponse à chacune.
4. Valider le premier incrément. Ensuite, tout ce qu'on attend de vous est en tête de `docs/plans/current.md`.

Reprendre plus tard : `/starter-resume` ou `$starter-resume`.

Contrôles du socle, sans rien installer :

```sh
python3 scripts/check_starter.py
python3 -m unittest discover -s tests/starter -v
node scripts/test_hook.cjs
```

Ils vérifient des fichiers, pas l'application ni le fonctionnement réel de GStack. Sous Windows, remplacer `python3` par `py -3` ; en cas d'incompatibilité d'outillage, utiliser WSL2. Aucun accès à des secrets de production. Pour un autre produit, créer un nouveau projet avec le kit plutôt que copier celui-ci.

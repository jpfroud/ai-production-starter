# AI Production Starter 0.2.1

Kit générique, trois profils actifs, Codex et Claude Code. Python 3.11+ ; Git pour l'initialisation locale. Pas de dépendance Python externe, aucun accès réseau lors de la génération. Le kit inclut le socle Entreprise 0.1.0 enrichi, non un produit préconçu. GStack/Spec Kit ne sont pas inclus ni installés par le générateur.

## Démarrer depuis Codex Remote

Sélectionner le PC et un espace de travail local autorisé. Envoyer :

> Récupère https://github.com/jpfroud/ai-production-starter. Lis son README et le skill ai-starter. Utilise la dernière version validée de main, demande-moi le profil et le chemin du nouveau projet, initialise-le et guide-moi jusqu’au cadrage. Ne modifie pas de projet existant.

L'agent doit cloner ou récupérer la mise à jour par fast-forward dans un dossier dédié, vérifier le commit, lire les scripts avant exécution, puis appeler le lanceur avec des arguments explicites. Le projet est créé séparément. Si l'agent ne peut pas changer le dossier de travail de la session Remote, ouvrir le nouveau dossier comme projet depuis l'interface Remote et envoyer le prompt de FIRST-PROMPT.md. Ne jamais prétendre avoir changé de session si ce n'est pas le cas.

## Démarrer maintenant

Cloner ce dépôt (`git clone https://github.com/jpfroud/ai-production-starter.git`), ouvrir un terminal dans ce dossier. Le template source est versionné dans `skill/ai-starter/template/`. Si Codex CLI est déjà installé et connecté :

```sh
python3 starter.py new --launch
```

Windows : `py -3 starter.py new --launch` (si wrapper .cmd, lancement manuel signalé ; WSL2 recommandé). Choisir le profil, l'agent et le dossier. Le lanceur crée un nouveau projet Git local, vérifie le socle et ouvre la session CLI avec le premier prompt, si le CLI est disponible. L'installation GStack/Spec Kit est effectuée ensuite par l'agent après autorisation. Sans `--launch`, il crée simplement le dossier. Dans l'application Codex, ouvrir le dossier généré comme projet et écrire `$starter-bootstrap` ou `Lis FIRST-PROMPT.md et applique-le.`

Premier essai sans menu :

```sh
python3 starter.py new --profile enterprise --agent codex --path ./mon-premier-projet --launch
```

## Réutiliser avec une seule invocation

Installer le skill une fois sur la machine où tourne ton agent :

```sh
python3 starter.py install --agent both
```

`--agent codex` installe uniquement le skill dans `~/.agents/skills/ai-starter/` ; `--agent claude` dans `~/.claude/skills/ai-starter/` (chemin standard ; si configuration Claude personnalisée, copier manuellement dans son répertoire de skills). Redémarrer l'agent si nécessaire. Pour chaque projet futur : `$ai-starter` dans Codex, `/ai-starter` dans Claude Code. Le skill demande le profil et le chemin, génère les fichiers puis indique comment ouvrir la nouvelle session. Aucun accès global ni activation automatique des hooks tiers. Si le skill ne s'affiche pas, utiliser le lanceur. Il ne s'installe pas automatiquement dans Codex cloud : rendre le kit ou le projet accessible via un dépôt privé autorisé et sélectionner ce dépôt dans Codex web.

## Profils

Léger : outil simple, risques faibles ; Production : application utilisée réellement ; Entreprise : règles métier complexes, données sensibles, contraintes organisationnelles. Les trois gardent CI, tests, mises à jour de dépendances, sécurité minimale, GStack et Spec Kit. Les politiques de risque plus strictes prévalent. Aucun profil ne garantit zéro vulnérabilité.

Le support Codex de GStack est classé expérimental ; la parité avec Claude required n'est pas acquise. Le bootstrap Entreprise demande un accord explicite sur cette limite avant d'implémenter du métier. Voir le fichier docs/engineering/codex.md dans le projet généré. La CI produit sera construite une fois la stack choisie. Le socle est testé localement ; les outils et hooks natifs restent à tester sur la machine cible.

## Capitalisation

Garder ce dépôt générique sans données client, taguer les releases et réinstaller le skill sur approbation. La branche main est la référence initiale ; préférer un tag stable lorsqu’il existe. L'installation refuse l'écrasement d'une version différente : sauvegarder/déplacer l'ancien dossier de skill avant de réinstaller. Reporter les améliorations génériques sans données client, tester les trois profils, migrer les projets existants par PR revue. Ne pas recopier le contenu métier d'un projet dans le starter.

Sources : https://github.com/garrytan/gstack/blob/main/docs/hosts.md ; https://github.com/github/spec-kit/blob/main/docs/integrations/codex.md ; https://developers.openai.com/blog/skills-agents-sdk .

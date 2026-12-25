# Installation et validation de l'environnement

**Profils :** les adaptations de `docs/engineering/active-profile.md` prévalent sur les exigences Entreprise non pertinentes, jamais sur la sécurité minimale ni les accords. Codex : suivre `docs/engineering/codex.md`, sans exécuter les instructions Claude littéralement.

Ce document est une procédure exécutable par l'agent avec approbation, pas un script qui exécute à l'aveugle du code téléchargé. Les commandes de référence ont été vérifiées dans les docs officielles le 26/11/2026 et rejouées dans un conteneur le 25/12/2026 aux versions citées plus bas ; relire les docs de la version retenue avant toute exécution.

## A. Diagnostic

- Python >= 3.11, Git, Node.js sur PATH, Bun compatible GStack (la doc actuelle recommande 1.4.2+), uv, Claude Code à jour ; selon l'OS, Git Bash/WSL ou outils natifs. GStack required nécessite Node sur tous les OS. La doc GStack indique que le comportement fail-closed de son hook en cas d'échec est pris en charge à partir de Claude Code 2.1.295 ; vérifier les versions actuelles et les hooks réellement supportés.
- Vérifier `claude --version`, `git --version`, `node --version`, `bun --version`, `uv --version`, `python3 --version`. Exécuter `scripts/preflight.py`.
- Examiner les configurations locales/globales sans afficher de secrets. Pour un projet existant, ne jamais initialiser en écrasant des modifications ; sauvegarde/commit préalable approuvé. Vérifier règles de confidentialité et permissions. Ne pas installer via `sudo` ou pipe curl→shell sans contrôle explicite.

## B. GStack (global + required au niveau du projet)

Référence https://github.com/garrytan/gstack/blob/main/docs/install.md et README officiel. Le chemin canonique ci-dessous est celui de l'installation standard. Pour une configuration personnalisée, utiliser le chemin détecté/documenté.

1. Sélectionner une release stable officielle (tag + SHA vérifié), examiner le script `setup`, les dépendances et hooks. Reporter tag et commit complet dans `starter.project.json` (`tools.gstack`) : `scripts/agent/prepare.sh --tools` réinstalle exactement cette version dans un conteneur neuf. Version essayée par le kit le 25/12/2026 : `v1.114.1.0`, commit `776333f4c14db6332e00257129283d2199e36df2`. Les étiquettes de GStack sont annotées : relever le commit avec `git rev-parse HEAD`, pas l'identifiant de l'étiquette. Ne pas réutiliser une installation inconnue ; si déjà installée, identifier la version et vérifier l'intégrité et les autres projets affectés. Les commandes ci-dessous sont pour un shell POSIX.

```bash
# Remplacer TAG_VERIFIE par le vrai tag stable avant exécution.
git clone --branch TAG_VERIFIE --single-branch --depth 1 https://github.com/garrytan/gstack.git "$HOME/.claude/skills/gstack"
git -C "$HOME/.claude/skills/gstack" rev-parse HEAD
(cd "$HOME/.claude/skills/gstack" && ./setup --team --pack design --add-include qa-only --skill-contracts)
# Depuis la racine d'un dépôt Git :
"$HOME/.claude/skills/gstack/bin/gstack-team-init" required
```

Les versions récentes n'installent que dix skills par défaut : `--pack design` et `--add-include qa-only` ajoutent ceux que cite AGENTS.md. `--skill-contracts` garde le contrôle qui empêche un skill de s'arrêter sans ses résultats obligatoires, désormais éteint par défaut. Une version plus ancienne n'a pas ces options. Le routage automatique (`skill_routing`) reste éteint : il ne reconnaît que des formules anglaises, et le hook du projet rappelle le routage à chaque message.

Ne pas cloner par-dessus un dossier existant. La procédure officielle team mode configure un auto-update du canal stable ; ce comportement est global, pas un verrouillage permanent du tag initial. Pour le profil Entreprise, préférer un cycle de mise à jour de l'outillage revu par l'équipe ; confirmer avec l'utilisateur si le mode stable auto-update est autorisé. Si non, choisir le mécanisme d'opt-out pris en charge par la version installée, sans neutraliser le hook required ; ne pas inventer de flag. Si aucune configuration ne satisfait les exigences, signaler le blocage avant de développer. Conserver les versions/références effectives au bootstrap et après mises à jour. Un conteneur cloud reçoit la version fixée, sans mise à jour automatique.

2. Avec accord pour ces réglages utilisateur, utiliser les clés documentées :

```bash
"$HOME/.claude/skills/gstack/bin/gstack-config" set telemetry off
"$HOME/.claude/skills/gstack/bin/gstack-config" set cross_project_learnings false
"$HOME/.claude/skills/gstack/bin/gstack-config" set proactive core
(cd "$HOME/.claude/skills/gstack" && ./setup --status)
```

Le mode core limite l'auto-invocation au cœur de GStack lorsqu'il cohabite avec d'autres packs ; les autres skills sont invoqués explicitement selon AGENTS.md. Examiner les autres flux réseau et réglages facultatifs selon https://github.com/garrytan/gstack/blob/main/docs/privacy.md. Ne pas activer l'accès navigateur personnel, gbrain partagé, télémétrie ou cross-project learnings. Ne pas accepter les réglages globaux sans regarder leur effet sur d'autres dépôts.

Le garde-fou des commandes destructives de GStack (`destructive_guard`) est actif par défaut sur tout le poste. Il demande une confirmation pour chaque commande qui ressemble à une suppression (`rm -rf`, `dropdb`, `docker rm -f`…), même sur des ressources de test jetables, ce qui interrompt souvent le travail. Le garder ou le couper est le choix de la personne, jamais celui de l'agent : pour le couper, elle lance elle-même `"$HOME/.claude/skills/gstack/bin/gstack-config" set destructive_guard off`, réglage valable pour tous les projets du poste. L'agent ne lance jamais cette commande ; il la donne à la personne. Ce garde-fou ne remplace pas les protections du projet (droits, CI, sauvegardes testées).

3. Vérifier le diff de `.claude/`, `CLAUDE.md`, `AGENTS.md` et config globale (sans exposer le contenu privé). Conserver l'import `@AGENTS.md`, le hook enterprise-context, les hooks officiels, les règles de permissions. Ne pas ajouter un deuxième routeur GStack maison. Si l'outil team-init a remplacé un fichier, fusionner les entrées JSON sans écraser les autres handlers. Utiliser le hook `check-gstack` réellement généré (nom/extension selon version) et sa configuration officielle.

## C. Spec Kit (spécifications versionnées)

Références https://github.github.com/spec-kit/installation.html et https://github.github.com/spec-kit/integrations/claude.html. Installer la version stable officielle choisie et reporter tag et commit dans `starter.project.json` (`tools.spec_kit`). Version essayée par le kit le 25/12/2026 : `v1.5.1`, commit `76b80b5f439b7413978c2b28c752a09f92918b3e`. Exemple documenté :

```bash
# Remplacer vX.Y.Z par la release stable officielle choisie.
uv tool install specify-cli --from 'git+https://github.com/github/spec-kit.git@vX.Y.Z'
specify version
# Dans le dépôt du starter, après backup/commit et revue des options :
specify init --here --force --non-interactive --integration claude --integration-options="--events false"
```

Si `specify` existe, ne pas le réinstaller automatiquement ; contrôler version et provenance. `--force` signifie fusion dans un dossier non vide : uniquement après sauvegarde et vérification du diff. La désactivation des événements d'intégration est volontaire pour éviter les dispatchs parallèles ; garder les skills modèle-invocables pour orchestrer le cycle automatiquement. Ne pas activer d'extensions supplémentaires à l'aveugle. Vérifier les skills `.claude/skills/speckit-*`, leur contenu et les règles de résolution de feature active (`.specify/feature.json` ou mécanisme de la version). Ne pas supposer que changer de branche suffit. L'agent doit invoquer réellement la constitution Spec Kit à partir de `constitution.md` ; la relire, vérifier qu'elle reflète le profil actif et qu'elle ne génère pas une deuxième politique divergente.

## D. Preuves et test d'intégration dans Claude

Redémarrer une session si nécessaire. Utiliser `/memory`, `/hooks`, `/permissions` et le catalogue de skills ; si un nom change, mettre à jour la carte dans AGENTS.md sans inventer un alias. Exécuter le contrôle Python et le test de hook local. Vérifier dans un dépôt/compte de test, sans données client :

- prompt français « J'ai un bug : ... » → reproduction et recherche de la cause avant toute correction (sur bug fictif ou exercice read-only autorisé ; GStack a retiré son skill dédié en novembre 2026) ; prompt de cadrage → office-hours ; demande de revue → review ; prompt explicite de spécification → Spec Kit ; question simple → exception annoncée. Enregistrer les résultats réels, ne pas créer de feature métier fictive dans le dépôt final.
- le hook du projet injecte son rappel à chaque message ; vérifier effectivement l'appel Skill. Le hook required bloque les appels de skills lorsque l'installation manque, **pas l'ensemble des écritures**. Tester l'absence dans un environnement isolé selon le fonctionnement réel ; ne pas déplacer l'installation globale de travail. Vérifier que l'échec du hook ne passe pas silencieusement. La CI/les droits distants restent la barrière de livraison.
- accès aux fichiers secrets refusé par les outils de fichier ; vérifier que le shell et le sandbox ne permettent pas un accès non voulu. Les règles Read ne sont pas une frontière contre toutes les lectures shell ; isoler le workspace, ne pas monter les secrets et activer sandbox/permissions appropriés à l'OS et aux règles de l'entreprise.
- `gstack-ship` ne pousse, ne fusionne et ne déploie pas au-delà du niveau d'autonomie du projet ; vérifier la configuration et utiliser des simulations locales non destructives. Ne pas invoquer un skill potentiellement déployant pour un test non autorisé.

## E. Contrôles locaux et sessions cloud

- `bash scripts/agent/prepare.sh` installe les dépendances verrouillées et active le contrôle des secrets avant chaque poussée (`.git/hooks/pre-push`, qui appelle `.githooks/pre-push`). Si d'autres hooks Git occupent la place, il ne change rien et donne la ligne à y ajouter.
- `python3 scripts/check_project_docs.py` et `python3 scripts/check_exceptions.py` tournent aussi en CI.
- Dans un conteneur cloud de Claude Code, le hook `SessionStart` lance cette préparation tout seul. Ses limites sont dans `docs/engineering/sessions.md`. Une étape propre au projet (compilation, navigateurs de test, base éphémère) se met dans `scripts/agent/prepare-project.sh`.

Renseigner `docs/quality/bootstrap-report.md` et `starter.project.json`. Une fois le bootstrap prêt, poser en un seul message les questions de `docs/project/brief.md`, chacune avec la réponse proposée. Aucun choix de métier, aucun pipeline prod ni aucun dépôt distant créé automatiquement.

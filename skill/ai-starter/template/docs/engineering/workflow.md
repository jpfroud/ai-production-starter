# Cycle de développement agentique

**Profils :** les adaptations de `docs/engineering/active-profile.md` prévalent sur les exigences Entreprise non pertinentes, jamais sur la sécurité minimale ni les accords. Codex : suivre `docs/engineering/codex.md`, sans exécuter les instructions Claude littéralement.

## Responsabilités (pas de duplication des outils)

- GStack : discussion initiale, revues d'architecture/design, revue de code, QA réelle, préparation de livraison. Le hook du projet rappelle à chaque message d'évaluer quel skill convient ; l'agent le choisit et l'annonce. Il peut générer des artefacts locaux : intégrer les conclusions validées aux docs/specs du dépôt et ne pas entretenir deux vérités. Les skills changent de nom ou disparaissent d'une version à l'autre ; utiliser la liste installée.
- Spec Kit : constitution, exigences et clarifications, plan technique, critères d'acceptation, liste des tâches et convergence. Le mode de commande documenté pour Claude Code est `/speckit-...` et pour Codex `$speckit-...` (adapter aux skills installés). Les commandes sont dans le chat, pas le terminal. Un plan GStack ne remplace pas la spec.
- Claude Code : implémente en petites tranches avec tests. Agent reviewer et agent sécurité indépendants en lecture seule ; le développeur ne s'auto-valide pas. L'IA peut proposer les résultats, le responsable valide les décisions métier et les risques.
- CI/CD : arbitre mécanique, contrôles indépendants des déclarations de l'IA. Les hooks fournissent le contexte ; ils ne suffisent pas à empêcher toutes les mauvaises actions.

## 0. Initialisation (une fois)

Bootstrap validé → questions de `docs/project/brief.md`, posées en un seul message avec la réponse proposée → GStack office-hours (cadrage) → brief validé. Si un produit sert de modèle, remplir `docs/project/reference.md` avant tout écran et montrer le premier écran complet avant de construire les suivants. Identifier utilisateurs, objectifs mesurables, données, contraintes, intégrations, non-objectifs. Comparer build / buy / réutilisation pour éviter de recréer inutilement. Distinguer confirmé, hypothèse, proposition et question ouverte. Écrire l'architecture générale et ADR structurants (stack, authentification, données, déploiement). Ne pas sélectionner un hébergement ou un fournisseur payant sans accord. Valider le premier incrément et ses critères. Définir les environnements, exigences non fonctionnelles et modèle de menaces. L'agent prépare les commandes de vérification et la CI réelle avant le premier incrément exécutable ; ne pas laisser une dette de sécurité au démarrage.

## 1. Boucle pour une fonctionnalité structurante

| Étape | Outil / résultat | Porte |
|---|---|---|
| Spécifier | `/speckit-specify`, critères Given/When/Then, IDs, non-objectifs | Besoin compris |
| Clarifier | `/speckit-clarify`, règles et exemples chiffrés, cas limites | Pas d'inconnue bloquante |
| Planifier | `/speckit-plan` + GStack plan-eng-review (design si UX) ; découpage en lots | Choix risqués et ADR relus ; accord de la personne pour les cinq cas de `autonomy.md` |
| Préparer | `/speckit-checklist` → `/speckit-tasks` → `/speckit-analyze` | Cohérence, critères testables ; checklists approuvées selon responsabilités |
| Réaliser | Une session et une fiche par lot (`sessions.md`) ; `/speckit-implement` une tranche à la fois ; tests et docs associés | Vérification rapide à chaque tranche |
| Converger | `/speckit-converge` ; corriger les écarts | Critères réellement démontrés |
| Revoir | Une revue par PR, selon le profil : GStack review ou enterprise-reviewer, plus enterprise-security-reviewer selon le risque ; après correction, relire la correction seulement | Constats bloquants et importants résolus, revue humaine des sujets sensibles |
| QA | GStack qa/qa-only + automatisation Playwright ou équivalent | Parcours principaux, droits, erreurs, rendu réel ; `docs/quality/usage-checklist.md` avant une livraison |
| PR | CI Success, revue, preuve de qualité, approbations | Fusion par la personne, ou par l'agent au niveau `autonomous-merge` |
| Livrer | Préversion tôt et souvent (`delivery.md`) ; vérification de l'artefact, préprod, approbation prod | Bouton actionné par la personne ; checklist release |

Les conclusions de GStack modifiant une exigence sont reprises dans la spec et ses tests après validation. Les commandes Spec Kit sont des étapes distinctes, avec lecture des résultats entre elles. Pas de génération de toute l'application en un seul run. Les tâches peuvent être parallélisées uniquement lorsque les interfaces sont stabilisées ; un seul écrivain par branche/fichier, worktrees isolés, intégration avec tests. Respecter l'état de la feature active Spec Kit.

## 2. Variantes

- Bug : reproduire de façon isolée, chercher la cause avant de corriger (une hypothèse à la fois, vérifiée), test qui échoue si possible, correction limitée, test qui passe, revue + CI. Ligne dans `docs/quality/corrections.md` jusqu'à l'essai sur la version livrée. Si l'attendu change, actualiser spec et demander arbitrage ; utiliser extension bug Spec Kit seulement si choisie et installée.
- Petite modification sans risque : plan bref, tests ciblés + CI complète, revue proportionnée. Aucune exception pour auth, intégrité des données, changements de CI, permissions et secrets.
- Dépendances : PR bot, changelog, vulnérabilités et compatibilité, CI normale, classification sûre ; merge autorisé selon politique, puis nouveau build et promotion. CVE urgente suit un circuit accéléré mais testé.
- Reprise : `/starter-resume`. Mettre à jour `docs/plans/current.md` et la fiche du lot avant de s'arrêter ou de changer de session. Nouvelle session reviewer avec un contexte borné (spec, diff, preuves), pas l'historique d'autojustification.

## 3. Les accords humains

Le cadrage et le premier parcours, puis les cinq cas de `docs/engineering/autonomy.md` : production, dépense, données réelles, irréversible ou public, protection. Une règle métier ou un périmètre validés ne changent pas sans la personne. Tout le reste suit le niveau d'autonomie du projet et se note. L'agent ne s'attribue pas une approbation et n'invente ni nom ni date.

## 4. Harness progressif

Fournir à l'agent des commandes documentées et rapides, base de données de test éphémère, fixtures synthétiques, navigateur local, logs de test, rapports E2E et scripts de santé. Les règles d'architecture/test deviennent exécutables dès qu'elles sont stabilisées. Si l'agent répète une erreur, ajouter un test, un lint ou un contrôle déterministe ; mettre à jour les règles au lieu d'allonger les prompts sans fin. Tout changement d'un hook, d'une politique, d'une CI ou d'un skill exige sa propre revue et un test de non-contournement.

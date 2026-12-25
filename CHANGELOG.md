# Historique du kit

## 0.3.0 — 25 décembre 2026

Leçons tirées de projets menés avec le kit.

**Cadrage et autonomie**

- Les questions qui coûtent cher quand elles arrivent tard sont posées le premier jour, en un message, avec une réponse proposée (`docs/project/brief.md`). Un produit à imiter se décrit avant tout écran (`reference.md`).
- Niveau d'autonomie choisi à la création : `guided`, `autonomous` (par défaut) ou `autonomous-merge`. Cinq cas demandent toujours un accord écrit. Tout ce qui attend la personne tient dans une seule liste, en tête de `docs/plans/current.md`.

**Sessions et documents**

- Une session et une fiche par lot, effort moyen, une relecture par PR, pause propre avant la limite de quota (`sessions.md`).
- `scripts/check_project_docs.py` limite la taille des documents relus à chaque session ; ce qui est clos part dans `docs/archive/`.

**Outils**

- `scripts/agent/prepare.sh` et un hook de démarrage préparent un conteneur cloud : historique, dépendances verrouillées, GStack et Spec Kit au commit fixé par le projet.
- `scripts/agent/secrets.sh` cherche les secrets avant chaque poussée, et en CI dans l'historique de la branche. Les mots de passe d'essai se tirent au sort.
- `docs/security/exceptions.json` : registre unique d'exceptions, contrôlé par `scripts/check_exceptions.py`, qui refuse une exception expirée ou accordée pour plus d'un an.

**Livraison et usage réel**

- `delivery.md`, exemple de bouton de préversion, modèle de notes de version, guide d'installation par cible. Un navigateur à chaque PR, trois avant une livraison.
- Liste de contrôle de l'usage réel et registre des corrections, suivies jusqu'à leur essai sur la version livrée.

**Entretien**

- `starter.py compare` liste ce qu'un projet existant peut reprendre, sans rien modifier. Le commit du kit est noté dans chaque projet.
- Claude Code devient l'agent proposé par défaut ; Codex reste pris en charge.
- Le modèle ne cite plus les skills retirés de GStack (`investigate`, `cso`) et tient compte de ses nouveaux réglages par défaut.
- Un projet peut être généré dans un dépôt cloné encore vide.
- Une version de Python trop ancienne est refusée dès le départ, en une phrase.
- Corrigé : échecs sous Windows quand la console n'est pas en UTF-8 ; le diagnostic affichait la bannière de Spec Kit au lieu de sa version.
- Le garde-fou GStack des commandes destructives est au choix de la personne ; les agents évitent les commandes locales qui demandent une confirmation (fusionné le 11 décembre, sans numéro de version).
- `CHANGELOG.md` quitte le modèle : c'était l'historique du kit, pas celui du projet.

## 0.2.1 — 28 novembre 2026

- Modèle source versionné et copié directement par le lanceur.

## 0.2.0 — 28 novembre 2026

- Lanceur guidé, trois profils, Codex et Claude Code, skills de bootstrap et de reprise.

## 0.1.0 — 26 novembre 2026

- Profil Entreprise générique, GStack et Spec Kit, revue indépendante, contrat de CI/CD et de sécurité, modèles de cadrage, d'ADR et d'exploitation.

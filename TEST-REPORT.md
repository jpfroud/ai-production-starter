# Ce qui a été réellement essayé — 0.3.0

Le 25 décembre 2026. La CI du dépôt rejoue les tests automatiques à chaque PR ; le reste a été fait à la main, une fois, dans un conteneur Linux.

## Tests automatiques

- **Lanceur** (`tests_launcher`, 19 tests) : chaque combinaison de profil, d'agent et d'autonomie, dossier existant refusé, dépôt cloné vide accepté, choix guidé, installation du skill sans écrasement, classement de `compare` et absence d'écriture, empreinte du modèle et refus de réécrire celle d'une version publiée, fichiers cités réellement livrés.
- **Outils du modèle** (`tests_template`, 26 tests) : contrôles de chaque projet généré ; préparation d'une session, reprise après échec, version et commit de GStack et de Spec Kit (doublures) ; secret tiré au sort refusé à la poussée et jamais affiché, y compris dans une fusion, vers un autre dépôt distant, derrière un réglage de Git ou de gitleaks qui le cacherait, ou à travers le hook d'un autre outil.
- **Projet généré** (`tests/starter`, 26 tests) : structure, tailles des documents, exceptions, corrections, agrégat de CI.
- Mêmes tests sur une console qui n'est pas en UTF-8, et avec Python 3.11. Linux, Windows et macOS dans la CI.

## Essais à la main

- Procédure de `bootstrap.md`, sections B et C, dans un dossier personnel vide : GStack 1.114.1.0 en mode team required, puis Spec Kit 1.5.1. Les contrôles du socle passent encore ensuite. Sans GStack, l'appel d'un skill est refusé.
- `prepare.sh --tools` avec les vrais outils : 12 secondes la première fois, moins d'une seconde ensuite.
- Hook de démarrage lancé par Claude Code 2.1.358 (`claude --init-only`) : compte rendu accepté, skills rechargés.
- `compare` sur deux projets existants nés de la 0.2.1 : aucun fichier modifié.
- Repli du contrôle des secrets avec un Git antérieur à 2.36, simulé ; refus du lanceur avec un vrai Python 3.9.
- Contrôle des secrets : 71 réglages de Git et 7 variables essayés un par un, aucun ne cache un secret d'essai ; ligne à ajouter au hook d'un autre outil essayée avec Git LFS 3.8.1 et Husky 9.1.7.
- Vingt-neuf garde-fous retirés un par un dans une copie : le test prévu échoue à chaque fois.
- Relectures par des agents indépendants en lecture seule ; aucune personne n'a relu le détail.

## Pas essayé

- Codex : procédure relue, non exécutée.
- Une vraie session cloud ouverte sur un projet généré, et le respect des consignes par un agent dans la durée.
- `templates/publish-preview.yml` : vérifié par actionlint, et sa lecture de la CI essayée sur ce dépôt ; aucune préversion publiée avec lui.
- Hook de poussée et préparation sur un vrai poste Windows ou macOS, au-delà de la CI.
- Protections de branche, CI applicative et déploiement : ils appartiennent à chaque projet.

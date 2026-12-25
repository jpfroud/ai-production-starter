---
name: ai-starter
description: Crée un nouveau projet logiciel avec le kit AI Production Starter (profil Léger, Production ou Entreprise, niveau d'autonomie, Claude Code ou Codex), ou liste ce qu'un projet déjà né du kit peut reprendre d'une nouvelle version. Ne pas utiliser pour une simple évolution d'un projet existant.
---
# Créer un projet

1. Demander en un seul message ce qui manque, avec une proposition : profil (`profiles.json` ; proposer Entreprise pour un métier complexe ou des données sensibles), autonomie (`autonomy.json` ; proposer Autonome), dossier, agent s'il n'est pas identifié. Pas encore de question métier. Ne pas réduire un profil pour contourner un contrôle ; le niveau « Autonome avec fusion » se choisit, il ne se suppose pas.
2. Lancer `launcher.py`, dans **le dossier de ce skill**, avec des arguments séparés : `new --profile light|production|enterprise --autonomy guided|autonomous|autonomous-merge --agent claude|codex --path CHEMIN`. Le dossier doit être nouveau, ou être un dépôt Git cloné et encore vide (cas d'une session cloud). Ne pas ajouter `--launch` depuis une conversation : le CLI imbriqué n'ouvre pas de session dans l'application. Ne rien changer au projet courant, ne publier aucun dépôt.
3. Donner le chemin, le profil, l'autonomie et l'agent. Si la session travaille déjà dans ce dossier, continuer avec `starter-bootstrap` ; sinon, demander d'ouvrir ce dossier et d'y lancer `/starter-bootstrap` (Claude Code), `$starter-bootstrap` (Codex) ou « Lis FIRST-PROMPT.md et applique-le ». Ne pas prétendre avoir ouvert une autre session.
4. Ne pas installer GStack ni Spec Kit depuis ce skill : le bootstrap du projet demande l'accord et contrôle la provenance.

# Mettre à jour un projet né du kit

`launcher.py compare --path CHEMIN` classe les fichiers du projet face à ce modèle, sans rien modifier. Appliquer ensuite `docs/engineering/reuse.md` (version du kit) sur une branche du projet, par PR, en gardant ses adaptations.

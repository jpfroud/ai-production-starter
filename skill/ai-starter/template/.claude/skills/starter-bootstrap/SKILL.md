---
name: starter-bootstrap
description: Initialise ou répare le socle AI Production Starter, vérifie GStack et Spec Kit pour le profil et l'agent actifs, puis pose les questions de cadrage du premier jour, sans coder de métier.
---
Lire FIRST-PROMPT.md, AGENTS.md, starter.project.json et docs/engineering/active-profile.md. Exécuter `scripts/preflight.py`, `scripts/check_starter.py` et les tests du socle.

1. Agent Codex : suivre docs/engineering/codex.md. Claude Code : docs/engineering/bootstrap.md et le skill enterprise-bootstrap, adaptés au profil actif. Ne jamais simuler un skill ni présenter des hooks Claude comme actifs dans Codex.
2. Avant d'installer, demander un accord unique : outils, provenance, versions, effets sur le poste. Reporter ensuite tags et commits dans starter.project.json, et les preuves dans docs/quality/bootstrap-report.md.
3. Poser en un seul message les questions de docs/project/brief.md : la question en mots simples, la réponse proposée, ce que coûterait de l'apprendre tard. Ne pas redemander ce que la personne a déjà dit.
4. Écrire ses réponses dans le brief, les hypothèses dans docs/project/decisions.md, le produit à imiter dans docs/project/reference.md. Mettre à jour « Attendu de vous » dans docs/plans/current.md.
5. Ne pas coder avant la validation du premier incrément. Ne pas créer de dépôt distant ni publier.

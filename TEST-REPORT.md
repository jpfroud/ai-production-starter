# Vérifications — distribution Git 0.2.1

- 6 tests du lanceur réussis : trois profils × deux agents, refus d’écraser un projet, Git local, installation idempotente et refus d’écrasement, choix guidé, détection d’une modification dans le template installé.
- 12 tests unitaires du projet généré Entreprise/Codex réussis.
- Test autonome du hook Claude réussi (hors session Claude réelle).
- GStack et Spec Kit ne sont pas inclus ; leur installation, leurs hooks et le fonctionnement Codex Remote restent à vérifier sur la machine cible. Aucune CI applicative, aucun déploiement, aucune certification de sécurité.
- Intégration Codex de GStack expérimentale ; conserver les garde-fous et expliciter les limites.

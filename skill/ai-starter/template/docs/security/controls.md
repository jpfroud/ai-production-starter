# Registre des contrôles — aucun contrôle applicatif validé au départ

Statuts : À définir / Configuré / Exécuté (résultat daté) / Bloquant vérifié / Hors périmètre justifié. Un contrôle configuré n'est pas une preuve. Remplir les références vers la CI, rapports, ADR, tests et version de l'artefact.

| ID | Objectif | Outil / périmètre | Preuve / date / commit | Statut | Responsable |
|---|---|---|---|---|---|
| SEC-01 | Inventaire dépendances + SCA direct/transitif | À choisir | — | À définir | — |
| SEC-02 | Analyse statique sécurité | À choisir | — | À définir | — |
| SEC-03 | Détection secrets | Gitleaks, fourni par le socle : avant chaque poussée, et en CI sur l'historique de la branche examinée | — | Configuré | — |
| SEC-04 | Auth et autorisations négatives | À définir | — | À définir | — |
| SEC-05 | Scan artefact et OS, SBOM, provenance | À définir | — | À définir | — |
| SEC-06 | DAST préproduction autorisé | À définir | — | À définir | — |
| SEC-07 | Tests frontières architecturales | À définir | — | À définir | — |
| SEC-08 | Scan régulier des versions en service | À définir | — | À définir | — |
| SEC-09 | Restrictions agent, CI, secrets, egress | À définir | — | À définir | — |
| SEC-10 | Restauration et incident | À définir | — | À définir | — |

## Exceptions

Registre unique : `docs/security/exceptions.json`, vide au départ. Une entrée par risque accepté :

```json
{
  "id": "EXC-01",
  "tool": "gitleaks",
  "entries": ["identifiant ou empreinte exacte donnée par l'outil"],
  "reason": "pourquoi ce n'est pas exploitable ici, et où",
  "mitigation": "ce qui limite le risque en attendant",
  "approved_by": "personne qui accepte le risque",
  "approved_on": "AAAA-MM-JJ",
  "expires_on": "AAAA-MM-JJ"
}
```

`python3 scripts/check_exceptions.py` échoue sur une exception expirée, incomplète ou accordée pour plus d'un an, et sur toute ligne de `.gitleaksignore` ou `.trivyignore` absente du registre. Pour un outil qui prend ses exceptions en option, `--list OUTIL` donne ses entrées, une par ligne. Les autres façons de taire gitleaks n'ont pas cours : `gitleaks:allow` reste sans effet, `.gitleaks.toml` est refusé. Il ne lit ni les archives (`.zip`, `.docx`…) ni les textes en UTF-16 : un contrôle propre n'est pas une preuve d'absence. Une exception expirée bloque la CI jusqu'à réexamen ; l'agent ne remplit jamais `approved_by` au nom de quelqu'un.

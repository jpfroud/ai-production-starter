# Brief produit — à compléter avec la personne responsable

Statut : non spécifié. Aucune règle métier présumée. Pas de code avant la validation du premier incrément.

## Les questions qui coûtent cher quand elles arrivent tard

À poser en un seul message, dès le premier jour, avec la réponse proposée. « Je ne sais pas » : garder la proposition et la noter comme hypothèse. Adapter les propositions au besoin décrit ; ce sont des points de départ, pas des exigences.

| Question | Proposition | Si on l'apprend tard | Réponse |
|---|---|---|---|
| Un produit existant sert-il de modèle ? Faut-il s'en inspirer, en être très proche, ou en reprendre les gestes à l'identique ? | Aucun modèle | Refaire l'interface | |
| Combien de comptes, de personnes en même temps, et sur le même objet ? Quel volume de données ? | Une équipe : 50 comptes, 10 en même temps | Changer base, temps réel et tests de charge | |
| Comment se connecte-t-on : compte local, compte d'entreprise (SSO), invité sans compte ? Qui a quels droits ? | Compte local, place prévue pour le SSO, pas d'invité | Refaire comptes et droits | |
| Quelles coupures sont acceptables pour une mise à jour ou une panne ? Une seule instance suffit-elle ? | Quelques minutes, annoncées ; une instance | Changer base, sessions et déploiement | |
| Quelles langues, maintenant et plus tard ? | Une langue, textes séparés du code dès le premier écran | Reprendre tous les textes | |
| Quels navigateurs, téléphones et tablettes ? Réseau faible ou absent ? | Chrome, Edge, Firefox et Safari à jour ; consultation sur téléphone | Refaire mise en page et gestes | |
| Où l'application sera-t-elle installée exactement, et par qui ? | Docker sur un serveur Linux | Refaire paquets et guides | |
| Qui l'essaiera, quand, sur quel appareil ? Quelqu'un qui ne la connaît pas ? | La personne, à chaque préversion | Découvrir tous les défauts à la fin | |
| Quelles obligations : données personnelles, lieu d'hébergement, accessibilité, licences ? | Données personnelles au minimum, WCAG 2.2 AA | Refaire données, écrans ou dépendances | |
| Quels services payants sont permis ? | Aucun | Remplacer un composant | |
| Quelle autonomie pour l'agent ? | Celle de `starter.project.json` | Être interrompu, ou surpris | |

Un produit de référence cité ici se détaille dans `reference.md` avant tout écran.

## Le produit

- Problème et résultat attendu :
- Utilisateurs, acteurs et rôles :
- Parcours prioritaires et critères de succès :
- Exigences fonctionnelles et non-objectifs :
- Données, confidentialité, réglementation :
- Intégrations et outils existants :
- Exigences non fonctionnelles (disponibilité, performance, sécurité) :
- Hébergement, budget, exploitation, durée de vie :
- Alternatives existantes et décision construire, acheter ou réutiliser :
- Premier incrément complet et critères d'acceptation :
- Sources autorisées, dates et personnes habilitées à valider :

Validation humaine (identité, date, périmètre) : non encore obtenue.

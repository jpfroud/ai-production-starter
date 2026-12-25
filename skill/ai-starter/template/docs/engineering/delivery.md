# Livrer tôt, et livrer pour de bon

## Rythme

- Première préversion dès que le premier parcours tient debout, puis une à chaque lot utile. C'est l'essai de la personne qui corrige la trajectoire ; chaque semaine sans essai se paie en reprises.
- Une préversion n'attend pas les contrôles longs. Elle dit ce qui n'a pas été contrôlé.
- La personne sait quoi essayer : trois à cinq gestes, sur quel appareil, et où signaler un défaut.

## Quels contrôles, à quel moment

| Moment | Contrôles |
|---|---|
| Chaque PR | `quality`, `unit-integration`, `e2e` sur un navigateur (Chromium), `security`, `build` |
| Préversion | `CI Success` vert sur le commit publié, installation complète essayée sur une cible |
| Avant une livraison | Parcours sur Chromium, Firefox et WebKit, vrais appareils et usage réel (`docs/quality/usage-checklist.md`), accessibilité, charge et restauration selon le profil, corrections rejouées |

Garder la CI d'une PR courte : lots de tests en parallèle, contrôles longs planifiés la nuit ou avant livraison. Un contrôle déplacé reste obligatoire avant la livraison.

## Fusion automatique

C'est une option, au niveau `autonomous-merge` seulement. Conditions dans `autonomy.md`. Sur GitHub, les contrôles obligatoires et la fusion automatique native existent pour les dépôts publics ; pour un dépôt privé, il faut une offre payante. La fusion native n'attend que les contrôles obligatoires : `CI Success` et les deux de `Starter checks` doivent l'être. Sans ces protections, l'agent vérifie lui-même tous les contrôles du dernier commit, juste avant de fusionner, et le dit dans la PR.

## Bouton de préversion

`templates/publish-preview.yml` est un exemple non actif : copié dans `.github/workflows/`, il donne à la personne un bouton « Publier une préversion » dans l'onglet Actions. Il reprend le paquet déjà construit et contrôlé par la CI, sans le reconstruire. Seule la personne appuie ; aucun agent ne le lance.

## Notes de version

Une page par version, à partir de `templates/release-notes.md`, dans `docs/releases/`. Dans cet ordre :

1. ce qui est livré mais éteint, et comment l'allumer ;
2. ce qui est nouveau depuis la version que la personne utilise, pas depuis le dernier commit ;
3. ce qui est corrigé ;
4. les limites connues et ce qui n'a pas été contrôlé ;
5. la commande complète pour installer ou mettre à jour.

## Installation

`docs/operations/install.md` contient, par cible, un bloc unique à copier. Une cible est dite prise en charge quand ce bloc a été exécuté tel quel, de zéro, sur une machine propre.

# Contrôle de l'usage réel

À passer avant chaque livraison, sur l'application installée et non sur le serveur de développement. Ces points échappent régulièrement à des suites de tests vertes. Noter version, appareil et résultat ; un défaut va dans `corrections.md`.

## Rien ne se perd

- [ ] Toute suppression demande confirmation, ou s'annule depuis un message visible. On voit ce qui va disparaître avant de valider.
- [ ] Réseau coupé pendant une saisie : le texte reste, l'état se voit, l'envoi reprend tout seul.
- [ ] Rechargement, retour arrière, onglet fermé, session expirée : rien de tapé n'est perdu sans avertissement.
- [ ] Double clic, double envoi, deux personnes sur le même objet : pas de doublon, pas d'écrasement silencieux.

## Vrais appareils

- [ ] Vrai Safari d'iPhone. Le WebKit de Playwright n'est pas Safari : utiliser un iPhone, ou le simulateur d'Xcode sur macOS (`safaridriver`, capacité `safari:useSimulator`).
- [ ] Un téléphone Android et un ordinateur Windows, si le brief les vise.
- [ ] Clavier affiché, barre d'adresse repliée, écran tourné, encoche : rien d'important n'est caché ni ne déborde.
- [ ] Clavier seul, zoom à 200 %, contraste, lecteur d'écran sur le parcours principal.

## Première fois

- [ ] Quelqu'un qui n'a rien lu installe avec `docs/operations/install.md`, puis atteint le but du premier parcours. Noter chaque hésitation. À défaut d'une personne disponible, un agent neuf qui ne reçoit que l'adresse et le but ; le dire dans le résultat.
- [ ] Écran vide, premier compte, premier objet : la prochaine action est évidente.
- [ ] Messages d'erreur : ce qui s'est passé et quoi faire, dans la langue de l'interface, sans jargon.
- [ ] Le parcours courant se fait sans boîte de dialogue inutile.

## Dans la durée

- [ ] Volume prévu par le brief : listes, recherche et écrans principaux restent rapides.
- [ ] Mise à jour depuis la version précédente, avec des données : rien ne disparaît, la coupure reste dans la limite acceptée.
- [ ] Toutes les langues du brief, y compris les textes longs, les dates et les erreurs.
- [ ] Si un produit sert de modèle : table de `docs/project/reference.md` rejouée côte à côte.

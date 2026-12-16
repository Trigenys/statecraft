# C01 — Art Bible v0.1 — Statecraft

**Orientation approuvée par l'utilisateur le 15/12/2026 : hybride premium, immersif, cinématographique en 2D/2.5D.** La direction est approuvée, pas le visa de livraison C01 ou les maquettes elles-mêmes. PC et Android restent la cible. Aucun engagement de dépense.

## Identité
La politique comme expérience humaine et institutionnelle, pas comme ERP. La carte expose les conséquences; les portraits incarnent les acteurs; les scènes font sentir la tension; les chiffres expliquent sans inventer des effets. Design original, pas de copie d'assets ou d'interface de jeux existants. Trois influences historiques : Victoria 3 (lecture territoriale et économie), Crusader Kings III (personnages et trajectoires), Suzerain (mise en scène et dramaturgie). Detroit: Become Human inspire la mise en perspective des choix, sans promesse de cinématique 3D.
- **Plan stratégique** : carte topographique stylisée, masses géographiques, couches socio-économiques; accents sobres.
- **Plan humain** : portraits 2D, plans illustrés multicouches, lumière chaude, sobriété des transitions, dialogues et contexte visible.
- **Plan institutionnel** : typographie sérif éditoriale pour les titres, sans-serif lisible pour les données, couleur doublée de texte ou d'icône, chroniques et rapports.

## Maquettes éditables
[Prototype autonome](prototype/index.html), trois écrans dans la même direction approuvée : briefing national, conseil des ministres, soirée électorale. Desktop et mobile responsive; navigation, carte fictive interactive, choix illustratifs, décompte progressif. Les chiffres, personnes et lieux sont synthétiques, distincts des futurs country packs. Aucun lien moteur ni action effective. Les portraits et la carte SVG sont des concepts originaux, non des assets finaux. La scène est une composition 2D; le parallaxe et le son ne sont pas encore implémentés.
[Design tokens](tokens.json) : palette, typographie, spacing, mouvement, contraintes responsive. Fond ardoise-bleu, or mat réservé aux actions et au focus, ivoire chaud, vert et rouge accompagnés de libellés. Police système et Georgia comme placeholders; police finale licenciée à sélectionner. Iconographie linéaire et géométrique originale ou sous licence explicite. Carte finale : géométries versionnées, droits vérifiés, labels lisibles; aucune projection d'une prétendue frontière juridique dans cette fixture. Portraits finaux : variété des âges, vêtements, profils et silhouettes, pas d'inférence politique par apparence. Son : thème instrumental feutré, ambiance de salle de conseil, confirmations discrètes, contrôles indépendants et sous-titres; composition/licences ouvertes.

## Contraintes proposées à mesurer en C02/A01
Textures 2D compressées par cible, atlas, budget mémoire/VRAM mesuré sur appareil de référence, couches par écran et transitions sans dépendance au framerate de simulation; réduire les effets sur Android. Touch targets de 44 px visés, focus clavier, réduction de mouvement, pas de logique métier dans les scènes. Étendre à FR/EN en C02. Tests de contraste et lecteurs d'écran nécessaires avant acceptation.
## État
Orientation approuvée. Trois écrans livrés pour revue; les trois moodboards originaux/sourcés exigés par BACKLOG, export de captures, revue d'accessibilité et budget/performance/licences finaux restent ouverts. Le prototype est une pièce de conception, non F02, non G1/G2 accepté. C02 vise six écrans haute fidélité PC/mobile, kit composants et registre des assets. Ne pas produire tous les assets avant l'approbation du kit.

## Planches sources v0.2

Trois études originales, éditables en SVG : [territoire](boards/map.svg), [portraits](boards/portraits.svg), [scène](boards/scene.svg). Elles explorent les trois composantes d'une même direction approuvée, pas trois directions alternatives. Les variantes artistiques historiques sont documentées; les planches ne constituent pas des assets définitifs ni des illustrations photoréalistes. Revue visuelle et exports PNG restent ouverts.

## Révision cartographique approuvée

La carte polygonale est obsolète en tant que proposition artistique. Conserver uniquement comme wireframe historique. [MAP Engineering](../../cartography/README.md) remplace cette approche par des données géographiques réelles et qualification visuelle.

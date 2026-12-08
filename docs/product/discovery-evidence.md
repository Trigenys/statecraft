# P01 — Complément d'analyse et validation des hypothèses
07/12/2026 — #6. Recherche documentaire exploratoire P02 #8, sous réserve de ratification P01. Ni entretiens, ni achats, ni playtests effectués.

## Jobs to be done et résultats attendus
U01 : quand ma coalition se fissure, je veux identifier mes leviers institutionnels, anticiper les concessions et décider sans devenir omnipotent. Résultat : le joueur explique ce qui relève de son mandat et distingue négociation, vote et exécution.
U02 : quand plusieurs services manquent de moyens, je veux suivre les ressources, les bénéficiaires et les coûts différés pour arbitrer. Résultat : un choix de budget se traduit dans les comptes et un indicateur relié, plutôt qu'une simple hausse de popularité.
U03 : quand je perds le pouvoir, je veux continuer à jouer un rôle pertinent dans une société qui garde la mémoire de mes actes. Résultat : objectifs et compétences changent; pas de remise à zéro automatique.

## Piliers candidats et anti-objectifs
1. Autorité située : la fonction détermine ce que le personnage peut décider. Contre-exemple à éliminer : tout acteur peut modifier n'importe quel budget. Preuve future D01/B02/Q01.
2. Monde autonome : les organisations et agents agissent selon leurs propres intérêts, même sans commande du joueur. Contre-exemple : monde figé entre dialogues. Preuve R03/B05.
3. Conséquences réconciliables : politique → mise en œuvre → ressources/activité → perceptions → évolution électorale. Chaque étape a délai, information observable et incertitude. Contre-exemple : effet gratuit, immédiat et identique pour tous. Preuve D05/B03.
4. Continuité de carrière : perdre un mandat change l'accès aux actions, pas l'identité du joueur ni le passé du pays. Contre-exemple : écran de fin automatique. Preuve B02/Q01.
5. Lisibilité et rythme : proposer les informations utiles à la décision; détail à la demande. Contre-exemple : un tableur de statistiques sans enjeux humains. Preuve F01/Q01.

## Choix de périmètre à tester
Indispensable slice : boucle élection/mandat, arbitrage, décision sous contrainte, conséquences, poursuite. Élargissement du nombre de pays, conquête militaire, commerce détaillé, modding, IA générative ne sont pas une raison suffisante pour retarder la boucle. Ne pas réduire la vision complète au slice. P04 doit distinguer must/should/could/won't pour chaque feature, avec coût et risque. Priorité P0 ne signifie pas implémenter tout à G3.

## Hypothèses falsifiables
H1 : au moins 4/5 testeurs du slice comprennent pourquoi une décision est refusée et identifient un recours. Si échec : revoir UI/règle avant élargissement.
H2 : au moins 4/5 distinguent deux politiques qui ont des effets différents sur les ressources et bénéficiaires. Si échec : revoir modèle et feedback.
H3 : au moins 4/5 peuvent continuer après perte de mandat sans aide critique ; le critère de plaisir/retour sera mesuré séparément.
H4 : sur PC et mobile, les mêmes décisions sont accessibles sans perte de logique métier ; 3 tests de navigation minimum au stade F01, qualification plus large Q01.
Ces seuils sont proposés, non résultats.

## Recherche utilisateur proposée (non effectuée)
Recruter 3 profils, 2 participants par profil au minimum pour découverte qualitative, sans prétention de représentativité. Demander leurs jeux actuels, leur dernière partie, frustrations, contournements, durée et appareil, exemples de décisions mémorables, réaction à la perte de pouvoir. Présenter deux formulations de valeur sans promesse de features. Éviter les questions suggestives. Consentement, notes anonymisées, aucun contact créé ou message envoyé. Livrer verbatims anonymisés et tableau hypothèse/preuve/contradiction/décision. Les testeurs de découverte ne remplacent pas les seuils Q01/Q04.

## Hypothèse commerciale et contrôle des coûts
Premium complet sans publicité ni monnaie énergétique : hypothèse de positionnement, pas décision. Alternative : démo gratuite + achat complet unique; extensions facultatives plus tard uniquement si la base est suffisante. P02 vérifiera les modèles de revenus, tarifs régionaux et limites du marché. Calcul break-even : coût restant / contribution nette par vente (prix réellement encaissé moins frais, taxes et coûts variables). Aucune estimation de ventes crédible à ce stade. Ne pas utiliser l'enveloppe des services mutualisés comme budget approuvé de Statecraft. Les tarifs, budget propre, capacité nette et T0 restent à ratifier.

## Décisions et écarts
Le benchmark initial contredit l'idée que la carrière politique serait à elle seule une innovation. Lawgivers II, The Political Process et GovCraft doivent faire l'objet d'une comparaison approfondie, non d'une liste de fonctionnalités génériques. La combinaison des piliers reste une hypothèse de différenciation. P02 en collecte partielle; aucun lot accepté par ce complément.

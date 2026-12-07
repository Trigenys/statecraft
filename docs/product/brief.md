# P01 — Product brief
2026-12-07 · v0.1 · Proposition à revoir · Issue #6 · Gate G0

## Vision et proposition de valeur
Statecraft est un RPG politique et simulateur de gouvernance contemporain, solo hors ligne, PC et Android, dans lequel le joueur incarne un acteur politique au sein d'une société simulée. Il doit conquérir ou conserver un mandat, négocier dans les limites institutionnelles, arbitrer les ressources publiques et assumer les conséquences économiques et sociales de ses décisions, sans contrôler arbitrairement l'ensemble de la société. Une défaite électorale change sa trajectoire au lieu de terminer automatiquement la partie.
Promesse : comprendre et exercer le pouvoir dans un monde qui continue d'évoluer indépendamment du joueur, avec des conséquences cohérentes, explicables mais non toujours prévisibles.
Différenciation à tester en P02 : combinaison de carrière politique persistante, institutions contraignantes, économie et population réactives, et accessibilité PC/mobile. Ce n'est pas encore une revendication d'unicité commerciale.

## Segments hypothétiques (pas de recherche utilisateur effectuée)
- U01 — stratège politique : joueur de gestion/stratégie qui veut négocier, comprendre les rapports de force et construire une carrière. Besoin : choix significatifs, opposition autonome, conséquences et rejouabilité. Risque : décisions purement scriptées.
- U02 — gestionnaire de systèmes : joueur intéressé par les budgets, services et économie. Besoin : arbitrages et indicateurs compréhensibles, causalité observable. Risque : tableau de bord sans gameplay ou chiffres arbitraires.
- U03 — amateur de politique/narration : joueur qui veut incarner un personnage, suivre des crises et des coalitions sans expertise préalable. Besoin : contexte, personnages cohérents et commandes lisibles sur mobile. Risque : complexité d'entrée ou histoire linéaire imposée.
Priorité proposée U01, puis U02/U03 ; tester chevauchement et volonté de payer, sans inventer taille de marché. L'éducation est une extension possible, pas un quatrième marché engagé.

## Trois parcours de référence
J01 — Réforme sous contrainte (U01). Un élu reçoit un rapport sur un service en difficulté, formule une réforme, cherche une majorité, accepte ou refuse un compromis, puis observe les effets. Alternative : projet rejeté, renégociation ou abandon. Succès : le joueur explique pourquoi la réforme passe ou échoue et quelles options restent possibles. Trace FR009/011/012/035/036.
J02 — Arbitrage budgétaire (U02). Face à un budget limité, le joueur compare deux allocations, en choisit une, suit les effets directs et différés, et réévalue le choix. Alternative : crédit indisponible ou dépense incompatible avec l'autorité ; état conservé, motif lisible. Succès : retrouver l'origine des ressources et le coût d'opportunité. Trace FR014–020/035/036.
J03 — Défaite et reconquête (U03). Le joueur découvre une campagne contextualisée, participe au scrutin, perd son mandat, conserve son identité et peut poursuivre son activité depuis un rôle autorisé. Alternative : réélection et nouvelles responsabilités. Succès : la défaite ne réinitialise pas le monde, les décisions passées restent traçables. Trace FR024–028/032–037.
Ces parcours sont des intentions de design et non des scénarios déjà implémentés. P06 précisera états, règles et critères d'équilibrage ; Q01/Q04 testeront l'expérience.

## Hypothèses et preuve attendue
H-P01-01 : les limites institutionnelles améliorent le sentiment d'agence plutôt que la frustration ; entretiens et comparaison P02, puis Q01.
H-P01-02 : les rapports et conséquences explicables sont lisibles sans formation économique ; F01/Q01.
H-P01-03 : continuer après perte du pouvoir augmente l'intérêt de la carrière ; Q01/Q04.
H-P01-04 : une interface adaptée conserve la même logique PC/mobile sans reproduire une interface PC miniature ; A03/F01/F02.
H-P01-05 : un modèle de vente premium hors ligne est viable ; P02 évalue prix publics et offres, G0/G1 arbitrent après budget et preuves. Aucun revenu prévu à ce stade.

## Mesure et risques
Objectifs provisoires Q01 : 5 testeurs externes, 4/5 terminent la boucle et 4/5 expliquent autorité et conséquence ; durée cible 15–30 minutes, à ratifier (GDD initial 30–60). Aucune mesure utilisateur réalisée. Risques majeurs : complexité, incohérence simulation, biais des modèles, lisibilité mobile, coût de contenu, disponibilité de l'équipe, droits des assets et titre commercial.
Méthode : P02 documente les comparables, P04/P05 tracent fonctionnalités/realms, P06 définit gameplay, P07 gèle exigences/test. Pas de nouvelle implémentation produit avant G2.

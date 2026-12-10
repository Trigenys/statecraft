# D01 — Causalité émergente et effets systémiques
2026-12-10 · complément de conception au socle PD-22, issue #16 / PR #17. Rappel utilisateur : préserver les effets papillon, domino et émergents. Aucun nouveau lot ou feature, aucun code moteur, aucune validation implicite des règles scientifiques.

## Principes transversaux
- L'ordre technique des phases DC-05/DC-09 limite la récursion et protège les invariants; il ne plafonne pas arbitrairement la profondeur des conséquences métier. Une cascade peut traverser plusieurs phases, domaines et horizons temporels. Une file bornée par fenêtre conserve le travail non traité, sans effacer silencieusement les conséquences ni repousser indûment une échéance légale.
- Une conséquence découle d'un fait commis, d'une règle versionnée, d'un contexte et de gardes admissibles. Propagation conditionnelle, plusieurs causes et plusieurs effets possibles, délais et persistance; possibilité d'atténuation, d'interruption, d'amplification ou de non-effet. Pas d'enchaînement universel ni de catastrophe imposée à chaque petite décision.
- Rétroactions positives et négatives, seuils, inertie, hystérésis et dépendance au sentier sont des mécanismes candidats à modéliser et calibrer domaine par domaine (R03); bornes et conservation des ressources restent obligatoires.
- Le directeur narratif sélectionne des scènes issues des faits et connaissances admissibles; il ne crée ni choc ni résultat institutionnel pour produire du drame. Les acteurs continuent à agir hors des scènes. Les flux exogènes restent distincts des réactions endogènes.
- Déterminisme de rejeu à version, état, commandes et graine identiques; trajectoires différentes avec d'autres choix, états ou graines. Pas de garantie mathématique de chaos ni de prédiction politique réelle.
- En conception MCD/MLD, préserver la provenance et causalité multiple (références d'événements, règles, corrélation, échéances, résultats de commandes), l'histoire utile et les états latents. Distinguer cause connue, hypothèse, influence et simple corrélation; ne pas révéler les faits cachés dans la chronique joueur. Aucune obligation de stockage exhaustif de tous les micro-événements: rétention, agrégation et reconstruction à qualifier D03/D05.

## Cas de qualification candidats
### CD-01 — Effet papillon
Même monde initial, mêmes événements exogènes et décisions ultérieures comparables; une petite décision initiale diffère. Des conséquences peuvent diverger via mémoire, disponibilité, intentions et événements futurs, mais une divergence spectaculaire n'est pas obligatoire.
Features : SC-F-C05, SC-F-W03, SC-F-C04, SC-F-K04, SC-F-K06.
Statut : TEST_DESIGN_ONLY.

### CD-02 — Effet domino
Une défaillance fictive de service produit un impact propriétaire, une demande administrative, un rapport accessible et éventuellement une évolution d'opinion. Chaque maillon vérifie sa garde; un maillon refusé ne produit pas son effet supposé.
Features : SC-F-X01, SC-F-T01, SC-F-E02, SC-F-O01, SC-F-M01, SC-F-A02.
Statut : TEST_DESIGN_ONLY.

### CD-03 — Rétroaction amplifiante ou régulatrice
Comparer une série de chocs avec et sans capacité de réparation. Les effets peuvent amplifier, amortir ou disparaître selon ressources et état. Aucun signe causal universel, ni croissance illimitée introduite par erreur.
Features : SC-F-E02, SC-F-A02, SC-F-T02, SC-F-F02.
Statut : TEST_DESIGN_ONLY.

### CD-04 — Seuil, inertie et hystérésis
Tester valeurs de part et d'autre d'un seuil de règle fictive, accumulation et retour. Si une règle prévoit un seuil différent de rétablissement, ne pas effacer l'histoire par simple retour de l'indicateur.
Features : SC-F-C05, SC-F-A02, SC-F-T01, SC-F-W03.
Statut : TEST_DESIGN_ONLY.

### CD-05 — Dépendance au sentier et causalité multiple
Deux historiques distincts avec indicateurs agrégés identiques peuvent présenter des possibilités différentes selon engagements, relations, versions et échéances. Un effet peut avoir plusieurs causes; aucune chaîne causale unique imposée.
Features : SC-F-C05, SC-F-K03, SC-F-K04, SC-F-K06, SC-F-W03.
Statut : TEST_DESIGN_ONLY.

### CD-06 — Ordre, budget de traitement et rejeu
Injecter une cascade finie dépassant le budget d'une phase; travail restant conservé et échéances prioritaires protégées. Rejeu à version et commandes identiques; vérifier absence de double application, de perte silencieuse et de récursion dans le même commit.
Features : SC-F-W02, SC-F-W03, SC-F-W04, SC-F-S01.
Statut : TEST_DESIGN_ONLY.

## Intégration
Référencer ce complément dans D02 (temporalité, relations et provenance), D03/D05 (historique, file, transactions, reprise), R03 (sensibilité et stabilité), A02 (ordre et contrats), P06/Q01 (lisibilité et expérience). Les 6 cas sont des conceptions de tests, non des résultats. Les 59 contrôles de conventions déjà réalisés ne démontrent pas ces propriétés émergentes.

## Précision du 10/12/2026
L'effet papillon relationnel repose sur une accumulation de perceptions et de souvenirs, non une chaîne de départ fixée à partir d'un seul refus. Voir [RELATIONSHIP-DYNAMICS.md](RELATIONSHIP-DYNAMICS.md), huit cas candidats REL-01–08. Les relations orientées et les états de l'acteur sont des entrées de décisions autonomes; les seuils ne suffisent pas à imposer une action.

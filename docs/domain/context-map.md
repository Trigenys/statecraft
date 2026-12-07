# Domain baseline

20 candidate bounded contexts, not deployable microservices: world/time; territories; population; political characters; constitution/legal authority; elections/parties; legislature/government; public administration; justice/accountability; macroeconomy/markets; enterprises/employment; public finance/taxation; monetary/banking; infrastructure/services; media/opinion; social organizations; diplomacy/trade; environment/crisis; political career/narrative; save/optional multiplayer.

## Key ownership boundaries
World/time schedules and coordinates but does not own domain decisions. Institutional authority validates office, jurisdiction, procedure and mandate. Elections owns ballots, seats and results. Legislature owns bills, votes, law enactment. Public finance owns authoritative balanced accounts; economy owns production, prices, labor and consumption; cross-context transfers reconcile through explicit transactions. Population owns cohort totals. Agent engine owns political preferences and bounded decisions; narrative consumes committed facts, not private or omniscient data.

## Important events
ElectionCompleted, GovernmentFormed, BillSubmitted, LawEnacted, BudgetApproved, TaxCollected, EnterpriseBankrupted, InfrastructureCommissioned, CourtJudgmentIssued, TreatyRatified, EconomicShockOccurred.

## Invariants
No double counting of persons or resources; no unbalanced transaction; no action outside authority; no impossible mandate; no retrospective mutation without versioned migration; same logical input gives same canonical state on qualified platforms.

## Next
Event storming, context mapping relationships, aggregate/state-machine definitions, economic stock-flow model and contract tests. No physical database schema frozen yet.

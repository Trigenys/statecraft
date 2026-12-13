# D05 batch 02 — bounded simulation transactions

Baseline ed56738357527ae668121a49775c7ab0f8d3a103. All eight jobs in D04 run 49054098912 succeeded, as did Statecraft Lab 49054098861. This batch adds five independent fixture lanes. The generated DDL and all production write guards remain unchanged; root fixture lifts its three existing guards only in memory; obligations lifts tax_assessment, stocks lifts enterprise and product_definition only in memory.

- Population: anonymous residual movement, internal conservation, external flow reconciliation, same-world and pack checks, atomic rejection. Named moves, cohort exclusivity and age/household modeling remain open.
- Elections: fictional party and independent routes, same-election candidate option, polling interval, positive unit ballots, invalid ballot exclusion, single-seat fixture tally. The model still needs frozen-electorate eligibility, secret vote deduplication, historical source/authority, generalized counting and immutable results. Fixture registers synthetic pre-opening candidacies against an open seeded election; not a production lifecycle.
- Institutions: bounded incompatible offices, adjacency and character-level vote uniqueness by subject version and round. Active scope/interval checks are fixture-only; no office competence matrix, legal installation, quorum, majority or historical suspension resolution.
- Obligations: one test primary tax source, exact two-decimal partial payments, journal capacity and obligation cap, atomic settlement. Journal debit/credit totals represent a synthetic payment capacity, not proof of actual payer/payee or compatible settlement authority.
- Stocks: whole pieces, exact edition and unit, input consumption/output production, duplicate and negative-stock rejection, rollback. Recipe, capacity, physical delivery, market clearing and actual economic balancing remain open.

All 86 owner ledger entries remain OPEN; additional planned lanes are not acceptance. Run python db/schema/qualify_simulation.py --lot all or any single lane. CI matrix runs the five independently.

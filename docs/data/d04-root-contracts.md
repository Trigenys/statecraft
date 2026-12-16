# D04 root contracts — candidate qualification batch A/B/C

Source D03 v0.8 / physical baseline v0.2 (commit 17576004d859eb47b24fc6c9c9433758ca6a0e3d).
The three independent CI lanes use the same generated 150-table schema in disposable SQLite memory, remove only the three named write blockers inside that fixture, and leave all production SQL unchanged. No production authorization or field closure is inferred.

- A / CL: exact fictional qualified pack and clause; enacted act reference with explicit fixture authorization, half-open intervals, overlap rejection, same-world/country applicability. The synthetic authority whitelist is not a full LG competence proof or country law; retroactive legal amendments, bitemporal correction, future applicability, original document hashes and evidence custody remain open.
- B / WT: four new example event kinds, owner-source identity, terminal receipt, canonical payload, ordered sequence, rollback, append-only conflict guards and causal ordering. Existing R02 three event examples remain separate. Link tests prove ordering only, not causal truth. General event registry, independent facts, event-specific authorization and source historical evidence remain open.
- C / EP: fictional recognition vocabulary and transitions, atomic party/statute creation with deferred FK, receipt replay/conflict, rollback and world isolation. Recognition registry is pack-specific. No real electoral or party recognition law, authority identity, nomination eligibility or full membership policy accepted.

Run `python db/schema/qualify_roots.py --lot all` or one of legal/causal/political. CI matrix parallelizes the isolated tests. No generated SQL, MLD gates or blocked-table classification changed. No acceptance or deployment.

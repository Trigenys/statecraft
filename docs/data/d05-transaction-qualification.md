# D05 — owner transaction qualification batch 01

On D04 exact generated schema, no production write guard removed. Four isolated lanes run in parallel. Previous D04 root fixture CI at 0efbd7b305947e2d994fab2b2da6fdbbff90e5f6: legal 16, causal 22, political 20 assertions passed (run 49051863002). The 86 source contracts are preserved verbatim in d05-owner-ledger.json; lane mapping is a planning aid, not qualification status.

- Psychology / CA (RG-04, RG-23): atomic OCEAN profile and five dimensions, exact values, replay, world isolation, rollback. Initial archetype is synthetic; evolution and appraisal remain open.
- Information / MO (RG-05, RG-23): fictional public publications and exact named actor CLAIM_READ grant with half-open interval; projection is actor-scoped and as-of limited; memory retains prior exposure in this test policy. No actual legal access policy, group entitlement, fact provenance, retroactive revocation or direct SQL isolation claim.
- Finance / PF (RG-08): balanced double entry per fictional currency, exact positive two-decimal transport, account scope/status, duplicate journal rejection and rollback. No currency generalization, settlement, allocation, immutable journal or correction-history proof.
- Agenda / PA (RG-10, RG-21): finite half-open slots, actor overlap across multiple agendas, adjacency and release history. No assignment, capacity accounting, task authority or concurrent writer evidence.

Run python db/schema/qualify_transactions.py --lot all or the individual lanes. No physical migration, schema activation, or field disposition change. D04 acceptance remains open.

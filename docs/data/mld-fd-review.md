# D03 — targeted dependency and gameplay review

Source 30492c72bdc34ce383f363323f7cd11126c086af. No model changes, no business acceptance. This pass reviews 187 remaining fields, maps 21 reference contracts and 7 structured values; one misclassified REFERENCE_INSTANT becomes a presence/domain item (159). Every disposition remains REVIEW_REQUIRED; this is triage, not a closure count.

## Candidate keys / dependencies
- **ballot — PASS_STRUCTURE**: election and option share election key. MA-055/160
- **party_decision — PASS_STRUCTURE**: statute key uses same party as owning decision. MA-062/165
- **relationship_modifier — PASS_STRUCTURE**: observation/pair/rule/dimension is candidate alternate key. RG-04
- **household_cohort_weight — BLOCKING_CANDIDATE_KEY**: repeated noncontiguous periods cannot share the current PK. RG-02/20; propose stable period ID or start bound; do not change D02 identity silently
- **economic_indicator — BLOCKING_IDENTITY_CONTRACT**: indicator/period/version must distinguish country or prove indicator id globally country-specific. RG-16; choose owner-scoped indicator identity
- **execution_plan — BLOCKING_HISTORY_CONTRACT**: plan version is non-key; if referenced revisions must survive, identify revision separately. DC-02/08; clarify mutable aggregate vs immutable revisions
- **inventory — REVIEW_REQUIRED**: enterprise/item identity must be reconciled with product version and lot/location if simulated. RG-22; avoid duplicate product stock
- **mandate — REVIEW_REQUIRED**: current status and status history must not diverge. RG-07; derive or transactionally maintain with explicit owner
- **vote — BLOCKING_CROSS_RELATION**: voter/subject/round uniqueness must use character identity rather than mandate alone. RG-18
- **obligation_source — BLOCKING_CROSS_RELATION**: exactly one primary source; alternative cardinalities must preserve original inverse maxima. RG-19
- **world_country — BLOCKING_CROSS_RELATION**: all world→pack links must match owning country's pinned version. RG-01
- **domain_fact — BLOCKING_OWNER_CONTRACT**: owner source reference unresolved; recordedAt not unique event order. RG-12; explicit commit order and fact envelope
- **scheduled_event — BLOCKING_OWNER_CONTRACT**: stable sequence and future phase; command payload contract missing. DC-09
- **relationship_assessment — REVIEW_REQUIRED**: assessment context and decision reference unresolved; no current gauge stored. REL-05/08
- **save_version_binding — REVIEW_REQUIRED**: one effective binding per dependency kind/identity; kind alone insufficient for multiple packs. RG-13/25

## Play-first evidence, reuse existing labs
The roadmap already allows isolated experiments before G2 and suspends product prototype PR #4 expansion. Do not change gates without ratification. Reuse P06-LAB03 (Valmont, 12 months), P06-LAB01/02 and existing REL-01..08/CD-01..06 before any new prototype. Existing lab has no participant/browser proof recorded and only limited consequences. Proposed next evidence: (1) compare same seed with different histories/choices, (2) compare same choices with different seeds, (3) explain consequences from player-visible facts, (4) observe whether players want to continue and can distinguish cause from coincidence. Record participant observations, not synthetic ratings. Focus on the existing local-politics slice (CA/WT/MO/CN/PA/EP/CL/PF/IP relevant contracts), not all 20 realms implemented. Keep legal rules and PF conservation as hard guards; game balance and story emergence are empirical. Defer unused depth of diplomacy and economy to later slices, without deleting their conceptual coverage. No new product feature or test participant claimed.

## Checks
- ballot shares election FK: PASS
- party decision shares party FK: PASS
- relationship unique key has observation dimension and rule: PASS
- household interval key deficiency detected: PASS
- all open fields dispositioned: PASS
- all typed unresolved contracts mapped: PASS
- no current synthesized gauge: PASS
- no redundant financial FK: PASS

These eight checks were executed against the logical model in the authoring JS context; not native CI, not an engine or playtest. Known deficiencies are explicitly detected, not solved. D01/D02 consolidation and review remain required.

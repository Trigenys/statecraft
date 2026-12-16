# D03 — audit transversal v0.2

Source e9a0664ca4ba744bba513acfb246124e877b07b1. Candidate only. 328 → 187 field-level open items, not equivalent to business validation. 48 explicit changes; 516 structural assertions executed during authoring. 147 relations, 935 fields.

## Dispositions
{"PRESENCE_OR_DOMAIN":279,"REFERENCE_TARGET":41,"VALUE_CONTRACT":8} → {"PRESENCE_OR_DOMAIN":158,"REFERENCE_TARGET":22,"VALUE_CONTRACT":7}.

- ballot: remove election_id — Share scope key election_055_election_id; cannot reference distinct parent
- party_decision: remove party_statute_version_165_party_id — Share scope key party_062_party_id; cannot reference distinct parent
- party_decision: remove statute_version — Version already included in MA-165
- household: remove composition_ref — Composition derives from HouseholdCohortWeight MA-155/156
- jurisdiction: remove territory_ref — Territorial perimeter derives from MA-037
- journal_entry: remove obligation_ref — Obligations derive from PaymentAllocation MA-091/092; journal may have no allocation
- memory: remove source_ref — Source observation already MA-029; provenance through observation
- actor_observation: remove source_ref — Primary observed fact or claim via MA-032/033; secondary provenance remains in authoritative object
- election: remove rule_version_ref — Replace scalar by complete typed key to rule_version
- certified_result: remove rule_version_ref — Replace scalar by complete typed key to rule_version
- electorate_snapshot: remove rule_version_ref — Replace scalar by complete typed key to rule_version
- vote_subject: remove rule_version_ref — Replace scalar by complete typed key to rule_version
- office_definition: remove term_rule_ref — Replace scalar by complete typed key to rule_version
- monetary_policy: remove rule_ref — Replace scalar by complete typed key to rule_version
- party_statute_version: remove rule_ref — Replace scalar by complete typed key to rule_version
- result_allocation: remove allocation_rule_ref — Replace scalar by complete typed key to rule_version
- bank: remove regime_ref — Replace scalar by complete typed key to rule_version
- procurement_contract: remove procedure_ref — Replace scalar by complete typed key to rule_version
- enterprise: remove territory_ref — Replace scalar by complete typed key to territory
- public_asset: remove territory_ref — Replace scalar by complete typed key to territory
- domain_fact: remove rule_version — Replace scalar by complete typed key to rule_version
- causal_link: remove rule_version — Replace scalar by complete typed key to rule_version
- relationship_assessment: remove rule_version — Replace scalar by complete typed key to rule_version
- settlement_instruction: remove obligation_ref — Replace scalar by complete typed key to financial_obligation
- settlement_instruction: remove obligation_obligation_id — Canonical inverse MA-116 on obligation; not a second FK
- scheduled_event: remove causation_ref — Replace scalar by complete typed key to domain_fact
- infrastructure_project: remove act_ref — Replace scalar by complete typed key to enacted_act
- mandate_status_history: add resulting_status — SM-04 resulting status of history transition
- vote: add round_id — RG-18 round identity within vote subject and session; owner contract pending
- scheduled_event: add sequence — DC-09 stable order tie-breaker within world
- relationship_modifier: add category — REL-04 category for duplicate/cumulative contribution limits
- obligation_source: add source_role — RG-19 primary vs supporting provenance
- relationship_assessment: add assessment_kind — Significant contextual assessment, not current gauge
- relationship: remove base_profile — REL-01..08 candidate four-axis profile; no fifth stored opinion score
- relationship: four baseline axes — Candidate D01 relationship dimensions; no aggregate gauge
- account_owner: remove source_ref — Replace generic reference with typed exclusive candidate alternatives
- account_owner: typed alternatives 6 — Exclusive alternatives with full keys; taxonomy not ratified
- obligation_source: remove source_ref — Replace generic reference with typed exclusive candidate alternatives
- obligation_source: typed alternatives 7 — Exclusive alternatives with full keys; taxonomy not ratified
- information_recipient: remove subject_ref — Replace generic reference with typed exclusive candidate alternatives
- information_recipient: typed alternatives 4 — Exclusive alternatives with full keys; taxonomy not ratified
- financial_obligation: remove tax_assessment_093_assessment_id — Provenance canonical through obligation_source typed union
- financial_obligation: remove public_debt_094_debt_id — Provenance canonical through obligation_source typed union
- financial_obligation: remove procurement_contract_095_procurement_id — Provenance canonical through obligation_source typed union
- financial_obligation: remove campaign_activity_097_activity_id — Provenance canonical through obligation_source typed union
- financial_obligation: remove market_allocation_103_allocation_id — Provenance canonical through obligation_source typed union
- financial_obligation: remove wage_obligation_113_wage_id — Provenance canonical through obligation_source typed union
- financial_obligation: remove settlement_instruction_116_instruction_id — Provenance canonical through obligation_source typed union

## Cross-domain gates still open
- country/pack ownership for all world-to-reference links
- temporal keys and historical revision identity for repeated household/cohort membership, rule validity and coverage
- rule/terms contracts and exact value representations
- provenance union taxonomy and conditional cardinalities
- vote round and voter identity contract; electoral snapshot content
- domain fact owner reference and command envelope contracts
- D01/D02 ratification and independent review

D03 cannot claim 3NF complete: candidate keys, functional dependencies, historic version keys and typed source contracts remain open. No SQL, no physical migration, no CI execution. The proposed derived obligation-source paths and four baseline axes require D02/domain ratification. Presence REQUIRED_CANDIDATE is a design proposal, not proof; numeric precision, code taxonomies and lifecycle conditions remain open even if the intrinsic domain is documented. Rule links introduced for bank/procurement/terms are candidates, not authoritative legal interpretations.

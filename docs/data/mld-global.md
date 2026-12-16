# D03 — MLD global v0.8

Statut candidat non accepté. D02 source 279fc47740af72015465f9c006320df319c281ab. 150 relations : 136 entités D02, 11 relations d'association et trois extensions CA candidates. 1000 champs logiques, 196 associations, 25 règles, 20 realms, 39 champs ouverts. Aucun SQL ni choix moteur.

## Conventions
Clés de monde et références typées à version exacte. Minima et exclusion temporelle contrôlés à la frontière propriétaire. Les valeurs exactes nécessitent précision et unités explicites. Projection traits reconstruite, pas de duplication du score ou registre financier. Les extensions CA et changements d'identité requièrent ratification D02. Les fiches de realms, registre et modèle JSON sont synchronisés.

## WT
- `world_session` (world_id)
- `world_country` (world_id, country_instance_id)
- `scheduled_event` (world_id, schedule_id)
- `command_receipt` (world_id, command_id)
- `domain_fact` (world_id, fact_id)
- `causal_link` (world_id, cause_ref, effect_ref, relation_kind)

## GT
- `country_pack_manifest` (pack_id, version)
- `territory` (pack_id, version, territory_id)
- `boundary_version` (pack_id, version, boundary_id)
- `constituency` (pack_id, version, constituency_id)
- `reference_dataset` (dataset_id, version)
- `territorial_coverage` (pack_id, version, coverage_id)
- `link_ma_008_country_pack_manifest_reference_dataset` (left_pack_id, left_version, right_dataset_id, right_version)

## PD
- `cohort` (world_id, cohort_id)
- `household` (world_id, household_id)
- `demographic_flow` (world_id, flow_id)
- `cohort_membership` (world_id, character_id, membership_period_id)
- `opinion_observation` (world_id, observation_id)
- `household_cohort_weight` (world_id, household_id, cohort_id, valid_interval_from)

## CA
- `character` (world_id, character_id)
- `goal` (world_id, goal_id)
- `relationship` (world_id, observer_id, subject_id)
- `memory` (world_id, memory_id)
- `agent_intent` (world_id, intent_id)
- `relationship_modifier` (world_id, modifier_id)
- `actor_observation` (world_id, observation_id)
- `relationship_assessment` (world_id, assessment_id)
- `link_ma_193_actor_observation_relationship_assessment` (world_id, left_observation_id, right_assessment_id)
- `character_psychology` (world_id, character_id)
- `character_trait_state` (world_id, character_id, dimension)
- `character_appraisal_receipt` (world_id, observation_id, rule_id, rule_version)

## CL
- `rule_version` (world_id, rule_id, version)
- `office_definition` (world_id, office_id, version)
- `mandate` (world_id, mandate_id)
- `mandate_status_history` (world_id, mandate_id, change_id)
- `jurisdiction` (world_id, jurisdiction_id)
- `office_incompatibility` (world_id, rule_version_ref_rule_id, rule_version_ref_version, office_pair_id)
- `link_ma_037_territory_jurisdiction` (left_pack_id, left_version, left_territory_id, world_id, right_jurisdiction_id)
- `link_ma_072_government_composition_mandate` (world_id, left_formation_id, left_version, right_mandate_id)

## EP
- `party` (world_id, party_id)
- `membership` (world_id, membership_id)
- `nomination` (world_id, nomination_id)
- `candidacy` (world_id, candidacy_id)
- `election` (world_id, election_id)
- `ballot` (world_id, ballot_id)
- `certified_result` (world_id, election_id, result_version)
- `campaign_activity` (world_id, activity_id)
- `campaign_commitment` (world_id, pledge_id)
- `party_decision` (world_id, decision_id)
- `electorate_snapshot` (world_id, election_id, snapshot_version)
- `election_option` (world_id, election_id, option_id)
- `result_allocation` (world_id, election_id, result_version, allocation_id)
- `party_statute_version` (world_id, party_id, version)
- `link_ma_063_party_decision_party` (world_id, left_decision_id, right_party_id)
- `link_ma_163_candidacy_election_option` (world_id, left_candidacy_id, right_election_id, right_option_id)

## LG
- `assembly` (world_id, assembly_id)
- `session` (world_id, session_id)
- `bill` (world_id, bill_id, version)
- `amendment` (world_id, amendment_id)
- `vote` (world_id, vote_id)
- `enacted_act` (world_id, act_id, version)
- `government_composition` (world_id, formation_id, version)
- `vote_subject` (world_id, subject_id, version)
- `link_ma_066_session_bill` (world_id, left_session_id, right_bill_id, right_version)

## PA
- `agenda` (world_id, agenda_id)
- `task` (world_id, task_id)
- `delegation` (world_id, offer_id)
- `case` (world_id, case_id)
- `execution_plan` (world_id, plan_id, version)
- `task_outcome` (world_id, outcome_id)
- `agenda_reservation` (world_id, reservation_id)
- `task_assignment` (world_id, assignment_id)

## JA
- `case_file` (world_id, review_id)
- `audit_finding` (world_id, finding_id)
- `judgment` (world_id, judgment_id, version)
- `remedy` (world_id, remedy_id)
- `interest_disclosure` (world_id, disclosure_id)

## PF
- `account` (world_id, account_id)
- `journal_entry` (world_id, journal_entry_id)
- `posting` (world_id, journal_entry_id, line_id)
- `appropriation` (world_id, appropriation_id)
- `commitment` (world_id, commitment_id)
- `tax_assessment` (world_id, assessment_id)
- `public_debt` (world_id, debt_id)
- `financial_obligation` (world_id, obligation_id)
- `payment_allocation` (world_id, allocation_id)
- `procurement_contract` (world_id, procurement_id)
- `account_owner` (world_id, owner_id)
- `obligation_source` (world_id, obligation_id, source_id)

## MM
- `market` (world_id, market_id)
- `order` (world_id, order_id)
- `clearing_result` (world_id, clearing_id)
- `price_observation` (world_id, price_observation_id)
- `economic_indicator` (world_id, world_country_105_country_instance_id, indicator_id, period, version)
- `policy_impact` (world_id, impact_id)
- `market_allocation` (world_id, allocation_id)
- `allocation_delivery` (world_id, delivery_id)
- `link_ma_106_domain_fact_policy_impact` (world_id, left_fact_id, right_impact_id)

## EE
- `enterprise` (world_id, enterprise_id)
- `inventory` (world_id, enterprise_id, item_id)
- `production_batch` (world_id, batch_id)
- `employment_contract` (world_id, employment_id)
- `wage_obligation` (world_id, wage_id)
- `product_definition` (pack_id, version, product_id)
- `production_movement` (world_id, movement_id)

## BM
- `bank` (world_id, bank_id)
- `credit_contract` (world_id, credit_id)
- `monetary_policy` (world_id, monetary_policy_id, version)
- `settlement_instruction` (world_id, instruction_id)

## IP
- `public_asset` (world_id, asset_id)
- `public_service` (world_id, service_id)
- `demand_estimate` (world_id, estimate_id)
- `infrastructure_project` (world_id, project_id)
- `delivery_milestone` (world_id, milestone_id)
- `asset_capacity_contribution` (world_id, contribution_id)
- `asset_incident_impact` (world_id, impact_id)
- `link_ma_121_infrastructure_project_public_asset` (world_id, left_project_id, right_asset_id)

## MO
- `publication` (world_id, publication_id)
- `information_claim` (world_id, claim_id)
- `access_grant` (world_id, grant_id)
- `information_recipient` (world_id, recipient_id)

## SO
- `organization` (world_id, organization_id)
- `collective_demand` (world_id, demand_id)
- `organization_decision` (world_id, decision_id)
- `organization_membership` (world_id, organization_id, character_id, period_id)

## DT
- `state_relation` (world_id, relation_id)
- `treaty` (world_id, treaty_id, version)
- `ratification` (world_id, ratification_id)
- `cross_border_contract` (world_id, contract_id)
- `international_organization` (world_id, organization_id)
- `treaty_party` (world_id, treaty_id, version, country_instance_id)
- `international_membership` (world_id, membership_id)

## EC
- `incident` (world_id, incident_id)
- `hazard` (world_id, hazard_id, version)
- `crisis_state` (world_id, crisis_id)
- `response_need` (world_id, need_id)
- `link_ma_138_incident_crisis_state` (world_id, left_incident_id, right_crisis_id)

## CN
- `career_goal` (world_id, goal_id)
- `storylet_template` (pack_id, version, storylet_id)
- `scene_instance` (world_id, scene_id)
- `choice_proposal` (world_id, choice_id)
- `chronicle_entry` (world_id, entry_id)
- `scene_participant` (world_id, scene_id, character_id)

## SP
- `save_envelope` (world_id, save_id)
- `snapshot_component` (world_id, save_id, component_id)
- `migration_record` (world_id, migration_id)
- `session_ref` (world_id, session_id)
- `replay_manifest` (world_id, replay_id)
- `save_version_binding` (world_id, save_id, binding_id)
- `link_ma_154_replay_manifest_save_envelope` (world_id, left_replay_id, right_save_id)

Voir mld-cross-contracts.json et mld-consolidation.md pour les blocages non levés.

## Contrats v0.4
19 champs reclassés candidats, 9 chemins propriétaire de pack définis, 76 tests de fixture, 547 contrôles structurels. Voir mld-owner-contracts.json et mcd-d03-proposed-delta.json. Les contrats légaux, précision numérique et taxonomies restants ne sont pas clos. D02 non modifié.

## Contrats v0.5
169 champs examinés; 63 reclassés candidats, 106 restent en registre. 21 machines/états candidats, 62 commandes D01 recensées, payloads non qualifiés. 549 assertions de familles, 547 structurelles; 39 + 76 preuves précédentes reproduites. Les codes nouveaux ne sont pas des faits juridiques ni des paramètres calibrés.

## Contrats v0.6
25 références/valeurs examinées, 13 reclassées candidates, 12 preuves propriétaires restantes dans ce lot. Registre global 93 ouverts. 87 nouvelles assertions. Trois payloads seulement illustrés; pas de registre complet ni d'autorisation d'exécution. Les projections de références ne sont pas des colonnes physiques supplémentaires.

## v0.7 — readiness
25 nouveaux contrats candidats; 68 ouverts ({"SLICE_OR_FOUNDATION":40,"EXTENSION_CANDIDATE":28}). Audit 150 relations, no formal 3NF proof; memory-state model and D04 gate register. D03 remains not accepted; D04 production blocked. No scope deferral ratified.

## v0.8 — tranche locale
29/40 contrats candidats précisés, 11 restent coeur; 28 extensions candidates non arbitrées. Six schémas de faits et trois commandes illustrés, pas de registre complet. Réconciliation D02 proposée, pas ratifiée. D04 non accepté.

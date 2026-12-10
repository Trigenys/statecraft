# D03 — MLD global v0.2

Statut : candidat, non accepté. Source D02 279fc47740af72015465f9c006320df319c281ab. D01/D02 non fusionnés. Aucun SQL, choix moteur ou migration.

147 relations candidates (136 entités et 11 associations N:N), 935 champs logiques, 196 dispositions d'associations, 25 règles, 20 realms. Sept associations dérivées D02, MA-070 et sept liens de provenance financière proposés dérivés ne sont pas matérialisés en doublon. Voir mld-audit.md pour les arbitrages.

## Conventions
- Clés composites avec world_id partagé; références de catalogue par version exacte, jamais le dernier pack implicite. Les liens world→pack doivent être compatibles avec le WorldCountry propriétaire; contrôle inter-relation à qualifier.
- Les PK et FK sont logiques, pas des prescriptions SQL. Les minima sur côté parent (1..N, 2..N) exigent contrôle de cycle de vie, non une simple FK. Les groupes FK optionnels sont entièrement présents ou absents hors clé de scope partagée. Les FK de versions ne sont pas des références à une version courante.
- MONEY_EXACT et EXACT_NUMBER sont des valeurs exactes à échelle/unité explicite à qualifier, pas des flottants; pas de précision physique fixée. LOGICAL_INSTANT est indépendant du calendrier réel. Les périodes et versions sont des clés stables. Les valeurs structurées et références non résolues restent en registre ouvert, sans blob ou FK polymorphe imposé. Les champs TO_QUALIFY ne sont pas déclarés nullable par défaut.
- Les références doublonnées explicitement liées sont remplacées par leur groupe FK; les références encore non réconciliées restent candidates, non des colonnes physiques supplémentaires. Les attributs structurés seront décomposés si leur dépendance ou cardinalité le justifie. Les relations historisées et les projections ne sont pas confondues.
- Le registre PF est unique; aucun solde indépendant dans BM/MM. Les jauges CA sont des projections des observations, mémoires et modificateurs; assessment conserve uniquement une évaluation significative. WT conserve les liens de causalité multiples et ordonnés; une absence d'effet est valide. SP n'est pas propriétaire des faits.

## Unions à normaliser
- **account_owner** : character, party, enterprise, bank, world_country, organization — exactly one declared alternative; exhaustive owner taxonomy pending.
- **obligation_source** : tax_assessment, public_debt, procurement_contract, wage_obligation, campaign_activity, market_allocation, settlement_instruction — one primary source per obligation; roles and completeness pending; reconcile MA-093/094/095/097/103/113/116.
- **information_recipient** : character, organization, cohort, office_definition — one alternative; role/group authorization semantics pending.
- **domain_fact** : catalogue des contrats propriétaires à compléter — owner realm and versioned fact contract; owner aggregate catalog pending.
- **actor_observation** : information_claim, domain_fact — MA-032/033: one primary observed object; visibility constraints RG-05.
- **vote_subject** : bill, amendment, government_composition — MA-167/168/169 mutually exclusive for covered kinds; additional procedures pending.
- **employment_contract** : household, character — MA-110/111 exactly one worker representation; no double counting.
- **demographic_flow** : cohort — MA-019/020 origin/destination conditional on flow kind; conservation RG-03.

Proposition D03 : chaque alternative confirmée sera un groupe de clés typées exclusif ou une relation de sous-type avec clé du parent et FK réelle. Pas de couple type/id sans contrôle. Les listes ne sont pas ratifiées et ne sont pas exhaustives; aucune validation métier n'est revendiquée.

## Relations par realm
### WT
- `world_session` (world_id)
- `world_country` (world_id, country_instance_id)
- `scheduled_event` (world_id, schedule_id)
- `command_receipt` (world_id, command_id)
- `domain_fact` (world_id, fact_id)
- `causal_link` (world_id, cause_ref, effect_ref, relation_kind)

### GT
- `country_pack_manifest` (pack_id, version)
- `territory` (pack_id, version, territory_id)
- `boundary_version` (pack_id, version, boundary_id)
- `constituency` (pack_id, version, constituency_id)
- `reference_dataset` (dataset_id, version)
- `territorial_coverage` (pack_id, version, coverage_id)
- `link_ma_008_country_pack_manifest_reference_dataset` (left_pack_id, left_version, right_dataset_id, right_version)

### PD
- `cohort` (world_id, cohort_id)
- `household` (world_id, household_id)
- `demographic_flow` (world_id, flow_id)
- `cohort_membership` (world_id, character_id, membership_period_id)
- `opinion_observation` (world_id, observation_id)
- `household_cohort_weight` (world_id, household_id, cohort_id)

### CA
- `character` (world_id, character_id)
- `goal` (world_id, goal_id)
- `relationship` (world_id, observer_id, subject_id)
- `memory` (world_id, memory_id)
- `agent_intent` (world_id, intent_id)
- `relationship_modifier` (world_id, modifier_id)
- `actor_observation` (world_id, observation_id)
- `relationship_assessment` (world_id, assessment_id)
- `link_ma_193_actor_observation_relationship_assessment` (world_id, left_observation_id, right_assessment_id)

### CL
- `rule_version` (world_id, rule_id, version)
- `office_definition` (world_id, office_id, version)
- `mandate` (world_id, mandate_id)
- `mandate_status_history` (world_id, mandate_id, change_id)
- `jurisdiction` (world_id, jurisdiction_id)
- `office_incompatibility` (world_id, rule_version_ref_rule_id, rule_version_ref_version, office_pair_id)
- `link_ma_037_territory_jurisdiction` (left_pack_id, left_version, left_territory_id, world_id, right_jurisdiction_id)
- `link_ma_072_government_composition_mandate` (world_id, left_formation_id, left_version, right_mandate_id)

### EP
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

### LG
- `assembly` (world_id, assembly_id)
- `session` (world_id, session_id)
- `bill` (world_id, bill_id, version)
- `amendment` (world_id, amendment_id)
- `vote` (world_id, vote_id)
- `enacted_act` (world_id, act_id, version)
- `government_composition` (world_id, formation_id, version)
- `vote_subject` (world_id, subject_id, version)
- `link_ma_066_session_bill` (world_id, left_session_id, right_bill_id, right_version)

### PA
- `agenda` (world_id, agenda_id)
- `task` (world_id, task_id)
- `delegation` (world_id, offer_id)
- `case` (world_id, case_id)
- `execution_plan` (world_id, plan_id)
- `task_outcome` (world_id, outcome_id)
- `agenda_reservation` (world_id, reservation_id)
- `task_assignment` (world_id, assignment_id)

### JA
- `case_file` (world_id, review_id)
- `audit_finding` (world_id, finding_id)
- `judgment` (world_id, judgment_id, version)
- `remedy` (world_id, remedy_id)
- `interest_disclosure` (world_id, disclosure_id)

### PF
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

### MM
- `market` (world_id, market_id)
- `order` (world_id, order_id)
- `clearing_result` (world_id, clearing_id)
- `price_observation` (world_id, price_observation_id)
- `economic_indicator` (world_id, indicator_id, period, version)
- `policy_impact` (world_id, impact_id)
- `market_allocation` (world_id, allocation_id)
- `allocation_delivery` (world_id, delivery_id)
- `link_ma_106_domain_fact_policy_impact` (world_id, left_fact_id, right_impact_id)

### EE
- `enterprise` (world_id, enterprise_id)
- `inventory` (world_id, enterprise_id, item_id)
- `production_batch` (world_id, batch_id)
- `employment_contract` (world_id, employment_id)
- `wage_obligation` (world_id, wage_id)
- `product_definition` (pack_id, version, product_id)
- `production_movement` (world_id, movement_id)

### BM
- `bank` (world_id, bank_id)
- `credit_contract` (world_id, credit_id)
- `monetary_policy` (world_id, monetary_policy_id, version)
- `settlement_instruction` (world_id, instruction_id)

### IP
- `public_asset` (world_id, asset_id)
- `public_service` (world_id, service_id)
- `demand_estimate` (world_id, estimate_id)
- `infrastructure_project` (world_id, project_id)
- `delivery_milestone` (world_id, milestone_id)
- `asset_capacity_contribution` (world_id, contribution_id)
- `asset_incident_impact` (world_id, impact_id)
- `link_ma_121_infrastructure_project_public_asset` (world_id, left_project_id, right_asset_id)

### MO
- `publication` (world_id, publication_id)
- `information_claim` (world_id, claim_id)
- `access_grant` (world_id, grant_id)
- `information_recipient` (world_id, recipient_id)

### SO
- `organization` (world_id, organization_id)
- `collective_demand` (world_id, demand_id)
- `organization_decision` (world_id, decision_id)
- `organization_membership` (world_id, organization_id, character_id, period_id)

### DT
- `state_relation` (world_id, relation_id)
- `treaty` (world_id, treaty_id, version)
- `ratification` (world_id, ratification_id)
- `cross_border_contract` (world_id, contract_id)
- `international_organization` (world_id, organization_id)
- `treaty_party` (world_id, treaty_id, version, country_instance_id)
- `international_membership` (world_id, membership_id)

### EC
- `incident` (world_id, incident_id)
- `hazard` (world_id, hazard_id, version)
- `crisis_state` (world_id, crisis_id)
- `response_need` (world_id, need_id)
- `link_ma_138_incident_crisis_state` (world_id, left_incident_id, right_crisis_id)

### CN
- `career_goal` (world_id, goal_id)
- `storylet_template` (pack_id, version, storylet_id)
- `scene_instance` (world_id, scene_id)
- `choice_proposal` (world_id, choice_id)
- `chronicle_entry` (world_id, entry_id)
- `scene_participant` (world_id, scene_id, character_id)

### SP
- `save_envelope` (world_id, save_id)
- `snapshot_component` (world_id, save_id, component_id)
- `migration_record` (world_id, migration_id)
- `session_ref` (world_id, session_id)
- `replay_manifest` (world_id, replay_id)
- `save_version_binding` (world_id, save_id, binding_id)
- `link_ma_154_replay_manifest_save_envelope` (world_id, left_replay_id, right_save_id)

## Qualification
Le registre des règles est tracé dans mld-model.json; le contrôle structurel ne prouve ni 3NF complète, ni cardinalités légales, ni atomicité, ni exclusion temporelle. Les groupes de références et présences ouverts, les identités pays, les unités, les codes, les périodes et la conservation restent à qualifier avant clôture D03. Voir mld-open-items.csv. Les règles 1..N/2..N sont conservées dans mld-associations.csv.

## Audit v0.2

Voir [mld-audit.md](mld-audit.md). Les unions AccountOwner, ObligationSource et InformationRecipient disposent de clés typées candidates exclusives; leur exhaustivité et les contraintes de cycle de vie restent ouvertes. Les domaines intrinsèques qualifiés restent des propositions.

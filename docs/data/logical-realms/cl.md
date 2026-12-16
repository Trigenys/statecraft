# CL — modèle logique candidat v0.8

## rule_version
PK: world_id, rule_id, version

- `world_id` : ID / REQUIRED — MC-RuleVersion.worldId
- `rule_id` : ID / REQUIRED — MC-RuleVersion.ruleId
- `version` : VERSION_TOKEN / REQUIRED — MC-RuleVersion.version
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-RuleVersion.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-RuleVersion.validInterval
- `recorded_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-RuleVersion.recordedAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `source_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-RuleVersion.sourceRef
- `world_country_034_country_instance_id` : ID / REQUIRED — MA-034

- FK MA-034: (world_id, world_country_034_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## office_definition
PK: world_id, office_id, version

- `world_id` : ID / REQUIRED — MC-OfficeDefinition.worldId
- `office_id` : ID / REQUIRED — MC-OfficeDefinition.officeId
- `version` : VERSION_TOKEN / REQUIRED — MC-OfficeDefinition.version
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-OfficeDefinition.kind ; {"values":["LOCAL_COUNCILLOR","LOCAL_EXECUTIVE"],"rule":"NEW-GAME: normalized role categories, actual legal powers, offices and procedures remain pack-bound","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-OfficeDefinition.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-OfficeDefinition.validInterval
- `world_country_035_country_instance_id` : ID / REQUIRED — MA-035
- `term_rule_rule_id` : ID / OPTIONAL_GROUP — MC-OfficeDefinition.termRuleRef
- `term_rule_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-OfficeDefinition.termRuleRef

- FK MA-035: (world_id, world_country_035_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-OfficeDefinition.termRuleRef: (world_id, term_rule_rule_id, term_rule_version) → rule_version(world_id, rule_id, version) optionnelle

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## mandate
PK: world_id, mandate_id

- `world_id` : ID / REQUIRED — MC-Mandate.worldId
- `mandate_id` : ID / REQUIRED — MC-Mandate.mandateId
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Mandate.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-Mandate.validInterval
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Mandate.status ; {"values":["PENDING","ACTIVE","SUSPENDED","ENDED"],"source":"docs/domain/state-machines.md"}
- `character_038_character_id` : ID / REQUIRED — MA-038
- `office_definition_039_office_id` : ID / REQUIRED — MA-039
- `office_definition_039_version` : VERSION_TOKEN / REQUIRED — MA-039
- `jurisdiction_040_jurisdiction_id` : ID / REQUIRED — MA-040
- `certified_result_057_election_id` : ID / OPTIONAL_GROUP — MA-057
- `certified_result_057_result_version` : VERSION_TOKEN / OPTIONAL_GROUP — MA-057

- FK MA-038: (world_id, character_038_character_id) → character(world_id, character_id) requise
- FK MA-039: (world_id, office_definition_039_office_id, office_definition_039_version) → office_definition(world_id, office_id, version) requise
- FK MA-040: (world_id, jurisdiction_040_jurisdiction_id) → jurisdiction(world_id, jurisdiction_id) requise
- FK MA-057: (world_id, certified_result_057_election_id, certified_result_057_result_version) → certified_result(world_id, election_id, result_version) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, mandate_id, character_038_character_id) — always ; RG-18 candidate referenced superkey
- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from
- Contrainte candidate : Current status is owner-maintained cache of effective status history at current logical instant; order by effective_at then recorded_at then change_id only after legal precedence qualified; no independent mutation; historical future transitions must not alter current status

## mandate_status_history
PK: world_id, mandate_id, change_id

- `world_id` : ID / REQUIRED — MC-MandateStatusHistory.worldId
- `mandate_id` : ID / REQUIRED — MC-MandateStatusHistory.mandateId
- `change_id` : ID / REQUIRED — MC-MandateStatusHistory.changeId
- `effective_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-MandateStatusHistory.effectiveAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"DC-02/RG-07"}
- `recorded_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-MandateStatusHistory.recordedAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `reason_ref` : REFERENCE_PROJECTION / DERIVED_CANDIDATE — MC-MandateStatusHistory.reasonRef ; {"target":"domain_fact","columns":["world_id","reason_fact_fact_id"],"rule":"Committed legal transition fact explaining this mandate, not arbitrary event; owner validates mandate identity and authority"}
- `resulting_status` : DOMAIN_CODE / REQUIRED_CANDIDATE — D03-AUDIT ; {"values":["PENDING","ACTIVE","SUSPENDED","ENDED"],"source":"SM-04"}
- `reason_fact_fact_id` : ID / REQUIRED — D03-v0.6/mandate_status_history.reason_ref

- FK MA-041: (world_id, mandate_id) → mandate(world_id, mandate_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK D03-REF-mandate_status_history-reason_ref: (world_id, reason_fact_fact_id) → domain_fact(world_id, fact_id) requise



## jurisdiction
PK: world_id, jurisdiction_id

- `world_id` : ID / REQUIRED — MC-Jurisdiction.worldId
- `jurisdiction_id` : ID / REQUIRED — MC-Jurisdiction.jurisdictionId
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Jurisdiction.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-Jurisdiction.validInterval
- `world_country_036_country_instance_id` : ID / REQUIRED — MA-036

- FK MA-036: (world_id, world_country_036_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## office_incompatibility
PK: world_id, rule_version_ref_rule_id, rule_version_ref_version, office_pair_id

- `world_id` : ID / REQUIRED — MC-OfficeIncompatibility.worldId
- `office_pair_id` : ID / REQUIRED — MC-OfficeIncompatibility.officePairId
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-OfficeIncompatibility.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-OfficeIncompatibility.validInterval
- `condition_ref` : STRUCTURED_CONTRACT / REQUIRED_CANDIDATE — MC-OfficeIncompatibility.conditionRef ; {"schema":"RULE_CLAUSE_V1","fields":{"clause_id":"stable clause in existing MA-044 rule version"},"rule":"Existing rule FK pins version; clause lookup must be declarative and owner-validated; no executable source supplied"}
- `rule_version_ref_rule_id` : ID / REQUIRED — MC-OfficeIncompatibility.ruleVersionRef
- `rule_version_ref_version` : VERSION_TOKEN / REQUIRED — MC-OfficeIncompatibility.ruleVersionRef
- `office_a_office_id` : ID / REQUIRED — MA-042
- `office_a_version` : VERSION_TOKEN / REQUIRED — MA-042
- `office_b_office_id` : ID / REQUIRED — MA-043
- `office_b_version` : VERSION_TOKEN / REQUIRED — MA-043

- FK MA-042: (world_id, office_a_office_id, office_a_version) → office_definition(world_id, office_id, version) requise
- FK MA-043: (world_id, office_b_office_id, office_b_version) → office_definition(world_id, office_id, version) requise
- FK MA-044: (world_id, rule_version_ref_rule_id, rule_version_ref_version) → rule_version(world_id, rule_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## link_ma_037_territory_jurisdiction
PK: left_pack_id, left_version, left_territory_id, world_id, right_jurisdiction_id

- `left_pack_id` : ID / REQUIRED — MA-037
- `left_version` : VERSION_TOKEN / REQUIRED — MA-037
- `left_territory_id` : ID / REQUIRED — MA-037
- `world_id` : ID / REQUIRED — MA-037
- `right_jurisdiction_id` : ID / REQUIRED — MA-037

- FK MA-037: (left_pack_id, left_version, left_territory_id) → territory(pack_id, version, territory_id) requise
- FK MA-037: (world_id, right_jurisdiction_id) → jurisdiction(world_id, jurisdiction_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : RG-01: catalogue left_pack_id/left_version must equal pin of owner resolved through MA-037:jurisdiction → MA-036; no inference by matching pack alone

## link_ma_072_government_composition_mandate
PK: world_id, left_formation_id, left_version, right_mandate_id

- `world_id` : ID / REQUIRED — MA-072
- `left_formation_id` : ID / REQUIRED — MA-072
- `left_version` : VERSION_TOKEN / REQUIRED — MA-072
- `right_mandate_id` : ID / REQUIRED — MA-072

- FK MA-072: (world_id, left_formation_id, left_version) → government_composition(world_id, formation_id, version) requise
- FK MA-072: (world_id, right_mandate_id) → mandate(world_id, mandate_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



# PD — modèle logique candidat v0.8

## cohort
PK: world_id, cohort_id

- `world_id` : ID / REQUIRED — MC-Cohort.worldId
- `cohort_id` : ID / REQUIRED — MC-Cohort.cohortId
- `total` : NONNEG_INTEGER / REQUIRED_CANDIDATE — MC-Cohort.total ; {"rule":"integer >= 0; owner-specific caps pending","source":"D03 candidate intrinsic logical domain"}
- `category` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Cohort.category ; {"values":["RESIDENT_POPULATION"],"rule":"P07 V04: synthetic residual/named count within resident aggregate; segmentation requires further owner model","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `world_country_014_country_instance_id` : ID / REQUIRED — MA-014
- `territory_pack_id` : ID / REQUIRED — MA-015
- `territory_version` : VERSION_TOKEN / REQUIRED — MA-015
- `territory_territory_id` : ID / REQUIRED — MA-015

- FK MA-014: (world_id, world_country_014_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK MA-015: (territory_pack_id, territory_version, territory_territory_id) → territory(pack_id, version, territory_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : RG-01: catalogue territory_pack_id/territory_version must equal pin of owner resolved through MA-014; no inference by matching pack alone

## household
PK: world_id, household_id

- `world_id` : ID / REQUIRED — MC-Household.worldId
- `household_id` : ID / REQUIRED — MC-Household.householdId
- `weight` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-Household.weight ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## demographic_flow
PK: world_id, flow_id

- `world_id` : ID / REQUIRED — MC-DemographicFlow.worldId
- `flow_id` : ID / REQUIRED — MC-DemographicFlow.flowId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-DemographicFlow.kind ; {"values":["BIRTH","DEATH","INTERNAL_MOVE","IMMIGRATION","EMIGRATION"],"source":"DC-01/RG-03; external moves candidate, separate conservation","qualification":"logical candidate vocabulary; owner ratification pending"}
- `count` : NONNEG_INTEGER / REQUIRED_CANDIDATE — MC-DemographicFlow.count ; {"rule":"integer >= 0; owner-specific caps pending","source":"D03 candidate intrinsic logical domain"}
- `effective_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-DemographicFlow.effectiveAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"DC-01/RG-03"}
- `origin_cohort_cohort_id` : ID / OPTIONAL_GROUP — MA-019
- `destination_cohort_cohort_id` : ID / OPTIONAL_GROUP — MA-020

- FK MA-019: (world_id, origin_cohort_cohort_id) → cohort(world_id, cohort_id) optionnelle
- FK MA-020: (world_id, destination_cohort_cohort_id) → cohort(world_id, cohort_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : BIRTH destination only; DEATH origin only; INTERNAL_MOVE both distinct in same world; IMMIGRATION destination only; EMIGRATION origin only; count >0; external vs internal conservation explicit

## cohort_membership
PK: world_id, character_id, membership_period_id

- `world_id` : ID / REQUIRED — MC-CohortMembership.worldId
- `character_id` : ID / REQUIRED — MC-CohortMembership.characterId
- `membership_period_id` : ID / REQUIRED — MC-CohortMembership.membershipPeriodId
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-CohortMembership.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-CohortMembership.validInterval
- `cohort_018_cohort_id` : ID / REQUIRED — MA-018

- FK MA-017: (world_id, character_id) → character(world_id, character_id) requise
- FK MA-018: (world_id, cohort_018_cohort_id) → cohort(world_id, cohort_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## opinion_observation
PK: world_id, observation_id

- `world_id` : ID / REQUIRED — MC-OpinionObservation.worldId
- `observation_id` : ID / REQUIRED — MC-OpinionObservation.observationId
- `observed_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-OpinionObservation.observedAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `source_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-OpinionObservation.sourceRef
- `cohort_021_cohort_id` : ID / REQUIRED — MA-021
- `information_claim_125_claim_id` : ID / REQUIRED — MA-125

- FK MA-021: (world_id, cohort_021_cohort_id) → cohort(world_id, cohort_id) requise
- FK MA-125: (world_id, information_claim_125_claim_id) → information_claim(world_id, claim_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## household_cohort_weight
PK: world_id, household_id, cohort_id, valid_interval_from

- `world_id` : ID / REQUIRED — MC-HouseholdCohortWeight.worldId
- `household_id` : ID / REQUIRED — MC-HouseholdCohortWeight.householdId
- `cohort_id` : ID / REQUIRED — MC-HouseholdCohortWeight.cohortId
- `represented_persons` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-HouseholdCohortWeight.representedPersons ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED — MC-HouseholdCohortWeight.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-HouseholdCohortWeight.validInterval

- FK MA-155: (world_id, household_id) → household(world_id, household_id) requise
- FK MA-156: (world_id, cohort_id) → cohort(world_id, cohort_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from
- Contrainte candidate : RG-02: no overlapping intervals for same household/cohort; adjacency allowed

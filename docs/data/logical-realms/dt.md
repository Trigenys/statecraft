# DT — modèle logique candidat v0.6

## state_relation
PK: world_id, relation_id

- `world_id` : ID / REQUIRED — MC-StateRelation.worldId
- `relation_id` : ID / REQUIRED — MC-StateRelation.relationId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-StateRelation.status
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-StateRelation.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-StateRelation.validInterval
- `source_country_country_instance_id` : ID / REQUIRED — MA-130
- `target_country_country_instance_id` : ID / REQUIRED — MA-131

- FK MA-130: (world_id, source_country_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK MA-131: (world_id, target_country_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## treaty
PK: world_id, treaty_id, version

- `world_id` : ID / REQUIRED — MC-Treaty.worldId
- `treaty_id` : ID / REQUIRED — MC-Treaty.treatyId
- `version` : VERSION_TOKEN / REQUIRED — MC-Treaty.version
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Treaty.status
- `effective_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-Treaty.effectiveAt ; {"rule":"Present when entry into force determined; distinct from ratification","source":"RG-15","representation":"nonnegative exact logical instant"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## ratification
PK: world_id, ratification_id

- `world_id` : ID / REQUIRED — MC-Ratification.worldId
- `ratification_id` : ID / REQUIRED — MC-Ratification.ratificationId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Ratification.status
- `decided_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-Ratification.decidedAt ; {"rule":"Present after competent authority decision; not treaty effect","source":"MC-Ratification/RG-15","representation":"nonnegative exact logical instant"}
- `treaty_132_treaty_id` : ID / REQUIRED — MA-132
- `treaty_132_version` : VERSION_TOKEN / REQUIRED — MA-132
- `world_country_133_country_instance_id` : ID / REQUIRED — MA-133

- FK MA-132: (world_id, treaty_132_treaty_id, treaty_132_version) → treaty(world_id, treaty_id, version) requise
- FK MA-133: (world_id, world_country_133_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## cross_border_contract
PK: world_id, contract_id

- `world_id` : ID / REQUIRED — MC-CrossBorderContract.worldId
- `contract_id` : ID / REQUIRED — MC-CrossBorderContract.contractId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-CrossBorderContract.status
- `terms_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-CrossBorderContract.termsRef ; OPEN {"owner":"DT/MM/PF","proposal":"Owner-versioned parties, goods/services, trade quantities and obligations","evidence":"Qualify cross-border catalog mapping, parties, payment and delivery terms"}
- `treaty_135_treaty_id` : ID / OPTIONAL_GROUP — MA-135
- `treaty_135_version` : VERSION_TOKEN / OPTIONAL_GROUP — MA-135

- FK MA-135: (world_id, treaty_135_treaty_id, treaty_135_version) → treaty(world_id, treaty_id, version) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## international_organization
PK: world_id, organization_id

- `world_id` : ID / REQUIRED — MC-InternationalOrganization.worldId
- `organization_id` : ID / REQUIRED — MC-InternationalOrganization.organizationId
- `statute_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-InternationalOrganization.statuteVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-InternationalOrganization.status

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## treaty_party
PK: world_id, treaty_id, version, country_instance_id

- `world_id` : ID / REQUIRED — MC-TreatyParty.worldId
- `treaty_id` : ID / REQUIRED — MC-TreatyParty.treatyId
- `version` : VERSION_TOKEN / REQUIRED — MC-TreatyParty.version
- `country_instance_id` : ID / REQUIRED — MC-TreatyParty.countryInstanceId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-TreatyParty.status
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-TreatyParty.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-TreatyParty.validInterval

- FK MA-186: (world_id, treaty_id, version) → treaty(world_id, treaty_id, version) requise
- FK MA-187: (world_id, country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## international_membership
PK: world_id, membership_id

- `world_id` : ID / REQUIRED — MC-InternationalMembership.worldId
- `membership_id` : ID / REQUIRED — MC-InternationalMembership.membershipId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-InternationalMembership.status
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-InternationalMembership.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-InternationalMembership.validInterval
- `international_organization_188_organization_id` : ID / REQUIRED — MA-188
- `world_country_189_country_instance_id` : ID / REQUIRED — MA-189

- FK MA-188: (world_id, international_organization_188_organization_id) → international_organization(world_id, organization_id) requise
- FK MA-189: (world_id, world_country_189_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

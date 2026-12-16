# EE — modèle logique candidat v0.8

## enterprise
PK: world_id, enterprise_id

- `world_id` : ID / REQUIRED — MC-Enterprise.worldId
- `enterprise_id` : ID / REQUIRED — MC-Enterprise.enterpriseId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-Enterprise.kind
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Enterprise.status
- `territory_pack_id` : ID / REQUIRED — MC-Enterprise.territoryRef
- `territory_version` : VERSION_TOKEN / REQUIRED — MC-Enterprise.territoryRef
- `territory_territory_id` : ID / REQUIRED — MC-Enterprise.territoryRef
- `country_instance_id` : ID / REQUIRED — RG-01/D03-X06

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-Enterprise.territoryRef: (territory_pack_id, territory_version, territory_territory_id) → territory(pack_id, version, territory_id) requise
- FK PACK-PIN-enterprise: (world_id, country_instance_id, territory_pack_id, territory_version) → world_country(world_id, country_instance_id, country_pack_manifest_002_pack_id, country_pack_manifest_002_version) requise

- Contrainte candidate : RG-01: catalogue territory_pack_id/territory_version must equal pin of owner resolved through PACK-PIN-enterprise; no inference by matching pack alone

## inventory
PK: world_id, enterprise_id, item_id

- `world_id` : ID / REQUIRED — MC-Inventory.worldId
- `enterprise_id` : ID / REQUIRED — MC-Inventory.enterpriseId
- `item_id` : ID / REQUIRED — MC-Inventory.itemId
- `quantity` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-Inventory.quantity ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-Inventory.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `product_definition_176_pack_id` : ID / REQUIRED — MA-176
- `product_definition_176_version` : VERSION_TOKEN / REQUIRED — MA-176
- `product_definition_176_product_id` : ID / REQUIRED — MA-176

- FK MA-107: (world_id, enterprise_id) → enterprise(world_id, enterprise_id) requise
- FK MA-176: (product_definition_176_pack_id, product_definition_176_version, product_definition_176_product_id) → product_definition(pack_id, version, product_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, enterprise_id, product_definition_176_pack_id, product_definition_176_version, product_definition_176_product_id) — always ; RG-22 aggregate stock per enterprise/product in local slice; lot/location requires explicit future split
- Contrainte candidate : RG-01: catalogue product_definition_176_pack_id/product_definition_176_version must equal pin of owner resolved through MA-107 → PACK-PIN-enterprise; no inference by matching pack alone
- Contrainte candidate : Local aggregate stock one per exact product edition; quantity and unit reconciled with production/delivery movements; no duplicate stock per item alias

## production_batch
PK: world_id, batch_id

- `world_id` : ID / REQUIRED — MC-ProductionBatch.worldId
- `batch_id` : ID / REQUIRED — MC-ProductionBatch.batchId
- `period` : PERIOD_KEY / REQUIRED_CANDIDATE — MC-ProductionBatch.period ; {"rule":"explicit logical period key, start/end owner contract pending","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ProductionBatch.status ; {"values":["PLANNED","COMMITTED","REJECTED"],"source":"RG-22/AG-EE01; candidate batch atomic movements","transitions":[["PLANNED","COMMITTED"],["PLANNED","REJECTED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `enterprise_108_enterprise_id` : ID / REQUIRED — MA-108

- FK MA-108: (world_id, enterprise_108_enterprise_id) → enterprise(world_id, enterprise_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## employment_contract
PK: world_id, employment_id

- `world_id` : ID / REQUIRED — MC-EmploymentContract.worldId
- `employment_id` : ID / REQUIRED — MC-EmploymentContract.employmentId
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-EmploymentContract.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-EmploymentContract.validInterval
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-EmploymentContract.status
- `weight` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-EmploymentContract.weight ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `enterprise_109_enterprise_id` : ID / REQUIRED — MA-109
- `household_110_household_id` : ID / OPTIONAL_GROUP — MA-110
- `character_111_character_id` : ID / OPTIONAL_GROUP — MA-111

- FK MA-109: (world_id, enterprise_109_enterprise_id) → enterprise(world_id, enterprise_id) requise
- FK MA-110: (world_id, household_110_household_id) → household(world_id, household_id) optionnelle
- FK MA-111: (world_id, character_111_character_id) → character(world_id, character_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from
- Contrainte candidate : Exactly one named or represented worker; validate weight and cohort coverage

## wage_obligation
PK: world_id, wage_id

- `world_id` : ID / REQUIRED — MC-WageObligation.worldId
- `wage_id` : ID / REQUIRED — MC-WageObligation.wageId
- `period` : PERIOD_KEY / REQUIRED_CANDIDATE — MC-WageObligation.period ; {"rule":"explicit logical period key, start/end owner contract pending","source":"D03 candidate intrinsic logical domain"}
- `amount` : MONEY_EXACT / REQUIRED_CANDIDATE — MC-WageObligation.amount ; {"rule":"nonnegative exact amount; currency scale/rounding and compensation rules pending","source":"D03 candidate intrinsic logical domain"}
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-WageObligation.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
- `employment_contract_112_employment_id` : ID / REQUIRED — MA-112

- FK MA-112: (world_id, employment_contract_112_employment_id) → employment_contract(world_id, employment_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## product_definition
PK: pack_id, version, product_id

- `pack_id` : ID / REQUIRED — MC-ProductDefinition.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-ProductDefinition.version
- `product_id` : ID / REQUIRED — MC-ProductDefinition.productId
- `name` : TEXT / REQUIRED_CANDIDATE — MC-ProductDefinition.name ; {"rule":"nonempty label; not identifier","source":"D03 candidate intrinsic logical domain"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-ProductDefinition.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `category` : DOMAIN_CODE / TO_QUALIFY — MC-ProductDefinition.category





## production_movement
PK: world_id, movement_id

- `world_id` : ID / REQUIRED — MC-ProductionMovement.worldId
- `movement_id` : ID / REQUIRED — MC-ProductionMovement.movementId
- `direction` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ProductionMovement.direction ; {"values":["INPUT_CONSUMED","OUTPUT_PRODUCED"],"source":"MC-ProductionMovement; RG-22"}
- `quantity` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-ProductionMovement.quantity ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-ProductionMovement.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `production_batch_177_batch_id` : ID / REQUIRED — MA-177
- `product_definition_178_pack_id` : ID / REQUIRED — MA-178
- `product_definition_178_version` : VERSION_TOKEN / REQUIRED — MA-178
- `product_definition_178_product_id` : ID / REQUIRED — MA-178

- FK MA-177: (world_id, production_batch_177_batch_id) → production_batch(world_id, batch_id) requise
- FK MA-178: (product_definition_178_pack_id, product_definition_178_version, product_definition_178_product_id) → product_definition(pack_id, version, product_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : RG-01: catalogue product_definition_178_pack_id/product_definition_178_version must equal pin of owner resolved through MA-177 → MA-108 → PACK-PIN-enterprise; no inference by matching pack alone

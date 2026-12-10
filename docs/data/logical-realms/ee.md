# EE — modèle logique candidat

Source MCD v0.2 ; D03 non accepté.

## enterprise
PK: world_id, enterprise_id

- `world_id` : ID / REQUIRED — MC-Enterprise.worldId
- `enterprise_id` : ID / REQUIRED — MC-Enterprise.enterpriseId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-Enterprise.kind
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Enterprise.status
- `territory_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-Enterprise.territoryRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## inventory
PK: world_id, enterprise_id, item_id

- `world_id` : ID / REQUIRED — MC-Inventory.worldId
- `enterprise_id` : ID / REQUIRED — MC-Inventory.enterpriseId
- `item_id` : ID / REQUIRED — MC-Inventory.itemId
- `quantity` : EXACT_NUMBER / TO_QUALIFY — MC-Inventory.quantity
- `unit` : UNIT_CODE / TO_QUALIFY — MC-Inventory.unit
- `product_definition_176_pack_id` : ID / REQUIRED — MA-176
- `product_definition_176_version` : VERSION_TOKEN / REQUIRED — MA-176
- `product_definition_176_product_id` : ID / REQUIRED — MA-176

- FK MA-107: (world_id, enterprise_id) → enterprise(world_id, enterprise_id) requise
- FK MA-176: (product_definition_176_pack_id, product_definition_176_version, product_definition_176_product_id) → product_definition(pack_id, version, product_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## production_batch
PK: world_id, batch_id

- `world_id` : ID / REQUIRED — MC-ProductionBatch.worldId
- `batch_id` : ID / REQUIRED — MC-ProductionBatch.batchId
- `period` : PERIOD_KEY / TO_QUALIFY — MC-ProductionBatch.period
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-ProductionBatch.status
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
- `weight` : EXACT_NUMBER / TO_QUALIFY — MC-EmploymentContract.weight
- `enterprise_109_enterprise_id` : ID / REQUIRED — MA-109
- `household_110_household_id` : ID / OPTIONAL_GROUP — MA-110
- `character_111_character_id` : ID / OPTIONAL_GROUP — MA-111

- FK MA-109: (world_id, enterprise_109_enterprise_id) → enterprise(world_id, enterprise_id) requise
- FK MA-110: (world_id, household_110_household_id) → household(world_id, household_id) optionnelle
- FK MA-111: (world_id, character_111_character_id) → character(world_id, character_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## wage_obligation
PK: world_id, wage_id

- `world_id` : ID / REQUIRED — MC-WageObligation.worldId
- `wage_id` : ID / REQUIRED — MC-WageObligation.wageId
- `period` : PERIOD_KEY / TO_QUALIFY — MC-WageObligation.period
- `amount` : MONEY_EXACT / TO_QUALIFY — MC-WageObligation.amount
- `currency` : CURRENCY_CODE / TO_QUALIFY — MC-WageObligation.currency
- `employment_contract_112_employment_id` : ID / REQUIRED — MA-112

- FK MA-112: (world_id, employment_contract_112_employment_id) → employment_contract(world_id, employment_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## product_definition
PK: pack_id, version, product_id

- `pack_id` : ID / REQUIRED — MC-ProductDefinition.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-ProductDefinition.version
- `product_id` : ID / REQUIRED — MC-ProductDefinition.productId
- `name` : TEXT / TO_QUALIFY — MC-ProductDefinition.name
- `unit` : UNIT_CODE / TO_QUALIFY — MC-ProductDefinition.unit
- `category` : DOMAIN_CODE / TO_QUALIFY — MC-ProductDefinition.category




## production_movement
PK: world_id, movement_id

- `world_id` : ID / REQUIRED — MC-ProductionMovement.worldId
- `movement_id` : ID / REQUIRED — MC-ProductionMovement.movementId
- `direction` : DOMAIN_CODE / TO_QUALIFY — MC-ProductionMovement.direction
- `quantity` : EXACT_NUMBER / TO_QUALIFY — MC-ProductionMovement.quantity
- `unit` : UNIT_CODE / TO_QUALIFY — MC-ProductionMovement.unit
- `production_batch_177_batch_id` : ID / REQUIRED — MA-177
- `product_definition_178_pack_id` : ID / REQUIRED — MA-178
- `product_definition_178_version` : VERSION_TOKEN / REQUIRED — MA-178
- `product_definition_178_product_id` : ID / REQUIRED — MA-178

- FK MA-177: (world_id, production_batch_177_batch_id) → production_batch(world_id, batch_id) requise
- FK MA-178: (product_definition_178_pack_id, product_definition_178_version, product_definition_178_product_id) → product_definition(pack_id, version, product_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


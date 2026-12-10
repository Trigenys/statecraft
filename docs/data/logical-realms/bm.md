# BM — modèle logique candidat

Source MCD v0.2 ; D03 non accepté.

## bank
PK: world_id, bank_id

- `world_id` : ID / REQUIRED — MC-Bank.worldId
- `bank_id` : ID / REQUIRED — MC-Bank.bankId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Bank.status
- `regime_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-Bank.regimeRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## credit_contract
PK: world_id, credit_id

- `world_id` : ID / REQUIRED — MC-CreditContract.worldId
- `credit_id` : ID / REQUIRED — MC-CreditContract.creditId
- `terms_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-CreditContract.termsRef
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-CreditContract.status
- `currency` : CURRENCY_CODE / TO_QUALIFY — MC-CreditContract.currency
- `bank_114_bank_id` : ID / REQUIRED — MA-114

- FK MA-114: (world_id, bank_114_bank_id) → bank(world_id, bank_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## monetary_policy
PK: world_id, monetary_policy_id, version

- `world_id` : ID / REQUIRED — MC-MonetaryPolicy.worldId
- `monetary_policy_id` : ID / REQUIRED — MC-MonetaryPolicy.monetaryPolicyId
- `version` : VERSION_TOKEN / REQUIRED — MC-MonetaryPolicy.version
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-MonetaryPolicy.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-MonetaryPolicy.validInterval
- `rule_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-MonetaryPolicy.ruleRef
- `world_country_117_country_instance_id` : ID / REQUIRED — MA-117

- FK MA-117: (world_id, world_country_117_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## settlement_instruction
PK: world_id, instruction_id

- `world_id` : ID / REQUIRED — MC-SettlementInstruction.worldId
- `instruction_id` : ID / REQUIRED — MC-SettlementInstruction.instructionId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-SettlementInstruction.status
- `obligation_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-SettlementInstruction.obligationRef
- `credit_contract_115_credit_id` : ID / REQUIRED — MA-115

- FK MA-115: (world_id, credit_contract_115_credit_id) → credit_contract(world_id, credit_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


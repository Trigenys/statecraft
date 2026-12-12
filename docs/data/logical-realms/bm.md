# BM — modèle logique candidat v0.6

## bank
PK: world_id, bank_id

- `world_id` : ID / REQUIRED — MC-Bank.worldId
- `bank_id` : ID / REQUIRED — MC-Bank.bankId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Bank.status
- `regime_rule_id` : ID / OPTIONAL_GROUP — MC-Bank.regimeRef
- `regime_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-Bank.regimeRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-Bank.regimeRef: (world_id, regime_rule_id, regime_version) → rule_version(world_id, rule_id, version) optionnelle



## credit_contract
PK: world_id, credit_id

- `world_id` : ID / REQUIRED — MC-CreditContract.worldId
- `credit_id` : ID / REQUIRED — MC-CreditContract.creditId
- `terms_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-CreditContract.termsRef ; OPEN {"owner":"BM/PF","proposal":"Owner-versioned credit terms; currency and bank existing FK, PF settlement distinct","evidence":"Specify borrower, principal, maturity, repayment and amendment history"}
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-CreditContract.status
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-CreditContract.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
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
- `world_country_117_country_instance_id` : ID / REQUIRED — MA-117
- `rule_rule_id` : ID / OPTIONAL_GROUP — MC-MonetaryPolicy.ruleRef
- `rule_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-MonetaryPolicy.ruleRef

- FK MA-117: (world_id, world_country_117_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-MonetaryPolicy.ruleRef: (world_id, rule_rule_id, rule_version) → rule_version(world_id, rule_id, version) optionnelle

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## settlement_instruction
PK: world_id, instruction_id

- `world_id` : ID / REQUIRED — MC-SettlementInstruction.worldId
- `instruction_id` : ID / REQUIRED — MC-SettlementInstruction.instructionId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-SettlementInstruction.status ; {"values":["REQUESTED","APPLIED","REJECTED"],"source":"DC-06/RG-08; no payment success without PF receipt","transitions":[["REQUESTED","APPLIED"],["REQUESTED","REJECTED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `credit_contract_115_credit_id` : ID / REQUIRED — MA-115

- FK MA-115: (world_id, credit_contract_115_credit_id) → credit_contract(world_id, credit_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



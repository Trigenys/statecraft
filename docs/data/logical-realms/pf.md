# PF — modèle logique candidat

Source MCD v0.2 ; D03 non accepté.

## account
PK: world_id, account_id

- `world_id` : ID / REQUIRED — MC-Account.worldId
- `account_id` : ID / REQUIRED — MC-Account.accountId
- `currency` : CURRENCY_CODE / TO_QUALIFY — MC-Account.currency
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Account.status
- `account_owner_owner_id` : ID / REQUIRED — MA-174

- FK MA-174: (world_id, account_owner_owner_id) → account_owner(world_id, owner_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## journal_entry
PK: world_id, journal_entry_id

- `world_id` : ID / REQUIRED — MC-JournalEntry.worldId
- `journal_entry_id` : ID / REQUIRED — MC-JournalEntry.journalEntryId
- `currency` : CURRENCY_CODE / TO_QUALIFY — MC-JournalEntry.currency
- `posted_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-JournalEntry.postedAt
- `obligation_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-JournalEntry.obligationRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## posting
PK: world_id, journal_entry_id, line_id

- `world_id` : ID / REQUIRED — MC-Posting.worldId
- `journal_entry_id` : ID / REQUIRED — MC-Posting.journalEntryId
- `line_id` : ID / REQUIRED — MC-Posting.lineId
- `side` : DOMAIN_CODE / TO_QUALIFY — MC-Posting.side
- `amount` : MONEY_EXACT / TO_QUALIFY — MC-Posting.amount
- `account_086_account_id` : ID / REQUIRED — MA-086

- FK MA-086: (world_id, account_086_account_id) → account(world_id, account_id) requise
- FK MA-087: (world_id, journal_entry_id) → journal_entry(world_id, journal_entry_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## appropriation
PK: world_id, appropriation_id

- `world_id` : ID / REQUIRED — MC-Appropriation.worldId
- `appropriation_id` : ID / REQUIRED — MC-Appropriation.appropriationId
- `limit` : MONEY_EXACT / TO_QUALIFY — MC-Appropriation.limit
- `currency` : CURRENCY_CODE / TO_QUALIFY — MC-Appropriation.currency
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Appropriation.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-Appropriation.validInterval
- `enacted_act_088_act_id` : ID / REQUIRED — MA-088
- `enacted_act_088_version` : VERSION_TOKEN / REQUIRED — MA-088

- FK MA-088: (world_id, enacted_act_088_act_id, enacted_act_088_version) → enacted_act(world_id, act_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## commitment
PK: world_id, commitment_id

- `world_id` : ID / REQUIRED — MC-Commitment.worldId
- `commitment_id` : ID / REQUIRED — MC-Commitment.commitmentId
- `amount` : MONEY_EXACT / TO_QUALIFY — MC-Commitment.amount
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Commitment.status
- `appropriation_089_appropriation_id` : ID / REQUIRED — MA-089
- `task_096_task_id` : ID / OPTIONAL_GROUP — MA-096

- FK MA-089: (world_id, appropriation_089_appropriation_id) → appropriation(world_id, appropriation_id) requise
- FK MA-096: (world_id, task_096_task_id) → task(world_id, task_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## tax_assessment
PK: world_id, assessment_id

- `world_id` : ID / REQUIRED — MC-TaxAssessment.worldId
- `assessment_id` : ID / REQUIRED — MC-TaxAssessment.assessmentId
- `amount` : MONEY_EXACT / TO_QUALIFY — MC-TaxAssessment.amount
- `currency` : CURRENCY_CODE / TO_QUALIFY — MC-TaxAssessment.currency
- `due_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-TaxAssessment.dueAt
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-TaxAssessment.status

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## public_debt
PK: world_id, debt_id

- `world_id` : ID / REQUIRED — MC-PublicDebt.worldId
- `debt_id` : ID / REQUIRED — MC-PublicDebt.debtId
- `principal` : MONEY_EXACT / TO_QUALIFY — MC-PublicDebt.principal
- `currency` : CURRENCY_CODE / TO_QUALIFY — MC-PublicDebt.currency
- `terms_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-PublicDebt.termsRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## financial_obligation
PK: world_id, obligation_id

- `world_id` : ID / REQUIRED — MC-FinancialObligation.worldId
- `obligation_id` : ID / REQUIRED — MC-FinancialObligation.obligationId
- `amount` : MONEY_EXACT / TO_QUALIFY — MC-FinancialObligation.amount
- `currency` : CURRENCY_CODE / TO_QUALIFY — MC-FinancialObligation.currency
- `due_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-FinancialObligation.dueAt
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-FinancialObligation.status
- `commitment_090_commitment_id` : ID / OPTIONAL_GROUP — MA-090
- `tax_assessment_093_assessment_id` : ID / OPTIONAL_GROUP — MA-093
- `public_debt_094_debt_id` : ID / OPTIONAL_GROUP — MA-094
- `procurement_contract_095_procurement_id` : ID / OPTIONAL_GROUP — MA-095
- `campaign_activity_097_activity_id` : ID / OPTIONAL_GROUP — MA-097
- `market_allocation_103_allocation_id` : ID / OPTIONAL_GROUP — MA-103
- `wage_obligation_113_wage_id` : ID / OPTIONAL_GROUP — MA-113
- `settlement_instruction_116_instruction_id` : ID / OPTIONAL_GROUP — MA-116

- FK MA-090: (world_id, commitment_090_commitment_id) → commitment(world_id, commitment_id) optionnelle
- FK MA-093: (world_id, tax_assessment_093_assessment_id) → tax_assessment(world_id, assessment_id) optionnelle
- FK MA-094: (world_id, public_debt_094_debt_id) → public_debt(world_id, debt_id) optionnelle
- FK MA-095: (world_id, procurement_contract_095_procurement_id) → procurement_contract(world_id, procurement_id) optionnelle
- FK MA-097: (world_id, campaign_activity_097_activity_id) → campaign_activity(world_id, activity_id) optionnelle
- FK MA-103: (world_id, market_allocation_103_allocation_id) → market_allocation(world_id, allocation_id) optionnelle
- FK MA-113: (world_id, wage_obligation_113_wage_id) → wage_obligation(world_id, wage_id) optionnelle
- FK MA-116: (world_id, settlement_instruction_116_instruction_id) → settlement_instruction(world_id, instruction_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## payment_allocation
PK: world_id, allocation_id

- `world_id` : ID / REQUIRED — MC-PaymentAllocation.worldId
- `allocation_id` : ID / REQUIRED — MC-PaymentAllocation.allocationId
- `amount` : MONEY_EXACT / TO_QUALIFY — MC-PaymentAllocation.amount
- `currency` : CURRENCY_CODE / TO_QUALIFY — MC-PaymentAllocation.currency
- `financial_obligation_091_obligation_id` : ID / REQUIRED — MA-091
- `journal_entry_092_journal_entry_id` : ID / REQUIRED — MA-092

- FK MA-091: (world_id, financial_obligation_091_obligation_id) → financial_obligation(world_id, obligation_id) requise
- FK MA-092: (world_id, journal_entry_092_journal_entry_id) → journal_entry(world_id, journal_entry_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## procurement_contract
PK: world_id, procurement_id

- `world_id` : ID / REQUIRED — MC-ProcurementContract.worldId
- `procurement_id` : ID / REQUIRED — MC-ProcurementContract.procurementId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-ProcurementContract.status
- `procedure_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-ProcurementContract.procedureRef
- `infrastructure_project_122_project_id` : ID / OPTIONAL_GROUP — MA-122

- FK MA-122: (world_id, infrastructure_project_122_project_id) → infrastructure_project(world_id, project_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## account_owner
PK: world_id, owner_id

- `world_id` : ID / REQUIRED — MC-AccountOwner.worldId
- `owner_id` : ID / REQUIRED — MC-AccountOwner.ownerId
- `owner_kind` : DOMAIN_CODE / TO_QUALIFY — MC-AccountOwner.ownerKind
- `source_ref` : DISCRIMINATED_REFERENCE_PENDING / TO_QUALIFY — MC-AccountOwner.sourceRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## obligation_source
PK: world_id, obligation_id, source_id

- `world_id` : ID / REQUIRED — MC-ObligationSource.worldId
- `obligation_id` : ID / REQUIRED — MC-ObligationSource.obligationId
- `source_id` : ID / REQUIRED — MC-ObligationSource.sourceId
- `source_kind` : DOMAIN_CODE / TO_QUALIFY — MC-ObligationSource.sourceKind
- `source_ref` : DISCRIMINATED_REFERENCE_PENDING / TO_QUALIFY — MC-ObligationSource.sourceRef

- FK MA-175: (world_id, obligation_id) → financial_obligation(world_id, obligation_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


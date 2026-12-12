# PF — modèle logique candidat v0.8

## account
PK: world_id, account_id

- `world_id` : ID / REQUIRED — MC-Account.worldId
- `account_id` : ID / REQUIRED — MC-Account.accountId
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-Account.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Account.status ; {"values":["OPEN","CLOSED"],"rule":"RG-08; no deletion of entries; close only under owner settlement policy","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `account_owner_owner_id` : ID / REQUIRED — MA-174

- FK MA-174: (world_id, account_owner_owner_id) → account_owner(world_id, owner_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## journal_entry
PK: world_id, journal_entry_id

- `world_id` : ID / REQUIRED — MC-JournalEntry.worldId
- `journal_entry_id` : ID / REQUIRED — MC-JournalEntry.journalEntryId
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-JournalEntry.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
- `posted_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-JournalEntry.postedAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## posting
PK: world_id, journal_entry_id, line_id

- `world_id` : ID / REQUIRED — MC-Posting.worldId
- `journal_entry_id` : ID / REQUIRED — MC-Posting.journalEntryId
- `line_id` : ID / REQUIRED — MC-Posting.lineId
- `side` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Posting.side ; {"values":["DEBIT","CREDIT"],"source":"RG-08; MC-Posting"}
- `amount` : MONEY_EXACT / REQUIRED_CANDIDATE — MC-Posting.amount ; {"rule":"nonnegative exact amount; currency scale/rounding and compensation rules pending","source":"D03 candidate intrinsic logical domain"}
- `account_086_account_id` : ID / REQUIRED — MA-086

- FK MA-086: (world_id, account_086_account_id) → account(world_id, account_id) requise
- FK MA-087: (world_id, journal_entry_id) → journal_entry(world_id, journal_entry_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## appropriation
PK: world_id, appropriation_id

- `world_id` : ID / REQUIRED — MC-Appropriation.worldId
- `appropriation_id` : ID / REQUIRED — MC-Appropriation.appropriationId
- `limit` : MONEY_EXACT / REQUIRED_CANDIDATE — MC-Appropriation.limit ; {"rule":"nonnegative exact amount; currency scale/rounding and compensation rules pending","source":"D03 candidate intrinsic logical domain"}
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-Appropriation.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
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
- `amount` : MONEY_EXACT / REQUIRED_CANDIDATE — MC-Commitment.amount ; {"rule":"nonnegative exact amount; currency scale/rounding and compensation rules pending","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Commitment.status ; {"values":["REQUESTED","RESERVED","REJECTED","PARTLY_PAID","SETTLED","CANCELLED"],"source":"docs/domain/state-machines.md"}
- `appropriation_089_appropriation_id` : ID / REQUIRED — MA-089
- `task_096_task_id` : ID / OPTIONAL_GROUP — MA-096

- FK MA-089: (world_id, appropriation_089_appropriation_id) → appropriation(world_id, appropriation_id) requise
- FK MA-096: (world_id, task_096_task_id) → task(world_id, task_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## tax_assessment
PK: world_id, assessment_id

- `world_id` : ID / REQUIRED — MC-TaxAssessment.worldId
- `assessment_id` : ID / REQUIRED — MC-TaxAssessment.assessmentId
- `amount` : MONEY_EXACT / REQUIRED_CANDIDATE — MC-TaxAssessment.amount ; {"rule":"nonnegative exact amount; currency scale/rounding and compensation rules pending","source":"D03 candidate intrinsic logical domain"}
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-TaxAssessment.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
- `due_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-TaxAssessment.dueAt ; {"rule":"Exact nonnegative logical instant for payable dated obligation; absence only when explicit owner rule permits open-ended obligation; no inferred date","source":"DC-06/RG-08/09"}
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-TaxAssessment.status

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## public_debt
PK: world_id, debt_id

- `world_id` : ID / REQUIRED — MC-PublicDebt.worldId
- `debt_id` : ID / REQUIRED — MC-PublicDebt.debtId
- `principal` : MONEY_EXACT / REQUIRED_CANDIDATE — MC-PublicDebt.principal ; {"rule":"nonnegative exact amount; currency scale/rounding and compensation rules pending","source":"D03 candidate intrinsic logical domain"}
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-PublicDebt.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
- `terms_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-PublicDebt.termsRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## financial_obligation
PK: world_id, obligation_id

- `world_id` : ID / REQUIRED — MC-FinancialObligation.worldId
- `obligation_id` : ID / REQUIRED — MC-FinancialObligation.obligationId
- `amount` : MONEY_EXACT / REQUIRED_CANDIDATE — MC-FinancialObligation.amount ; {"rule":"nonnegative exact amount; currency scale/rounding and compensation rules pending","source":"D03 candidate intrinsic logical domain"}
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-FinancialObligation.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
- `due_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-FinancialObligation.dueAt ; {"rule":"Exact nonnegative logical instant for payable dated obligation; absence only when explicit owner rule permits open-ended obligation; no inferred date","source":"DC-06/RG-08/09"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-FinancialObligation.status ; {"values":["OPEN","SETTLED","CANCELLED"],"rule":"DC-06/RG-08/09: partial payment remains OPEN; outstanding and paid net derived from PF; cancellation only unpaid remainder, compensation separate","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `commitment_090_commitment_id` : ID / OPTIONAL_GROUP — MA-090

- FK MA-090: (world_id, commitment_090_commitment_id) → commitment(world_id, commitment_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : RG-19 exactly one primary provenance; sum effective allocations <= due; no balance duplication
- Contrainte candidate : SETTLED requires effective allocation total equal due; OPEN may include partial; CANCELLED cannot erase paid history; remaining cancellation/compensation owner PF.

## payment_allocation
PK: world_id, allocation_id

- `world_id` : ID / REQUIRED — MC-PaymentAllocation.worldId
- `allocation_id` : ID / REQUIRED — MC-PaymentAllocation.allocationId
- `amount` : MONEY_EXACT / REQUIRED_CANDIDATE — MC-PaymentAllocation.amount ; {"rule":"nonnegative exact amount; currency scale/rounding and compensation rules pending","source":"D03 candidate intrinsic logical domain"}
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-PaymentAllocation.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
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
- `infrastructure_project_122_project_id` : ID / OPTIONAL_GROUP — MA-122
- `procedure_rule_id` : ID / OPTIONAL_GROUP — MC-ProcurementContract.procedureRef
- `procedure_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-ProcurementContract.procedureRef

- FK MA-122: (world_id, infrastructure_project_122_project_id) → infrastructure_project(world_id, project_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-ProcurementContract.procedureRef: (world_id, procedure_rule_id, procedure_version) → rule_version(world_id, rule_id, version) optionnelle



## account_owner
PK: world_id, owner_id

- `world_id` : ID / REQUIRED — MC-AccountOwner.worldId
- `owner_id` : ID / REQUIRED — MC-AccountOwner.ownerId
- `owner_kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-AccountOwner.ownerKind ; {"values":["CHARACTER","PARTY","ENTERPRISE","BANK","WORLD_COUNTRY","ORGANIZATION"],"rule":"Only existing typed alternatives supported; extension requires explicit owner review; no fallback owner","source":"RG-19/23","qualification":"candidate current supported subset"}
- `alt_character_character_id` : ID / OPTIONAL_GROUP — MC-AccountOwner.sourceRef:character
- `alt_party_party_id` : ID / OPTIONAL_GROUP — MC-AccountOwner.sourceRef:party
- `alt_enterprise_enterprise_id` : ID / OPTIONAL_GROUP — MC-AccountOwner.sourceRef:enterprise
- `alt_bank_bank_id` : ID / OPTIONAL_GROUP — MC-AccountOwner.sourceRef:bank
- `alt_world_country_country_instance_id` : ID / OPTIONAL_GROUP — MC-AccountOwner.sourceRef:world_country
- `alt_organization_organization_id` : ID / OPTIONAL_GROUP — MC-AccountOwner.sourceRef:organization

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-AccountOwner.sourceRef:character: (world_id, alt_character_character_id) → character(world_id, character_id) optionnelle
- FK MC-AccountOwner.sourceRef:party: (world_id, alt_party_party_id) → party(world_id, party_id) optionnelle
- FK MC-AccountOwner.sourceRef:enterprise: (world_id, alt_enterprise_enterprise_id) → enterprise(world_id, enterprise_id) optionnelle
- FK MC-AccountOwner.sourceRef:bank: (world_id, alt_bank_bank_id) → bank(world_id, bank_id) optionnelle
- FK MC-AccountOwner.sourceRef:world_country: (world_id, alt_world_country_country_instance_id) → world_country(world_id, country_instance_id) optionnelle
- FK MC-AccountOwner.sourceRef:organization: (world_id, alt_organization_organization_id) → organization(world_id, organization_id) optionnelle
- Unique (world_id, alt_character_character_id) — owner_kind = CHARACTER ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Unique (world_id, alt_party_party_id) — owner_kind = PARTY ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Unique (world_id, alt_enterprise_enterprise_id) — owner_kind = ENTERPRISE ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Unique (world_id, alt_bank_bank_id) — owner_kind = BANK ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Unique (world_id, alt_world_country_country_instance_id) — owner_kind = WORLD_COUNTRY ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Unique (world_id, alt_organization_organization_id) — owner_kind = ORGANIZATION ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Contrainte candidate : Exactly one typed alternative; canonical wrapper unique per source

## obligation_source
PK: world_id, obligation_id, source_id

- `world_id` : ID / REQUIRED — MC-ObligationSource.worldId
- `obligation_id` : ID / REQUIRED — MC-ObligationSource.obligationId
- `source_id` : ID / REQUIRED — MC-ObligationSource.sourceId
- `source_kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ObligationSource.sourceKind ; {"values":["TAX_ASSESSMENT","PUBLIC_DEBT","PROCUREMENT_CONTRACT","WAGE_OBLIGATION","CAMPAIGN_ACTIVITY","MARKET_ALLOCATION","SETTLEMENT_INSTRUCTION"],"rule":"Only existing typed alternatives supported; extension requires explicit owner review; no fallback owner","source":"RG-19/23","qualification":"candidate current supported subset"}
- `source_role` : DOMAIN_CODE / REQUIRED_CANDIDATE — D03-AUDIT ; {"values":["PRIMARY","SUPPORTING"],"rule":"candidate roles"}
- `alt_tax_assessment_assessment_id` : ID / OPTIONAL_GROUP — MC-ObligationSource.sourceRef:tax_assessment
- `alt_public_debt_debt_id` : ID / OPTIONAL_GROUP — MC-ObligationSource.sourceRef:public_debt
- `alt_procurement_contract_procurement_id` : ID / OPTIONAL_GROUP — MC-ObligationSource.sourceRef:procurement_contract
- `alt_wage_obligation_wage_id` : ID / OPTIONAL_GROUP — MC-ObligationSource.sourceRef:wage_obligation
- `alt_campaign_activity_activity_id` : ID / OPTIONAL_GROUP — MC-ObligationSource.sourceRef:campaign_activity
- `alt_market_allocation_allocation_id` : ID / OPTIONAL_GROUP — MC-ObligationSource.sourceRef:market_allocation
- `alt_settlement_instruction_instruction_id` : ID / OPTIONAL_GROUP — MC-ObligationSource.sourceRef:settlement_instruction

- FK MA-175: (world_id, obligation_id) → financial_obligation(world_id, obligation_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-ObligationSource.sourceRef:tax_assessment: (world_id, alt_tax_assessment_assessment_id) → tax_assessment(world_id, assessment_id) optionnelle
- FK MC-ObligationSource.sourceRef:public_debt: (world_id, alt_public_debt_debt_id) → public_debt(world_id, debt_id) optionnelle
- FK MC-ObligationSource.sourceRef:procurement_contract: (world_id, alt_procurement_contract_procurement_id) → procurement_contract(world_id, procurement_id) optionnelle
- FK MC-ObligationSource.sourceRef:wage_obligation: (world_id, alt_wage_obligation_wage_id) → wage_obligation(world_id, wage_id) optionnelle
- FK MC-ObligationSource.sourceRef:campaign_activity: (world_id, alt_campaign_activity_activity_id) → campaign_activity(world_id, activity_id) optionnelle
- FK MC-ObligationSource.sourceRef:market_allocation: (world_id, alt_market_allocation_allocation_id) → market_allocation(world_id, allocation_id) optionnelle
- FK MC-ObligationSource.sourceRef:settlement_instruction: (world_id, alt_settlement_instruction_instruction_id) → settlement_instruction(world_id, instruction_id) optionnelle
- Unique (world_id, obligation_id) — source_role = PRIMARY ; RG-19 max one primary
- Unique (world_id, obligation_id, source_kind) — always ; MA-093/094/095/097/103/113/116 each category max one source per obligation
- Unique (world_id, alt_tax_assessment_assessment_id) — source_kind = TAX_ASSESSMENT ; MA-093/113 inverse max one obligation
- Unique (world_id, alt_wage_obligation_wage_id) — source_kind = WAGE_OBLIGATION ; MA-093/113 inverse max one obligation
- Contrainte candidate : exactly one typed alternative; discriminator matches; committed obligation exactly one PRIMARY source; source category compatible; supporting provenance cannot bypass maxima

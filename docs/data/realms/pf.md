# PF — Public Finance & Taxation
MCD candidat, propriétaire logique PF.

- **Account** (PF) — Compte monétaire unique, propriétaire et devise. Identité : worldId + accountId. Attributs conceptuels : currency, ownerRef, status.
- **JournalEntry** (PF) — Transaction comptable immuable et corrélée. Identité : worldId + journalEntryId. Attributs conceptuels : currency, postedAt, obligationRef.
- **Posting** (PF) — Ligne débit ou crédit vers compte. Identité : worldId + journalEntryId + lineId. Attributs conceptuels : side, amount.
- **Appropriation** (PF) — Autorisation budgétaire versionnée. Identité : worldId + appropriationId. Attributs conceptuels : limit, currency, validInterval.
- **Commitment** (PF) — Réservation de crédit, non paiement. Identité : worldId + commitmentId. Attributs conceptuels : amount, status.
- **TaxAssessment** (PF) — Obligation fiscale et période. Identité : worldId + assessmentId. Attributs conceptuels : amount, currency, dueAt, status.
- **PublicDebt** (PF) — Contrat de dette et échéances. Identité : worldId + debtId. Attributs conceptuels : principal, currency, termsRef.
- **FinancialObligation** (PF) — Obligation contractuelle, fiscale ou salariale. Identité : worldId + obligationId. Attributs conceptuels : amount, currency, dueAt, status.
- **PaymentAllocation** (PF) — Rapprochement paiement/obligation; partiels possibles. Identité : worldId + allocationId. Attributs conceptuels : amount, currency.
- **ProcurementContract** (PF) — Attribution et obligation contractuelle publique. Identité : worldId + procurementId. Attributs conceptuels : status, procedureRef.

## Associations
- Account (1) — reçoit — Posting (0..N). Un registre de soldes PF; devise compatible.
- JournalEntry (1) — décompose — Posting (2..N). Équilibre par devise, pas de suppression.
- EnactedAct (1) — autorise — Appropriation (0..N). Crédit distinct de trésorerie.
- Appropriation (1) — réserve — Commitment (0..N). Disponible = autorisé - payé net - restant engagé.
- Commitment (0..1) — couvre — FinancialObligation (0..N). Obligation privée/fiscale peut ne pas avoir crédit public.
- FinancialObligation (1) — règle — PaymentAllocation (0..N). Rapprochement unique et partiels contrôlés.
- JournalEntry (1) — justifie — PaymentAllocation (0..N). Règlement rapproché, pas livraison implicite.
- TaxAssessment (1) — génère — FinancialObligation (0..1). Une obligation source stable; détail échéances à qualifier.
- PublicDebt (1) — échéance — FinancialObligation (0..N). Principal et intérêts distincts.
- ProcurementContract (1) — engendre — FinancialObligation (0..N). Contrat distinct d'engagement/paiement.
- Task (0..1) — référence — Commitment (0..N). PF propriétaire, PA rapproche.
- CampaignActivity (0..1) — coût facultatif — FinancialObligation (0..N). Pas d'argent obligatoire dans tranche; fonds séparés.
- MarketAllocation (0..1) — règlement — FinancialObligation (0..N). Quantité et argent distincts.
- WageObligation (1) — rapproche — FinancialObligation (0..1). Pas de deuxième mouvement monétaire.
- SettlementInstruction (0..1) — référence — FinancialObligation (0..N). Ledger PF autoritatif.
- InfrastructureProject (0..1) — finance contrat — ProcurementContract (0..N). Projet et procédure.

## Concepts initiaux
- PF.Account: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PF.JournalEntry: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PF.Posting: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PF.Appropriation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PF.Commitment: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PF.TaxAssessment: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PF.PublicDebt: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

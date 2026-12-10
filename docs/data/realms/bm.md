# BM — Banking & Monetary
MCD candidat, propriétaire logique BM.

- **Bank** (BM) — Institution financière du régime simulé. Identité : worldId + bankId. Attributs conceptuels : status, regimeRef.
- **CreditContract** (BM) — Contrat financier et passif/actif rapproché. Identité : worldId + creditId. Attributs conceptuels : termsRef, status, currency.
- **MonetaryPolicy** (BM) — Paramètres monétaires applicables. Identité : worldId + monetaryPolicyId + version. Attributs conceptuels : validInterval, ruleRef.
- **SettlementInstruction** (BM) — Instruction de règlement au ledger PF. Identité : worldId + instructionId. Attributs conceptuels : status, obligationRef.

## Associations
- Bank (1) — contracte — CreditContract (0..N). Régime et bilan.
- CreditContract (1) — ordonne — SettlementInstruction (0..N). Instruction distincte de règlement effectif.
- SettlementInstruction (0..1) — référence — FinancialObligation (0..N). Ledger PF autoritatif.
- WorldCountry (1) — applique — MonetaryPolicy (0..N). Version et intervalle.

## Concepts initiaux
- BM.Bank: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- BM.CreditContract: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- BM.DepositLiabilityRef: REFERENCE — Passif rapproché du compte PF, pas deuxième solde.
- BM.MonetaryPolicy: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- BM.SettlementInstruction: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

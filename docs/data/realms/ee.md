# EE — Enterprises & Employment
MCD candidat, propriétaire logique EE.

- **Enterprise** (EE) — Unité productive autonome. Identité : worldId + enterpriseId. Attributs conceptuels : kind, status, territoryRef.
- **Inventory** (EE) — Stock par produit/unité. Identité : worldId + enterpriseId + itemId. Attributs conceptuels : quantity, unit.
- **ProductionBatch** (EE) — Consommation d'intrants et production. Identité : worldId + batchId. Attributs conceptuels : period, status.
- **EmploymentContract** (EE) — Contrat de travail et effectif représenté. Identité : worldId + employmentId. Attributs conceptuels : validInterval, status, weight.
- **WageObligation** (EE) — Obligation salariale source, référence obligation PF. Identité : worldId + wageId. Attributs conceptuels : period, amount, currency.

## Associations
- Enterprise (1) — détient — Inventory (0..N). Stock non négatif par produit.
- Enterprise (1) — produit — ProductionBatch (0..N). Intrants et quantités.
- Enterprise (1) — emploie — EmploymentContract (0..N). Contrat et effectifs rapprochés.
- Household (0..1) — représente anonyme — EmploymentContract (0..N). Alternative nommé Character, sans double comptage.
- Character (0..1) — emploie nommé — EmploymentContract (0..N). Exclusivité de représentation à qualifier.
- EmploymentContract (1) — rémunère — WageObligation (0..N). Période, montant et obligation PF.
- WageObligation (1) — rapproche — FinancialObligation (0..1). Pas de deuxième mouvement monétaire.

## Concepts initiaux
- EE.Enterprise: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EE.Inventory: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EE.ProductionBatch: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EE.EmploymentContract: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EE.WageObligation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

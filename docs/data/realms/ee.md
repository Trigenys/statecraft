# EE — Enterprises & Employment v0.2
## Concepts
- **Enterprise** (EE) — Unité productive autonome. Identité : worldId + enterpriseId. Attributs : kind, status, territoryRef.
- **Inventory** (EE) — Stock par produit/unité. Identité : worldId + enterpriseId + itemId. Attributs : quantity, unit.
- **ProductionBatch** (EE) — Consommation d'intrants et production. Identité : worldId + batchId. Attributs : period, status.
- **EmploymentContract** (EE) — Contrat de travail et effectif représenté. Identité : worldId + employmentId. Attributs : validInterval, status, weight.
- **WageObligation** (EE) — Obligation salariale source, référence obligation PF. Identité : worldId + wageId. Attributs : period, amount, currency.
- **ProductDefinition** (EE) — Catalogue versionné des biens et services et unités compatibles. Identité : packId + version + productId. Attributs : name, unit, category.
- **ProductionMovement** (EE) — Quantité d'intrant consommé ou de produit généré, traçable par lot. Identité : worldId + movementId. Attributs : direction, quantity, unit.
## Associations
- Enterprise (1) — détient — Inventory (0..N). Stock non négatif par produit.
- Enterprise (1) — produit — ProductionBatch (0..N). Intrants et quantités.
- Enterprise (1) — emploie — EmploymentContract (0..N). Contrat et effectifs rapprochés.
- Household (0..1) — représente anonyme — EmploymentContract (0..N). Alternative nommé Character, sans double comptage.
- Character (0..1) — emploie nommé — EmploymentContract (0..N). Exclusivité de représentation à qualifier.
- EmploymentContract (1) — rémunère — WageObligation (0..N). Période, montant et obligation PF.
- WageObligation (0..1) — rapproche — FinancialObligation (0..1). Une obligation salariale référence son obligation PF; autres obligations sans source salariale.
- ProductDefinition (1) — identifie — Inventory (0..N). Unité et version de catalogue compatibles.
- ProductionBatch (1) — trace — ProductionMovement (1..N). Mouvements intrant/produit; conservation selon modèle.
- ProductDefinition (1) — quantifie — ProductionMovement (0..N). Unités compatibles.
- ProductDefinition (0..1) — objet — Market (0..N). Marché du travail peut utiliser autre unité.
## Dispositions initiales
- EE.Enterprise: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EE.Inventory: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EE.ProductionBatch: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EE.EmploymentContract: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EE.WageObligation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

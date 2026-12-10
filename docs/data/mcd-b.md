# MCD-B — Économie
Brouillon conceptuel, source cdae9b03854fdab2f3eb320610468779f3927234. Realms PF, MM, EE, BM, IP, DT. ledger unique, crédits/obligations, quantités, contrats, réception, devises

## Concepts propriétaires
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
- **Market** (MM) — Marché par type, territoire et unité. Identité : worldId + marketId. Attributs conceptuels : kind, unit, status.
- **Order** (MM) — Offre ou demande admissible, référence acteur. Identité : worldId + orderId. Attributs conceptuels : side, quantity, unit, period.
- **ClearingResult** (MM) — Résolution versionnée d'une période. Identité : worldId + clearingId. Attributs conceptuels : period, modelVersion, status.
- **PriceObservation** (MM) — Prix observé et période. Identité : worldId + priceObservationId. Attributs conceptuels : value, unit, currency.
- **EconomicIndicator** (MM) — Mesure publiée avec provenance, pas solde autoritatif. Identité : worldId + indicatorId + period + version. Attributs conceptuels : value, unit, modelVersion, quality.
- **PolicyImpact** (MM) — Effet local attribué et modélisé. Identité : worldId + impactId. Attributs conceptuels : unit, period, value, modelVersion.
- **MarketAllocation** (MM) — Allocation réservée, règlement et livraison distincts. Identité : worldId + allocationId. Attributs conceptuels : quantity, status.
- **Enterprise** (EE) — Unité productive autonome. Identité : worldId + enterpriseId. Attributs conceptuels : kind, status, territoryRef.
- **Inventory** (EE) — Stock par produit/unité. Identité : worldId + enterpriseId + itemId. Attributs conceptuels : quantity, unit.
- **ProductionBatch** (EE) — Consommation d'intrants et production. Identité : worldId + batchId. Attributs conceptuels : period, status.
- **EmploymentContract** (EE) — Contrat de travail et effectif représenté. Identité : worldId + employmentId. Attributs conceptuels : validInterval, status, weight.
- **WageObligation** (EE) — Obligation salariale source, référence obligation PF. Identité : worldId + wageId. Attributs conceptuels : period, amount, currency.
- **Bank** (BM) — Institution financière du régime simulé. Identité : worldId + bankId. Attributs conceptuels : status, regimeRef.
- **CreditContract** (BM) — Contrat financier et passif/actif rapproché. Identité : worldId + creditId. Attributs conceptuels : termsRef, status, currency.
- **MonetaryPolicy** (BM) — Paramètres monétaires applicables. Identité : worldId + monetaryPolicyId + version. Attributs conceptuels : validInterval, ruleRef.
- **SettlementInstruction** (BM) — Instruction de règlement au ledger PF. Identité : worldId + instructionId. Attributs conceptuels : status, obligationRef.
- **PublicAsset** (IP) — Équipement public physique. Identité : worldId + assetId. Attributs conceptuels : kind, condition, territoryRef.
- **PublicService** (IP) — Service et capacité issue des actifs. Identité : worldId + serviceId. Attributs conceptuels : kind, capacityUnit.
- **DemandEstimate** (IP) — Estimation datée du besoin. Identité : worldId + estimateId. Attributs conceptuels : quantity, unit, period.
- **InfrastructureProject** (IP) — Projet physique, autorisation et état. Identité : worldId + projectId. Attributs conceptuels : status, actRef.
- **DeliveryMilestone** (IP) — Jalon de réception avec preuve. Identité : worldId + milestoneId. Attributs conceptuels : status, verifiedAt.
- **StateRelation** (DT) — Relation orientée entre États simulés. Identité : worldId + relationId. Attributs conceptuels : status, validInterval.
- **Treaty** (DT) — Texte et conditions d'effet. Identité : worldId + treatyId + version. Attributs conceptuels : status, effectiveAt.
- **Ratification** (DT) — Décision par autorité compétente. Identité : worldId + ratificationId. Attributs conceptuels : status, decidedAt.
- **CrossBorderContract** (DT) — Obligations de flux externes. Identité : worldId + contractId. Attributs conceptuels : status, termsRef.
- **InternationalOrganization** (DT) — Organisation interétatique et statuts. Identité : worldId + organizationId. Attributs conceptuels : statuteVersion, status.

## Associations internes
- Account (1) — reçoit — Posting (0..N). Un registre de soldes PF; devise compatible.
- JournalEntry (1) — décompose — Posting (2..N). Équilibre par devise, pas de suppression.
- Appropriation (1) — réserve — Commitment (0..N). Disponible = autorisé - payé net - restant engagé.
- Commitment (0..1) — couvre — FinancialObligation (0..N). Obligation privée/fiscale peut ne pas avoir crédit public.
- FinancialObligation (1) — règle — PaymentAllocation (0..N). Rapprochement unique et partiels contrôlés.
- JournalEntry (1) — justifie — PaymentAllocation (0..N). Règlement rapproché, pas livraison implicite.
- TaxAssessment (1) — génère — FinancialObligation (0..1). Une obligation source stable; détail échéances à qualifier.
- PublicDebt (1) — échéance — FinancialObligation (0..N). Principal et intérêts distincts.
- ProcurementContract (1) — engendre — FinancialObligation (0..N). Contrat distinct d'engagement/paiement.
- Market (1) — reçoit — Order (0..N). Offre/demande et unité.
- Market (1) — résout — ClearingResult (0..N). Période et version de modèle.
- ClearingResult (1) — alloue — MarketAllocation (0..N). Quantités bornées.
- Order (1) — source offre — MarketAllocation (0..N). Réservation chez propriétaire.
- Order (1) — source demande — MarketAllocation (0..N). Confirmation après règlement/livraison.
- MarketAllocation (0..1) — règlement — FinancialObligation (0..N). Quantité et argent distincts.
- Market (1) — observe — PriceObservation (0..N). Prix, unité et période.
- Enterprise (1) — détient — Inventory (0..N). Stock non négatif par produit.
- Enterprise (1) — produit — ProductionBatch (0..N). Intrants et quantités.
- Enterprise (1) — emploie — EmploymentContract (0..N). Contrat et effectifs rapprochés.
- EmploymentContract (1) — rémunère — WageObligation (0..N). Période, montant et obligation PF.
- WageObligation (1) — rapproche — FinancialObligation (0..1). Pas de deuxième mouvement monétaire.
- Bank (1) — contracte — CreditContract (0..N). Régime et bilan.
- CreditContract (1) — ordonne — SettlementInstruction (0..N). Instruction distincte de règlement effectif.
- SettlementInstruction (0..1) — référence — FinancialObligation (0..N). Ledger PF autoritatif.
- PublicService (0..N) — s'appuie sur — PublicAsset (0..N). Allocation de capacité à qualifier.
- PublicService (1) — estime — DemandEstimate (0..N). Besoin daté.
- InfrastructureProject (1) — livre — DeliveryMilestone (1..N). Réception vérifiée avant effet physique.
- InfrastructureProject (0..N) — crée ou rénove — PublicAsset (0..N). Relation physique distincte du coût.
- InfrastructureProject (0..1) — finance contrat — ProcurementContract (0..N). Projet et procédure.
- Treaty (1) — requiert — Ratification (0..N). Conditions cumulatives selon traité.
- Treaty (0..1) — encadre — CrossBorderContract (0..N). Contrat peut avoir autre fondement.

## Références externes (ne pas répliquer les entités)
- EnactedAct (1) — autorise — Appropriation (0..N). Crédit distinct de trésorerie.
- Task (0..1) — référence — Commitment (0..N). PF propriétaire, PA rapproche.
- CampaignActivity (0..1) — coût facultatif — FinancialObligation (0..N). Pas d'argent obligatoire dans tranche; fonds séparés.
- WorldCountry (1) — mesure — EconomicIndicator (0..N). Provenance et agrégat versionnés.
- DomainFact (0..N) — explique — PolicyImpact (0..N). Causes multiples et hypothèses distinguées.
- Household (0..1) — représente anonyme — EmploymentContract (0..N). Alternative nommé Character, sans double comptage.
- Character (0..1) — emploie nommé — EmploymentContract (0..N). Exclusivité de représentation à qualifier.
- WorldCountry (1) — applique — MonetaryPolicy (0..N). Version et intervalle.
- WorldCountry (1) — État source — StateRelation (0..N). Relation orientée entre États distincts.
- WorldCountry (1) — État cible — StateRelation (0..N). Pas de relation à soi-même.
- WorldCountry (1) — décide — Ratification (0..N). Autorité et procédure qualifiées.
- Treaty (0..N) — parties — WorldCountry (0..N). Signataires, adhésion et temporalité à préciser.
- InternationalOrganization (0..N) — membres — WorldCountry (0..N). Statuts et validité.
- Incident (0..N) — affecte — PublicAsset (0..N). IP décide effet réel, pas EC directement.

Voir mcd-global.md, mcd-model.json et règles communes. Cardinalités non ratifiées.

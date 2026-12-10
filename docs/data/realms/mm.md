# MM — Macroeconomics & Markets v0.2
## Concepts
- **Market** (MM) — Marché par type, territoire et unité. Identité : worldId + marketId. Attributs : kind, unit, status.
- **Order** (MM) — Offre ou demande admissible, référence acteur. Identité : worldId + orderId. Attributs : side, quantity, unit, period.
- **ClearingResult** (MM) — Résolution versionnée d'une période. Identité : worldId + clearingId. Attributs : period, modelVersion, status.
- **PriceObservation** (MM) — Prix observé et période. Identité : worldId + priceObservationId. Attributs : value, unit, currency.
- **EconomicIndicator** (MM) — Mesure publiée avec provenance, pas solde autoritatif. Identité : worldId + indicatorId + period + version. Attributs : value, unit, modelVersion, quality.
- **PolicyImpact** (MM) — Effet local attribué et modélisé. Identité : worldId + impactId. Attributs : unit, period, value, modelVersion.
- **MarketAllocation** (MM) — Allocation réservée, règlement et livraison distincts. Identité : worldId + allocationId. Attributs : quantity, status.
- **AllocationDelivery** (MM) — Preuve de livraison ou exécution d'une allocation, distincte du règlement PF. Identité : worldId + deliveryId. Attributs : quantity, unit, status, effectiveAt.
## Associations
- Market (1) — reçoit — Order (0..N). Offre/demande et unité.
- Market (1) — résout — ClearingResult (0..N). Période et version de modèle.
- ClearingResult (1) — alloue — MarketAllocation (0..N). Quantités bornées.
- Order (1) — source offre — MarketAllocation (0..N). Réservation chez propriétaire.
- Order (1) — source demande — MarketAllocation (0..N). Confirmation après règlement/livraison.
- MarketAllocation (0..1) — règlement — FinancialObligation (0..N). Quantité et argent distincts.
- Market (1) — observe — PriceObservation (0..N). Prix, unité et période.
- WorldCountry (1) — mesure — EconomicIndicator (0..N). Provenance et agrégat versionnés.
- DomainFact (0..N) — explique — PolicyImpact (0..N). Causes multiples et hypothèses distinguées.
- ProductDefinition (0..1) — objet — Market (0..N). Marché du travail peut utiliser autre unité.
- MarketAllocation (1) — confirme — AllocationDelivery (0..N). Quantités livrées cumulées bornées par allocation.
## Dispositions initiales
- MM.Market: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.Order: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.ClearingResult: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.PriceObservation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.EconomicIndicator: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.PolicyImpact: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

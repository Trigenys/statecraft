# MM — Macroeconomics & Markets
MCD candidat, propriétaire logique MM.

- **Market** (MM) — Marché par type, territoire et unité. Identité : worldId + marketId. Attributs conceptuels : kind, unit, status.
- **Order** (MM) — Offre ou demande admissible, référence acteur. Identité : worldId + orderId. Attributs conceptuels : side, quantity, unit, period.
- **ClearingResult** (MM) — Résolution versionnée d'une période. Identité : worldId + clearingId. Attributs conceptuels : period, modelVersion, status.
- **PriceObservation** (MM) — Prix observé et période. Identité : worldId + priceObservationId. Attributs conceptuels : value, unit, currency.
- **EconomicIndicator** (MM) — Mesure publiée avec provenance, pas solde autoritatif. Identité : worldId + indicatorId + period + version. Attributs conceptuels : value, unit, modelVersion, quality.
- **PolicyImpact** (MM) — Effet local attribué et modélisé. Identité : worldId + impactId. Attributs conceptuels : unit, period, value, modelVersion.
- **MarketAllocation** (MM) — Allocation réservée, règlement et livraison distincts. Identité : worldId + allocationId. Attributs conceptuels : quantity, status.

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

## Concepts initiaux
- MM.Market: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.Order: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.ClearingResult: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.PriceObservation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.EconomicIndicator: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MM.PolicyImpact: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

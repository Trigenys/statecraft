# IP — Infrastructure & Public Services v0.2
## Concepts
- **PublicAsset** (IP) — Équipement public physique. Identité : worldId + assetId. Attributs : kind, condition, territoryRef.
- **PublicService** (IP) — Service et capacité issue des actifs. Identité : worldId + serviceId. Attributs : kind, capacityUnit.
- **DemandEstimate** (IP) — Estimation datée du besoin. Identité : worldId + estimateId. Attributs : quantity, unit, period.
- **InfrastructureProject** (IP) — Projet physique, autorisation et état. Identité : worldId + projectId. Attributs : status, actRef.
- **DeliveryMilestone** (IP) — Jalon de réception avec preuve. Identité : worldId + milestoneId. Attributs : status, verifiedAt.
- **AssetCapacityContribution** (IP) — Part de capacité d'un actif allouée à un service, datée et bornée. Identité : worldId + contributionId. Attributs : capacity, unit, validInterval.
- **AssetIncidentImpact** (IP) — Impact physique décidé par IP sur actif, attribué à incident et modèle. Identité : worldId + impactId. Attributs : delta, unit, effectiveAt, modelVersion.
## Associations
- PublicService (0..N) — s'appuie sur — PublicAsset (0..N). Allocation de capacité à qualifier. Relation dérivée; ne pas persister en parallèle. [Dérivée via MC-AssetCapacityContribution]
- PublicService (1) — estime — DemandEstimate (0..N). Besoin daté.
- InfrastructureProject (1) — livre — DeliveryMilestone (0..N). Projet brouillon sans jalon possible; projet autorisé nécessite au moins un jalon de réception.
- InfrastructureProject (0..N) — crée ou rénove — PublicAsset (0..N). Relation physique distincte du coût.
- InfrastructureProject (0..1) — finance contrat — ProcurementContract (0..N). Projet et procédure.
- Incident (0..N) — affecte — PublicAsset (0..N). IP décide effet réel, pas EC directement. Relation dérivée; ne pas persister en parallèle. [Dérivée via MC-AssetIncidentImpact]
- PublicService (1) — agrège — AssetCapacityContribution (0..N). Capacité dérivée des contributions admissibles.
- PublicAsset (1) — contribue — AssetCapacityContribution (0..N). Allocation totale bornée par capacité physique.
- PublicAsset (1) — subit — AssetIncidentImpact (0..N). IP seul confirme l'impact.
- Incident (1) — explique — AssetIncidentImpact (0..N). Lien causal versionné; impact non automatique.
## Dispositions initiales
- IP.PublicAsset: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- IP.ServiceCapacity: VALUE — Capacité dérivée des actifs et état physique; valeur datée.
- IP.DemandEstimate: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- IP.InfrastructureProject: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- IP.DeliveryMilestone: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

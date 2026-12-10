# IP — Infrastructure & Public Services
MCD candidat, propriétaire logique IP.

- **PublicAsset** (IP) — Équipement public physique. Identité : worldId + assetId. Attributs conceptuels : kind, condition, territoryRef.
- **PublicService** (IP) — Service et capacité issue des actifs. Identité : worldId + serviceId. Attributs conceptuels : kind, capacityUnit.
- **DemandEstimate** (IP) — Estimation datée du besoin. Identité : worldId + estimateId. Attributs conceptuels : quantity, unit, period.
- **InfrastructureProject** (IP) — Projet physique, autorisation et état. Identité : worldId + projectId. Attributs conceptuels : status, actRef.
- **DeliveryMilestone** (IP) — Jalon de réception avec preuve. Identité : worldId + milestoneId. Attributs conceptuels : status, verifiedAt.

## Associations
- PublicService (0..N) — s'appuie sur — PublicAsset (0..N). Allocation de capacité à qualifier.
- PublicService (1) — estime — DemandEstimate (0..N). Besoin daté.
- InfrastructureProject (1) — livre — DeliveryMilestone (1..N). Réception vérifiée avant effet physique.
- InfrastructureProject (0..N) — crée ou rénove — PublicAsset (0..N). Relation physique distincte du coût.
- InfrastructureProject (0..1) — finance contrat — ProcurementContract (0..N). Projet et procédure.
- Incident (0..N) — affecte — PublicAsset (0..N). IP décide effet réel, pas EC directement.

## Concepts initiaux
- IP.PublicAsset: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- IP.ServiceCapacity: VALUE — Capacité dérivée des actifs et état physique; valeur datée.
- IP.DemandEstimate: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- IP.InfrastructureProject: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- IP.DeliveryMilestone: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

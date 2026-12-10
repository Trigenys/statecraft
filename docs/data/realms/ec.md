# EC — Environment & Crisis
MCD candidat, propriétaire logique EC.

- **Incident** (EC) — Occurrence exogène sourcée. Identité : worldId + incidentId. Attributs conceptuels : kind, severity, occurredAt.
- **Hazard** (EC) — Danger et modèle de survenance. Identité : worldId + hazardId + version. Attributs conceptuels : modelVersion, exposureRef.
- **CrisisState** (EC) — Évolution d'une crise. Identité : worldId + crisisId. Attributs conceptuels : status, period.
- **ResponseNeed** (EC) — Besoin de réponse identifié. Identité : worldId + needId. Attributs conceptuels : kind, quantity, unit, deadline.

## Associations
- Hazard (0..1) — survient — Incident (0..N). Occurrence exogène et flux indépendant.
- Incident (0..N) — contribue — CrisisState (0..N). Une crise peut agréger plusieurs incidents.
- CrisisState (0..1) — nécessite — ResponseNeed (0..N). Besoins indépendants de récit.
- Incident (0..1) — déclenche — ResponseNeed (0..N). Référence crise ou incident selon cause.
- Incident (0..N) — affecte — PublicAsset (0..N). IP décide effet réel, pas EC directement.

## Concepts initiaux
- EC.Incident: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EC.Hazard: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EC.CrisisState: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EC.ResponseNeed: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

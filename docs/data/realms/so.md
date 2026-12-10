# SO — Social Organizations v0.2
## Concepts
- **Organization** (SO) — Organisation collective non partisane. Identité : worldId + organizationId. Attributs : kind, status.
- **CollectiveDemand** (SO) — Demande attribuée et échéance. Identité : worldId + demandId. Attributs : status, expiresAt.
- **OrganizationDecision** (SO) — Décision interne et action collective. Identité : worldId + decisionId. Attributs : kind, status, decidedAt.
- **OrganizationMembership** (SO) — Adhésion temporelle à association. Identité : worldId + organizationId + characterId + periodId. Attributs : validInterval, status.
## Associations
- Organization (1) — admet — OrganizationMembership (0..N). Association non partisane.
- Character (1) — participe — OrganizationMembership (0..N). Mandats et groupes distincts.
- Organization (1) — décide — OrganizationDecision (0..N). Autonomie.
- Organization (1) — soumet — CollectiveDemand (0..N). Demande et statut.
## Dispositions initiales
- SO.Organization: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SO.MembershipRef: REFERENCE — Association temporelle, identité source conservée.
- SO.CollectiveDemand: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SO.OrganizationDecision: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

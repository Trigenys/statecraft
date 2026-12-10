# SO — Social Organizations
MCD candidat, propriétaire logique SO.

- **Organization** (SO) — Organisation collective non partisane. Identité : worldId + organizationId. Attributs conceptuels : kind, status.
- **CollectiveDemand** (SO) — Demande attribuée et échéance. Identité : worldId + demandId. Attributs conceptuels : status, expiresAt.
- **OrganizationDecision** (SO) — Décision interne et action collective. Identité : worldId + decisionId. Attributs conceptuels : kind, status, decidedAt.
- **OrganizationMembership** (SO) — Adhésion temporelle à association. Identité : worldId + organizationId + characterId + periodId. Attributs conceptuels : validInterval, status.

## Associations
- Organization (1) — admet — OrganizationMembership (0..N). Association non partisane.
- Character (1) — participe — OrganizationMembership (0..N). Mandats et groupes distincts.
- Organization (1) — décide — OrganizationDecision (0..N). Autonomie.
- Organization (1) — soumet — CollectiveDemand (0..N). Demande et statut.

## Concepts initiaux
- SO.Organization: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SO.MembershipRef: REFERENCE — Association temporelle, identité source conservée.
- SO.CollectiveDemand: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SO.OrganizationDecision: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

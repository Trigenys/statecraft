# DT — Diplomacy & Trade
MCD candidat, propriétaire logique DT.

- **StateRelation** (DT) — Relation orientée entre États simulés. Identité : worldId + relationId. Attributs conceptuels : status, validInterval.
- **Treaty** (DT) — Texte et conditions d'effet. Identité : worldId + treatyId + version. Attributs conceptuels : status, effectiveAt.
- **Ratification** (DT) — Décision par autorité compétente. Identité : worldId + ratificationId. Attributs conceptuels : status, decidedAt.
- **CrossBorderContract** (DT) — Obligations de flux externes. Identité : worldId + contractId. Attributs conceptuels : status, termsRef.
- **InternationalOrganization** (DT) — Organisation interétatique et statuts. Identité : worldId + organizationId. Attributs conceptuels : statuteVersion, status.

## Associations
- WorldCountry (1) — État source — StateRelation (0..N). Relation orientée entre États distincts.
- WorldCountry (1) — État cible — StateRelation (0..N). Pas de relation à soi-même.
- Treaty (1) — requiert — Ratification (0..N). Conditions cumulatives selon traité.
- WorldCountry (1) — décide — Ratification (0..N). Autorité et procédure qualifiées.
- Treaty (0..N) — parties — WorldCountry (0..N). Signataires, adhésion et temporalité à préciser.
- Treaty (0..1) — encadre — CrossBorderContract (0..N). Contrat peut avoir autre fondement.
- InternationalOrganization (0..N) — membres — WorldCountry (0..N). Statuts et validité.

## Concepts initiaux
- DT.StateRelation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- DT.Treaty: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- DT.Ratification: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- DT.CrossBorderContract: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- DT.InternationalOrganization: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

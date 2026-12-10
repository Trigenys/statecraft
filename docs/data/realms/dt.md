# DT — Diplomacy & Trade v0.2
## Concepts
- **StateRelation** (DT) — Relation orientée entre États simulés. Identité : worldId + relationId. Attributs : status, validInterval.
- **Treaty** (DT) — Texte et conditions d'effet. Identité : worldId + treatyId + version. Attributs : status, effectiveAt.
- **Ratification** (DT) — Décision par autorité compétente. Identité : worldId + ratificationId. Attributs : status, decidedAt.
- **CrossBorderContract** (DT) — Obligations de flux externes. Identité : worldId + contractId. Attributs : status, termsRef.
- **InternationalOrganization** (DT) — Organisation interétatique et statuts. Identité : worldId + organizationId. Attributs : statuteVersion, status.
- **TreatyParty** (DT) — Participation temporelle à une version de traité. Identité : worldId + treatyId + version + countryInstanceId. Attributs : status, validInterval.
- **InternationalMembership** (DT) — Adhésion temporelle à organisation internationale. Identité : worldId + membershipId. Attributs : status, validInterval.
## Associations
- WorldCountry (1) — État source — StateRelation (0..N). Relation orientée entre États distincts.
- WorldCountry (1) — État cible — StateRelation (0..N). Pas de relation à soi-même.
- Treaty (1) — requiert — Ratification (0..N). Ratification se rapporte à une version déterminée du traité; aucune propagation automatique à nouvelle version.
- WorldCountry (1) — décide — Ratification (0..N). Autorité et procédure qualifiées.
- Treaty (0..N) — parties — WorldCountry (0..N). Signataires, adhésion et temporalité à préciser. Relation dérivée; ne pas persister en parallèle. [Dérivée via MC-TreatyParty]
- Treaty (0..1) — encadre — CrossBorderContract (0..N). Contrat peut avoir autre fondement.
- InternationalOrganization (0..N) — membres — WorldCountry (0..N). Statuts et validité. Relation dérivée; ne pas persister en parallèle. [Dérivée via MC-InternationalMembership]
- Treaty (1) — définit — TreatyParty (0..N). Version et statut de participation.
- WorldCountry (1) — participe — TreatyParty (0..N). Entrée/sortie selon règle.
- InternationalOrganization (1) — admet — InternationalMembership (0..N). Adhésion versionnée.
- WorldCountry (1) — adhère — InternationalMembership (0..N). État simulé du même monde.
## Dispositions initiales
- DT.StateRelation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- DT.Treaty: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- DT.Ratification: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- DT.CrossBorderContract: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- DT.InternationalOrganization: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.

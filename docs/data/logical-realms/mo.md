# MO — modèle logique candidat v0.7

## publication
PK: world_id, publication_id

- `world_id` : ID / REQUIRED — MC-Publication.worldId
- `publication_id` : ID / REQUIRED — MC-Publication.publicationId
- `published_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Publication.publishedAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"DC-03/RG-05"}
- `visibility` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Publication.visibility ; {"values":["PUBLIC","RESTRICTED"],"source":"DC-03/RG-05; classification only","qualification":"logical candidate vocabulary; owner ratification pending"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## information_claim
PK: world_id, claim_id

- `world_id` : ID / REQUIRED — MC-InformationClaim.worldId
- `claim_id` : ID / REQUIRED — MC-InformationClaim.claimId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-InformationClaim.kind ; {"values":["REPORT","ASSERTION"],"rule":"DC-03; candidate presentation categories, not truth status","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `confidence` : EXACT_NUMBER / CONDITIONAL_CANDIDATE — MC-InformationClaim.confidence ; {"rule":"Exact normalized confidence [0,1] if assessed; absent means unknown, not zero or truth","source":"DC-03/RG-05; candidate representation"}
- `source_ref` : TAGGED_VALUE_CONTRACT / REQUIRED_CANDIDATE — MC-InformationClaim.sourceRef ; {"schema":"CLAIM_PROVENANCE_V1","variants":[{"kind":"FACT","required":["fact_id"]},{"kind":"UNVERIFIED_ASSERTION","required":["source_label"]},{"kind":"UNKNOWN","required":[]}],"rule":"FACT resolves exact world fact with visibility check; provenance never converts assertion into fact; source_label not an actor identity FACT.fact_id is a projection of source_fact_id; do not persist a second copy."}
- `publication_123_publication_id` : ID / OPTIONAL_GROUP — MA-123
- `source_fact_id` : ID / OPTIONAL_GROUP — DC-03

- FK MA-123: (world_id, publication_123_publication_id) → publication(world_id, publication_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK D03-REF-claim-fact: (world_id, source_fact_id) → domain_fact(world_id, fact_id) optionnelle

- Contrainte candidate : FACT provenance iff source_fact_id present; UNKNOWN and UNVERIFIED_ASSERTION do not point to canonical fact; no hidden fact disclosure

## access_grant
PK: world_id, grant_id

- `world_id` : ID / REQUIRED — MC-AccessGrant.worldId
- `grant_id` : ID / REQUIRED — MC-AccessGrant.grantId
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-AccessGrant.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-AccessGrant.validInterval
- `scope` : TAGGED_VALUE_CONTRACT / REQUIRED_CANDIDATE — MC-AccessGrant.scope ; {"schema":"CLAIM_ACCESS_V1","variants":[{"kind":"READ_CLAIM","required":[]}],"rule":"Access only to linked claim and named recipient during applicable interval; no transitive grant, deny by default; additional scope extension requires owner review","source":"DC-03/RG-05/23"}
- `information_claim_124_claim_id` : ID / REQUIRED — MA-124
- `information_recipient_181_recipient_id` : ID / REQUIRED — MA-181

- FK MA-124: (world_id, information_claim_124_claim_id) → information_claim(world_id, claim_id) requise
- FK MA-181: (world_id, information_recipient_181_recipient_id) → information_recipient(world_id, recipient_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## information_recipient
PK: world_id, recipient_id

- `world_id` : ID / REQUIRED — MC-InformationRecipient.worldId
- `recipient_id` : ID / REQUIRED — MC-InformationRecipient.recipientId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-InformationRecipient.kind ; {"values":["CHARACTER","ORGANIZATION","COHORT","OFFICE_DEFINITION"],"rule":"Only existing typed alternatives supported; extension requires explicit owner review; no fallback owner","source":"RG-19/23","qualification":"candidate current supported subset"}
- `alt_character_character_id` : ID / OPTIONAL_GROUP — MC-InformationRecipient.subjectRef:character
- `alt_organization_organization_id` : ID / OPTIONAL_GROUP — MC-InformationRecipient.subjectRef:organization
- `alt_cohort_cohort_id` : ID / OPTIONAL_GROUP — MC-InformationRecipient.subjectRef:cohort
- `alt_office_definition_office_id` : ID / OPTIONAL_GROUP — MC-InformationRecipient.subjectRef:office_definition
- `alt_office_definition_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-InformationRecipient.subjectRef:office_definition

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-InformationRecipient.subjectRef:character: (world_id, alt_character_character_id) → character(world_id, character_id) optionnelle
- FK MC-InformationRecipient.subjectRef:organization: (world_id, alt_organization_organization_id) → organization(world_id, organization_id) optionnelle
- FK MC-InformationRecipient.subjectRef:cohort: (world_id, alt_cohort_cohort_id) → cohort(world_id, cohort_id) optionnelle
- FK MC-InformationRecipient.subjectRef:office_definition: (world_id, alt_office_definition_office_id, alt_office_definition_version) → office_definition(world_id, office_id, version) optionnelle
- Unique (world_id, alt_character_character_id) — kind = CHARACTER ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Unique (world_id, alt_organization_organization_id) — kind = ORGANIZATION ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Unique (world_id, alt_cohort_cohort_id) — kind = COHORT ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Unique (world_id, alt_office_definition_office_id, alt_office_definition_version) — kind = OFFICE_DEFINITION ; RG-16/19/23 canonical wrapper for exact typed owner/recipient
- Contrainte candidate : Exactly one typed alternative; canonical wrapper unique per source; current authorization still checked

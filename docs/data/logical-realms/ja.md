# JA — modèle logique candidat v0.7

## case_file
PK: world_id, review_id

- `world_id` : ID / REQUIRED — MC-CaseFile.worldId
- `review_id` : ID / REQUIRED — MC-CaseFile.reviewId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-CaseFile.kind
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-CaseFile.status
- `filed_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-CaseFile.filedAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"MC-CaseFile"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## audit_finding
PK: world_id, finding_id

- `world_id` : ID / REQUIRED — MC-AuditFinding.worldId
- `finding_id` : ID / REQUIRED — MC-AuditFinding.findingId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-AuditFinding.status
- `recorded_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-AuditFinding.recordedAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `case_file_082_review_id` : ID / REQUIRED — MA-082

- FK MA-082: (world_id, case_file_082_review_id) → case_file(world_id, review_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## judgment
PK: world_id, judgment_id, version

- `world_id` : ID / REQUIRED — MC-Judgment.worldId
- `judgment_id` : ID / REQUIRED — MC-Judgment.judgmentId
- `version` : VERSION_TOKEN / REQUIRED — MC-Judgment.version
- `effective_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-Judgment.effectiveAt ; {"rule":"Present when judgment has legally defined enforceability; remedy cannot precede enforceability","source":"RG-14","representation":"nonnegative exact logical instant"}
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Judgment.status
- `case_file_083_review_id` : ID / REQUIRED — MA-083

- FK MA-083: (world_id, case_file_083_review_id) → case_file(world_id, review_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## remedy
PK: world_id, remedy_id

- `world_id` : ID / REQUIRED — MC-Remedy.worldId
- `remedy_id` : ID / REQUIRED — MC-Remedy.remedyId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-Remedy.kind
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Remedy.status
- `effective_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-Remedy.effectiveAt ; {"rule":"Present when ordered remedy becomes effective; owner application remains distinct","source":"RG-14","representation":"nonnegative exact logical instant"}
- `judgment_084_judgment_id` : ID / REQUIRED — MA-084
- `judgment_084_version` : VERSION_TOKEN / REQUIRED — MA-084

- FK MA-084: (world_id, judgment_084_judgment_id, judgment_084_version) → judgment(world_id, judgment_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## interest_disclosure
PK: world_id, disclosure_id

- `world_id` : ID / REQUIRED — MC-InterestDisclosure.worldId
- `disclosure_id` : ID / REQUIRED — MC-InterestDisclosure.disclosureId
- `submitted_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-InterestDisclosure.submittedAt ; {"rule":"Required for persisted disclosure submission; draft separate","source":"MC-InterestDisclosure","representation":"nonnegative exact logical instant"}
- `visibility` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-InterestDisclosure.visibility ; {"values":["PUBLIC","RESTRICTED"],"rule":"DC-03; disclosure policy and actual rights owner-specific","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-InterestDisclosure.status
- `character_085_character_id` : ID / REQUIRED — MA-085

- FK MA-085: (world_id, character_085_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



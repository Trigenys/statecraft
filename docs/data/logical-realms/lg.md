# LG — modèle logique candidat v0.4

## assembly
PK: world_id, assembly_id

- `world_id` : ID / REQUIRED — MC-Assembly.worldId
- `assembly_id` : ID / REQUIRED — MC-Assembly.assemblyId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-Assembly.kind
- `jurisdiction_064_jurisdiction_id` : ID / REQUIRED — MA-064

- FK MA-064: (world_id, jurisdiction_064_jurisdiction_id) → jurisdiction(world_id, jurisdiction_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## session
PK: world_id, session_id

- `world_id` : ID / REQUIRED — MC-Session.worldId
- `session_id` : ID / REQUIRED — MC-Session.sessionId
- `opens_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-Session.opensAt
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Session.status
- `quorum_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-Session.quorumRef
- `assembly_065_assembly_id` : ID / REQUIRED — MA-065

- FK MA-065: (world_id, assembly_065_assembly_id) → assembly(world_id, assembly_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## bill
PK: world_id, bill_id, version

- `world_id` : ID / REQUIRED — MC-Bill.worldId
- `bill_id` : ID / REQUIRED — MC-Bill.billId
- `version` : VERSION_TOKEN / REQUIRED — MC-Bill.version
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Bill.status
- `submitted_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-Bill.submittedAt

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## amendment
PK: world_id, amendment_id

- `world_id` : ID / REQUIRED — MC-Amendment.worldId
- `amendment_id` : ID / REQUIRED — MC-Amendment.amendmentId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Amendment.status
- `proposed_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-Amendment.proposedAt
- `bill_067_bill_id` : ID / REQUIRED — MA-067
- `bill_067_version` : VERSION_TOKEN / REQUIRED — MA-067

- FK MA-067: (world_id, bill_067_bill_id, bill_067_version) → bill(world_id, bill_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## vote
PK: world_id, vote_id

- `world_id` : ID / REQUIRED — MC-Vote.worldId
- `vote_id` : ID / REQUIRED — MC-Vote.voteId
- `choice` : DOMAIN_CODE / TO_QUALIFY — MC-Vote.choice
- `cast_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Vote.castAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `session_068_session_id` : ID / REQUIRED — MA-068
- `mandate_mandate_id` : ID / REQUIRED — MA-069
- `vote_subject_166_subject_id` : ID / REQUIRED — MA-166
- `vote_subject_166_version` : VERSION_TOKEN / REQUIRED — MA-166
- `round_id` : ID / REQUIRED_CANDIDATE — D03-AUDIT
- `voter_character_id` : ID / REQUIRED — RG-18 ; {}

- FK MA-068: (world_id, session_068_session_id) → session(world_id, session_id) requise
- FK MA-069: (world_id, mandate_mandate_id, voter_character_id) → mandate(world_id, mandate_id, character_038_character_id) requise
- FK MA-166: (world_id, vote_subject_166_subject_id, vote_subject_166_version) → vote_subject(world_id, subject_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, voter_character_id, vote_subject_166_subject_id, vote_subject_166_version, round_id) — always ; RG-18 subject-scoped round; owner contract pending
- Contrainte candidate : RG-18 unique voter character / subject version / round (derive from mandate, not mandate id alone); validate owner at cast_at
- Contrainte candidate : Mandate validity and authority at cast_at; round scoped to subject version

## enacted_act
PK: world_id, act_id, version

- `world_id` : ID / REQUIRED — MC-EnactedAct.worldId
- `act_id` : ID / REQUIRED — MC-EnactedAct.actId
- `version` : VERSION_TOKEN / REQUIRED — MC-EnactedAct.version
- `adopted_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-EnactedAct.adoptedAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"SM-05/RG-07"}
- `effective_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-EnactedAct.effectiveAt
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-EnactedAct.status
- `bill_071_bill_id` : ID / REQUIRED — MA-071
- `bill_071_version` : VERSION_TOKEN / REQUIRED — MA-071

- FK MA-071: (world_id, bill_071_bill_id, bill_071_version) → bill(world_id, bill_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## government_composition
PK: world_id, formation_id, version

- `world_id` : ID / REQUIRED — MC-GovernmentComposition.worldId
- `formation_id` : ID / REQUIRED — MC-GovernmentComposition.formationId
- `version` : VERSION_TOKEN / REQUIRED — MC-GovernmentComposition.version
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-GovernmentComposition.status
- `effective_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-GovernmentComposition.effectiveAt

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## vote_subject
PK: world_id, subject_id, version

- `world_id` : ID / REQUIRED — MC-VoteSubject.worldId
- `subject_id` : ID / REQUIRED — MC-VoteSubject.subjectId
- `version` : VERSION_TOKEN / REQUIRED — MC-VoteSubject.version
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-VoteSubject.kind
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-VoteSubject.status
- `bill_167_bill_id` : ID / OPTIONAL_GROUP — MA-167
- `bill_167_version` : VERSION_TOKEN / OPTIONAL_GROUP — MA-167
- `amendment_168_amendment_id` : ID / OPTIONAL_GROUP — MA-168
- `government_composition_169_formation_id` : ID / OPTIONAL_GROUP — MA-169
- `government_composition_169_version` : VERSION_TOKEN / OPTIONAL_GROUP — MA-169
- `rule_version_rule_id` : ID / REQUIRED — MC-VoteSubject.ruleVersionRef
- `rule_version_version` : VERSION_TOKEN / REQUIRED — MC-VoteSubject.ruleVersionRef

- FK MA-167: (world_id, bill_167_bill_id, bill_167_version) → bill(world_id, bill_id, version) optionnelle
- FK MA-168: (world_id, amendment_168_amendment_id) → amendment(world_id, amendment_id) optionnelle
- FK MA-169: (world_id, government_composition_169_formation_id, government_composition_169_version) → government_composition(world_id, formation_id, version) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-VoteSubject.ruleVersionRef: (world_id, rule_version_rule_id, rule_version_version) → rule_version(world_id, rule_id, version) requise

- Contrainte candidate : Covered subject kinds require exactly one applicable source; unknown procedure remains qualification blocker

## link_ma_066_session_bill
PK: world_id, left_session_id, right_bill_id, right_version

- `world_id` : ID / REQUIRED — MA-066
- `left_session_id` : ID / REQUIRED — MA-066
- `right_bill_id` : ID / REQUIRED — MA-066
- `right_version` : VERSION_TOKEN / REQUIRED — MA-066

- FK MA-066: (world_id, left_session_id) → session(world_id, session_id) requise
- FK MA-066: (world_id, right_bill_id, right_version) → bill(world_id, bill_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



# LG — modèle logique candidat v0.8

## assembly
PK: world_id, assembly_id

- `world_id` : ID / REQUIRED — MC-Assembly.worldId
- `assembly_id` : ID / REQUIRED — MC-Assembly.assemblyId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Assembly.kind ; {"values":["LOCAL_COUNCIL"],"rule":"P07 V03 local council only; no assertion of real country composition","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `jurisdiction_064_jurisdiction_id` : ID / REQUIRED — MA-064

- FK MA-064: (world_id, jurisdiction_064_jurisdiction_id) → jurisdiction(world_id, jurisdiction_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## session
PK: world_id, session_id

- `world_id` : ID / REQUIRED — MC-Session.worldId
- `session_id` : ID / REQUIRED — MC-Session.sessionId
- `opens_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Session.opensAt ; {"rule":"Scheduled opening instant; actual opening separate committed fact","source":"ES-25","representation":"nonnegative exact logical instant"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Session.status ; {"values":["SCHEDULED","OPEN","CLOSED","CANCELLED"],"rule":"AG-LG01/ES-25; no vote outside admissible session","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `quorum_ref` : REFERENCE_PROJECTION / DERIVED_CANDIDATE — MC-Session.quorumRef ; {"target":"rule_version","columns":["world_id","quorum_rule_rule_id","quorum_rule_version"],"rule":"Versioned procedure applicable to assembly/session; not quorum tally"}
- `assembly_065_assembly_id` : ID / REQUIRED — MA-065
- `quorum_rule_rule_id` : ID / REQUIRED — D03-v0.6/session.quorum_ref
- `quorum_rule_version` : VERSION_TOKEN / REQUIRED — D03-v0.6/session.quorum_ref

- FK MA-065: (world_id, assembly_065_assembly_id) → assembly(world_id, assembly_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK D03-REF-session-quorum_ref: (world_id, quorum_rule_rule_id, quorum_rule_version) → rule_version(world_id, rule_id, version) requise



## bill
PK: world_id, bill_id, version

- `world_id` : ID / REQUIRED — MC-Bill.worldId
- `bill_id` : ID / REQUIRED — MC-Bill.billId
- `version` : VERSION_TOKEN / REQUIRED — MC-Bill.version
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Bill.status ; {"values":["DRAFT","SUBMITTED","DELIBERATION","ADOPTED","REJECTED","WITHDRAWN"],"source":"SM-05/LC-08/09; effect owned by enacted_act","transitions":[["DRAFT","SUBMITTED"],["SUBMITTED","DELIBERATION"],["DELIBERATION","DELIBERATION"],["DELIBERATION","ADOPTED"],["DELIBERATION","REJECTED"],["DELIBERATION","WITHDRAWN"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `submitted_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-Bill.submittedAt ; {"rule":"Absent in DRAFT; required after SUBMITTED and retained in subsequent revisions; actual submission occurrence","source":"SM-05","representation":"nonnegative exact logical instant"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : submitted_at required after DRAFT

## amendment
PK: world_id, amendment_id

- `world_id` : ID / REQUIRED — MC-Amendment.worldId
- `amendment_id` : ID / REQUIRED — MC-Amendment.amendmentId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Amendment.status ; {"values":["PROPOSED","ADOPTED","REJECTED","WITHDRAWN"],"rule":"LC-08/SM-05; result owner LG; no automatic law","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `proposed_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Amendment.proposedAt ; {"rule":"Required for persisted proposed amendment occurrence","source":"LC-08","representation":"nonnegative exact logical instant"}
- `bill_067_bill_id` : ID / REQUIRED — MA-067
- `bill_067_version` : VERSION_TOKEN / REQUIRED — MA-067

- FK MA-067: (world_id, bill_067_bill_id, bill_067_version) → bill(world_id, bill_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## vote
PK: world_id, vote_id

- `world_id` : ID / REQUIRED — MC-Vote.worldId
- `vote_id` : ID / REQUIRED — MC-Vote.voteId
- `choice` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Vote.choice ; {"values":["FOR","AGAINST","ABSTAIN"],"rule":"LG local deliberation only; not electoral ballot; procedure decides admissibility","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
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
- `effective_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-EnactedAct.effectiveAt ; {"rule":"Present once legally scheduled/effective; may differ from adoption; pack legal retroactivity remains owner rule","source":"SM-05/LC-10","representation":"nonnegative exact logical instant"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-EnactedAct.status ; {"values":["ADOPTED","EFFECTIVE"],"source":"SM-05/LC-10; repeal/suspension extension remains pack-owned","transitions":[["ADOPTED","EFFECTIVE"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `bill_071_bill_id` : ID / REQUIRED — MA-071
- `bill_071_version` : VERSION_TOKEN / REQUIRED — MA-071

- FK MA-071: (world_id, bill_071_bill_id, bill_071_version) → bill(world_id, bill_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## government_composition
PK: world_id, formation_id, version

- `world_id` : ID / REQUIRED — MC-GovernmentComposition.worldId
- `formation_id` : ID / REQUIRED — MC-GovernmentComposition.formationId
- `version` : VERSION_TOKEN / REQUIRED — MC-GovernmentComposition.version
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-GovernmentComposition.status ; {"values":["PROPOSED","AUTHORIZED","EFFECTIVE"],"rule":"ES-27; actual authority and effective date require applicable pack","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `effective_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-GovernmentComposition.effectiveAt ; {"rule":"Present once composition legally takes effect; no intrinsic mandate","source":"AG-LG03/RG-07","representation":"nonnegative exact logical instant"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## vote_subject
PK: world_id, subject_id, version

- `world_id` : ID / REQUIRED — MC-VoteSubject.worldId
- `subject_id` : ID / REQUIRED — MC-VoteSubject.subjectId
- `version` : VERSION_TOKEN / REQUIRED — MC-VoteSubject.version
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-VoteSubject.kind ; {"values":["BILL","AMENDMENT","GOVERNMENT_COMPOSITION"],"source":"MA-167/168/169 covered kinds only; additional procedures remain owner extension","qualification":"logical candidate vocabulary; owner ratification pending"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-VoteSubject.status ; {"values":["OPEN","CLOSED"],"rule":"RG-18; owner decides round eligibility","qualification":"Candidate internal vocabulary; owner ratification pending"}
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
- Contrainte candidate : One complete typed target matching covered kind; unsupported kinds cannot instantiate until owner extension

## link_ma_066_session_bill
PK: world_id, left_session_id, right_bill_id, right_version

- `world_id` : ID / REQUIRED — MA-066
- `left_session_id` : ID / REQUIRED — MA-066
- `right_bill_id` : ID / REQUIRED — MA-066
- `right_version` : VERSION_TOKEN / REQUIRED — MA-066

- FK MA-066: (world_id, left_session_id) → session(world_id, session_id) requise
- FK MA-066: (world_id, right_bill_id, right_version) → bill(world_id, bill_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



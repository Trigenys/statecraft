# CA — modèle logique candidat v0.8

## character
PK: world_id, character_id

- `world_id` : ID / REQUIRED — MC-Character.worldId
- `character_id` : ID / REQUIRED — MC-Character.characterId
- `origin` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Character.origin ; {"values":["CITIZEN","ACTIVIST","COMMUNITY_ACTOR"],"rule":"NEW-GAME/P07 V01: three fictional background presets proposed; no mandate or legal entitlement conferred; distinct from difficulty","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `traits` : PROFILE_PROJECTION / DERIVED_CANDIDATE — MC-Character.traits
- `life_status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Character.lifeStatus ; {"values":["ALIVE","DEAD"],"source":"DC-01 living named count; candidate no resurrection","qualification":"logical candidate vocabulary; owner ratification pending"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : Profile absent until detailed simulation activated; exactly five trait rows when activated

## goal
PK: world_id, goal_id

- `world_id` : ID / REQUIRED — MC-Goal.worldId
- `goal_id` : ID / REQUIRED — MC-Goal.goalId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Goal.kind ; {"values":["PUBLIC_SERVICE","POLITICAL_ENTRY","COMMUNITY_INTEREST"],"rule":"CA lab and P07; fictional priority goals; other motivations not yet supported","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Goal.status ; {"values":["ACTIVE","ACHIEVED","ABANDONED"],"rule":"AG-CA01; candidate goal lifecycle independent of mandate","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `priority` : SIGNED_INTEGER / REQUIRED_CANDIDATE — MC-Goal.priority ; {"rule":"integer; owner bounds pending","source":"D03 candidate intrinsic logical domain"}
- `character_022_character_id` : ID / REQUIRED — MA-022

- FK MA-022: (world_id, character_022_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## relationship
PK: world_id, observer_id, subject_id

- `world_id` : ID / REQUIRED — MC-Relationship.worldId
- `observer_id` : ID / REQUIRED — MC-Relationship.observerId
- `subject_id` : ID / REQUIRED — MC-Relationship.subjectId
- `created_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Relationship.createdAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `base_affinity` : BOUNDED_SCORE / REQUIRED_CANDIDATE — REL-01..08
- `base_trust` : BOUNDED_SCORE / REQUIRED_CANDIDATE — REL-01..08
- `base_competence_respect` : BOUNDED_SCORE / REQUIRED_CANDIDATE — REL-01..08
- `base_ideological_compatibility` : BOUNDED_SCORE / REQUIRED_CANDIDATE — REL-01..08

- FK MA-023: (world_id, observer_id) → character(world_id, character_id) requise
- FK MA-024: (world_id, subject_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : observer_id != subject_id; all four baseline axes 0..100; gauge is projection

## memory
PK: world_id, memory_id

- `world_id` : ID / REQUIRED — MC-Memory.worldId
- `memory_id` : ID / REQUIRED — MC-Memory.memoryId
- `observed_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Memory.observedAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `significance` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-Memory.significance ; {"rule":"Candidate normalized integer ordinal 0..100, 0 permitted, no interpretation as probability; calibration and forgetting policy R03, no automatic erasure","min":0,"max":100,"scale":0}
- `character_028_character_id` : ID / REQUIRED — MA-028
- `actor_observation_029_observation_id` : ID / REQUIRED — MA-029

- FK MA-028: (world_id, character_028_character_id) → character(world_id, character_id) requise
- FK MA-029: (world_id, actor_observation_029_observation_id, character_028_character_id) → actor_observation(world_id, observation_id, character_030_character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : Memory character matches observation actor; observed_at derives from exposure if same occurrence

## agent_intent
PK: world_id, intent_id

- `world_id` : ID / REQUIRED — MC-AgentIntent.worldId
- `intent_id` : ID / REQUIRED — MC-AgentIntent.intentId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-AgentIntent.status ; {"values":["PROPOSED","DISPATCHED","EXPIRED","WITHDRAWN","RESOLVED"],"source":"ES-12/DC-09; candidate intent lifecycle, not action result","transitions":[["PROPOSED","DISPATCHED"],["PROPOSED","EXPIRED"],["PROPOSED","WITHDRAWN"],["DISPATCHED","RESOLVED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `expires_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-AgentIntent.expiresAt ; {"rule":"Explicit expiry when time-bounded; absent only if rule permits open-ended intent","source":"DC-09","representation":"nonnegative exact logical instant"}
- `action_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-AgentIntent.actionRef
- `character_031_character_id` : ID / REQUIRED — MA-031

- FK MA-031: (world_id, character_031_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## relationship_modifier
PK: world_id, modifier_id

- `world_id` : ID / REQUIRED — MC-RelationshipModifier.worldId
- `modifier_id` : ID / REQUIRED — MC-RelationshipModifier.modifierId
- `dimension` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-RelationshipModifier.dimension ; {"values":["AFFINITY","TRUST","COMPETENCE_RESPECT","IDEOLOGICAL_COMPATIBILITY"],"source":"REL-01..08"}
- `amplitude` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-RelationshipModifier.amplitude ; {"rule":"Signed exact contribution in relationship score points; no direct automatic action; final projection clamped 0..100; calibration per rule","source":"REL-01..08"}
- `created_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-RelationshipModifier.createdAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `persistence_policy` : TAGGED_VALUE_CONTRACT / REQUIRED_CANDIDATE — MC-RelationshipModifier.persistencePolicy ; {"schema":"REL_PERSISTENCE_V1","variants":[{"kind":"UNTIL","required":["end_at"]},{"kind":"DECAY","required":["curve_id","curve_version","end_at"]},{"kind":"DURABLE","required":[]}],"rule":"end_at > created_at; versioned curve; durable does not mean permanent memory; no global decay","source":"REL-04/08"}
- `relationship_025_observer_id` : ID / REQUIRED — MA-025
- `relationship_025_subject_id` : ID / REQUIRED — MA-025
- `actor_observation_026_observation_id` : ID / REQUIRED — MA-026
- `rule_version_027_rule_id` : ID / REQUIRED — MA-027
- `rule_version_027_version` : VERSION_TOKEN / REQUIRED — MA-027
- `category` : DOMAIN_CODE / REQUIRED_CANDIDATE — D03-AUDIT

- FK MA-025: (world_id, relationship_025_observer_id, relationship_025_subject_id) → relationship(world_id, observer_id, subject_id) requise
- FK MA-026: (world_id, actor_observation_026_observation_id, relationship_025_observer_id) → actor_observation(world_id, observation_id, character_030_character_id) requise
- FK MA-027: (world_id, rule_version_027_rule_id, rule_version_027_version) → rule_version(world_id, rule_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, relationship_025_observer_id, relationship_025_subject_id, actor_observation_026_observation_id, rule_version_027_rule_id, rule_version_027_version, dimension) — always ; RG-04/REL-08
- Contrainte candidate : Observer must match exposure actor; private knowledge not transferred by modifier

## actor_observation
PK: world_id, observation_id

- `world_id` : ID / REQUIRED — MC-ActorObservation.worldId
- `observation_id` : ID / REQUIRED — MC-ActorObservation.observationId
- `observed_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-ActorObservation.observedAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `visibility` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ActorObservation.visibility ; {"values":["PUBLIC","RESTRICTED"],"source":"DC-03/RG-05; classification only, permission separate","qualification":"logical candidate vocabulary; owner ratification pending"}
- `character_030_character_id` : ID / REQUIRED — MA-030
- `claim_claim_id` : ID / OPTIONAL_GROUP — MA-032
- `fact_fact_id` : ID / OPTIONAL_GROUP — MA-033

- FK MA-030: (world_id, character_030_character_id) → character(world_id, character_id) requise
- FK MA-032: (world_id, claim_claim_id) → information_claim(world_id, claim_id) optionnelle
- FK MA-033: (world_id, fact_fact_id) → domain_fact(world_id, fact_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, observation_id, character_030_character_id) — always ; CA appraisal actor consistency
- Contrainte candidate : Exactly one primary object (claim or fact) per observed occurrence; permission at observation and projection

## relationship_assessment
PK: world_id, assessment_id

- `world_id` : ID / REQUIRED — MC-RelationshipAssessment.worldId
- `assessment_id` : ID / REQUIRED — MC-RelationshipAssessment.assessmentId
- `as_of` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-RelationshipAssessment.asOf ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `context_ref` : STRUCTURED_CONTRACT / REQUIRED_CANDIDATE — MC-RelationshipAssessment.contextRef ; {"schema":"REL_CONTEXT_LOCAL_V1","fields":{"purpose":"DECISION_REVIEW","evaluation_version":"version token"},"rule":"Evidence comes from MA-193 observation links, as_of and actor pair; optional decision via existing typed reference. No hidden state snapshot or option list asserted; owner checks observer and time; reconstructibility and retention still D05."}
- `decision_ref` : REFERENCE_PROJECTION / DERIVED_CANDIDATE — MC-RelationshipAssessment.decisionRef ; {"discriminator":"decision_ref_kind","alternatives":[{"kind":"INTENT","target":"agent_intent","columns":["world_id","decision_ref_intent_intent_id"]},{"kind":"RECEIPT","target":"command_receipt","columns":["world_id","decision_ref_receipt_command_id"]}],"optional":true,"rule":"Optional linked actual intent or terminal command receipt; not an invented decision; owner/actor consistency required"}
- `relationship_observer_id` : ID / REQUIRED — MA-192
- `relationship_subject_id` : ID / REQUIRED — MA-192
- `rule_version_rule_id` : ID / OPTIONAL_GROUP — MC-RelationshipAssessment.ruleVersion
- `rule_version_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-RelationshipAssessment.ruleVersion
- `assessment_kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — D03-AUDIT
- `decision_ref_kind` : DOMAIN_CODE / OPTIONAL — D03-v0.6 ; {"values":["INTENT","RECEIPT"]}
- `decision_ref_intent_intent_id` : ID / OPTIONAL_GROUP — D03-v0.6
- `decision_ref_receipt_command_id` : ID / OPTIONAL_GROUP — D03-v0.6

- FK MA-192: (world_id, relationship_observer_id, relationship_subject_id) → relationship(world_id, observer_id, subject_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-RelationshipAssessment.ruleVersion: (world_id, rule_version_rule_id, rule_version_version) → rule_version(world_id, rule_id, version) optionnelle
- FK D03-REF-relationship_assessment-decision_ref:INTENT: (world_id, decision_ref_intent_intent_id) → agent_intent(world_id, intent_id) optionnelle
- FK D03-REF-relationship_assessment-decision_ref:RECEIPT: (world_id, decision_ref_receipt_command_id) → command_receipt(world_id, command_id) optionnelle

- Contrainte candidate : Decision reference is optional and exactly one typed alternative when present; cannot infer permission
- Contrainte candidate : All MA-193 observations belong to assessment observer and occurred no later than as_of; observation access valid at exposure; no privileged view.

## link_ma_193_actor_observation_relationship_assessment
PK: world_id, left_observation_id, right_assessment_id

- `world_id` : ID / REQUIRED — MA-193
- `left_observation_id` : ID / REQUIRED — MA-193
- `right_assessment_id` : ID / REQUIRED — MA-193

- FK MA-193: (world_id, left_observation_id) → actor_observation(world_id, observation_id) requise
- FK MA-193: (world_id, right_assessment_id) → relationship_assessment(world_id, assessment_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## character_psychology — extension candidate
PK: world_id, character_id

- `world_id` : ID / REQUIRED — CA/OCEAN ; {}
- `character_id` : ID / REQUIRED — CA/OCEAN ; {}
- `model_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {}
- `initial_archetype` : DOMAIN_CODE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"values":["INTJ","INTP","ENTJ","ENTP","INFJ","INFP","ENFJ","ENFP","ISTJ","ISFJ","ESTJ","ESFJ","ISTP","ISFP","ESTP","ESFP"]}
- `plasticity` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":20,"max":85,"scale":0}
- `sensitivity` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":0,"max":100,"scale":0}
- `resilience` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":0,"max":100,"scale":0}
- `persistence` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":0,"max":100,"scale":0}
- `inertia` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":0,"max":100,"scale":0}
- `adaptability` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":0,"max":100,"scale":0}
- `stress` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":0,"max":100,"scale":0}
- `cooperation` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":0,"max":100,"scale":0}
- `public_service_priority` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":5,"max":95,"scale":0}
- `procedural_integrity_priority` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":5,"max":95,"scale":0}
- `plastic_evidence` : SIGNED_INTEGER / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":-12,"max":12}
- `last_revision_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {}
- `last_fact_id` : ID / OPTIONAL_GROUP — CA/OCEAN-v4 ; {}
- `public_service_evidence` : SIGNED_INTEGER / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":-12,"max":12}
- `public_service_carry` : SIGNED_INTEGER / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {}
- `procedural_integrity_evidence` : SIGNED_INTEGER / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":-12,"max":12}
- `procedural_integrity_carry` : SIGNED_INTEGER / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {}

- FK CA-PROFILE: (world_id, character_id) → character(world_id, character_id) requise
- FK CA-LAST-FACT: (world_id, last_fact_id) → domain_fact(world_id, fact_id) optionnelle

- Contrainte candidate : Named activated characters only; archetype provenance; player priorities explicit command; NPC changes observed evidence; atomic with traits and receipts

## character_trait_state — extension candidate
PK: world_id, character_id, dimension

- `world_id` : ID / REQUIRED — CA/OCEAN ; {}
- `character_id` : ID / REQUIRED — CA/OCEAN ; {}
- `dimension` : DOMAIN_CODE / REQUIRED — CA/OCEAN-v4 ; {"values":["openness","conscientiousness","extraversion","agreeableness","neuroticism"]}
- `value` : BOUNDED_SCORE / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":5,"max":95,"scale":0}
- `evidence` : SIGNED_INTEGER / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {"min":-1200,"max":1200}
- `residual` : SIGNED_INTEGER / REQUIRED_CANDIDATE — CA/OCEAN-v4 ; {}

- FK CA-TRAIT-PROFILE: (world_id, character_id) → character_psychology(world_id, character_id) requise

- Contrainte candidate : Exactly one row per five dimensions at activation; no redundant four-trait or current MBTI type

## character_appraisal_receipt — extension candidate
PK: world_id, observation_id, rule_id, rule_version

- `world_id` : ID / REQUIRED — CA/OCEAN ; {}
- `character_id` : ID / REQUIRED — CA/OCEAN ; {}
- `observation_id` : ID / REQUIRED — CA/OCEAN-v4 ; {}
- `rule_id` : ID / REQUIRED — CA/OCEAN-v4 ; {}
- `rule_version` : VERSION_TOKEN / REQUIRED — CA/OCEAN-v4 ; {}
- `applied_fact_id` : ID / REQUIRED — CA/OCEAN-v4 ; {}

- FK CA-APPRAISAL-OBS: (world_id, observation_id, character_id) → actor_observation(world_id, observation_id, character_030_character_id) requise
- FK CA-APPRAISAL-PROFILE: (world_id, character_id) → character_psychology(world_id, character_id) requise
- FK CA-APPRAISAL-RULE: (world_id, rule_id, rule_version) → rule_version(world_id, rule_id, version) requise
- FK CA-APPRAISAL-FACT: (world_id, applied_fact_id) → domain_fact(world_id, fact_id) requise

- Contrainte candidate : Idempotent by observation/rule version; owner commits profile revision and receipt atomically; accessible observation only; event-level dedup across exposures remains open

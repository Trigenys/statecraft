# CA — modèle logique candidat

Source MCD v0.2 ; D03 non accepté.

## character
PK: world_id, character_id

- `world_id` : ID / REQUIRED — MC-Character.worldId
- `character_id` : ID / REQUIRED — MC-Character.characterId
- `origin` : DOMAIN_CODE / TO_QUALIFY — MC-Character.origin
- `traits` : STRUCTURED_VALUE_PENDING / TO_QUALIFY — MC-Character.traits
- `life_status` : DOMAIN_CODE / TO_QUALIFY — MC-Character.lifeStatus

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## goal
PK: world_id, goal_id

- `world_id` : ID / REQUIRED — MC-Goal.worldId
- `goal_id` : ID / REQUIRED — MC-Goal.goalId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-Goal.kind
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Goal.status
- `priority` : SIGNED_INTEGER / TO_QUALIFY — MC-Goal.priority
- `character_022_character_id` : ID / REQUIRED — MA-022

- FK MA-022: (world_id, character_022_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## relationship
PK: world_id, observer_id, subject_id

- `world_id` : ID / REQUIRED — MC-Relationship.worldId
- `observer_id` : ID / REQUIRED — MC-Relationship.observerId
- `subject_id` : ID / REQUIRED — MC-Relationship.subjectId
- `base_profile` : STRUCTURED_VALUE_PENDING / TO_QUALIFY — MC-Relationship.baseProfile
- `created_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-Relationship.createdAt

- FK MA-023: (world_id, observer_id) → character(world_id, character_id) requise
- FK MA-024: (world_id, subject_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## memory
PK: world_id, memory_id

- `world_id` : ID / REQUIRED — MC-Memory.worldId
- `memory_id` : ID / REQUIRED — MC-Memory.memoryId
- `observed_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-Memory.observedAt
- `source_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-Memory.sourceRef
- `significance` : EXACT_NUMBER / TO_QUALIFY — MC-Memory.significance
- `character_028_character_id` : ID / REQUIRED — MA-028
- `actor_observation_029_observation_id` : ID / REQUIRED — MA-029

- FK MA-028: (world_id, character_028_character_id) → character(world_id, character_id) requise
- FK MA-029: (world_id, actor_observation_029_observation_id) → actor_observation(world_id, observation_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## agent_intent
PK: world_id, intent_id

- `world_id` : ID / REQUIRED — MC-AgentIntent.worldId
- `intent_id` : ID / REQUIRED — MC-AgentIntent.intentId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-AgentIntent.status
- `expires_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-AgentIntent.expiresAt
- `action_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-AgentIntent.actionRef
- `character_031_character_id` : ID / REQUIRED — MA-031

- FK MA-031: (world_id, character_031_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## relationship_modifier
PK: world_id, modifier_id

- `world_id` : ID / REQUIRED — MC-RelationshipModifier.worldId
- `modifier_id` : ID / REQUIRED — MC-RelationshipModifier.modifierId
- `dimension` : DOMAIN_CODE / TO_QUALIFY — MC-RelationshipModifier.dimension
- `amplitude` : EXACT_NUMBER / TO_QUALIFY — MC-RelationshipModifier.amplitude
- `created_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-RelationshipModifier.createdAt
- `persistence_policy` : STRUCTURED_VALUE_PENDING / TO_QUALIFY — MC-RelationshipModifier.persistencePolicy
- `relationship_025_observer_id` : ID / REQUIRED — MA-025
- `relationship_025_subject_id` : ID / REQUIRED — MA-025
- `actor_observation_026_observation_id` : ID / REQUIRED — MA-026
- `rule_version_027_rule_id` : ID / REQUIRED — MA-027
- `rule_version_027_version` : VERSION_TOKEN / REQUIRED — MA-027

- FK MA-025: (world_id, relationship_025_observer_id, relationship_025_subject_id) → relationship(world_id, observer_id, subject_id) requise
- FK MA-026: (world_id, actor_observation_026_observation_id) → actor_observation(world_id, observation_id) requise
- FK MA-027: (world_id, rule_version_027_rule_id, rule_version_027_version) → rule_version(world_id, rule_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## actor_observation
PK: world_id, observation_id

- `world_id` : ID / REQUIRED — MC-ActorObservation.worldId
- `observation_id` : ID / REQUIRED — MC-ActorObservation.observationId
- `observed_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-ActorObservation.observedAt
- `source_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-ActorObservation.sourceRef
- `visibility` : DOMAIN_CODE / TO_QUALIFY — MC-ActorObservation.visibility
- `character_030_character_id` : ID / REQUIRED — MA-030
- `claim_claim_id` : ID / OPTIONAL_GROUP — MA-032
- `fact_fact_id` : ID / OPTIONAL_GROUP — MA-033

- FK MA-030: (world_id, character_030_character_id) → character(world_id, character_id) requise
- FK MA-032: (world_id, claim_claim_id) → information_claim(world_id, claim_id) optionnelle
- FK MA-033: (world_id, fact_fact_id) → domain_fact(world_id, fact_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## relationship_assessment
PK: world_id, assessment_id

- `world_id` : ID / REQUIRED — MC-RelationshipAssessment.worldId
- `assessment_id` : ID / REQUIRED — MC-RelationshipAssessment.assessmentId
- `as_of` : LOGICAL_INSTANT / TO_QUALIFY — MC-RelationshipAssessment.asOf
- `context_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-RelationshipAssessment.contextRef
- `decision_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-RelationshipAssessment.decisionRef
- `rule_version` : VERSION_TOKEN / TO_QUALIFY — MC-RelationshipAssessment.ruleVersion
- `relationship_observer_id` : ID / REQUIRED — MA-192
- `relationship_subject_id` : ID / REQUIRED — MA-192

- FK MA-192: (world_id, relationship_observer_id, relationship_subject_id) → relationship(world_id, observer_id, subject_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## link_ma_193_actor_observation_relationship_assessment
PK: world_id, left_observation_id, right_assessment_id

- `world_id` : ID / REQUIRED — MA-193
- `left_observation_id` : ID / REQUIRED — MA-193
- `right_assessment_id` : ID / REQUIRED — MA-193

- FK MA-193: (world_id, left_observation_id) → actor_observation(world_id, observation_id) requise
- FK MA-193: (world_id, right_assessment_id) → relationship_assessment(world_id, assessment_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


# CN — modèle logique candidat v0.8

## career_goal
PK: world_id, goal_id

- `world_id` : ID / REQUIRED — MC-CareerGoal.worldId
- `goal_id` : ID / REQUIRED — MC-CareerGoal.goalId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-CareerGoal.status ; {"values":["ACTIVE","ACHIEVED","ABANDONED"],"rule":"AG-CN01/ES-41; voluntary change retains prior goal history","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-CareerGoal.kind ; {"values":["ENTER_POLITICS","SERVE_LOCAL_COMMUNITY","RECOVER_AFTER_SETBACK"],"rule":"NEW-01..08/P07; initial ambition, not guaranteed progression","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `character_142_character_id` : ID / REQUIRED — MA-142

- FK MA-142: (world_id, character_142_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## storylet_template
PK: pack_id, version, storylet_id

- `pack_id` : ID / REQUIRED — MC-StoryletTemplate.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-StoryletTemplate.version
- `storylet_id` : ID / REQUIRED — MC-StoryletTemplate.storyletId
- `preconditions` : STRUCTURED_CONTRACT / REQUIRED_CANDIDATE — MC-StoryletTemplate.preconditions ; {"schema":"STORYLET_PREDICATE_V1","ops":["ALL","ANY","KNOWN_FACT_KIND","ADMISSIBLE_COMMAND"],"limits":{"depth":6,"nodes":64},"rule":"Read-only predicates evaluated against actor-known projection and owner eligibility; no NOT over hidden facts, no eval, no mutation; unknown predicate rejects template"}
- `visibility` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-StoryletTemplate.visibility ; {"values":["PUBLIC","RESTRICTED"],"source":"DC-03/RG-05; template classification does not grant access","qualification":"logical candidate vocabulary; owner ratification pending"}
- `options` : STRUCTURED_CONTRACT / REQUIRED_CANDIDATE — MC-StoryletTemplate.options ; {"schema":"STORYLET_OPTIONS_V1","fields":{"option_id":"stable unique within template version","label_key":"localized presentation key","command":"owner realm, command kind and version","bindings":"declared context slot names"},"rule":"Ordered list of 1..16 options; optional no-op via explicit WAIT variant; owner validates typed payload and authority before mutation"}





## scene_instance
PK: world_id, scene_id

- `world_id` : ID / REQUIRED — MC-SceneInstance.worldId
- `scene_id` : ID / REQUIRED — MC-SceneInstance.sceneId
- `expires_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-SceneInstance.expiresAt ; {"rule":"Required expiry for candidate/presented scene; retained for historical scene","source":"SM-09/LC-20","representation":"nonnegative exact logical instant"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-SceneInstance.status ; {"values":["CANDIDATE","PRESENTED","CHOICE_PENDING","RESOLVED","EXPIRED","WITHDRAWN"],"source":"docs/domain/state-machines.md"}
- `template_pack_id` : ID / REQUIRED — MA-143
- `template_version` : VERSION_TOKEN / REQUIRED — MA-143
- `template_storylet_id` : ID / REQUIRED — MA-143
- `country_instance_id` : ID / REQUIRED — RG-01/D03-X06

- FK MA-143: (template_pack_id, template_version, template_storylet_id) → storylet_template(pack_id, version, storylet_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK PACK-PIN-scene_instance: (world_id, country_instance_id, template_pack_id, template_version) → world_country(world_id, country_instance_id, country_pack_manifest_002_pack_id, country_pack_manifest_002_version) requise

- Contrainte candidate : RG-01: catalogue template_pack_id/template_version must equal pin of owner resolved through PACK-PIN-scene_instance; no inference by matching pack alone

## choice_proposal
PK: world_id, choice_id

- `world_id` : ID / REQUIRED — MC-ChoiceProposal.worldId
- `choice_id` : ID / REQUIRED — MC-ChoiceProposal.choiceId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ChoiceProposal.status ; {"values":["SUBMITTED","RESOLVED"],"source":"SM-09/LC-19; receipt records success/refusal","transitions":[["SUBMITTED","RESOLVED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `scene_instance_145_scene_id` : ID / REQUIRED — MA-145
- `command_receipt_146_command_id` : ID / OPTIONAL_GROUP — MA-146

- FK MA-145: (world_id, scene_instance_145_scene_id) → scene_instance(world_id, scene_id) requise
- FK MA-146: (world_id, command_receipt_146_command_id) → command_receipt(world_id, command_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, command_receipt_146_command_id) — reference present ; MA-146
- Contrainte candidate : RESOLVED requires matching committed receipt; receipt rejection resolves choice but creates no success fact

## chronicle_entry
PK: world_id, entry_id

- `world_id` : ID / REQUIRED — MC-ChronicleEntry.worldId
- `entry_id` : ID / REQUIRED — MC-ChronicleEntry.entryId
- `observed_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-ChronicleEntry.observedAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `character_147_character_id` : ID / REQUIRED — MA-147
- `fact_fact_id` : ID / REQUIRED — MA-148

- FK MA-147: (world_id, character_147_character_id) → character(world_id, character_id) requise
- FK MA-148: (world_id, fact_fact_id) → domain_fact(world_id, fact_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## scene_participant
PK: world_id, scene_id, character_id

- `world_id` : ID / REQUIRED — MC-SceneParticipant.worldId
- `scene_id` : ID / REQUIRED — MC-SceneParticipant.sceneId
- `character_id` : ID / REQUIRED — MC-SceneParticipant.characterId
- `role` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-SceneParticipant.role ; {"values":["PLAYER","NPC"],"rule":"P07 V04/V05; explicit participant role for minimal slice; other role kinds deferred","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-SceneParticipant.status ; {"values":["AVAILABLE","UNAVAILABLE"],"rule":"RG-05/CN; current eligibility not access grant","qualification":"Candidate internal vocabulary; owner ratification pending"}

- FK MA-190: (world_id, scene_id) → scene_instance(world_id, scene_id) requise
- FK MA-191: (world_id, character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



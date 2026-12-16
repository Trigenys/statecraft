# SP — modèle logique candidat v0.8

## save_envelope
PK: world_id, save_id

- `world_id` : ID / REQUIRED — MC-SaveEnvelope.worldId
- `save_id` : ID / REQUIRED — MC-SaveEnvelope.saveId
- `integrity` : DIGEST / REQUIRED_CANDIDATE — MC-SaveEnvelope.integrity ; {"rule":"digest with explicit algorithm/version; format pending","source":"D03 candidate intrinsic logical domain"}
- `watermark` : COMMIT_WATERMARK / REQUIRED_CANDIDATE — MC-SaveEnvelope.watermark ; {"rule":"committed phase boundary, no pending mutation","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-SaveEnvelope.status ; {"values":["REQUESTED","CAPTURED","VALIDATED","PUBLISHED","REJECTED"],"source":"docs/domain/state-machines.md"}

- FK MA-149: (world_id) → world_session(world_id) requise



## snapshot_component
PK: world_id, save_id, component_id

- `world_id` : ID / REQUIRED — MC-SnapshotComponent.worldId
- `save_id` : ID / REQUIRED — MC-SnapshotComponent.saveId
- `component_id` : ID / REQUIRED — MC-SnapshotComponent.componentId
- `realm` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-SnapshotComponent.realm ; {"values":["WT","GT","PD","CA","CL","EP","LG","PA","JA","PF","MM","EE","BM","IP","MO","SO","DT","EC","CN","SP"],"source":"MCD realm list","rule":"one of 20 realm codes"}
- `version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-SnapshotComponent.version ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `integrity` : DIGEST / REQUIRED_CANDIDATE — MC-SnapshotComponent.integrity ; {"rule":"digest with explicit algorithm/version; format pending","source":"D03 candidate intrinsic logical domain"}

- FK MA-150: (world_id, save_id) → save_envelope(world_id, save_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## migration_record
PK: world_id, migration_id

- `world_id` : ID / REQUIRED — MC-MigrationRecord.worldId
- `migration_id` : ID / REQUIRED — MC-MigrationRecord.migrationId
- `from_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-MigrationRecord.fromVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `to_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-MigrationRecord.toVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-MigrationRecord.status ; {"values":["REQUESTED","VALIDATED","REJECTED","APPLIED"],"source":"DC-08/RG-13; candidate migration attempt, not save status","transitions":[["REQUESTED","VALIDATED"],["REQUESTED","REJECTED"],["VALIDATED","APPLIED"],["VALIDATED","REJECTED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `save_envelope_151_save_id` : ID / REQUIRED — MA-151

- FK MA-151: (world_id, save_envelope_151_save_id) → save_envelope(world_id, save_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## session_ref
PK: world_id, session_id

- `world_id` : ID / REQUIRED — MC-SessionRef.worldId
- `session_id` : ID / REQUIRED — MC-SessionRef.sessionId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-SessionRef.status ; {"values":["ACTIVE","CLOSED"],"rule":"DC-08; session identity not save generation","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `mode` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-SessionRef.mode ; {"values":["LOCAL_OFFLINE"],"rule":"P07 V06 solo offline; other modes disabled until scope approval","qualification":"Candidate internal vocabulary; owner ratification pending"}

- FK MA-152: (world_id) → world_session(world_id) requise



## replay_manifest
PK: world_id, replay_id

- `world_id` : ID / REQUIRED — MC-ReplayManifest.worldId
- `replay_id` : ID / REQUIRED — MC-ReplayManifest.replayId
- `engine_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-ReplayManifest.engineVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `content_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-ReplayManifest.contentVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `seed` : SEED / REQUIRED_CANDIDATE — MC-ReplayManifest.seed ; {"rule":"stable deterministic seed token; width not fixed","source":"D03 candidate intrinsic logical domain"}

- FK MA-153: (world_id) → world_session(world_id) requise



## save_version_binding
PK: world_id, save_id, binding_id

- `world_id` : ID / REQUIRED — MC-SaveVersionBinding.worldId
- `save_id` : ID / REQUIRED — MC-SaveVersionBinding.saveId
- `binding_id` : ID / REQUIRED — MC-SaveVersionBinding.bindingId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-SaveVersionBinding.kind ; {"values":["ENGINE","PACK","RULE","FORMAT"],"source":"MC-SaveVersionBinding/DC-08","qualification":"logical candidate vocabulary; owner ratification pending"}
- `version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-SaveVersionBinding.version ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `content_hash` : DIGEST / REQUIRED_CANDIDATE — MC-SaveVersionBinding.contentHash ; {"rule":"digest with explicit algorithm/version; format pending","source":"D03 candidate intrinsic logical domain"}
- `dependency_id` : ID / REQUIRED_CANDIDATE — RG-25 ; {}

- FK MA-196: (world_id, save_id) → save_envelope(world_id, save_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, save_id, kind, dependency_id) — always ; RG-13/25


## link_ma_154_replay_manifest_save_envelope
PK: world_id, left_replay_id, right_save_id

- `world_id` : ID / REQUIRED — MA-154
- `left_replay_id` : ID / REQUIRED — MA-154
- `right_save_id` : ID / REQUIRED — MA-154

- FK MA-154: (world_id, left_replay_id) → replay_manifest(world_id, replay_id) requise
- FK MA-154: (world_id, right_save_id) → save_envelope(world_id, save_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



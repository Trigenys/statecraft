# SP — modèle logique candidat

Source MCD v0.2 ; D03 non accepté.

## save_envelope
PK: world_id, save_id

- `world_id` : ID / REQUIRED — MC-SaveEnvelope.worldId
- `save_id` : ID / REQUIRED — MC-SaveEnvelope.saveId
- `integrity` : DIGEST / TO_QUALIFY — MC-SaveEnvelope.integrity
- `watermark` : COMMIT_WATERMARK / TO_QUALIFY — MC-SaveEnvelope.watermark
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-SaveEnvelope.status

- FK MA-149: (world_id) → world_session(world_id) requise


## snapshot_component
PK: world_id, save_id, component_id

- `world_id` : ID / REQUIRED — MC-SnapshotComponent.worldId
- `save_id` : ID / REQUIRED — MC-SnapshotComponent.saveId
- `component_id` : ID / REQUIRED — MC-SnapshotComponent.componentId
- `realm` : DOMAIN_CODE / TO_QUALIFY — MC-SnapshotComponent.realm
- `version` : VERSION_TOKEN / TO_QUALIFY — MC-SnapshotComponent.version
- `integrity` : DIGEST / TO_QUALIFY — MC-SnapshotComponent.integrity

- FK MA-150: (world_id, save_id) → save_envelope(world_id, save_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## migration_record
PK: world_id, migration_id

- `world_id` : ID / REQUIRED — MC-MigrationRecord.worldId
- `migration_id` : ID / REQUIRED — MC-MigrationRecord.migrationId
- `from_version` : VERSION_TOKEN / TO_QUALIFY — MC-MigrationRecord.fromVersion
- `to_version` : VERSION_TOKEN / TO_QUALIFY — MC-MigrationRecord.toVersion
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-MigrationRecord.status
- `save_envelope_151_save_id` : ID / REQUIRED — MA-151

- FK MA-151: (world_id, save_envelope_151_save_id) → save_envelope(world_id, save_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## session_ref
PK: world_id, session_id

- `world_id` : ID / REQUIRED — MC-SessionRef.worldId
- `session_id` : ID / REQUIRED — MC-SessionRef.sessionId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-SessionRef.status
- `mode` : DOMAIN_CODE / TO_QUALIFY — MC-SessionRef.mode

- FK MA-152: (world_id) → world_session(world_id) requise


## replay_manifest
PK: world_id, replay_id

- `world_id` : ID / REQUIRED — MC-ReplayManifest.worldId
- `replay_id` : ID / REQUIRED — MC-ReplayManifest.replayId
- `engine_version` : VERSION_TOKEN / TO_QUALIFY — MC-ReplayManifest.engineVersion
- `content_version` : VERSION_TOKEN / TO_QUALIFY — MC-ReplayManifest.contentVersion
- `seed` : SEED / TO_QUALIFY — MC-ReplayManifest.seed

- FK MA-153: (world_id) → world_session(world_id) requise


## save_version_binding
PK: world_id, save_id, binding_id

- `world_id` : ID / REQUIRED — MC-SaveVersionBinding.worldId
- `save_id` : ID / REQUIRED — MC-SaveVersionBinding.saveId
- `binding_id` : ID / REQUIRED — MC-SaveVersionBinding.bindingId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-SaveVersionBinding.kind
- `version` : VERSION_TOKEN / TO_QUALIFY — MC-SaveVersionBinding.version
- `content_hash` : DIGEST / TO_QUALIFY — MC-SaveVersionBinding.contentHash

- FK MA-196: (world_id, save_id) → save_envelope(world_id, save_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## link_ma_154_replay_manifest_save_envelope
PK: world_id, left_replay_id, right_save_id

- `world_id` : ID / REQUIRED — MA-154
- `left_replay_id` : ID / REQUIRED — MA-154
- `right_save_id` : ID / REQUIRED — MA-154

- FK MA-154: (world_id, left_replay_id) → replay_manifest(world_id, replay_id) requise
- FK MA-154: (world_id, right_save_id) → save_envelope(world_id, save_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


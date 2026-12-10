# WT — modèle logique candidat

Source MCD v0.2 ; D03 non accepté.

## world_session
PK: world_id

- `world_id` : ID / REQUIRED — MC-WorldSession.worldId
- `logical_time` : LOGICAL_INSTANT / TO_QUALIFY — MC-WorldSession.logicalTime
- `phase` : DOMAIN_CODE / TO_QUALIFY — MC-WorldSession.phase
- `seed` : SEED / TO_QUALIFY — MC-WorldSession.seed
- `engine_version` : VERSION_TOKEN / TO_QUALIFY — MC-WorldSession.engineVersion




## world_country
PK: world_id, country_instance_id

- `world_id` : ID / REQUIRED — MC-WorldCountry.worldId
- `country_instance_id` : ID / REQUIRED — MC-WorldCountry.countryInstanceId
- `scenario_date` : CALENDAR_DATE / TO_QUALIFY — MC-WorldCountry.scenarioDate
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-WorldCountry.status
- `country_pack_manifest_002_pack_id` : ID / REQUIRED — MA-002
- `country_pack_manifest_002_version` : VERSION_TOKEN / REQUIRED — MA-002

- FK MA-001: (world_id) → world_session(world_id) requise
- FK MA-002: (country_pack_manifest_002_pack_id, country_pack_manifest_002_version) → country_pack_manifest(pack_id, version) requise


## scheduled_event
PK: world_id, schedule_id

- `world_id` : ID / REQUIRED — MC-ScheduledEvent.worldId
- `schedule_id` : ID / REQUIRED — MC-ScheduledEvent.scheduleId
- `due_time` : LOGICAL_INSTANT / TO_QUALIFY — MC-ScheduledEvent.dueTime
- `phase` : DOMAIN_CODE / TO_QUALIFY — MC-ScheduledEvent.phase
- `priority` : SIGNED_INTEGER / TO_QUALIFY — MC-ScheduledEvent.priority
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-ScheduledEvent.status
- `causation_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-ScheduledEvent.causationRef

- FK MA-009: (world_id) → world_session(world_id) requise


## command_receipt
PK: world_id, command_id

- `world_id` : ID / REQUIRED — MC-CommandReceipt.worldId
- `command_id` : ID / REQUIRED — MC-CommandReceipt.commandId
- `payload_fingerprint` : DIGEST / TO_QUALIFY — MC-CommandReceipt.payloadFingerprint
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-CommandReceipt.status
- `reason` : TEXT / TO_QUALIFY — MC-CommandReceipt.reason
- `committed_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-CommandReceipt.committedAt

- FK MA-010: (world_id) → world_session(world_id) requise


## domain_fact
PK: world_id, fact_id

- `world_id` : ID / REQUIRED — MC-DomainFact.worldId
- `fact_id` : ID / REQUIRED — MC-DomainFact.factId
- `source_realm` : DOMAIN_CODE / TO_QUALIFY — MC-DomainFact.sourceRealm
- `source_ref` : DISCRIMINATED_REFERENCE_PENDING / TO_QUALIFY — MC-DomainFact.sourceRef
- `occurred_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-DomainFact.occurredAt
- `recorded_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-DomainFact.recordedAt
- `rule_version` : VERSION_TOKEN / TO_QUALIFY — MC-DomainFact.ruleVersion

- FK MA-011: (world_id) → world_session(world_id) requise


## causal_link
PK: world_id, cause_ref, effect_ref, relation_kind

- `world_id` : ID / REQUIRED — MC-CausalLink.worldId
- `cause_ref` : ID / REQUIRED — MC-CausalLink.causeRef
- `effect_ref` : ID / REQUIRED — MC-CausalLink.effectRef
- `relation_kind` : DOMAIN_CODE / REQUIRED — MC-CausalLink.relationKind
- `evidence_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-CausalLink.evidenceRef
- `rule_version` : VERSION_TOKEN / TO_QUALIFY — MC-CausalLink.ruleVersion

- FK MA-012: (world_id, cause_ref) → domain_fact(world_id, fact_id) requise
- FK MA-013: (world_id, effect_ref) → domain_fact(world_id, fact_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


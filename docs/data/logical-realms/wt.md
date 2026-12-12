# WT — modèle logique candidat v0.6

## world_session
PK: world_id

- `world_id` : ID / REQUIRED — MC-WorldSession.worldId
- `logical_time` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-WorldSession.logicalTime ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `phase` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-WorldSession.phase ; {"values":["DUE_AUTHORITY","AUTONOMOUS_INTENT","OWNER_EXECUTION","PUBLICATION_OBSERVATION","NARRATIVE_SELECTION"],"source":"DC-09 ordered five phases; names are candidate stable codes","qualification":"logical candidate vocabulary; owner ratification pending"}
- `seed` : SEED / REQUIRED_CANDIDATE — MC-WorldSession.seed ; {"rule":"stable deterministic seed token; width not fixed","source":"D03 candidate intrinsic logical domain"}
- `engine_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-WorldSession.engineVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}





## world_country
PK: world_id, country_instance_id

- `world_id` : ID / REQUIRED — MC-WorldCountry.worldId
- `country_instance_id` : ID / REQUIRED — MC-WorldCountry.countryInstanceId
- `scenario_date` : CALENDAR_DATE / REQUIRED_CANDIDATE — MC-WorldCountry.scenarioDate ; {"rule":"calendar date separate from logical tick","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-WorldCountry.status
- `country_pack_manifest_002_pack_id` : ID / REQUIRED — MA-002
- `country_pack_manifest_002_version` : VERSION_TOKEN / REQUIRED — MA-002

- FK MA-001: (world_id) → world_session(world_id) requise
- FK MA-002: (country_pack_manifest_002_pack_id, country_pack_manifest_002_version) → country_pack_manifest(pack_id, version) requise
- Unique (world_id, country_instance_id, country_pack_manifest_002_pack_id, country_pack_manifest_002_version) — always ; RG-01 exact owner + pinned version


## scheduled_event
PK: world_id, schedule_id

- `world_id` : ID / REQUIRED — MC-ScheduledEvent.worldId
- `schedule_id` : ID / REQUIRED — MC-ScheduledEvent.scheduleId
- `due_time` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-ScheduledEvent.dueTime ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `phase` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ScheduledEvent.phase ; {"values":["DUE_AUTHORITY","AUTONOMOUS_INTENT","OWNER_EXECUTION","PUBLICATION_OBSERVATION","NARRATIVE_SELECTION"],"source":"DC-09 ordered five phases; names are candidate stable codes","qualification":"logical candidate vocabulary; owner ratification pending"}
- `priority` : SIGNED_INTEGER / REQUIRED_CANDIDATE — MC-ScheduledEvent.priority ; {"rule":"integer; owner bounds pending","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ScheduledEvent.status ; {"values":["PENDING","DISPATCHED","COMPLETED","CANCELLED","REJECTED"],"source":"DC-09/AG-WT02; retry retains command identity; candidate states","transitions":[["PENDING","DISPATCHED"],["PENDING","CANCELLED"],["DISPATCHED","COMPLETED"],["DISPATCHED","REJECTED"],["DISPATCHED","PENDING"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `causation_fact_id` : ID / OPTIONAL_GROUP — MC-ScheduledEvent.causationRef
- `sequence` : NONNEG_INTEGER / REQUIRED_CANDIDATE — D03-AUDIT
- `command_id` : ID / REQUIRED_CANDIDATE — DC-09 ; {}
- `owner_realm` : DOMAIN_CODE / REQUIRED_CANDIDATE — DC-09 ; {"values":["WT","GT","PD","CA","CL","EP","LG","PA","JA","PF","MM","EE","BM","IP","MO","SO","DT","EC","CN","SP"]}
- `command_kind` : DOMAIN_CODE / TO_QUALIFY — DC-09 ; {}
- `command_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — DC-09 ; {}
- `command_payload` : STRUCTURED_VALUE_PENDING / TO_QUALIFY — DC-09 ; {} ; OPEN {"owner":"WT/ALL","proposal":"Versioned owner-validated command payload; no arbitrary JSON or executable code","evidence":"Qualify canonical schema and fingerprints per command; only three illustrative schemas tested"}

- FK MA-009: (world_id) → world_session(world_id) requise
- FK MC-ScheduledEvent.causationRef: (world_id, causation_fact_id) → domain_fact(world_id, fact_id) optionnelle
- Unique (world_id, sequence) — always ; DC-09
- Unique (world_id, command_id) — always ; DC-09 retry retains id
- Contrainte candidate : Strict future (tick,phase) relative to trigger; stable (due_time,phase,priority,sequence,schedule_id); committed receipt lookup by command_id; payload fingerprint match
- Contrainte candidate : Phase codes ordered by DC-09 list, not alphabetical; retry preserves command identity and cannot repeat successful receipt

## command_receipt
PK: world_id, command_id

- `world_id` : ID / REQUIRED — MC-CommandReceipt.worldId
- `command_id` : ID / REQUIRED — MC-CommandReceipt.commandId
- `payload_fingerprint` : DIGEST / REQUIRED_CANDIDATE — MC-CommandReceipt.payloadFingerprint ; {"rule":"digest with explicit algorithm/version; format pending","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-CommandReceipt.status ; {"values":["APPLIED","REJECTED"],"source":"DC-05/DC-09 terminal receipt only; no mutable pending receipt","transitions":[],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `reason` : TEXT / OPTIONAL — MC-CommandReceipt.reason ; {"rule":"diagnostic reason conditional on outcome","source":"D03 candidate intrinsic logical domain"}
- `committed_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-CommandReceipt.committedAt ; {"rule":"Required at durable terminal receipt; rejected receipt is not a successful domain fact","source":"DC-05/DC-09","representation":"nonnegative exact logical instant"}

- FK MA-010: (world_id) → world_session(world_id) requise

- Contrainte candidate : Terminal receipt immutable; replay with same fingerprint returns receipt; conflicting fingerprint rejected

## domain_fact
PK: world_id, fact_id

- `world_id` : ID / REQUIRED — MC-DomainFact.worldId
- `fact_id` : ID / REQUIRED — MC-DomainFact.factId
- `source_realm` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-DomainFact.sourceRealm ; {"values":["WT","GT","PD","CA","CL","EP","LG","PA","JA","PF","MM","EE","BM","IP","MO","SO","DT","EC","CN","SP"],"source":"MCD realm list","rule":"one of 20 realm codes"}
- `source_ref` : DISCRIMINATED_REFERENCE_PENDING / TO_QUALIFY — MC-DomainFact.sourceRef ; OPEN {"owner":"WT/ALL","proposal":"Fact-event registry keyed by owner aggregate + event code/version; exact canonical identity; 62 D01 commands not equivalent to exhaustive fact registry","evidence":"Provide owner fact schemas, supported aggregate-to-relation mappings and committed source validation"}
- `occurred_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-DomainFact.occurredAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `recorded_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-DomainFact.recordedAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `rule_version_rule_id` : ID / OPTIONAL_GROUP — MC-DomainFact.ruleVersion
- `rule_version_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-DomainFact.ruleVersion
- `commit_sequence` : COMMIT_WATERMARK / REQUIRED_CANDIDATE — RG-12/DC-08 ; {"rule":"positive monotonic sequence, unique in world"}

- FK MA-011: (world_id) → world_session(world_id) requise
- FK MC-DomainFact.ruleVersion: (world_id, rule_version_rule_id, rule_version_version) → rule_version(world_id, rule_id, version) optionnelle
- Unique (world_id, commit_sequence) — always ; RG-12
- Contrainte candidate : occurred_at <= recorded_at; source_ref owner contract still open; commit_sequence never reused

## causal_link
PK: world_id, cause_ref, effect_ref, relation_kind

- `world_id` : ID / REQUIRED — MC-CausalLink.worldId
- `cause_ref` : ID / REQUIRED — MC-CausalLink.causeRef
- `effect_ref` : ID / REQUIRED — MC-CausalLink.effectRef
- `relation_kind` : DOMAIN_CODE / REQUIRED — MC-CausalLink.relationKind
- `evidence_ref` : REFERENCE_PROJECTION / DERIVED_CANDIDATE — MC-CausalLink.evidenceRef ; {"target":"domain_fact","columns":["world_id","evidence_fact_fact_id"],"rule":"Committed supporting evidence, optional when no separate evidence exists; not a claim of causation proof; evidence at or before effect commit"}
- `rule_version_rule_id` : ID / OPTIONAL_GROUP — MC-CausalLink.ruleVersion
- `rule_version_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-CausalLink.ruleVersion
- `evidence_fact_fact_id` : ID / OPTIONAL_GROUP — D03-v0.6/causal_link.evidence_ref

- FK MA-012: (world_id, cause_ref) → domain_fact(world_id, fact_id) requise
- FK MA-013: (world_id, effect_ref) → domain_fact(world_id, fact_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-CausalLink.ruleVersion: (world_id, rule_version_rule_id, rule_version_version) → rule_version(world_id, rule_id, version) optionnelle
- FK D03-REF-causal_link-evidence_ref: (world_id, evidence_fact_fact_id) → domain_fact(world_id, fact_id) optionnelle

- Contrainte candidate : cause_ref != effect_ref; strict causal order of committed events, not wall-clock
- Contrainte candidate : Evidence fact, when present, belongs to same world and has commit_sequence <= effect commit_sequence; causal order is separate

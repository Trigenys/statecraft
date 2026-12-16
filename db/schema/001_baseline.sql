CREATE TABLE "world_session" (
  "world_id" TEXT NOT NULL,
  "logical_time" INTEGER NOT NULL,
  "phase" TEXT NOT NULL,
  "seed" TEXT NOT NULL,
  "engine_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id"),
  CHECK (length("world_id")>0),
  CHECK ("logical_time">=0),
  CHECK ("phase" IN ('DUE_AUTHORITY', 'AUTONOMOUS_INTENT', 'OWNER_EXECUTION', 'PUBLICATION_OBSERVATION', 'NARRATIVE_SELECTION')),
  CHECK (length("phase")>0),
  CHECK (length("seed")>0),
  CHECK (length("engine_version")>0)
) STRICT;

CREATE TABLE "world_country" (
  "world_id" TEXT NOT NULL,
  "country_instance_id" TEXT NOT NULL,
  "scenario_date" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "country_pack_manifest_002_pack_id" TEXT NOT NULL,
  "country_pack_manifest_002_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "country_instance_id"),
  UNIQUE ("world_id", "country_instance_id", "country_pack_manifest_002_pack_id", "country_pack_manifest_002_version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("country_pack_manifest_002_pack_id", "country_pack_manifest_002_version") REFERENCES "country_pack_manifest" ("pack_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("country_instance_id")>0),
  CHECK ("status" IN ('ACTIVE', 'INACTIVE')),
  CHECK (length("status")>0),
  CHECK (length("country_pack_manifest_002_pack_id")>0),
  CHECK (length("country_pack_manifest_002_version")>0)
) STRICT;

CREATE TABLE "scheduled_event" (
  "world_id" TEXT NOT NULL,
  "schedule_id" TEXT NOT NULL,
  "due_time" INTEGER NOT NULL,
  "phase" TEXT NOT NULL,
  "priority" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "causation_fact_id" TEXT,
  "sequence" INTEGER NOT NULL,
  "command_id" TEXT NOT NULL,
  "owner_realm" TEXT NOT NULL,
  "command_kind" TEXT,
  "command_version" TEXT NOT NULL,
  "command_payload" TEXT,
  PRIMARY KEY ("world_id", "schedule_id"),
  UNIQUE ("world_id", "sequence"),
  UNIQUE ("world_id", "command_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "causation_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  CHECK (length("world_id")>0),
  CHECK (length("schedule_id")>0),
  CHECK ("due_time">=0),
  CHECK ("phase" IN ('DUE_AUTHORITY', 'AUTONOMOUS_INTENT', 'OWNER_EXECUTION', 'PUBLICATION_OBSERVATION', 'NARRATIVE_SELECTION')),
  CHECK (length("phase")>0),
  CHECK ("status" IN ('PENDING', 'DISPATCHED', 'COMPLETED', 'CANCELLED', 'REJECTED')),
  CHECK (length("status")>0),
  CHECK (length("causation_fact_id")>0),
  CHECK ("sequence">=0),
  CHECK (length("command_id")>0),
  CHECK ("owner_realm" IN ('WT', 'GT', 'PD', 'CA', 'CL', 'EP', 'LG', 'PA', 'JA', 'PF', 'MM', 'EE', 'BM', 'IP', 'MO', 'SO', 'DT', 'EC', 'CN', 'SP')),
  CHECK (length("owner_realm")>0),
  CHECK (length("command_version")>0)
) STRICT;

CREATE TABLE "command_receipt" (
  "world_id" TEXT NOT NULL,
  "command_id" TEXT NOT NULL,
  "payload_fingerprint" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "reason" TEXT,
  "committed_at" INTEGER NOT NULL,
  PRIMARY KEY ("world_id", "command_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("command_id")>0),
  CHECK (length("payload_fingerprint")>0),
  CHECK ("status" IN ('APPLIED', 'REJECTED')),
  CHECK (length("status")>0),
  CHECK ("committed_at">=0),
  CHECK (("status"='APPLIED' AND "reason" IS NULL) OR ("status"='REJECTED' AND "reason" IS NOT NULL AND length("reason")>0))
) STRICT;

CREATE TABLE "domain_fact" (
  "world_id" TEXT NOT NULL,
  "fact_id" TEXT NOT NULL,
  "source_realm" TEXT NOT NULL,
  "source_ref" TEXT,
  "occurred_at" INTEGER NOT NULL,
  "recorded_at" INTEGER NOT NULL,
  "rule_version_rule_id" TEXT,
  "rule_version_version" TEXT,
  "commit_sequence" INTEGER NOT NULL,
  PRIMARY KEY ("world_id", "fact_id"),
  UNIQUE ("world_id", "commit_sequence"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "rule_version_rule_id", "rule_version_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("fact_id")>0),
  CHECK ("source_realm" IN ('WT', 'GT', 'PD', 'CA', 'CL', 'EP', 'LG', 'PA', 'JA', 'PF', 'MM', 'EE', 'BM', 'IP', 'MO', 'SO', 'DT', 'EC', 'CN', 'SP')),
  CHECK (length("source_realm")>0),
  CHECK ("occurred_at">=0),
  CHECK ("recorded_at">=0),
  CHECK (length("rule_version_rule_id")>0),
  CHECK (length("rule_version_version")>0),
  CHECK ("commit_sequence">0),
  CHECK (("rule_version_rule_id" IS NULL AND "rule_version_version" IS NULL) OR ("rule_version_rule_id" IS NOT NULL AND "rule_version_version" IS NOT NULL)),
  CHECK ("occurred_at"<="recorded_at")
) STRICT;

CREATE TABLE "causal_link" (
  "world_id" TEXT NOT NULL,
  "cause_ref" TEXT NOT NULL,
  "effect_ref" TEXT NOT NULL,
  "relation_kind" TEXT NOT NULL,
  "rule_version_rule_id" TEXT,
  "rule_version_version" TEXT,
  "evidence_fact_fact_id" TEXT,
  PRIMARY KEY ("world_id", "cause_ref", "effect_ref", "relation_kind"),
  FOREIGN KEY ("world_id", "cause_ref") REFERENCES "domain_fact" ("world_id", "fact_id"),
  FOREIGN KEY ("world_id", "effect_ref") REFERENCES "domain_fact" ("world_id", "fact_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "rule_version_rule_id", "rule_version_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  FOREIGN KEY ("world_id", "evidence_fact_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  CHECK (length("world_id")>0),
  CHECK (length("cause_ref")>0),
  CHECK (length("effect_ref")>0),
  CHECK (length("relation_kind")>0),
  CHECK (length("rule_version_rule_id")>0),
  CHECK (length("rule_version_version")>0),
  CHECK (length("evidence_fact_fact_id")>0),
  CHECK (("rule_version_rule_id" IS NULL AND "rule_version_version" IS NULL) OR ("rule_version_rule_id" IS NOT NULL AND "rule_version_version" IS NOT NULL)),
  CHECK ("cause_ref"<>"effect_ref")
) STRICT;

CREATE TABLE "country_pack_manifest" (
  "pack_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "scenario_date" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "manifest_hash" TEXT NOT NULL,
  PRIMARY KEY ("pack_id", "version"),
  CHECK (length("pack_id")>0),
  CHECK (length("version")>0),
  CHECK ("status" IN ('DRAFT', 'QUALIFIED', 'REJECTED')),
  CHECK (length("status")>0),
  CHECK (length("manifest_hash")>0)
) STRICT;

CREATE TABLE "territory" (
  "pack_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "territory_id" TEXT NOT NULL,
  "name" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "valid_interval_from" TEXT NOT NULL,
  "valid_interval_to" TEXT,
  "territory_004_territory_id" TEXT,
  PRIMARY KEY ("pack_id", "version", "territory_id"),
  FOREIGN KEY ("pack_id", "version") REFERENCES "country_pack_manifest" ("pack_id", "version"),
  FOREIGN KEY ("pack_id", "version", "territory_004_territory_id") REFERENCES "territory" ("pack_id", "version", "territory_id"),
  CHECK (length("pack_id")>0),
  CHECK (length("version")>0),
  CHECK (length("territory_id")>0),
  CHECK ("kind" IN ('COUNTRY', 'LOCAL_ADMINISTRATIVE')),
  CHECK (length("kind")>0),
  CHECK (length("territory_004_territory_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "boundary_version" (
  "pack_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "boundary_id" TEXT NOT NULL,
  "valid_interval_from" TEXT NOT NULL,
  "valid_interval_to" TEXT,
  "territory_005_territory_id" TEXT NOT NULL,
  "source_dataset_dataset_id" TEXT NOT NULL,
  "source_dataset_version" TEXT NOT NULL,
  PRIMARY KEY ("pack_id", "version", "boundary_id"),
  FOREIGN KEY ("pack_id", "version", "territory_005_territory_id") REFERENCES "territory" ("pack_id", "version", "territory_id"),
  FOREIGN KEY ("source_dataset_dataset_id", "source_dataset_version") REFERENCES "reference_dataset" ("dataset_id", "version"),
  CHECK (length("pack_id")>0),
  CHECK (length("version")>0),
  CHECK (length("boundary_id")>0),
  CHECK (length("territory_005_territory_id")>0),
  CHECK (length("source_dataset_dataset_id")>0),
  CHECK (length("source_dataset_version")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "constituency" (
  "pack_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "constituency_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "valid_interval_from" TEXT NOT NULL,
  "valid_interval_to" TEXT,
  PRIMARY KEY ("pack_id", "version", "constituency_id"),
  FOREIGN KEY ("pack_id", "version") REFERENCES "country_pack_manifest" ("pack_id", "version"),
  CHECK (length("pack_id")>0),
  CHECK (length("version")>0),
  CHECK (length("constituency_id")>0),
  CHECK ("kind" IN ('LOCAL_ELECTORAL')),
  CHECK (length("kind")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "reference_dataset" (
  "dataset_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "as_of" TEXT NOT NULL,
  "source_ref" TEXT NOT NULL,
  "license" TEXT NOT NULL,
  "quality" TEXT,
  PRIMARY KEY ("dataset_id", "version"),
  CHECK (length("dataset_id")>0),
  CHECK (length("version")>0),
  CHECK (CASE WHEN json_valid("source_ref") THEN json_type("source_ref") IN ('object','array') ELSE 0 END)
) STRICT;

CREATE TABLE "cohort" (
  "world_id" TEXT NOT NULL,
  "cohort_id" TEXT NOT NULL,
  "total" INTEGER NOT NULL,
  "category" TEXT NOT NULL,
  "world_country_014_country_instance_id" TEXT NOT NULL,
  "territory_pack_id" TEXT NOT NULL,
  "territory_version" TEXT NOT NULL,
  "territory_territory_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "cohort_id"),
  FOREIGN KEY ("world_id", "world_country_014_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("territory_pack_id", "territory_version", "territory_territory_id") REFERENCES "territory" ("pack_id", "version", "territory_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("cohort_id")>0),
  CHECK ("total">=0),
  CHECK ("category" IN ('RESIDENT_POPULATION')),
  CHECK (length("category")>0),
  CHECK (length("world_country_014_country_instance_id")>0),
  CHECK (length("territory_pack_id")>0),
  CHECK (length("territory_version")>0),
  CHECK (length("territory_territory_id")>0)
) STRICT;

CREATE TABLE "household" (
  "world_id" TEXT NOT NULL,
  "household_id" TEXT NOT NULL,
  "weight" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "household_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("household_id")>0),
  CHECK ((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END)<>'' AND (CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END))-length(replace((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),'.',''))<=1 AND (substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),1,1)<>'0' OR length((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END))=1 OR substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),2,1)='.') AND "weight"<>'-0')
) STRICT;

CREATE TABLE "demographic_flow" (
  "world_id" TEXT NOT NULL,
  "flow_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "count" INTEGER NOT NULL,
  "effective_at" INTEGER NOT NULL,
  "origin_cohort_cohort_id" TEXT,
  "destination_cohort_cohort_id" TEXT,
  PRIMARY KEY ("world_id", "flow_id"),
  FOREIGN KEY ("world_id", "origin_cohort_cohort_id") REFERENCES "cohort" ("world_id", "cohort_id"),
  FOREIGN KEY ("world_id", "destination_cohort_cohort_id") REFERENCES "cohort" ("world_id", "cohort_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("flow_id")>0),
  CHECK ("kind" IN ('BIRTH', 'DEATH', 'INTERNAL_MOVE', 'IMMIGRATION', 'EMIGRATION')),
  CHECK (length("kind")>0),
  CHECK ("count">=0),
  CHECK ("effective_at">=0),
  CHECK (length("origin_cohort_cohort_id")>0),
  CHECK (length("destination_cohort_cohort_id")>0)
) STRICT;

CREATE TABLE "cohort_membership" (
  "world_id" TEXT NOT NULL,
  "character_id" TEXT NOT NULL,
  "membership_period_id" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "cohort_018_cohort_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "character_id", "membership_period_id"),
  FOREIGN KEY ("world_id", "character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "cohort_018_cohort_id") REFERENCES "cohort" ("world_id", "cohort_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("character_id")>0),
  CHECK (length("membership_period_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (length("cohort_018_cohort_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "opinion_observation" (
  "world_id" TEXT NOT NULL,
  "observation_id" TEXT NOT NULL,
  "observed_at" INTEGER NOT NULL,
  "source_ref" TEXT,
  "cohort_021_cohort_id" TEXT NOT NULL,
  "information_claim_125_claim_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "observation_id"),
  FOREIGN KEY ("world_id", "cohort_021_cohort_id") REFERENCES "cohort" ("world_id", "cohort_id"),
  FOREIGN KEY ("world_id", "information_claim_125_claim_id") REFERENCES "information_claim" ("world_id", "claim_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("observation_id")>0),
  CHECK ("observed_at">=0),
  CHECK (length("cohort_021_cohort_id")>0),
  CHECK (length("information_claim_125_claim_id")>0)
) STRICT;

CREATE TABLE "character" (
  "world_id" TEXT NOT NULL,
  "character_id" TEXT NOT NULL,
  "origin" TEXT NOT NULL,
  "life_status" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("character_id")>0),
  CHECK ("origin" IN ('CITIZEN', 'ACTIVIST', 'COMMUNITY_ACTOR')),
  CHECK (length("origin")>0),
  CHECK ("life_status" IN ('ALIVE', 'DEAD')),
  CHECK (length("life_status")>0)
) STRICT;

CREATE TABLE "goal" (
  "world_id" TEXT NOT NULL,
  "goal_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "priority" INTEGER NOT NULL,
  "character_022_character_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "goal_id"),
  FOREIGN KEY ("world_id", "character_022_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("goal_id")>0),
  CHECK ("kind" IN ('PUBLIC_SERVICE', 'POLITICAL_ENTRY', 'COMMUNITY_INTEREST')),
  CHECK (length("kind")>0),
  CHECK ("status" IN ('ACTIVE', 'ACHIEVED', 'ABANDONED')),
  CHECK (length("status")>0),
  CHECK (length("character_022_character_id")>0)
) STRICT;

CREATE TABLE "relationship" (
  "world_id" TEXT NOT NULL,
  "observer_id" TEXT NOT NULL,
  "subject_id" TEXT NOT NULL,
  "created_at" INTEGER NOT NULL,
  "base_affinity" INTEGER NOT NULL,
  "base_trust" INTEGER NOT NULL,
  "base_competence_respect" INTEGER NOT NULL,
  "base_ideological_compatibility" INTEGER NOT NULL,
  PRIMARY KEY ("world_id", "observer_id", "subject_id"),
  FOREIGN KEY ("world_id", "observer_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "subject_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("observer_id")>0),
  CHECK (length("subject_id")>0),
  CHECK ("created_at">=0),
  CHECK ("base_affinity" BETWEEN 0 AND 100),
  CHECK ("base_trust" BETWEEN 0 AND 100),
  CHECK ("base_competence_respect" BETWEEN 0 AND 100),
  CHECK ("base_ideological_compatibility" BETWEEN 0 AND 100),
  CHECK ("observer_id"<>"subject_id")
) STRICT;

CREATE TABLE "memory" (
  "world_id" TEXT NOT NULL,
  "memory_id" TEXT NOT NULL,
  "observed_at" INTEGER NOT NULL,
  "significance" INTEGER NOT NULL,
  "character_028_character_id" TEXT NOT NULL,
  "actor_observation_029_observation_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "memory_id"),
  FOREIGN KEY ("world_id", "character_028_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "actor_observation_029_observation_id", "character_028_character_id") REFERENCES "actor_observation" ("world_id", "observation_id", "character_030_character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("memory_id")>0),
  CHECK ("observed_at">=0),
  CHECK ("significance">=0),
  CHECK ("significance"<=100),
  CHECK (length("character_028_character_id")>0),
  CHECK (length("actor_observation_029_observation_id")>0)
) STRICT;

CREATE TABLE "agent_intent" (
  "world_id" TEXT NOT NULL,
  "intent_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "expires_at" INTEGER,
  "action_ref" TEXT,
  "character_031_character_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "intent_id"),
  FOREIGN KEY ("world_id", "character_031_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("intent_id")>0),
  CHECK ("status" IN ('PROPOSED', 'DISPATCHED', 'EXPIRED', 'WITHDRAWN', 'RESOLVED')),
  CHECK (length("status")>0),
  CHECK ("expires_at">=0),
  CHECK (length("character_031_character_id")>0)
) STRICT;

CREATE TABLE "relationship_modifier" (
  "world_id" TEXT NOT NULL,
  "modifier_id" TEXT NOT NULL,
  "dimension" TEXT NOT NULL,
  "amplitude" TEXT NOT NULL,
  "created_at" INTEGER NOT NULL,
  "persistence_policy" TEXT NOT NULL,
  "relationship_025_observer_id" TEXT NOT NULL,
  "relationship_025_subject_id" TEXT NOT NULL,
  "actor_observation_026_observation_id" TEXT NOT NULL,
  "rule_version_027_rule_id" TEXT NOT NULL,
  "rule_version_027_version" TEXT NOT NULL,
  "category" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "modifier_id"),
  UNIQUE ("world_id", "relationship_025_observer_id", "relationship_025_subject_id", "actor_observation_026_observation_id", "rule_version_027_rule_id", "rule_version_027_version", "dimension"),
  FOREIGN KEY ("world_id", "relationship_025_observer_id", "relationship_025_subject_id") REFERENCES "relationship" ("world_id", "observer_id", "subject_id"),
  FOREIGN KEY ("world_id", "actor_observation_026_observation_id", "relationship_025_observer_id") REFERENCES "actor_observation" ("world_id", "observation_id", "character_030_character_id"),
  FOREIGN KEY ("world_id", "rule_version_027_rule_id", "rule_version_027_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("modifier_id")>0),
  CHECK ("dimension" IN ('AFFINITY', 'TRUST', 'COMPETENCE_RESPECT', 'IDEOLOGICAL_COMPATIBILITY')),
  CHECK (length("dimension")>0),
  CHECK ((CASE WHEN substr("amplitude",1,1)='-' THEN substr("amplitude",2) ELSE "amplitude" END)<>'' AND (CASE WHEN substr("amplitude",1,1)='-' THEN substr("amplitude",2) ELSE "amplitude" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("amplitude",1,1)='-' THEN substr("amplitude",2) ELSE "amplitude" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("amplitude",1,1)='-' THEN substr("amplitude",2) ELSE "amplitude" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("amplitude",1,1)='-' THEN substr("amplitude",2) ELSE "amplitude" END))-length(replace((CASE WHEN substr("amplitude",1,1)='-' THEN substr("amplitude",2) ELSE "amplitude" END),'.',''))<=1 AND (substr((CASE WHEN substr("amplitude",1,1)='-' THEN substr("amplitude",2) ELSE "amplitude" END),1,1)<>'0' OR length((CASE WHEN substr("amplitude",1,1)='-' THEN substr("amplitude",2) ELSE "amplitude" END))=1 OR substr((CASE WHEN substr("amplitude",1,1)='-' THEN substr("amplitude",2) ELSE "amplitude" END),2,1)='.') AND "amplitude"<>'-0'),
  CHECK ("created_at">=0),
  CHECK (CASE WHEN json_valid("persistence_policy") THEN json_type("persistence_policy") IN ('object','array') ELSE 0 END),
  CHECK (length("relationship_025_observer_id")>0),
  CHECK (length("relationship_025_subject_id")>0),
  CHECK (length("actor_observation_026_observation_id")>0),
  CHECK (length("rule_version_027_rule_id")>0),
  CHECK (length("rule_version_027_version")>0),
  CHECK (length("category")>0)
) STRICT;

CREATE TABLE "actor_observation" (
  "world_id" TEXT NOT NULL,
  "observation_id" TEXT NOT NULL,
  "observed_at" INTEGER NOT NULL,
  "visibility" TEXT NOT NULL,
  "character_030_character_id" TEXT NOT NULL,
  "claim_claim_id" TEXT,
  "fact_fact_id" TEXT,
  PRIMARY KEY ("world_id", "observation_id"),
  UNIQUE ("world_id", "observation_id", "character_030_character_id"),
  FOREIGN KEY ("world_id", "character_030_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "claim_claim_id") REFERENCES "information_claim" ("world_id", "claim_id"),
  FOREIGN KEY ("world_id", "fact_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("observation_id")>0),
  CHECK ("observed_at">=0),
  CHECK ("visibility" IN ('PUBLIC', 'RESTRICTED')),
  CHECK (length("visibility")>0),
  CHECK (length("character_030_character_id")>0),
  CHECK (length("claim_claim_id")>0),
  CHECK (length("fact_fact_id")>0),
  CHECK (("claim_claim_id" IS NOT NULL) + ("fact_fact_id" IS NOT NULL) = 1)
) STRICT;

CREATE TABLE "rule_version" (
  "world_id" TEXT NOT NULL,
  "rule_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "recorded_at" INTEGER NOT NULL,
  "source_ref" TEXT,
  "world_country_034_country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "rule_id", "version"),
  FOREIGN KEY ("world_id", "world_country_034_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("rule_id")>0),
  CHECK (length("version")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK ("recorded_at">=0),
  CHECK (length("world_country_034_country_instance_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "office_definition" (
  "world_id" TEXT NOT NULL,
  "office_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "world_country_035_country_instance_id" TEXT NOT NULL,
  "term_rule_rule_id" TEXT,
  "term_rule_version" TEXT,
  PRIMARY KEY ("world_id", "office_id", "version"),
  FOREIGN KEY ("world_id", "world_country_035_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "term_rule_rule_id", "term_rule_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("office_id")>0),
  CHECK (length("version")>0),
  CHECK ("kind" IN ('LOCAL_COUNCILLOR', 'LOCAL_EXECUTIVE')),
  CHECK (length("kind")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (length("world_country_035_country_instance_id")>0),
  CHECK (length("term_rule_rule_id")>0),
  CHECK (length("term_rule_version")>0),
  CHECK (("term_rule_rule_id" IS NULL AND "term_rule_version" IS NULL) OR ("term_rule_rule_id" IS NOT NULL AND "term_rule_version" IS NOT NULL)),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "mandate" (
  "world_id" TEXT NOT NULL,
  "mandate_id" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "status" TEXT NOT NULL,
  "character_038_character_id" TEXT NOT NULL,
  "office_definition_039_office_id" TEXT NOT NULL,
  "office_definition_039_version" TEXT NOT NULL,
  "jurisdiction_040_jurisdiction_id" TEXT NOT NULL,
  "certified_result_057_election_id" TEXT,
  "certified_result_057_result_version" TEXT,
  PRIMARY KEY ("world_id", "mandate_id"),
  UNIQUE ("world_id", "mandate_id", "character_038_character_id"),
  FOREIGN KEY ("world_id", "character_038_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "office_definition_039_office_id", "office_definition_039_version") REFERENCES "office_definition" ("world_id", "office_id", "version"),
  FOREIGN KEY ("world_id", "jurisdiction_040_jurisdiction_id") REFERENCES "jurisdiction" ("world_id", "jurisdiction_id"),
  FOREIGN KEY ("world_id", "certified_result_057_election_id", "certified_result_057_result_version") REFERENCES "certified_result" ("world_id", "election_id", "result_version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("mandate_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK ("status" IN ('PENDING', 'ACTIVE', 'SUSPENDED', 'ENDED')),
  CHECK (length("status")>0),
  CHECK (length("character_038_character_id")>0),
  CHECK (length("office_definition_039_office_id")>0),
  CHECK (length("office_definition_039_version")>0),
  CHECK (length("jurisdiction_040_jurisdiction_id")>0),
  CHECK (length("certified_result_057_election_id")>0),
  CHECK (length("certified_result_057_result_version")>0),
  CHECK (("certified_result_057_election_id" IS NULL AND "certified_result_057_result_version" IS NULL) OR ("certified_result_057_election_id" IS NOT NULL AND "certified_result_057_result_version" IS NOT NULL)),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "mandate_status_history" (
  "world_id" TEXT NOT NULL,
  "mandate_id" TEXT NOT NULL,
  "change_id" TEXT NOT NULL,
  "effective_at" INTEGER NOT NULL,
  "recorded_at" INTEGER NOT NULL,
  "resulting_status" TEXT NOT NULL,
  "reason_fact_fact_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "mandate_id", "change_id"),
  FOREIGN KEY ("world_id", "mandate_id") REFERENCES "mandate" ("world_id", "mandate_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "reason_fact_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  CHECK (length("world_id")>0),
  CHECK (length("mandate_id")>0),
  CHECK (length("change_id")>0),
  CHECK ("effective_at">=0),
  CHECK ("recorded_at">=0),
  CHECK ("resulting_status" IN ('PENDING', 'ACTIVE', 'SUSPENDED', 'ENDED')),
  CHECK (length("resulting_status")>0),
  CHECK (length("reason_fact_fact_id")>0)
) STRICT;

CREATE TABLE "jurisdiction" (
  "world_id" TEXT NOT NULL,
  "jurisdiction_id" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "world_country_036_country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "jurisdiction_id"),
  FOREIGN KEY ("world_id", "world_country_036_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("jurisdiction_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (length("world_country_036_country_instance_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "office_incompatibility" (
  "world_id" TEXT NOT NULL,
  "office_pair_id" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "condition_ref" TEXT NOT NULL,
  "rule_version_ref_rule_id" TEXT NOT NULL,
  "rule_version_ref_version" TEXT NOT NULL,
  "office_a_office_id" TEXT NOT NULL,
  "office_a_version" TEXT NOT NULL,
  "office_b_office_id" TEXT NOT NULL,
  "office_b_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "rule_version_ref_rule_id", "rule_version_ref_version", "office_pair_id"),
  FOREIGN KEY ("world_id", "office_a_office_id", "office_a_version") REFERENCES "office_definition" ("world_id", "office_id", "version"),
  FOREIGN KEY ("world_id", "office_b_office_id", "office_b_version") REFERENCES "office_definition" ("world_id", "office_id", "version"),
  FOREIGN KEY ("world_id", "rule_version_ref_rule_id", "rule_version_ref_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("office_pair_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (CASE WHEN json_valid("condition_ref") THEN json_type("condition_ref") IN ('object','array') ELSE 0 END),
  CHECK (length("rule_version_ref_rule_id")>0),
  CHECK (length("rule_version_ref_version")>0),
  CHECK (length("office_a_office_id")>0),
  CHECK (length("office_a_version")>0),
  CHECK (length("office_b_office_id")>0),
  CHECK (length("office_b_version")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "party" (
  "world_id" TEXT NOT NULL,
  "party_id" TEXT NOT NULL,
  "recognition_status" TEXT,
  "statute_version" TEXT NOT NULL,
  "world_country_045_country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "party_id"),
  UNIQUE ("world_id", "party_id", "statute_version"),
  FOREIGN KEY ("world_id", "world_country_045_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "party_id", "statute_version") REFERENCES "party_statute_version" ("world_id", "party_id", "version") DEFERRABLE INITIALLY DEFERRED,
  CHECK (length("world_id")>0),
  CHECK (length("party_id")>0),
  CHECK (length("statute_version")>0),
  CHECK (length("world_country_045_country_instance_id")>0)
) STRICT;

CREATE TABLE "membership" (
  "world_id" TEXT NOT NULL,
  "membership_id" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "status" TEXT NOT NULL,
  "party_046_party_id" TEXT NOT NULL,
  "character_047_character_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "membership_id"),
  FOREIGN KEY ("world_id", "party_046_party_id") REFERENCES "party" ("world_id", "party_id"),
  FOREIGN KEY ("world_id", "character_047_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("membership_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK ("status" IN ('NONE', 'REQUESTED', 'MEMBER', 'REFUSED', 'EXITED')),
  CHECK (length("status")>0),
  CHECK (length("party_046_party_id")>0),
  CHECK (length("character_047_character_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "nomination" (
  "world_id" TEXT NOT NULL,
  "nomination_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "decided_at" INTEGER,
  "party_048_party_id" TEXT NOT NULL,
  "character_049_character_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "nomination_id"),
  UNIQUE ("world_id", "nomination_id", "character_049_character_id"),
  FOREIGN KEY ("world_id", "party_048_party_id") REFERENCES "party" ("world_id", "party_id"),
  FOREIGN KEY ("world_id", "character_049_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("nomination_id")>0),
  CHECK ("status" IN ('SUBMITTED', 'ACCEPTED', 'REFUSED')),
  CHECK (length("status")>0),
  CHECK ("decided_at">=0),
  CHECK (length("party_048_party_id")>0),
  CHECK (length("character_049_character_id")>0)
) STRICT;

CREATE TABLE "candidacy" (
  "world_id" TEXT NOT NULL,
  "candidacy_id" TEXT NOT NULL,
  "route" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "registered_at" INTEGER,
  "character_050_character_id" TEXT NOT NULL,
  "nomination_051_nomination_id" TEXT,
  "election_052_election_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "candidacy_id"),
  UNIQUE ("world_id", "candidacy_id", "election_052_election_id"),
  FOREIGN KEY ("world_id", "character_050_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "nomination_051_nomination_id", "character_050_character_id") REFERENCES "nomination" ("world_id", "nomination_id", "character_049_character_id"),
  FOREIGN KEY ("world_id", "election_052_election_id") REFERENCES "election" ("world_id", "election_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("candidacy_id")>0),
  CHECK ("route" IN ('PARTY_NOMINATION', 'INDEPENDENT')),
  CHECK (length("route")>0),
  CHECK ("status" IN ('DRAFT', 'SUBMITTED', 'REGISTERED', 'REJECTED', 'WITHDRAWN', 'CLOSED')),
  CHECK (length("status")>0),
  CHECK ("registered_at">=0),
  CHECK (length("character_050_character_id")>0),
  CHECK (length("nomination_051_nomination_id")>0),
  CHECK (length("election_052_election_id")>0)
) STRICT;

CREATE TABLE "election" (
  "world_id" TEXT NOT NULL,
  "election_id" TEXT NOT NULL,
  "open_at" INTEGER NOT NULL,
  "close_at" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "office_definition_053_office_id" TEXT NOT NULL,
  "office_definition_053_version" TEXT NOT NULL,
  "constituency_054_pack_id" TEXT NOT NULL,
  "constituency_054_version" TEXT NOT NULL,
  "constituency_054_constituency_id" TEXT NOT NULL,
  "rule_version_rule_id" TEXT NOT NULL,
  "rule_version_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "election_id"),
  FOREIGN KEY ("world_id", "office_definition_053_office_id", "office_definition_053_version") REFERENCES "office_definition" ("world_id", "office_id", "version"),
  FOREIGN KEY ("constituency_054_pack_id", "constituency_054_version", "constituency_054_constituency_id") REFERENCES "constituency" ("pack_id", "version", "constituency_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "rule_version_rule_id", "rule_version_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("election_id")>0),
  CHECK ("open_at">=0),
  CHECK ("close_at">=0),
  CHECK ("status" IN ('SCHEDULED', 'OPEN', 'CLOSED', 'COUNTED', 'CERTIFIED', 'DISPUTED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("office_definition_053_office_id")>0),
  CHECK (length("office_definition_053_version")>0),
  CHECK (length("constituency_054_pack_id")>0),
  CHECK (length("constituency_054_version")>0),
  CHECK (length("constituency_054_constituency_id")>0),
  CHECK (length("rule_version_rule_id")>0),
  CHECK (length("rule_version_version")>0),
  CHECK ("close_at">"open_at")
) STRICT;

CREATE TABLE "ballot" (
  "world_id" TEXT NOT NULL,
  "ballot_id" TEXT NOT NULL,
  "weight" TEXT NOT NULL,
  "validity" TEXT NOT NULL,
  "election_055_election_id" TEXT NOT NULL,
  "choice_option_option_id" TEXT,
  PRIMARY KEY ("world_id", "ballot_id"),
  FOREIGN KEY ("world_id", "election_055_election_id") REFERENCES "election" ("world_id", "election_id"),
  FOREIGN KEY ("world_id", "election_055_election_id", "choice_option_option_id") REFERENCES "election_option" ("world_id", "election_id", "option_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("ballot_id")>0),
  CHECK ((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END)<>'' AND (CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END))-length(replace((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),'.',''))<=1 AND (substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),1,1)<>'0' OR length((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END))=1 OR substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),2,1)='.') AND "weight"<>'-0'),
  CHECK (CASE WHEN json_valid("validity") THEN json_type("validity") IN ('object','array') ELSE 0 END),
  CHECK (length("election_055_election_id")>0),
  CHECK (length("choice_option_option_id")>0)
) STRICT;

CREATE TABLE "certified_result" (
  "world_id" TEXT NOT NULL,
  "election_id" TEXT NOT NULL,
  "result_version" TEXT NOT NULL,
  "certified_at" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "electorate_snapshot_158_snapshot_version" TEXT NOT NULL,
  "rule_version_rule_id" TEXT NOT NULL,
  "rule_version_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "election_id", "result_version"),
  FOREIGN KEY ("world_id", "election_id") REFERENCES "election" ("world_id", "election_id"),
  FOREIGN KEY ("world_id", "election_id", "electorate_snapshot_158_snapshot_version") REFERENCES "electorate_snapshot" ("world_id", "election_id", "snapshot_version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "rule_version_rule_id", "rule_version_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("election_id")>0),
  CHECK (length("result_version")>0),
  CHECK ("certified_at">=0),
  CHECK ("status" IN ('CERTIFIED', 'SUPERSEDED')),
  CHECK (length("status")>0),
  CHECK (length("electorate_snapshot_158_snapshot_version")>0),
  CHECK (length("rule_version_rule_id")>0),
  CHECK (length("rule_version_version")>0)
) STRICT;

CREATE TABLE "campaign_activity" (
  "world_id" TEXT NOT NULL,
  "activity_id" TEXT NOT NULL,
  "window_from" INTEGER NOT NULL,
  "window_to" INTEGER,
  "status" TEXT NOT NULL,
  "candidacy_058_candidacy_id" TEXT NOT NULL,
  "agenda_reservation_061_reservation_id" TEXT,
  PRIMARY KEY ("world_id", "activity_id"),
  FOREIGN KEY ("world_id", "candidacy_058_candidacy_id") REFERENCES "candidacy" ("world_id", "candidacy_id"),
  FOREIGN KEY ("world_id", "agenda_reservation_061_reservation_id") REFERENCES "agenda_reservation" ("world_id", "reservation_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("activity_id")>0),
  CHECK ("window_from">=0),
  CHECK ("window_to">=0),
  CHECK ("status" IN ('PLANNED', 'COMPLETED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("candidacy_058_candidacy_id")>0),
  CHECK (length("agenda_reservation_061_reservation_id")>0)
) STRICT;

CREATE TABLE "campaign_commitment" (
  "world_id" TEXT NOT NULL,
  "pledge_id" TEXT NOT NULL,
  "promised_at" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "due_at" INTEGER,
  "candidacy_059_candidacy_id" TEXT NOT NULL,
  "campaign_activity_060_activity_id" TEXT,
  PRIMARY KEY ("world_id", "pledge_id"),
  FOREIGN KEY ("world_id", "candidacy_059_candidacy_id") REFERENCES "candidacy" ("world_id", "candidacy_id"),
  FOREIGN KEY ("world_id", "campaign_activity_060_activity_id") REFERENCES "campaign_activity" ("world_id", "activity_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("pledge_id")>0),
  CHECK ("promised_at">=0),
  CHECK ("status" IN ('OPEN', 'FULFILLED', 'WITHDRAWN')),
  CHECK (length("status")>0),
  CHECK ("due_at">=0),
  CHECK (length("candidacy_059_candidacy_id")>0),
  CHECK (length("campaign_activity_060_activity_id")>0)
) STRICT;

CREATE TABLE "party_decision" (
  "world_id" TEXT NOT NULL,
  "decision_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "party_062_party_id" TEXT NOT NULL,
  "party_statute_version_165_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "decision_id"),
  FOREIGN KEY ("world_id", "party_062_party_id") REFERENCES "party" ("world_id", "party_id"),
  FOREIGN KEY ("world_id", "party_062_party_id", "party_statute_version_165_version") REFERENCES "party_statute_version" ("world_id", "party_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("decision_id")>0),
  CHECK ("kind" IN ('ADMISSION', 'NOMINATION')),
  CHECK (length("kind")>0),
  CHECK ("status" IN ('PENDING', 'ACCEPTED', 'REFUSED')),
  CHECK (length("status")>0),
  CHECK (length("party_062_party_id")>0),
  CHECK (length("party_statute_version_165_version")>0)
) STRICT;

CREATE TABLE "assembly" (
  "world_id" TEXT NOT NULL,
  "assembly_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "jurisdiction_064_jurisdiction_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "assembly_id"),
  FOREIGN KEY ("world_id", "jurisdiction_064_jurisdiction_id") REFERENCES "jurisdiction" ("world_id", "jurisdiction_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("assembly_id")>0),
  CHECK ("kind" IN ('LOCAL_COUNCIL')),
  CHECK (length("kind")>0),
  CHECK (length("jurisdiction_064_jurisdiction_id")>0)
) STRICT;

CREATE TABLE "session" (
  "world_id" TEXT NOT NULL,
  "session_id" TEXT NOT NULL,
  "opens_at" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "assembly_065_assembly_id" TEXT NOT NULL,
  "quorum_rule_rule_id" TEXT NOT NULL,
  "quorum_rule_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "session_id"),
  FOREIGN KEY ("world_id", "assembly_065_assembly_id") REFERENCES "assembly" ("world_id", "assembly_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "quorum_rule_rule_id", "quorum_rule_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("session_id")>0),
  CHECK ("opens_at">=0),
  CHECK ("status" IN ('SCHEDULED', 'OPEN', 'CLOSED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("assembly_065_assembly_id")>0),
  CHECK (length("quorum_rule_rule_id")>0),
  CHECK (length("quorum_rule_version")>0)
) STRICT;

CREATE TABLE "bill" (
  "world_id" TEXT NOT NULL,
  "bill_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "submitted_at" INTEGER,
  PRIMARY KEY ("world_id", "bill_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("bill_id")>0),
  CHECK (length("version")>0),
  CHECK ("status" IN ('DRAFT', 'SUBMITTED', 'DELIBERATION', 'ADOPTED', 'REJECTED', 'WITHDRAWN')),
  CHECK (length("status")>0),
  CHECK ("submitted_at">=0)
) STRICT;

CREATE TABLE "amendment" (
  "world_id" TEXT NOT NULL,
  "amendment_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "proposed_at" INTEGER NOT NULL,
  "bill_067_bill_id" TEXT NOT NULL,
  "bill_067_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "amendment_id"),
  FOREIGN KEY ("world_id", "bill_067_bill_id", "bill_067_version") REFERENCES "bill" ("world_id", "bill_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("amendment_id")>0),
  CHECK ("status" IN ('PROPOSED', 'ADOPTED', 'REJECTED', 'WITHDRAWN')),
  CHECK (length("status")>0),
  CHECK ("proposed_at">=0),
  CHECK (length("bill_067_bill_id")>0),
  CHECK (length("bill_067_version")>0)
) STRICT;

CREATE TABLE "vote" (
  "world_id" TEXT NOT NULL,
  "vote_id" TEXT NOT NULL,
  "choice" TEXT NOT NULL,
  "cast_at" INTEGER NOT NULL,
  "session_068_session_id" TEXT NOT NULL,
  "mandate_mandate_id" TEXT NOT NULL,
  "vote_subject_166_subject_id" TEXT NOT NULL,
  "vote_subject_166_version" TEXT NOT NULL,
  "round_id" TEXT NOT NULL,
  "voter_character_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "vote_id"),
  UNIQUE ("world_id", "voter_character_id", "vote_subject_166_subject_id", "vote_subject_166_version", "round_id"),
  FOREIGN KEY ("world_id", "session_068_session_id") REFERENCES "session" ("world_id", "session_id"),
  FOREIGN KEY ("world_id", "mandate_mandate_id", "voter_character_id") REFERENCES "mandate" ("world_id", "mandate_id", "character_038_character_id"),
  FOREIGN KEY ("world_id", "vote_subject_166_subject_id", "vote_subject_166_version") REFERENCES "vote_subject" ("world_id", "subject_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("vote_id")>0),
  CHECK ("choice" IN ('FOR', 'AGAINST', 'ABSTAIN')),
  CHECK (length("choice")>0),
  CHECK ("cast_at">=0),
  CHECK (length("session_068_session_id")>0),
  CHECK (length("mandate_mandate_id")>0),
  CHECK (length("vote_subject_166_subject_id")>0),
  CHECK (length("vote_subject_166_version")>0),
  CHECK (length("round_id")>0),
  CHECK (length("voter_character_id")>0)
) STRICT;

CREATE TABLE "enacted_act" (
  "world_id" TEXT NOT NULL,
  "act_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "adopted_at" INTEGER NOT NULL,
  "effective_at" INTEGER,
  "status" TEXT NOT NULL,
  "bill_071_bill_id" TEXT NOT NULL,
  "bill_071_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "act_id", "version"),
  FOREIGN KEY ("world_id", "bill_071_bill_id", "bill_071_version") REFERENCES "bill" ("world_id", "bill_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("act_id")>0),
  CHECK (length("version")>0),
  CHECK ("adopted_at">=0),
  CHECK ("effective_at">=0),
  CHECK ("status" IN ('ADOPTED', 'EFFECTIVE')),
  CHECK (length("status")>0),
  CHECK (length("bill_071_bill_id")>0),
  CHECK (length("bill_071_version")>0)
) STRICT;

CREATE TABLE "government_composition" (
  "world_id" TEXT NOT NULL,
  "formation_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "effective_at" INTEGER,
  PRIMARY KEY ("world_id", "formation_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("formation_id")>0),
  CHECK (length("version")>0),
  CHECK ("status" IN ('PROPOSED', 'AUTHORIZED', 'EFFECTIVE')),
  CHECK (length("status")>0),
  CHECK ("effective_at">=0)
) STRICT;

CREATE TABLE "agenda" (
  "world_id" TEXT NOT NULL,
  "agenda_id" TEXT NOT NULL,
  "window_from" INTEGER NOT NULL,
  "window_to" INTEGER,
  "capacity" TEXT NOT NULL,
  "character_073_character_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "agenda_id"),
  FOREIGN KEY ("world_id", "character_073_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("agenda_id")>0),
  CHECK ("window_from">=0),
  CHECK ("window_to">=0),
  CHECK ((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END)<>'' AND (CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END))-length(replace((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),'.',''))<=1 AND (substr((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),1,1)<>'0' OR length((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END))=1 OR substr((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),2,1)='.') AND "capacity"<>'-0'),
  CHECK (length("character_073_character_id")>0)
) STRICT;

CREATE TABLE "task" (
  "world_id" TEXT NOT NULL,
  "task_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "due_at" INTEGER,
  "case_078_case_id" TEXT,
  "execution_plan_080_plan_id" TEXT,
  "execution_plan_080_version" TEXT,
  "authority_ref_kind" TEXT NOT NULL,
  "authority_ref_mandate_mandate_id" TEXT,
  "authority_ref_act_act_id" TEXT,
  "authority_ref_act_version" TEXT,
  "authority_ref_judgment_judgment_id" TEXT,
  "authority_ref_judgment_version" TEXT,
  PRIMARY KEY ("world_id", "task_id"),
  FOREIGN KEY ("world_id", "case_078_case_id") REFERENCES "case" ("world_id", "case_id"),
  FOREIGN KEY ("world_id", "execution_plan_080_plan_id", "execution_plan_080_version") REFERENCES "execution_plan" ("world_id", "plan_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "authority_ref_mandate_mandate_id") REFERENCES "mandate" ("world_id", "mandate_id"),
  FOREIGN KEY ("world_id", "authority_ref_act_act_id", "authority_ref_act_version") REFERENCES "enacted_act" ("world_id", "act_id", "version"),
  FOREIGN KEY ("world_id", "authority_ref_judgment_judgment_id", "authority_ref_judgment_version") REFERENCES "judgment" ("world_id", "judgment_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("task_id")>0),
  CHECK ("status" IN ('OPEN', 'OFFERED', 'ASSIGNED', 'RUNNING', 'BLOCKED', 'DONE', 'EXPIRED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK ("due_at">=0),
  CHECK (length("case_078_case_id")>0),
  CHECK (length("execution_plan_080_plan_id")>0),
  CHECK (length("execution_plan_080_version")>0),
  CHECK ("authority_ref_kind" IN ('MANDATE', 'ACT', 'JUDGMENT')),
  CHECK (length("authority_ref_kind")>0),
  CHECK (length("authority_ref_mandate_mandate_id")>0),
  CHECK (length("authority_ref_act_act_id")>0),
  CHECK (length("authority_ref_act_version")>0),
  CHECK (length("authority_ref_judgment_judgment_id")>0),
  CHECK (length("authority_ref_judgment_version")>0),
  CHECK (("execution_plan_080_plan_id" IS NULL AND "execution_plan_080_version" IS NULL) OR ("execution_plan_080_plan_id" IS NOT NULL AND "execution_plan_080_version" IS NOT NULL)),
  CHECK (("authority_ref_act_act_id" IS NULL AND "authority_ref_act_version" IS NULL) OR ("authority_ref_act_act_id" IS NOT NULL AND "authority_ref_act_version" IS NOT NULL)),
  CHECK (("authority_ref_judgment_judgment_id" IS NULL AND "authority_ref_judgment_version" IS NULL) OR ("authority_ref_judgment_judgment_id" IS NOT NULL AND "authority_ref_judgment_version" IS NOT NULL)),
  CHECK (("authority_ref_kind" IS 'MANDATE' AND "authority_ref_mandate_mandate_id" IS NOT NULL AND "authority_ref_act_act_id" IS NULL AND "authority_ref_act_version" IS NULL AND "authority_ref_judgment_judgment_id" IS NULL AND "authority_ref_judgment_version" IS NULL) OR ("authority_ref_kind" IS 'ACT' AND "authority_ref_act_act_id" IS NOT NULL AND "authority_ref_act_version" IS NOT NULL AND "authority_ref_mandate_mandate_id" IS NULL AND "authority_ref_judgment_judgment_id" IS NULL AND "authority_ref_judgment_version" IS NULL) OR ("authority_ref_kind" IS 'JUDGMENT' AND "authority_ref_judgment_judgment_id" IS NOT NULL AND "authority_ref_judgment_version" IS NOT NULL AND "authority_ref_mandate_mandate_id" IS NULL AND "authority_ref_act_act_id" IS NULL AND "authority_ref_act_version" IS NULL))
) STRICT;

CREATE TABLE "delegation" (
  "world_id" TEXT NOT NULL,
  "offer_id" TEXT NOT NULL,
  "offered_at" INTEGER NOT NULL,
  "expires_at" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "task_076_task_id" TEXT NOT NULL,
  "character_077_character_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "offer_id"),
  UNIQUE ("world_id", "offer_id", "task_076_task_id", "character_077_character_id"),
  FOREIGN KEY ("world_id", "task_076_task_id") REFERENCES "task" ("world_id", "task_id"),
  FOREIGN KEY ("world_id", "character_077_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("offer_id")>0),
  CHECK ("offered_at">=0),
  CHECK ("expires_at">=0),
  CHECK ("status" IN ('OFFERED', 'ACCEPTED', 'REFUSED', 'EXPIRED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("task_076_task_id")>0),
  CHECK (length("character_077_character_id")>0)
) STRICT;

CREATE TABLE "case" (
  "world_id" TEXT NOT NULL,
  "case_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "opened_at" INTEGER NOT NULL,
  PRIMARY KEY ("world_id", "case_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("case_id")>0),
  CHECK ("kind" IN ('SERVICE_REQUEST', 'PROJECT_FOLLOWUP')),
  CHECK (length("kind")>0),
  CHECK ("status" IN ('OPEN', 'CLOSED')),
  CHECK (length("status")>0),
  CHECK ("opened_at">=0)
) STRICT;

CREATE TABLE "execution_plan" (
  "world_id" TEXT NOT NULL,
  "plan_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "enacted_act_079_act_id" TEXT NOT NULL,
  "enacted_act_079_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "plan_id", "version"),
  FOREIGN KEY ("world_id", "enacted_act_079_act_id", "enacted_act_079_version") REFERENCES "enacted_act" ("world_id", "act_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("plan_id")>0),
  CHECK (length("version")>0),
  CHECK ("status" IN ('DRAFT', 'AUTHORIZED', 'SUPERSEDED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("enacted_act_079_act_id")>0),
  CHECK (length("enacted_act_079_version")>0)
) STRICT;

CREATE TABLE "task_outcome" (
  "world_id" TEXT NOT NULL,
  "outcome_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "completed_at" INTEGER NOT NULL,
  "task_081_task_id" TEXT NOT NULL,
  "proof_fact_fact_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "outcome_id"),
  FOREIGN KEY ("world_id", "task_081_task_id") REFERENCES "task" ("world_id", "task_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "proof_fact_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  CHECK (length("world_id")>0),
  CHECK (length("outcome_id")>0),
  CHECK ("status" IN ('VERIFIED', 'REJECTED')),
  CHECK (length("status")>0),
  CHECK ("completed_at">=0),
  CHECK (length("task_081_task_id")>0),
  CHECK (length("proof_fact_fact_id")>0)
) STRICT;

CREATE TABLE "agenda_reservation" (
  "world_id" TEXT NOT NULL,
  "reservation_id" TEXT NOT NULL,
  "interval_from" INTEGER NOT NULL,
  "interval_to" INTEGER,
  "status" TEXT NOT NULL,
  "agenda_074_agenda_id" TEXT NOT NULL,
  "task_075_task_id" TEXT,
  "task_assignment_173_assignment_id" TEXT,
  PRIMARY KEY ("world_id", "reservation_id"),
  FOREIGN KEY ("world_id", "agenda_074_agenda_id") REFERENCES "agenda" ("world_id", "agenda_id"),
  FOREIGN KEY ("world_id", "task_075_task_id") REFERENCES "task" ("world_id", "task_id"),
  FOREIGN KEY ("world_id", "task_assignment_173_assignment_id") REFERENCES "task_assignment" ("world_id", "assignment_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("reservation_id")>0),
  CHECK ("interval_from">=0),
  CHECK ("interval_to">=0),
  CHECK ("status" IN ('RESERVED', 'RELEASED', 'CONSUMED')),
  CHECK (length("status")>0),
  CHECK (length("agenda_074_agenda_id")>0),
  CHECK (length("task_075_task_id")>0),
  CHECK (length("task_assignment_173_assignment_id")>0)
) STRICT;

CREATE TABLE "case_file" (
  "world_id" TEXT NOT NULL,
  "review_id" TEXT NOT NULL,
  "kind" TEXT,
  "status" TEXT,
  "filed_at" INTEGER NOT NULL,
  PRIMARY KEY ("world_id", "review_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("review_id")>0),
  CHECK ("filed_at">=0)
) STRICT;

CREATE TABLE "audit_finding" (
  "world_id" TEXT NOT NULL,
  "finding_id" TEXT NOT NULL,
  "status" TEXT,
  "recorded_at" INTEGER NOT NULL,
  "case_file_082_review_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "finding_id"),
  FOREIGN KEY ("world_id", "case_file_082_review_id") REFERENCES "case_file" ("world_id", "review_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("finding_id")>0),
  CHECK ("recorded_at">=0),
  CHECK (length("case_file_082_review_id")>0)
) STRICT;

CREATE TABLE "judgment" (
  "world_id" TEXT NOT NULL,
  "judgment_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "effective_at" INTEGER,
  "status" TEXT,
  "case_file_083_review_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "judgment_id", "version"),
  FOREIGN KEY ("world_id", "case_file_083_review_id") REFERENCES "case_file" ("world_id", "review_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("judgment_id")>0),
  CHECK (length("version")>0),
  CHECK ("effective_at">=0),
  CHECK (length("case_file_083_review_id")>0)
) STRICT;

CREATE TABLE "remedy" (
  "world_id" TEXT NOT NULL,
  "remedy_id" TEXT NOT NULL,
  "kind" TEXT,
  "status" TEXT,
  "effective_at" INTEGER,
  "judgment_084_judgment_id" TEXT NOT NULL,
  "judgment_084_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "remedy_id"),
  FOREIGN KEY ("world_id", "judgment_084_judgment_id", "judgment_084_version") REFERENCES "judgment" ("world_id", "judgment_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("remedy_id")>0),
  CHECK ("effective_at">=0),
  CHECK (length("judgment_084_judgment_id")>0),
  CHECK (length("judgment_084_version")>0)
) STRICT;

CREATE TABLE "interest_disclosure" (
  "world_id" TEXT NOT NULL,
  "disclosure_id" TEXT NOT NULL,
  "submitted_at" INTEGER NOT NULL,
  "visibility" TEXT NOT NULL,
  "status" TEXT,
  "character_085_character_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "disclosure_id"),
  FOREIGN KEY ("world_id", "character_085_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("disclosure_id")>0),
  CHECK ("submitted_at">=0),
  CHECK ("visibility" IN ('PUBLIC', 'RESTRICTED')),
  CHECK (length("visibility")>0),
  CHECK (length("character_085_character_id")>0)
) STRICT;

CREATE TABLE "account" (
  "world_id" TEXT NOT NULL,
  "account_id" TEXT NOT NULL,
  "currency" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "account_owner_owner_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "account_id"),
  FOREIGN KEY ("world_id", "account_owner_owner_id") REFERENCES "account_owner" ("world_id", "owner_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("account_id")>0),
  CHECK (length("currency")>0),
  CHECK ("status" IN ('OPEN', 'CLOSED')),
  CHECK (length("status")>0),
  CHECK (length("account_owner_owner_id")>0)
) STRICT;

CREATE TABLE "journal_entry" (
  "world_id" TEXT NOT NULL,
  "journal_entry_id" TEXT NOT NULL,
  "currency" TEXT NOT NULL,
  "posted_at" INTEGER NOT NULL,
  PRIMARY KEY ("world_id", "journal_entry_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("journal_entry_id")>0),
  CHECK (length("currency")>0),
  CHECK ("posted_at">=0)
) STRICT;

CREATE TABLE "posting" (
  "world_id" TEXT NOT NULL,
  "journal_entry_id" TEXT NOT NULL,
  "line_id" TEXT NOT NULL,
  "side" TEXT NOT NULL,
  "amount" TEXT NOT NULL,
  "account_086_account_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "journal_entry_id", "line_id"),
  FOREIGN KEY ("world_id", "account_086_account_id") REFERENCES "account" ("world_id", "account_id"),
  FOREIGN KEY ("world_id", "journal_entry_id") REFERENCES "journal_entry" ("world_id", "journal_entry_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("journal_entry_id")>0),
  CHECK (length("line_id")>0),
  CHECK ("side" IN ('DEBIT', 'CREDIT')),
  CHECK (length("side")>0),
  CHECK ("amount"<>'' AND "amount" NOT GLOB '*[^0-9.]*' AND substr("amount",1,1) GLOB '[0-9]' AND substr("amount",-1,1) GLOB '[0-9]' AND length("amount")-length(replace("amount",'.',''))<=1 AND (substr("amount",1,1)<>'0' OR length("amount")=1 OR substr("amount",2,1)='.')),
  CHECK (length("account_086_account_id")>0)
) STRICT;

CREATE TABLE "appropriation" (
  "world_id" TEXT NOT NULL,
  "appropriation_id" TEXT NOT NULL,
  "limit" TEXT NOT NULL,
  "currency" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "enacted_act_088_act_id" TEXT NOT NULL,
  "enacted_act_088_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "appropriation_id"),
  FOREIGN KEY ("world_id", "enacted_act_088_act_id", "enacted_act_088_version") REFERENCES "enacted_act" ("world_id", "act_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("appropriation_id")>0),
  CHECK ("limit"<>'' AND "limit" NOT GLOB '*[^0-9.]*' AND substr("limit",1,1) GLOB '[0-9]' AND substr("limit",-1,1) GLOB '[0-9]' AND length("limit")-length(replace("limit",'.',''))<=1 AND (substr("limit",1,1)<>'0' OR length("limit")=1 OR substr("limit",2,1)='.')),
  CHECK (length("currency")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (length("enacted_act_088_act_id")>0),
  CHECK (length("enacted_act_088_version")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "commitment" (
  "world_id" TEXT NOT NULL,
  "commitment_id" TEXT NOT NULL,
  "amount" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "appropriation_089_appropriation_id" TEXT NOT NULL,
  "task_096_task_id" TEXT,
  PRIMARY KEY ("world_id", "commitment_id"),
  FOREIGN KEY ("world_id", "appropriation_089_appropriation_id") REFERENCES "appropriation" ("world_id", "appropriation_id"),
  FOREIGN KEY ("world_id", "task_096_task_id") REFERENCES "task" ("world_id", "task_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("commitment_id")>0),
  CHECK ("amount"<>'' AND "amount" NOT GLOB '*[^0-9.]*' AND substr("amount",1,1) GLOB '[0-9]' AND substr("amount",-1,1) GLOB '[0-9]' AND length("amount")-length(replace("amount",'.',''))<=1 AND (substr("amount",1,1)<>'0' OR length("amount")=1 OR substr("amount",2,1)='.')),
  CHECK ("status" IN ('REQUESTED', 'RESERVED', 'REJECTED', 'PARTLY_PAID', 'SETTLED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("appropriation_089_appropriation_id")>0),
  CHECK (length("task_096_task_id")>0)
) STRICT;

CREATE TABLE "tax_assessment" (
  "world_id" TEXT NOT NULL,
  "assessment_id" TEXT NOT NULL,
  "amount" TEXT NOT NULL,
  "currency" TEXT NOT NULL,
  "due_at" INTEGER,
  "status" TEXT,
  PRIMARY KEY ("world_id", "assessment_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("assessment_id")>0),
  CHECK ("amount"<>'' AND "amount" NOT GLOB '*[^0-9.]*' AND substr("amount",1,1) GLOB '[0-9]' AND substr("amount",-1,1) GLOB '[0-9]' AND length("amount")-length(replace("amount",'.',''))<=1 AND (substr("amount",1,1)<>'0' OR length("amount")=1 OR substr("amount",2,1)='.')),
  CHECK (length("currency")>0),
  CHECK ("due_at">=0)
) STRICT;

CREATE TABLE "public_debt" (
  "world_id" TEXT NOT NULL,
  "debt_id" TEXT NOT NULL,
  "principal" TEXT NOT NULL,
  "currency" TEXT NOT NULL,
  "terms_ref" TEXT,
  PRIMARY KEY ("world_id", "debt_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("debt_id")>0),
  CHECK ("principal"<>'' AND "principal" NOT GLOB '*[^0-9.]*' AND substr("principal",1,1) GLOB '[0-9]' AND substr("principal",-1,1) GLOB '[0-9]' AND length("principal")-length(replace("principal",'.',''))<=1 AND (substr("principal",1,1)<>'0' OR length("principal")=1 OR substr("principal",2,1)='.')),
  CHECK (length("currency")>0)
) STRICT;

CREATE TABLE "financial_obligation" (
  "world_id" TEXT NOT NULL,
  "obligation_id" TEXT NOT NULL,
  "amount" TEXT NOT NULL,
  "currency" TEXT NOT NULL,
  "due_at" INTEGER,
  "status" TEXT NOT NULL,
  "commitment_090_commitment_id" TEXT,
  PRIMARY KEY ("world_id", "obligation_id"),
  FOREIGN KEY ("world_id", "commitment_090_commitment_id") REFERENCES "commitment" ("world_id", "commitment_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("obligation_id")>0),
  CHECK ("amount"<>'' AND "amount" NOT GLOB '*[^0-9.]*' AND substr("amount",1,1) GLOB '[0-9]' AND substr("amount",-1,1) GLOB '[0-9]' AND length("amount")-length(replace("amount",'.',''))<=1 AND (substr("amount",1,1)<>'0' OR length("amount")=1 OR substr("amount",2,1)='.')),
  CHECK (length("currency")>0),
  CHECK ("due_at">=0),
  CHECK ("status" IN ('OPEN', 'SETTLED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("commitment_090_commitment_id")>0)
) STRICT;

CREATE TABLE "payment_allocation" (
  "world_id" TEXT NOT NULL,
  "allocation_id" TEXT NOT NULL,
  "amount" TEXT NOT NULL,
  "currency" TEXT NOT NULL,
  "financial_obligation_091_obligation_id" TEXT NOT NULL,
  "journal_entry_092_journal_entry_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "allocation_id"),
  FOREIGN KEY ("world_id", "financial_obligation_091_obligation_id") REFERENCES "financial_obligation" ("world_id", "obligation_id"),
  FOREIGN KEY ("world_id", "journal_entry_092_journal_entry_id") REFERENCES "journal_entry" ("world_id", "journal_entry_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("allocation_id")>0),
  CHECK ("amount"<>'' AND "amount" NOT GLOB '*[^0-9.]*' AND substr("amount",1,1) GLOB '[0-9]' AND substr("amount",-1,1) GLOB '[0-9]' AND length("amount")-length(replace("amount",'.',''))<=1 AND (substr("amount",1,1)<>'0' OR length("amount")=1 OR substr("amount",2,1)='.')),
  CHECK (length("currency")>0),
  CHECK (length("financial_obligation_091_obligation_id")>0),
  CHECK (length("journal_entry_092_journal_entry_id")>0)
) STRICT;

CREATE TABLE "procurement_contract" (
  "world_id" TEXT NOT NULL,
  "procurement_id" TEXT NOT NULL,
  "status" TEXT,
  "infrastructure_project_122_project_id" TEXT,
  "procedure_rule_id" TEXT,
  "procedure_version" TEXT,
  PRIMARY KEY ("world_id", "procurement_id"),
  FOREIGN KEY ("world_id", "infrastructure_project_122_project_id") REFERENCES "infrastructure_project" ("world_id", "project_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "procedure_rule_id", "procedure_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("procurement_id")>0),
  CHECK (length("infrastructure_project_122_project_id")>0),
  CHECK (length("procedure_rule_id")>0),
  CHECK (length("procedure_version")>0),
  CHECK (("procedure_rule_id" IS NULL AND "procedure_version" IS NULL) OR ("procedure_rule_id" IS NOT NULL AND "procedure_version" IS NOT NULL))
) STRICT;

CREATE TABLE "market" (
  "world_id" TEXT NOT NULL,
  "market_id" TEXT NOT NULL,
  "kind" TEXT,
  "unit" TEXT NOT NULL,
  "status" TEXT,
  "product_definition_179_pack_id" TEXT,
  "product_definition_179_version" TEXT,
  "product_definition_179_product_id" TEXT,
  "country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "market_id"),
  FOREIGN KEY ("product_definition_179_pack_id", "product_definition_179_version", "product_definition_179_product_id") REFERENCES "product_definition" ("pack_id", "version", "product_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "country_instance_id", "product_definition_179_pack_id", "product_definition_179_version") REFERENCES "world_country" ("world_id", "country_instance_id", "country_pack_manifest_002_pack_id", "country_pack_manifest_002_version"),
  CHECK (length("world_id")>0),
  CHECK (length("market_id")>0),
  CHECK (length("unit")>0),
  CHECK (length("product_definition_179_pack_id")>0),
  CHECK (length("product_definition_179_version")>0),
  CHECK (length("product_definition_179_product_id")>0),
  CHECK (length("country_instance_id")>0),
  CHECK (("product_definition_179_pack_id" IS NULL AND "product_definition_179_version" IS NULL AND "product_definition_179_product_id" IS NULL) OR ("product_definition_179_pack_id" IS NOT NULL AND "product_definition_179_version" IS NOT NULL AND "product_definition_179_product_id" IS NOT NULL))
) STRICT;

CREATE TABLE "order" (
  "world_id" TEXT NOT NULL,
  "order_id" TEXT NOT NULL,
  "side" TEXT NOT NULL,
  "quantity" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "period" TEXT NOT NULL,
  "market_098_market_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "order_id"),
  FOREIGN KEY ("world_id", "market_098_market_id") REFERENCES "market" ("world_id", "market_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("order_id")>0),
  CHECK ("side" IN ('SUPPLY', 'DEMAND')),
  CHECK (length("side")>0),
  CHECK ((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END)<>'' AND (CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))-length(replace((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),'.',''))<=1 AND (substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1)<>'0' OR length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))=1 OR substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),2,1)='.') AND "quantity"<>'-0'),
  CHECK (length("unit")>0),
  CHECK (length("period")>0),
  CHECK (length("market_098_market_id")>0)
) STRICT;

CREATE TABLE "clearing_result" (
  "world_id" TEXT NOT NULL,
  "clearing_id" TEXT NOT NULL,
  "period" TEXT NOT NULL,
  "model_version" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "market_099_market_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "clearing_id"),
  FOREIGN KEY ("world_id", "market_099_market_id") REFERENCES "market" ("world_id", "market_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("clearing_id")>0),
  CHECK (length("period")>0),
  CHECK (length("model_version")>0),
  CHECK ("status" IN ('DRAFT', 'COMMITTED', 'REJECTED')),
  CHECK (length("status")>0),
  CHECK (length("market_099_market_id")>0)
) STRICT;

CREATE TABLE "price_observation" (
  "world_id" TEXT NOT NULL,
  "price_observation_id" TEXT NOT NULL,
  "value" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "currency" TEXT NOT NULL,
  "market_104_market_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "price_observation_id"),
  FOREIGN KEY ("world_id", "market_104_market_id") REFERENCES "market" ("world_id", "market_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("price_observation_id")>0),
  CHECK ((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END)<>'' AND (CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END))-length(replace((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),'.',''))<=1 AND (substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),1,1)<>'0' OR length((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END))=1 OR substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),2,1)='.') AND "value"<>'-0'),
  CHECK (length("unit")>0),
  CHECK (length("currency")>0),
  CHECK (length("market_104_market_id")>0)
) STRICT;

CREATE TABLE "economic_indicator" (
  "world_id" TEXT NOT NULL,
  "indicator_id" TEXT NOT NULL,
  "period" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "value" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "model_version" TEXT NOT NULL,
  "quality" TEXT,
  "world_country_105_country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "world_country_105_country_instance_id", "indicator_id", "period", "version"),
  FOREIGN KEY ("world_id", "world_country_105_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("indicator_id")>0),
  CHECK (length("period")>0),
  CHECK (length("version")>0),
  CHECK ((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END)<>'' AND (CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END))-length(replace((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),'.',''))<=1 AND (substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),1,1)<>'0' OR length((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END))=1 OR substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),2,1)='.') AND "value"<>'-0'),
  CHECK (length("unit")>0),
  CHECK (length("model_version")>0),
  CHECK (length("world_country_105_country_instance_id")>0)
) STRICT;

CREATE TABLE "policy_impact" (
  "world_id" TEXT NOT NULL,
  "impact_id" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "period" TEXT NOT NULL,
  "value" TEXT NOT NULL,
  "model_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "impact_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("impact_id")>0),
  CHECK (length("unit")>0),
  CHECK (length("period")>0),
  CHECK ((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END)<>'' AND (CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END))-length(replace((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),'.',''))<=1 AND (substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),1,1)<>'0' OR length((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END))=1 OR substr((CASE WHEN substr("value",1,1)='-' THEN substr("value",2) ELSE "value" END),2,1)='.') AND "value"<>'-0'),
  CHECK (length("model_version")>0)
) STRICT;

CREATE TABLE "market_allocation" (
  "world_id" TEXT NOT NULL,
  "allocation_id" TEXT NOT NULL,
  "quantity" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "clearing_result_100_clearing_id" TEXT NOT NULL,
  "supply_order_order_id" TEXT NOT NULL,
  "demand_order_order_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "allocation_id"),
  FOREIGN KEY ("world_id", "clearing_result_100_clearing_id") REFERENCES "clearing_result" ("world_id", "clearing_id"),
  FOREIGN KEY ("world_id", "supply_order_order_id") REFERENCES "order" ("world_id", "order_id"),
  FOREIGN KEY ("world_id", "demand_order_order_id") REFERENCES "order" ("world_id", "order_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("allocation_id")>0),
  CHECK ((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END)<>'' AND (CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))-length(replace((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),'.',''))<=1 AND (substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1)<>'0' OR length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))=1 OR substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),2,1)='.') AND "quantity"<>'-0'),
  CHECK ("status" IN ('RESERVED', 'FULFILLED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("clearing_result_100_clearing_id")>0),
  CHECK (length("supply_order_order_id")>0),
  CHECK (length("demand_order_order_id")>0)
) STRICT;

CREATE TABLE "enterprise" (
  "world_id" TEXT NOT NULL,
  "enterprise_id" TEXT NOT NULL,
  "kind" TEXT,
  "status" TEXT,
  "territory_pack_id" TEXT NOT NULL,
  "territory_version" TEXT NOT NULL,
  "territory_territory_id" TEXT NOT NULL,
  "country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "enterprise_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("territory_pack_id", "territory_version", "territory_territory_id") REFERENCES "territory" ("pack_id", "version", "territory_id"),
  FOREIGN KEY ("world_id", "country_instance_id", "territory_pack_id", "territory_version") REFERENCES "world_country" ("world_id", "country_instance_id", "country_pack_manifest_002_pack_id", "country_pack_manifest_002_version"),
  CHECK (length("world_id")>0),
  CHECK (length("enterprise_id")>0),
  CHECK (length("territory_pack_id")>0),
  CHECK (length("territory_version")>0),
  CHECK (length("territory_territory_id")>0),
  CHECK (length("country_instance_id")>0)
) STRICT;

CREATE TABLE "inventory" (
  "world_id" TEXT NOT NULL,
  "enterprise_id" TEXT NOT NULL,
  "item_id" TEXT NOT NULL,
  "quantity" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "product_definition_176_pack_id" TEXT NOT NULL,
  "product_definition_176_version" TEXT NOT NULL,
  "product_definition_176_product_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "enterprise_id", "item_id"),
  UNIQUE ("world_id", "enterprise_id", "product_definition_176_pack_id", "product_definition_176_version", "product_definition_176_product_id"),
  FOREIGN KEY ("world_id", "enterprise_id") REFERENCES "enterprise" ("world_id", "enterprise_id"),
  FOREIGN KEY ("product_definition_176_pack_id", "product_definition_176_version", "product_definition_176_product_id") REFERENCES "product_definition" ("pack_id", "version", "product_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("enterprise_id")>0),
  CHECK (length("item_id")>0),
  CHECK ((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END)<>'' AND (CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))-length(replace((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),'.',''))<=1 AND (substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1)<>'0' OR length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))=1 OR substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),2,1)='.') AND "quantity"<>'-0'),
  CHECK (length("unit")>0),
  CHECK (length("product_definition_176_pack_id")>0),
  CHECK (length("product_definition_176_version")>0),
  CHECK (length("product_definition_176_product_id")>0)
) STRICT;

CREATE TABLE "production_batch" (
  "world_id" TEXT NOT NULL,
  "batch_id" TEXT NOT NULL,
  "period" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "enterprise_108_enterprise_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "batch_id"),
  FOREIGN KEY ("world_id", "enterprise_108_enterprise_id") REFERENCES "enterprise" ("world_id", "enterprise_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("batch_id")>0),
  CHECK (length("period")>0),
  CHECK ("status" IN ('PLANNED', 'COMMITTED', 'REJECTED')),
  CHECK (length("status")>0),
  CHECK (length("enterprise_108_enterprise_id")>0)
) STRICT;

CREATE TABLE "employment_contract" (
  "world_id" TEXT NOT NULL,
  "employment_id" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "status" TEXT,
  "weight" TEXT NOT NULL,
  "enterprise_109_enterprise_id" TEXT NOT NULL,
  "household_110_household_id" TEXT,
  "character_111_character_id" TEXT,
  PRIMARY KEY ("world_id", "employment_id"),
  FOREIGN KEY ("world_id", "enterprise_109_enterprise_id") REFERENCES "enterprise" ("world_id", "enterprise_id"),
  FOREIGN KEY ("world_id", "household_110_household_id") REFERENCES "household" ("world_id", "household_id"),
  FOREIGN KEY ("world_id", "character_111_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("employment_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK ((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END)<>'' AND (CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END))-length(replace((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),'.',''))<=1 AND (substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),1,1)<>'0' OR length((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END))=1 OR substr((CASE WHEN substr("weight",1,1)='-' THEN substr("weight",2) ELSE "weight" END),2,1)='.') AND "weight"<>'-0'),
  CHECK (length("enterprise_109_enterprise_id")>0),
  CHECK (length("household_110_household_id")>0),
  CHECK (length("character_111_character_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "wage_obligation" (
  "world_id" TEXT NOT NULL,
  "wage_id" TEXT NOT NULL,
  "period" TEXT NOT NULL,
  "amount" TEXT NOT NULL,
  "currency" TEXT NOT NULL,
  "employment_contract_112_employment_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "wage_id"),
  FOREIGN KEY ("world_id", "employment_contract_112_employment_id") REFERENCES "employment_contract" ("world_id", "employment_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("wage_id")>0),
  CHECK (length("period")>0),
  CHECK ("amount"<>'' AND "amount" NOT GLOB '*[^0-9.]*' AND substr("amount",1,1) GLOB '[0-9]' AND substr("amount",-1,1) GLOB '[0-9]' AND length("amount")-length(replace("amount",'.',''))<=1 AND (substr("amount",1,1)<>'0' OR length("amount")=1 OR substr("amount",2,1)='.')),
  CHECK (length("currency")>0),
  CHECK (length("employment_contract_112_employment_id")>0)
) STRICT;

CREATE TABLE "bank" (
  "world_id" TEXT NOT NULL,
  "bank_id" TEXT NOT NULL,
  "status" TEXT,
  "regime_rule_id" TEXT,
  "regime_version" TEXT,
  PRIMARY KEY ("world_id", "bank_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "regime_rule_id", "regime_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("bank_id")>0),
  CHECK (length("regime_rule_id")>0),
  CHECK (length("regime_version")>0),
  CHECK (("regime_rule_id" IS NULL AND "regime_version" IS NULL) OR ("regime_rule_id" IS NOT NULL AND "regime_version" IS NOT NULL))
) STRICT;

CREATE TABLE "credit_contract" (
  "world_id" TEXT NOT NULL,
  "credit_id" TEXT NOT NULL,
  "terms_ref" TEXT,
  "status" TEXT,
  "currency" TEXT NOT NULL,
  "bank_114_bank_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "credit_id"),
  FOREIGN KEY ("world_id", "bank_114_bank_id") REFERENCES "bank" ("world_id", "bank_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("credit_id")>0),
  CHECK (length("currency")>0),
  CHECK (length("bank_114_bank_id")>0)
) STRICT;

CREATE TABLE "monetary_policy" (
  "world_id" TEXT NOT NULL,
  "monetary_policy_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "world_country_117_country_instance_id" TEXT NOT NULL,
  "rule_rule_id" TEXT,
  "rule_version" TEXT,
  PRIMARY KEY ("world_id", "monetary_policy_id", "version"),
  FOREIGN KEY ("world_id", "world_country_117_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "rule_rule_id", "rule_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("monetary_policy_id")>0),
  CHECK (length("version")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (length("world_country_117_country_instance_id")>0),
  CHECK (length("rule_rule_id")>0),
  CHECK (length("rule_version")>0),
  CHECK (("rule_rule_id" IS NULL AND "rule_version" IS NULL) OR ("rule_rule_id" IS NOT NULL AND "rule_version" IS NOT NULL)),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "settlement_instruction" (
  "world_id" TEXT NOT NULL,
  "instruction_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "credit_contract_115_credit_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "instruction_id"),
  FOREIGN KEY ("world_id", "credit_contract_115_credit_id") REFERENCES "credit_contract" ("world_id", "credit_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("instruction_id")>0),
  CHECK ("status" IN ('REQUESTED', 'APPLIED', 'REJECTED')),
  CHECK (length("status")>0),
  CHECK (length("credit_contract_115_credit_id")>0)
) STRICT;

CREATE TABLE "public_asset" (
  "world_id" TEXT NOT NULL,
  "asset_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "condition" TEXT,
  "territory_pack_id" TEXT NOT NULL,
  "territory_version" TEXT NOT NULL,
  "territory_territory_id" TEXT NOT NULL,
  "country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "asset_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("territory_pack_id", "territory_version", "territory_territory_id") REFERENCES "territory" ("pack_id", "version", "territory_id"),
  FOREIGN KEY ("world_id", "country_instance_id", "territory_pack_id", "territory_version") REFERENCES "world_country" ("world_id", "country_instance_id", "country_pack_manifest_002_pack_id", "country_pack_manifest_002_version"),
  CHECK (length("world_id")>0),
  CHECK (length("asset_id")>0),
  CHECK ("kind" IN ('SERVICE_EQUIPMENT')),
  CHECK (length("kind")>0),
  CHECK (length("territory_pack_id")>0),
  CHECK (length("territory_version")>0),
  CHECK (length("territory_territory_id")>0),
  CHECK (length("country_instance_id")>0)
) STRICT;

CREATE TABLE "public_service" (
  "world_id" TEXT NOT NULL,
  "service_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "capacity_unit" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "service_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("service_id")>0),
  CHECK ("kind" IN ('LOCAL_WATER_SERVICE')),
  CHECK (length("kind")>0),
  CHECK (length("capacity_unit")>0)
) STRICT;

CREATE TABLE "demand_estimate" (
  "world_id" TEXT NOT NULL,
  "estimate_id" TEXT NOT NULL,
  "quantity" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "period" TEXT NOT NULL,
  "public_service_119_service_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "estimate_id"),
  FOREIGN KEY ("world_id", "public_service_119_service_id") REFERENCES "public_service" ("world_id", "service_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("estimate_id")>0),
  CHECK ((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END)<>'' AND (CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))-length(replace((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),'.',''))<=1 AND (substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1)<>'0' OR length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))=1 OR substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),2,1)='.') AND "quantity"<>'-0'),
  CHECK (length("unit")>0),
  CHECK (length("period")>0),
  CHECK (length("public_service_119_service_id")>0)
) STRICT;

CREATE TABLE "infrastructure_project" (
  "world_id" TEXT NOT NULL,
  "project_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "act_act_id" TEXT,
  "act_version" TEXT,
  PRIMARY KEY ("world_id", "project_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "act_act_id", "act_version") REFERENCES "enacted_act" ("world_id", "act_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("project_id")>0),
  CHECK ("status" IN ('PROPOSED', 'AUTHORIZED', 'EXECUTING', 'DELAYED', 'RECEIVED', 'REJECTED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("act_act_id")>0),
  CHECK (length("act_version")>0),
  CHECK (("act_act_id" IS NULL AND "act_version" IS NULL) OR ("act_act_id" IS NOT NULL AND "act_version" IS NOT NULL))
) STRICT;

CREATE TABLE "delivery_milestone" (
  "world_id" TEXT NOT NULL,
  "milestone_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "verified_at" INTEGER,
  "infrastructure_project_120_project_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "milestone_id"),
  FOREIGN KEY ("world_id", "infrastructure_project_120_project_id") REFERENCES "infrastructure_project" ("world_id", "project_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("milestone_id")>0),
  CHECK ("status" IN ('PENDING', 'VERIFIED', 'REJECTED')),
  CHECK (length("status")>0),
  CHECK ("verified_at">=0),
  CHECK (length("infrastructure_project_120_project_id")>0)
) STRICT;

CREATE TABLE "publication" (
  "world_id" TEXT NOT NULL,
  "publication_id" TEXT NOT NULL,
  "published_at" INTEGER NOT NULL,
  "visibility" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "publication_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("publication_id")>0),
  CHECK ("published_at">=0),
  CHECK ("visibility" IN ('PUBLIC', 'RESTRICTED')),
  CHECK (length("visibility")>0)
) STRICT;

CREATE TABLE "information_claim" (
  "world_id" TEXT NOT NULL,
  "claim_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "confidence" TEXT,
  "source_ref" TEXT NOT NULL,
  "publication_123_publication_id" TEXT,
  "source_fact_id" TEXT,
  PRIMARY KEY ("world_id", "claim_id"),
  FOREIGN KEY ("world_id", "publication_123_publication_id") REFERENCES "publication" ("world_id", "publication_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "source_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  CHECK (length("world_id")>0),
  CHECK (length("claim_id")>0),
  CHECK ("kind" IN ('REPORT', 'ASSERTION')),
  CHECK (length("kind")>0),
  CHECK ((CASE WHEN substr("confidence",1,1)='-' THEN substr("confidence",2) ELSE "confidence" END)<>'' AND (CASE WHEN substr("confidence",1,1)='-' THEN substr("confidence",2) ELSE "confidence" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("confidence",1,1)='-' THEN substr("confidence",2) ELSE "confidence" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("confidence",1,1)='-' THEN substr("confidence",2) ELSE "confidence" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("confidence",1,1)='-' THEN substr("confidence",2) ELSE "confidence" END))-length(replace((CASE WHEN substr("confidence",1,1)='-' THEN substr("confidence",2) ELSE "confidence" END),'.',''))<=1 AND (substr((CASE WHEN substr("confidence",1,1)='-' THEN substr("confidence",2) ELSE "confidence" END),1,1)<>'0' OR length((CASE WHEN substr("confidence",1,1)='-' THEN substr("confidence",2) ELSE "confidence" END))=1 OR substr((CASE WHEN substr("confidence",1,1)='-' THEN substr("confidence",2) ELSE "confidence" END),2,1)='.') AND "confidence"<>'-0'),
  CHECK (CASE WHEN json_valid("source_ref") THEN json_type("source_ref") IN ('object','array') ELSE 0 END),
  CHECK (length("publication_123_publication_id")>0),
  CHECK (length("source_fact_id")>0)
) STRICT;

CREATE TABLE "access_grant" (
  "world_id" TEXT NOT NULL,
  "grant_id" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "scope" TEXT NOT NULL,
  "information_claim_124_claim_id" TEXT NOT NULL,
  "information_recipient_181_recipient_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "grant_id"),
  FOREIGN KEY ("world_id", "information_claim_124_claim_id") REFERENCES "information_claim" ("world_id", "claim_id"),
  FOREIGN KEY ("world_id", "information_recipient_181_recipient_id") REFERENCES "information_recipient" ("world_id", "recipient_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("grant_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (CASE WHEN json_valid("scope") THEN json_type("scope") IN ('object','array') ELSE 0 END),
  CHECK (length("information_claim_124_claim_id")>0),
  CHECK (length("information_recipient_181_recipient_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "organization" (
  "world_id" TEXT NOT NULL,
  "organization_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "organization_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("organization_id")>0),
  CHECK ("kind" IN ('COMMUNITY_ASSOCIATION', 'TRADE_ASSOCIATION')),
  CHECK (length("kind")>0),
  CHECK ("status" IN ('ACTIVE', 'INACTIVE')),
  CHECK (length("status")>0)
) STRICT;

CREATE TABLE "collective_demand" (
  "world_id" TEXT NOT NULL,
  "demand_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "expires_at" INTEGER,
  "organization_129_organization_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "demand_id"),
  FOREIGN KEY ("world_id", "organization_129_organization_id") REFERENCES "organization" ("world_id", "organization_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("demand_id")>0),
  CHECK ("status" IN ('OPEN', 'RESOLVED', 'WITHDRAWN', 'EXPIRED')),
  CHECK (length("status")>0),
  CHECK ("expires_at">=0),
  CHECK (length("organization_129_organization_id")>0)
) STRICT;

CREATE TABLE "organization_decision" (
  "world_id" TEXT NOT NULL,
  "decision_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "decided_at" INTEGER,
  "organization_128_organization_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "decision_id"),
  FOREIGN KEY ("world_id", "organization_128_organization_id") REFERENCES "organization" ("world_id", "organization_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("decision_id")>0),
  CHECK ("kind" IN ('COLLECTIVE_DEMAND')),
  CHECK (length("kind")>0),
  CHECK ("status" IN ('PENDING', 'ACCEPTED', 'REFUSED')),
  CHECK (length("status")>0),
  CHECK ("decided_at">=0),
  CHECK (length("organization_128_organization_id")>0)
) STRICT;

CREATE TABLE "organization_membership" (
  "world_id" TEXT NOT NULL,
  "organization_id" TEXT NOT NULL,
  "character_id" TEXT NOT NULL,
  "period_id" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "status" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "organization_id", "character_id", "period_id"),
  FOREIGN KEY ("world_id", "organization_id") REFERENCES "organization" ("world_id", "organization_id"),
  FOREIGN KEY ("world_id", "character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("organization_id")>0),
  CHECK (length("character_id")>0),
  CHECK (length("period_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK ("status" IN ('ACTIVE', 'ENDED')),
  CHECK (length("status")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "state_relation" (
  "world_id" TEXT NOT NULL,
  "relation_id" TEXT NOT NULL,
  "status" TEXT,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "source_country_country_instance_id" TEXT NOT NULL,
  "target_country_country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "relation_id"),
  FOREIGN KEY ("world_id", "source_country_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id", "target_country_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("relation_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (length("source_country_country_instance_id")>0),
  CHECK (length("target_country_country_instance_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "treaty" (
  "world_id" TEXT NOT NULL,
  "treaty_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "status" TEXT,
  "effective_at" INTEGER,
  PRIMARY KEY ("world_id", "treaty_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("treaty_id")>0),
  CHECK (length("version")>0),
  CHECK ("effective_at">=0)
) STRICT;

CREATE TABLE "ratification" (
  "world_id" TEXT NOT NULL,
  "ratification_id" TEXT NOT NULL,
  "status" TEXT,
  "decided_at" INTEGER,
  "treaty_132_treaty_id" TEXT NOT NULL,
  "treaty_132_version" TEXT NOT NULL,
  "world_country_133_country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "ratification_id"),
  FOREIGN KEY ("world_id", "treaty_132_treaty_id", "treaty_132_version") REFERENCES "treaty" ("world_id", "treaty_id", "version"),
  FOREIGN KEY ("world_id", "world_country_133_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("ratification_id")>0),
  CHECK ("decided_at">=0),
  CHECK (length("treaty_132_treaty_id")>0),
  CHECK (length("treaty_132_version")>0),
  CHECK (length("world_country_133_country_instance_id")>0)
) STRICT;

CREATE TABLE "cross_border_contract" (
  "world_id" TEXT NOT NULL,
  "contract_id" TEXT NOT NULL,
  "status" TEXT,
  "terms_ref" TEXT,
  "treaty_135_treaty_id" TEXT,
  "treaty_135_version" TEXT,
  PRIMARY KEY ("world_id", "contract_id"),
  FOREIGN KEY ("world_id", "treaty_135_treaty_id", "treaty_135_version") REFERENCES "treaty" ("world_id", "treaty_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("contract_id")>0),
  CHECK (length("treaty_135_treaty_id")>0),
  CHECK (length("treaty_135_version")>0),
  CHECK (("treaty_135_treaty_id" IS NULL AND "treaty_135_version" IS NULL) OR ("treaty_135_treaty_id" IS NOT NULL AND "treaty_135_version" IS NOT NULL))
) STRICT;

CREATE TABLE "international_organization" (
  "world_id" TEXT NOT NULL,
  "organization_id" TEXT NOT NULL,
  "statute_version" TEXT NOT NULL,
  "status" TEXT,
  PRIMARY KEY ("world_id", "organization_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("organization_id")>0),
  CHECK (length("statute_version")>0)
) STRICT;

CREATE TABLE "incident" (
  "world_id" TEXT NOT NULL,
  "incident_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "severity" TEXT,
  "occurred_at" INTEGER NOT NULL,
  "hazard_137_hazard_id" TEXT,
  "hazard_137_version" TEXT,
  PRIMARY KEY ("world_id", "incident_id"),
  FOREIGN KEY ("world_id", "hazard_137_hazard_id", "hazard_137_version") REFERENCES "hazard" ("world_id", "hazard_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("incident_id")>0),
  CHECK ("kind" IN ('SERVICE_DISRUPTION', 'DELIVERY_DELAY')),
  CHECK (length("kind")>0),
  CHECK ("occurred_at">=0),
  CHECK (length("hazard_137_hazard_id")>0),
  CHECK (length("hazard_137_version")>0),
  CHECK (("hazard_137_hazard_id" IS NULL AND "hazard_137_version" IS NULL) OR ("hazard_137_hazard_id" IS NOT NULL AND "hazard_137_version" IS NOT NULL))
) STRICT;

CREATE TABLE "hazard" (
  "world_id" TEXT NOT NULL,
  "hazard_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "model_version" TEXT NOT NULL,
  "exposure_ref" TEXT,
  PRIMARY KEY ("world_id", "hazard_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("hazard_id")>0),
  CHECK (length("version")>0),
  CHECK (length("model_version")>0)
) STRICT;

CREATE TABLE "crisis_state" (
  "world_id" TEXT NOT NULL,
  "crisis_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "period" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "crisis_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("crisis_id")>0),
  CHECK ("status" IN ('OPEN', 'RESOLVED')),
  CHECK (length("status")>0),
  CHECK (length("period")>0)
) STRICT;

CREATE TABLE "response_need" (
  "world_id" TEXT NOT NULL,
  "need_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "quantity" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "deadline" INTEGER,
  "crisis_state_139_crisis_id" TEXT,
  "incident_140_incident_id" TEXT,
  PRIMARY KEY ("world_id", "need_id"),
  FOREIGN KEY ("world_id", "crisis_state_139_crisis_id") REFERENCES "crisis_state" ("world_id", "crisis_id"),
  FOREIGN KEY ("world_id", "incident_140_incident_id") REFERENCES "incident" ("world_id", "incident_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("need_id")>0),
  CHECK ("kind" IN ('SERVICE_RESTORATION')),
  CHECK (length("kind")>0),
  CHECK ((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END)<>'' AND (CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))-length(replace((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),'.',''))<=1 AND (substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1)<>'0' OR length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))=1 OR substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),2,1)='.') AND "quantity"<>'-0'),
  CHECK (length("unit")>0),
  CHECK ("deadline">=0),
  CHECK (length("crisis_state_139_crisis_id")>0),
  CHECK (length("incident_140_incident_id")>0)
) STRICT;

CREATE TABLE "career_goal" (
  "world_id" TEXT NOT NULL,
  "goal_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "character_142_character_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "goal_id"),
  FOREIGN KEY ("world_id", "character_142_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("goal_id")>0),
  CHECK ("status" IN ('ACTIVE', 'ACHIEVED', 'ABANDONED')),
  CHECK (length("status")>0),
  CHECK ("kind" IN ('ENTER_POLITICS', 'SERVE_LOCAL_COMMUNITY', 'RECOVER_AFTER_SETBACK')),
  CHECK (length("kind")>0),
  CHECK (length("character_142_character_id")>0)
) STRICT;

CREATE TABLE "storylet_template" (
  "pack_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "storylet_id" TEXT NOT NULL,
  "preconditions" TEXT NOT NULL,
  "visibility" TEXT NOT NULL,
  "options" TEXT NOT NULL,
  PRIMARY KEY ("pack_id", "version", "storylet_id"),
  CHECK (length("pack_id")>0),
  CHECK (length("version")>0),
  CHECK (length("storylet_id")>0),
  CHECK (CASE WHEN json_valid("preconditions") THEN json_type("preconditions") IN ('object','array') ELSE 0 END),
  CHECK ("visibility" IN ('PUBLIC', 'RESTRICTED')),
  CHECK (length("visibility")>0),
  CHECK (CASE WHEN json_valid("options") THEN json_type("options") IN ('object','array') ELSE 0 END)
) STRICT;

CREATE TABLE "scene_instance" (
  "world_id" TEXT NOT NULL,
  "scene_id" TEXT NOT NULL,
  "expires_at" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "template_pack_id" TEXT NOT NULL,
  "template_version" TEXT NOT NULL,
  "template_storylet_id" TEXT NOT NULL,
  "country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "scene_id"),
  FOREIGN KEY ("template_pack_id", "template_version", "template_storylet_id") REFERENCES "storylet_template" ("pack_id", "version", "storylet_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "country_instance_id", "template_pack_id", "template_version") REFERENCES "world_country" ("world_id", "country_instance_id", "country_pack_manifest_002_pack_id", "country_pack_manifest_002_version"),
  CHECK (length("world_id")>0),
  CHECK (length("scene_id")>0),
  CHECK ("expires_at">=0),
  CHECK ("status" IN ('CANDIDATE', 'PRESENTED', 'CHOICE_PENDING', 'RESOLVED', 'EXPIRED', 'WITHDRAWN')),
  CHECK (length("status")>0),
  CHECK (length("template_pack_id")>0),
  CHECK (length("template_version")>0),
  CHECK (length("template_storylet_id")>0),
  CHECK (length("country_instance_id")>0)
) STRICT;

CREATE TABLE "choice_proposal" (
  "world_id" TEXT NOT NULL,
  "choice_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "scene_instance_145_scene_id" TEXT NOT NULL,
  "command_receipt_146_command_id" TEXT,
  PRIMARY KEY ("world_id", "choice_id"),
  FOREIGN KEY ("world_id", "scene_instance_145_scene_id") REFERENCES "scene_instance" ("world_id", "scene_id"),
  FOREIGN KEY ("world_id", "command_receipt_146_command_id") REFERENCES "command_receipt" ("world_id", "command_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("choice_id")>0),
  CHECK ("status" IN ('SUBMITTED', 'RESOLVED')),
  CHECK (length("status")>0),
  CHECK (length("scene_instance_145_scene_id")>0),
  CHECK (length("command_receipt_146_command_id")>0)
) STRICT;

CREATE TABLE "chronicle_entry" (
  "world_id" TEXT NOT NULL,
  "entry_id" TEXT NOT NULL,
  "observed_at" INTEGER NOT NULL,
  "character_147_character_id" TEXT NOT NULL,
  "fact_fact_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "entry_id"),
  FOREIGN KEY ("world_id", "character_147_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "fact_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("entry_id")>0),
  CHECK ("observed_at">=0),
  CHECK (length("character_147_character_id")>0),
  CHECK (length("fact_fact_id")>0)
) STRICT;

CREATE TABLE "save_envelope" (
  "world_id" TEXT NOT NULL,
  "save_id" TEXT NOT NULL,
  "integrity" TEXT NOT NULL,
  "watermark" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "save_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("save_id")>0),
  CHECK (length("integrity")>0),
  CHECK ("watermark">0),
  CHECK ("status" IN ('REQUESTED', 'CAPTURED', 'VALIDATED', 'PUBLISHED', 'REJECTED')),
  CHECK (length("status")>0)
) STRICT;

CREATE TABLE "snapshot_component" (
  "world_id" TEXT NOT NULL,
  "save_id" TEXT NOT NULL,
  "component_id" TEXT NOT NULL,
  "realm" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "integrity" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "save_id", "component_id"),
  FOREIGN KEY ("world_id", "save_id") REFERENCES "save_envelope" ("world_id", "save_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("save_id")>0),
  CHECK (length("component_id")>0),
  CHECK ("realm" IN ('WT', 'GT', 'PD', 'CA', 'CL', 'EP', 'LG', 'PA', 'JA', 'PF', 'MM', 'EE', 'BM', 'IP', 'MO', 'SO', 'DT', 'EC', 'CN', 'SP')),
  CHECK (length("realm")>0),
  CHECK (length("version")>0),
  CHECK (length("integrity")>0)
) STRICT;

CREATE TABLE "migration_record" (
  "world_id" TEXT NOT NULL,
  "migration_id" TEXT NOT NULL,
  "from_version" TEXT NOT NULL,
  "to_version" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "save_envelope_151_save_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "migration_id"),
  FOREIGN KEY ("world_id", "save_envelope_151_save_id") REFERENCES "save_envelope" ("world_id", "save_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("migration_id")>0),
  CHECK (length("from_version")>0),
  CHECK (length("to_version")>0),
  CHECK ("status" IN ('REQUESTED', 'VALIDATED', 'REJECTED', 'APPLIED')),
  CHECK (length("status")>0),
  CHECK (length("save_envelope_151_save_id")>0)
) STRICT;

CREATE TABLE "session_ref" (
  "world_id" TEXT NOT NULL,
  "session_id" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "mode" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "session_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("session_id")>0),
  CHECK ("status" IN ('ACTIVE', 'CLOSED')),
  CHECK (length("status")>0),
  CHECK ("mode" IN ('LOCAL_OFFLINE')),
  CHECK (length("mode")>0)
) STRICT;

CREATE TABLE "replay_manifest" (
  "world_id" TEXT NOT NULL,
  "replay_id" TEXT NOT NULL,
  "engine_version" TEXT NOT NULL,
  "content_version" TEXT NOT NULL,
  "seed" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "replay_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("replay_id")>0),
  CHECK (length("engine_version")>0),
  CHECK (length("content_version")>0),
  CHECK (length("seed")>0)
) STRICT;

CREATE TABLE "household_cohort_weight" (
  "world_id" TEXT NOT NULL,
  "household_id" TEXT NOT NULL,
  "cohort_id" TEXT NOT NULL,
  "represented_persons" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  PRIMARY KEY ("world_id", "household_id", "cohort_id", "valid_interval_from"),
  FOREIGN KEY ("world_id", "household_id") REFERENCES "household" ("world_id", "household_id"),
  FOREIGN KEY ("world_id", "cohort_id") REFERENCES "cohort" ("world_id", "cohort_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("household_id")>0),
  CHECK (length("cohort_id")>0),
  CHECK ((CASE WHEN substr("represented_persons",1,1)='-' THEN substr("represented_persons",2) ELSE "represented_persons" END)<>'' AND (CASE WHEN substr("represented_persons",1,1)='-' THEN substr("represented_persons",2) ELSE "represented_persons" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("represented_persons",1,1)='-' THEN substr("represented_persons",2) ELSE "represented_persons" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("represented_persons",1,1)='-' THEN substr("represented_persons",2) ELSE "represented_persons" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("represented_persons",1,1)='-' THEN substr("represented_persons",2) ELSE "represented_persons" END))-length(replace((CASE WHEN substr("represented_persons",1,1)='-' THEN substr("represented_persons",2) ELSE "represented_persons" END),'.',''))<=1 AND (substr((CASE WHEN substr("represented_persons",1,1)='-' THEN substr("represented_persons",2) ELSE "represented_persons" END),1,1)<>'0' OR length((CASE WHEN substr("represented_persons",1,1)='-' THEN substr("represented_persons",2) ELSE "represented_persons" END))=1 OR substr((CASE WHEN substr("represented_persons",1,1)='-' THEN substr("represented_persons",2) ELSE "represented_persons" END),2,1)='.') AND "represented_persons"<>'-0'),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "electorate_snapshot" (
  "world_id" TEXT NOT NULL,
  "election_id" TEXT NOT NULL,
  "snapshot_version" TEXT NOT NULL,
  "as_of" INTEGER NOT NULL,
  "status" TEXT NOT NULL,
  "rule_version_rule_id" TEXT NOT NULL,
  "rule_version_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "election_id", "snapshot_version"),
  FOREIGN KEY ("world_id", "election_id") REFERENCES "election" ("world_id", "election_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "rule_version_rule_id", "rule_version_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("election_id")>0),
  CHECK (length("snapshot_version")>0),
  CHECK ("as_of">=0),
  CHECK ("status" IN ('DRAFT', 'FROZEN')),
  CHECK (length("status")>0),
  CHECK (length("rule_version_rule_id")>0),
  CHECK (length("rule_version_version")>0)
) STRICT;

CREATE TABLE "election_option" (
  "world_id" TEXT NOT NULL,
  "election_id" TEXT NOT NULL,
  "option_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "election_id", "option_id"),
  FOREIGN KEY ("world_id", "election_id") REFERENCES "election" ("world_id", "election_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("election_id")>0),
  CHECK (length("option_id")>0),
  CHECK ("kind" IN ('CANDIDATE', 'LIST', 'BLANK')),
  CHECK (length("kind")>0),
  CHECK ("status" IN ('ADMISSIBLE', 'WITHDRAWN')),
  CHECK (length("status")>0)
) STRICT;

CREATE TABLE "result_allocation" (
  "world_id" TEXT NOT NULL,
  "election_id" TEXT NOT NULL,
  "result_version" TEXT NOT NULL,
  "allocation_id" TEXT NOT NULL,
  "votes" TEXT NOT NULL,
  "seats" INTEGER NOT NULL,
  "election_option_162_option_id" TEXT NOT NULL,
  "allocation_rule_rule_id" TEXT,
  "allocation_rule_version" TEXT,
  PRIMARY KEY ("world_id", "election_id", "result_version", "allocation_id"),
  UNIQUE ("world_id", "election_id", "result_version", "election_option_162_option_id"),
  FOREIGN KEY ("world_id", "election_id", "result_version") REFERENCES "certified_result" ("world_id", "election_id", "result_version"),
  FOREIGN KEY ("world_id", "election_id", "election_option_162_option_id") REFERENCES "election_option" ("world_id", "election_id", "option_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "allocation_rule_rule_id", "allocation_rule_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("election_id")>0),
  CHECK (length("result_version")>0),
  CHECK (length("allocation_id")>0),
  CHECK ("votes"<>'' AND "votes" NOT GLOB '*[^0-9.]*' AND substr("votes",1,1) GLOB '[0-9]' AND substr("votes",-1,1) GLOB '[0-9]' AND length("votes")-length(replace("votes",'.',''))<=1 AND (substr("votes",1,1)<>'0' OR length("votes")=1 OR substr("votes",2,1)='.')),
  CHECK ("seats">=0),
  CHECK (length("election_option_162_option_id")>0),
  CHECK (length("allocation_rule_rule_id")>0),
  CHECK (length("allocation_rule_version")>0),
  CHECK (("allocation_rule_rule_id" IS NULL AND "allocation_rule_version" IS NULL) OR ("allocation_rule_rule_id" IS NOT NULL AND "allocation_rule_version" IS NOT NULL))
) STRICT;

CREATE TABLE "party_statute_version" (
  "world_id" TEXT NOT NULL,
  "party_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "rule_rule_id" TEXT,
  "rule_version" TEXT,
  PRIMARY KEY ("world_id", "party_id", "version"),
  FOREIGN KEY ("world_id", "party_id") REFERENCES "party" ("world_id", "party_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "rule_rule_id", "rule_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("party_id")>0),
  CHECK (length("version")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (length("rule_rule_id")>0),
  CHECK (length("rule_version")>0),
  CHECK (("rule_rule_id" IS NULL AND "rule_version" IS NULL) OR ("rule_rule_id" IS NOT NULL AND "rule_version" IS NOT NULL)),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "vote_subject" (
  "world_id" TEXT NOT NULL,
  "subject_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "bill_167_bill_id" TEXT,
  "bill_167_version" TEXT,
  "amendment_168_amendment_id" TEXT,
  "government_composition_169_formation_id" TEXT,
  "government_composition_169_version" TEXT,
  "rule_version_rule_id" TEXT NOT NULL,
  "rule_version_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "subject_id", "version"),
  FOREIGN KEY ("world_id", "bill_167_bill_id", "bill_167_version") REFERENCES "bill" ("world_id", "bill_id", "version"),
  FOREIGN KEY ("world_id", "amendment_168_amendment_id") REFERENCES "amendment" ("world_id", "amendment_id"),
  FOREIGN KEY ("world_id", "government_composition_169_formation_id", "government_composition_169_version") REFERENCES "government_composition" ("world_id", "formation_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "rule_version_rule_id", "rule_version_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("subject_id")>0),
  CHECK (length("version")>0),
  CHECK ("kind" IN ('BILL', 'AMENDMENT', 'GOVERNMENT_COMPOSITION')),
  CHECK (length("kind")>0),
  CHECK ("status" IN ('OPEN', 'CLOSED')),
  CHECK (length("status")>0),
  CHECK (length("bill_167_bill_id")>0),
  CHECK (length("bill_167_version")>0),
  CHECK (length("amendment_168_amendment_id")>0),
  CHECK (length("government_composition_169_formation_id")>0),
  CHECK (length("government_composition_169_version")>0),
  CHECK (length("rule_version_rule_id")>0),
  CHECK (length("rule_version_version")>0),
  CHECK (("bill_167_bill_id" IS NULL AND "bill_167_version" IS NULL) OR ("bill_167_bill_id" IS NOT NULL AND "bill_167_version" IS NOT NULL)),
  CHECK (("government_composition_169_formation_id" IS NULL AND "government_composition_169_version" IS NULL) OR ("government_composition_169_formation_id" IS NOT NULL AND "government_composition_169_version" IS NOT NULL))
) STRICT;

CREATE TABLE "task_assignment" (
  "world_id" TEXT NOT NULL,
  "assignment_id" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "status" TEXT NOT NULL,
  "task_170_task_id" TEXT NOT NULL,
  "character_171_character_id" TEXT NOT NULL,
  "delegation_172_offer_id" TEXT,
  PRIMARY KEY ("world_id", "assignment_id"),
  FOREIGN KEY ("world_id", "task_170_task_id") REFERENCES "task" ("world_id", "task_id"),
  FOREIGN KEY ("world_id", "character_171_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "delegation_172_offer_id", "task_170_task_id", "character_171_character_id") REFERENCES "delegation" ("world_id", "offer_id", "task_076_task_id", "character_077_character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("assignment_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK ("status" IN ('ACTIVE', 'ENDED', 'CANCELLED')),
  CHECK (length("status")>0),
  CHECK (length("task_170_task_id")>0),
  CHECK (length("character_171_character_id")>0),
  CHECK (length("delegation_172_offer_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "account_owner" (
  "world_id" TEXT NOT NULL,
  "owner_id" TEXT NOT NULL,
  "owner_kind" TEXT NOT NULL,
  "alt_character_character_id" TEXT,
  "alt_party_party_id" TEXT,
  "alt_enterprise_enterprise_id" TEXT,
  "alt_bank_bank_id" TEXT,
  "alt_world_country_country_instance_id" TEXT,
  "alt_organization_organization_id" TEXT,
  PRIMARY KEY ("world_id", "owner_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "alt_character_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "alt_party_party_id") REFERENCES "party" ("world_id", "party_id"),
  FOREIGN KEY ("world_id", "alt_enterprise_enterprise_id") REFERENCES "enterprise" ("world_id", "enterprise_id"),
  FOREIGN KEY ("world_id", "alt_bank_bank_id") REFERENCES "bank" ("world_id", "bank_id"),
  FOREIGN KEY ("world_id", "alt_world_country_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id", "alt_organization_organization_id") REFERENCES "organization" ("world_id", "organization_id"),
  CHECK (length("world_id")>0),
  CHECK (length("owner_id")>0),
  CHECK ("owner_kind" IN ('CHARACTER', 'PARTY', 'ENTERPRISE', 'BANK', 'WORLD_COUNTRY', 'ORGANIZATION')),
  CHECK (length("owner_kind")>0),
  CHECK (length("alt_character_character_id")>0),
  CHECK (length("alt_party_party_id")>0),
  CHECK (length("alt_enterprise_enterprise_id")>0),
  CHECK (length("alt_bank_bank_id")>0),
  CHECK (length("alt_world_country_country_instance_id")>0),
  CHECK (length("alt_organization_organization_id")>0),
  CHECK (("owner_kind" IS 'CHARACTER' AND "alt_character_character_id" IS NOT NULL AND "alt_party_party_id" IS NULL AND "alt_enterprise_enterprise_id" IS NULL AND "alt_bank_bank_id" IS NULL AND "alt_world_country_country_instance_id" IS NULL AND "alt_organization_organization_id" IS NULL) OR ("owner_kind" IS 'PARTY' AND "alt_party_party_id" IS NOT NULL AND "alt_character_character_id" IS NULL AND "alt_enterprise_enterprise_id" IS NULL AND "alt_bank_bank_id" IS NULL AND "alt_world_country_country_instance_id" IS NULL AND "alt_organization_organization_id" IS NULL) OR ("owner_kind" IS 'ENTERPRISE' AND "alt_enterprise_enterprise_id" IS NOT NULL AND "alt_character_character_id" IS NULL AND "alt_party_party_id" IS NULL AND "alt_bank_bank_id" IS NULL AND "alt_world_country_country_instance_id" IS NULL AND "alt_organization_organization_id" IS NULL) OR ("owner_kind" IS 'BANK' AND "alt_bank_bank_id" IS NOT NULL AND "alt_character_character_id" IS NULL AND "alt_party_party_id" IS NULL AND "alt_enterprise_enterprise_id" IS NULL AND "alt_world_country_country_instance_id" IS NULL AND "alt_organization_organization_id" IS NULL) OR ("owner_kind" IS 'WORLD_COUNTRY' AND "alt_world_country_country_instance_id" IS NOT NULL AND "alt_character_character_id" IS NULL AND "alt_party_party_id" IS NULL AND "alt_enterprise_enterprise_id" IS NULL AND "alt_bank_bank_id" IS NULL AND "alt_organization_organization_id" IS NULL) OR ("owner_kind" IS 'ORGANIZATION' AND "alt_organization_organization_id" IS NOT NULL AND "alt_character_character_id" IS NULL AND "alt_party_party_id" IS NULL AND "alt_enterprise_enterprise_id" IS NULL AND "alt_bank_bank_id" IS NULL AND "alt_world_country_country_instance_id" IS NULL))
) STRICT;

CREATE TABLE "obligation_source" (
  "world_id" TEXT NOT NULL,
  "obligation_id" TEXT NOT NULL,
  "source_id" TEXT NOT NULL,
  "source_kind" TEXT NOT NULL,
  "source_role" TEXT NOT NULL,
  "alt_tax_assessment_assessment_id" TEXT,
  "alt_public_debt_debt_id" TEXT,
  "alt_procurement_contract_procurement_id" TEXT,
  "alt_wage_obligation_wage_id" TEXT,
  "alt_campaign_activity_activity_id" TEXT,
  "alt_market_allocation_allocation_id" TEXT,
  "alt_settlement_instruction_instruction_id" TEXT,
  PRIMARY KEY ("world_id", "obligation_id", "source_id"),
  UNIQUE ("world_id", "obligation_id", "source_kind"),
  FOREIGN KEY ("world_id", "obligation_id") REFERENCES "financial_obligation" ("world_id", "obligation_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "alt_tax_assessment_assessment_id") REFERENCES "tax_assessment" ("world_id", "assessment_id"),
  FOREIGN KEY ("world_id", "alt_public_debt_debt_id") REFERENCES "public_debt" ("world_id", "debt_id"),
  FOREIGN KEY ("world_id", "alt_procurement_contract_procurement_id") REFERENCES "procurement_contract" ("world_id", "procurement_id"),
  FOREIGN KEY ("world_id", "alt_wage_obligation_wage_id") REFERENCES "wage_obligation" ("world_id", "wage_id"),
  FOREIGN KEY ("world_id", "alt_campaign_activity_activity_id") REFERENCES "campaign_activity" ("world_id", "activity_id"),
  FOREIGN KEY ("world_id", "alt_market_allocation_allocation_id") REFERENCES "market_allocation" ("world_id", "allocation_id"),
  FOREIGN KEY ("world_id", "alt_settlement_instruction_instruction_id") REFERENCES "settlement_instruction" ("world_id", "instruction_id"),
  CHECK (length("world_id")>0),
  CHECK (length("obligation_id")>0),
  CHECK (length("source_id")>0),
  CHECK ("source_kind" IN ('TAX_ASSESSMENT', 'PUBLIC_DEBT', 'PROCUREMENT_CONTRACT', 'WAGE_OBLIGATION', 'CAMPAIGN_ACTIVITY', 'MARKET_ALLOCATION', 'SETTLEMENT_INSTRUCTION')),
  CHECK (length("source_kind")>0),
  CHECK ("source_role" IN ('PRIMARY', 'SUPPORTING')),
  CHECK (length("source_role")>0),
  CHECK (length("alt_tax_assessment_assessment_id")>0),
  CHECK (length("alt_public_debt_debt_id")>0),
  CHECK (length("alt_procurement_contract_procurement_id")>0),
  CHECK (length("alt_wage_obligation_wage_id")>0),
  CHECK (length("alt_campaign_activity_activity_id")>0),
  CHECK (length("alt_market_allocation_allocation_id")>0),
  CHECK (length("alt_settlement_instruction_instruction_id")>0),
  CHECK (("source_kind" IS 'TAX_ASSESSMENT' AND "alt_tax_assessment_assessment_id" IS NOT NULL AND "alt_public_debt_debt_id" IS NULL AND "alt_procurement_contract_procurement_id" IS NULL AND "alt_wage_obligation_wage_id" IS NULL AND "alt_campaign_activity_activity_id" IS NULL AND "alt_market_allocation_allocation_id" IS NULL AND "alt_settlement_instruction_instruction_id" IS NULL) OR ("source_kind" IS 'PUBLIC_DEBT' AND "alt_public_debt_debt_id" IS NOT NULL AND "alt_tax_assessment_assessment_id" IS NULL AND "alt_procurement_contract_procurement_id" IS NULL AND "alt_wage_obligation_wage_id" IS NULL AND "alt_campaign_activity_activity_id" IS NULL AND "alt_market_allocation_allocation_id" IS NULL AND "alt_settlement_instruction_instruction_id" IS NULL) OR ("source_kind" IS 'PROCUREMENT_CONTRACT' AND "alt_procurement_contract_procurement_id" IS NOT NULL AND "alt_tax_assessment_assessment_id" IS NULL AND "alt_public_debt_debt_id" IS NULL AND "alt_wage_obligation_wage_id" IS NULL AND "alt_campaign_activity_activity_id" IS NULL AND "alt_market_allocation_allocation_id" IS NULL AND "alt_settlement_instruction_instruction_id" IS NULL) OR ("source_kind" IS 'WAGE_OBLIGATION' AND "alt_wage_obligation_wage_id" IS NOT NULL AND "alt_tax_assessment_assessment_id" IS NULL AND "alt_public_debt_debt_id" IS NULL AND "alt_procurement_contract_procurement_id" IS NULL AND "alt_campaign_activity_activity_id" IS NULL AND "alt_market_allocation_allocation_id" IS NULL AND "alt_settlement_instruction_instruction_id" IS NULL) OR ("source_kind" IS 'CAMPAIGN_ACTIVITY' AND "alt_campaign_activity_activity_id" IS NOT NULL AND "alt_tax_assessment_assessment_id" IS NULL AND "alt_public_debt_debt_id" IS NULL AND "alt_procurement_contract_procurement_id" IS NULL AND "alt_wage_obligation_wage_id" IS NULL AND "alt_market_allocation_allocation_id" IS NULL AND "alt_settlement_instruction_instruction_id" IS NULL) OR ("source_kind" IS 'MARKET_ALLOCATION' AND "alt_market_allocation_allocation_id" IS NOT NULL AND "alt_tax_assessment_assessment_id" IS NULL AND "alt_public_debt_debt_id" IS NULL AND "alt_procurement_contract_procurement_id" IS NULL AND "alt_wage_obligation_wage_id" IS NULL AND "alt_campaign_activity_activity_id" IS NULL AND "alt_settlement_instruction_instruction_id" IS NULL) OR ("source_kind" IS 'SETTLEMENT_INSTRUCTION' AND "alt_settlement_instruction_instruction_id" IS NOT NULL AND "alt_tax_assessment_assessment_id" IS NULL AND "alt_public_debt_debt_id" IS NULL AND "alt_procurement_contract_procurement_id" IS NULL AND "alt_wage_obligation_wage_id" IS NULL AND "alt_campaign_activity_activity_id" IS NULL AND "alt_market_allocation_allocation_id" IS NULL))
) STRICT;

CREATE TABLE "product_definition" (
  "pack_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "product_id" TEXT NOT NULL,
  "name" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "category" TEXT,
  PRIMARY KEY ("pack_id", "version", "product_id"),
  CHECK (length("pack_id")>0),
  CHECK (length("version")>0),
  CHECK (length("product_id")>0),
  CHECK (length("unit")>0)
) STRICT;

CREATE TABLE "production_movement" (
  "world_id" TEXT NOT NULL,
  "movement_id" TEXT NOT NULL,
  "direction" TEXT NOT NULL,
  "quantity" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "production_batch_177_batch_id" TEXT NOT NULL,
  "product_definition_178_pack_id" TEXT NOT NULL,
  "product_definition_178_version" TEXT NOT NULL,
  "product_definition_178_product_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "movement_id"),
  FOREIGN KEY ("world_id", "production_batch_177_batch_id") REFERENCES "production_batch" ("world_id", "batch_id"),
  FOREIGN KEY ("product_definition_178_pack_id", "product_definition_178_version", "product_definition_178_product_id") REFERENCES "product_definition" ("pack_id", "version", "product_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("movement_id")>0),
  CHECK ("direction" IN ('INPUT_CONSUMED', 'OUTPUT_PRODUCED')),
  CHECK (length("direction")>0),
  CHECK ((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END)<>'' AND (CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))-length(replace((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),'.',''))<=1 AND (substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1)<>'0' OR length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))=1 OR substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),2,1)='.') AND "quantity"<>'-0'),
  CHECK (length("unit")>0),
  CHECK (length("production_batch_177_batch_id")>0),
  CHECK (length("product_definition_178_pack_id")>0),
  CHECK (length("product_definition_178_version")>0),
  CHECK (length("product_definition_178_product_id")>0)
) STRICT;

CREATE TABLE "allocation_delivery" (
  "world_id" TEXT NOT NULL,
  "delivery_id" TEXT NOT NULL,
  "quantity" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  "effective_at" INTEGER NOT NULL,
  "market_allocation_180_allocation_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "delivery_id"),
  FOREIGN KEY ("world_id", "market_allocation_180_allocation_id") REFERENCES "market_allocation" ("world_id", "allocation_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("delivery_id")>0),
  CHECK ((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END)<>'' AND (CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))-length(replace((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),'.',''))<=1 AND (substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),1,1)<>'0' OR length((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END))=1 OR substr((CASE WHEN substr("quantity",1,1)='-' THEN substr("quantity",2) ELSE "quantity" END),2,1)='.') AND "quantity"<>'-0'),
  CHECK (length("unit")>0),
  CHECK ("status" IN ('VERIFIED', 'REVERSED')),
  CHECK (length("status")>0),
  CHECK ("effective_at">=0),
  CHECK (length("market_allocation_180_allocation_id")>0)
) STRICT;

CREATE TABLE "information_recipient" (
  "world_id" TEXT NOT NULL,
  "recipient_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "alt_character_character_id" TEXT,
  "alt_organization_organization_id" TEXT,
  "alt_cohort_cohort_id" TEXT,
  "alt_office_definition_office_id" TEXT,
  "alt_office_definition_version" TEXT,
  PRIMARY KEY ("world_id", "recipient_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "alt_character_character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "alt_organization_organization_id") REFERENCES "organization" ("world_id", "organization_id"),
  FOREIGN KEY ("world_id", "alt_cohort_cohort_id") REFERENCES "cohort" ("world_id", "cohort_id"),
  FOREIGN KEY ("world_id", "alt_office_definition_office_id", "alt_office_definition_version") REFERENCES "office_definition" ("world_id", "office_id", "version"),
  CHECK (length("world_id")>0),
  CHECK (length("recipient_id")>0),
  CHECK ("kind" IN ('CHARACTER', 'ORGANIZATION', 'COHORT', 'OFFICE_DEFINITION')),
  CHECK (length("kind")>0),
  CHECK (length("alt_character_character_id")>0),
  CHECK (length("alt_organization_organization_id")>0),
  CHECK (length("alt_cohort_cohort_id")>0),
  CHECK (length("alt_office_definition_office_id")>0),
  CHECK (length("alt_office_definition_version")>0),
  CHECK (("alt_office_definition_office_id" IS NULL AND "alt_office_definition_version" IS NULL) OR ("alt_office_definition_office_id" IS NOT NULL AND "alt_office_definition_version" IS NOT NULL)),
  CHECK (("kind" IS 'CHARACTER' AND "alt_character_character_id" IS NOT NULL AND "alt_organization_organization_id" IS NULL AND "alt_cohort_cohort_id" IS NULL AND "alt_office_definition_office_id" IS NULL AND "alt_office_definition_version" IS NULL) OR ("kind" IS 'ORGANIZATION' AND "alt_organization_organization_id" IS NOT NULL AND "alt_character_character_id" IS NULL AND "alt_cohort_cohort_id" IS NULL AND "alt_office_definition_office_id" IS NULL AND "alt_office_definition_version" IS NULL) OR ("kind" IS 'COHORT' AND "alt_cohort_cohort_id" IS NOT NULL AND "alt_character_character_id" IS NULL AND "alt_organization_organization_id" IS NULL AND "alt_office_definition_office_id" IS NULL AND "alt_office_definition_version" IS NULL) OR ("kind" IS 'OFFICE_DEFINITION' AND "alt_office_definition_office_id" IS NOT NULL AND "alt_office_definition_version" IS NOT NULL AND "alt_character_character_id" IS NULL AND "alt_organization_organization_id" IS NULL AND "alt_cohort_cohort_id" IS NULL))
) STRICT;

CREATE TABLE "asset_capacity_contribution" (
  "world_id" TEXT NOT NULL,
  "contribution_id" TEXT NOT NULL,
  "capacity" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "public_service_182_service_id" TEXT NOT NULL,
  "public_asset_183_asset_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "contribution_id"),
  FOREIGN KEY ("world_id", "public_service_182_service_id") REFERENCES "public_service" ("world_id", "service_id"),
  FOREIGN KEY ("world_id", "public_asset_183_asset_id") REFERENCES "public_asset" ("world_id", "asset_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("contribution_id")>0),
  CHECK ((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END)<>'' AND (CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END))-length(replace((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),'.',''))<=1 AND (substr((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),1,1)<>'0' OR length((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END))=1 OR substr((CASE WHEN substr("capacity",1,1)='-' THEN substr("capacity",2) ELSE "capacity" END),2,1)='.') AND "capacity"<>'-0'),
  CHECK (length("unit")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (length("public_service_182_service_id")>0),
  CHECK (length("public_asset_183_asset_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "asset_incident_impact" (
  "world_id" TEXT NOT NULL,
  "impact_id" TEXT NOT NULL,
  "delta" TEXT NOT NULL,
  "unit" TEXT NOT NULL,
  "effective_at" INTEGER NOT NULL,
  "model_version" TEXT NOT NULL,
  "public_asset_184_asset_id" TEXT NOT NULL,
  "incident_185_incident_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "impact_id"),
  FOREIGN KEY ("world_id", "public_asset_184_asset_id") REFERENCES "public_asset" ("world_id", "asset_id"),
  FOREIGN KEY ("world_id", "incident_185_incident_id") REFERENCES "incident" ("world_id", "incident_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("impact_id")>0),
  CHECK ((CASE WHEN substr("delta",1,1)='-' THEN substr("delta",2) ELSE "delta" END)<>'' AND (CASE WHEN substr("delta",1,1)='-' THEN substr("delta",2) ELSE "delta" END) NOT GLOB '*[^0-9.]*' AND substr((CASE WHEN substr("delta",1,1)='-' THEN substr("delta",2) ELSE "delta" END),1,1) GLOB '[0-9]' AND substr((CASE WHEN substr("delta",1,1)='-' THEN substr("delta",2) ELSE "delta" END),-1,1) GLOB '[0-9]' AND length((CASE WHEN substr("delta",1,1)='-' THEN substr("delta",2) ELSE "delta" END))-length(replace((CASE WHEN substr("delta",1,1)='-' THEN substr("delta",2) ELSE "delta" END),'.',''))<=1 AND (substr((CASE WHEN substr("delta",1,1)='-' THEN substr("delta",2) ELSE "delta" END),1,1)<>'0' OR length((CASE WHEN substr("delta",1,1)='-' THEN substr("delta",2) ELSE "delta" END))=1 OR substr((CASE WHEN substr("delta",1,1)='-' THEN substr("delta",2) ELSE "delta" END),2,1)='.') AND "delta"<>'-0'),
  CHECK (length("unit")>0),
  CHECK ("effective_at">=0),
  CHECK (length("model_version")>0),
  CHECK (length("public_asset_184_asset_id")>0),
  CHECK (length("incident_185_incident_id")>0)
) STRICT;

CREATE TABLE "treaty_party" (
  "world_id" TEXT NOT NULL,
  "treaty_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "country_instance_id" TEXT NOT NULL,
  "status" TEXT,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  PRIMARY KEY ("world_id", "treaty_id", "version", "country_instance_id"),
  FOREIGN KEY ("world_id", "treaty_id", "version") REFERENCES "treaty" ("world_id", "treaty_id", "version"),
  FOREIGN KEY ("world_id", "country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("treaty_id")>0),
  CHECK (length("version")>0),
  CHECK (length("country_instance_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "international_membership" (
  "world_id" TEXT NOT NULL,
  "membership_id" TEXT NOT NULL,
  "status" TEXT,
  "valid_interval_from" INTEGER NOT NULL,
  "valid_interval_to" INTEGER,
  "international_organization_188_organization_id" TEXT NOT NULL,
  "world_country_189_country_instance_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "membership_id"),
  FOREIGN KEY ("world_id", "international_organization_188_organization_id") REFERENCES "international_organization" ("world_id", "organization_id"),
  FOREIGN KEY ("world_id", "world_country_189_country_instance_id") REFERENCES "world_country" ("world_id", "country_instance_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("membership_id")>0),
  CHECK ("valid_interval_from">=0),
  CHECK ("valid_interval_to">=0),
  CHECK (length("international_organization_188_organization_id")>0),
  CHECK (length("world_country_189_country_instance_id")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "scene_participant" (
  "world_id" TEXT NOT NULL,
  "scene_id" TEXT NOT NULL,
  "character_id" TEXT NOT NULL,
  "role" TEXT NOT NULL,
  "status" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "scene_id", "character_id"),
  FOREIGN KEY ("world_id", "scene_id") REFERENCES "scene_instance" ("world_id", "scene_id"),
  FOREIGN KEY ("world_id", "character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("scene_id")>0),
  CHECK (length("character_id")>0),
  CHECK ("role" IN ('PLAYER', 'NPC')),
  CHECK (length("role")>0),
  CHECK ("status" IN ('AVAILABLE', 'UNAVAILABLE')),
  CHECK (length("status")>0)
) STRICT;

CREATE TABLE "relationship_assessment" (
  "world_id" TEXT NOT NULL,
  "assessment_id" TEXT NOT NULL,
  "as_of" INTEGER NOT NULL,
  "context_ref" TEXT NOT NULL,
  "relationship_observer_id" TEXT NOT NULL,
  "relationship_subject_id" TEXT NOT NULL,
  "rule_version_rule_id" TEXT,
  "rule_version_version" TEXT,
  "assessment_kind" TEXT NOT NULL,
  "decision_ref_kind" TEXT,
  "decision_ref_intent_intent_id" TEXT,
  "decision_ref_receipt_command_id" TEXT,
  PRIMARY KEY ("world_id", "assessment_id"),
  FOREIGN KEY ("world_id", "relationship_observer_id", "relationship_subject_id") REFERENCES "relationship" ("world_id", "observer_id", "subject_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  FOREIGN KEY ("world_id", "rule_version_rule_id", "rule_version_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  FOREIGN KEY ("world_id", "decision_ref_intent_intent_id") REFERENCES "agent_intent" ("world_id", "intent_id"),
  FOREIGN KEY ("world_id", "decision_ref_receipt_command_id") REFERENCES "command_receipt" ("world_id", "command_id"),
  CHECK (length("world_id")>0),
  CHECK (length("assessment_id")>0),
  CHECK ("as_of">=0),
  CHECK (CASE WHEN json_valid("context_ref") THEN json_type("context_ref") IN ('object','array') ELSE 0 END),
  CHECK (length("relationship_observer_id")>0),
  CHECK (length("relationship_subject_id")>0),
  CHECK (length("rule_version_rule_id")>0),
  CHECK (length("rule_version_version")>0),
  CHECK (length("assessment_kind")>0),
  CHECK ("decision_ref_kind" IN ('INTENT', 'RECEIPT')),
  CHECK (length("decision_ref_kind")>0),
  CHECK (length("decision_ref_intent_intent_id")>0),
  CHECK (length("decision_ref_receipt_command_id")>0),
  CHECK (("rule_version_rule_id" IS NULL AND "rule_version_version" IS NULL) OR ("rule_version_rule_id" IS NOT NULL AND "rule_version_version" IS NOT NULL)),
  CHECK (("decision_ref_kind" IS 'INTENT' AND "decision_ref_intent_intent_id" IS NOT NULL AND "decision_ref_receipt_command_id" IS NULL) OR ("decision_ref_kind" IS 'RECEIPT' AND "decision_ref_receipt_command_id" IS NOT NULL AND "decision_ref_intent_intent_id" IS NULL) OR ("decision_ref_kind" IS NULL AND "decision_ref_intent_intent_id" IS NULL AND "decision_ref_receipt_command_id" IS NULL))
) STRICT;

CREATE TABLE "territorial_coverage" (
  "pack_id" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "coverage_id" TEXT NOT NULL,
  "valid_interval_from" TEXT NOT NULL,
  "valid_interval_to" TEXT,
  "territory_194_territory_id" TEXT NOT NULL,
  "constituency_195_constituency_id" TEXT NOT NULL,
  "coverage_dataset_dataset_id" TEXT NOT NULL,
  "coverage_dataset_version" TEXT NOT NULL,
  PRIMARY KEY ("pack_id", "version", "coverage_id"),
  FOREIGN KEY ("pack_id", "version", "territory_194_territory_id") REFERENCES "territory" ("pack_id", "version", "territory_id"),
  FOREIGN KEY ("pack_id", "version", "constituency_195_constituency_id") REFERENCES "constituency" ("pack_id", "version", "constituency_id"),
  FOREIGN KEY ("coverage_dataset_dataset_id", "coverage_dataset_version") REFERENCES "reference_dataset" ("dataset_id", "version"),
  CHECK (length("pack_id")>0),
  CHECK (length("version")>0),
  CHECK (length("coverage_id")>0),
  CHECK (length("territory_194_territory_id")>0),
  CHECK (length("constituency_195_constituency_id")>0),
  CHECK (length("coverage_dataset_dataset_id")>0),
  CHECK (length("coverage_dataset_version")>0),
  CHECK ("valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from")
) STRICT;

CREATE TABLE "save_version_binding" (
  "world_id" TEXT NOT NULL,
  "save_id" TEXT NOT NULL,
  "binding_id" TEXT NOT NULL,
  "kind" TEXT NOT NULL,
  "version" TEXT NOT NULL,
  "content_hash" TEXT NOT NULL,
  "dependency_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "save_id", "binding_id"),
  UNIQUE ("world_id", "save_id", "kind", "dependency_id"),
  FOREIGN KEY ("world_id", "save_id") REFERENCES "save_envelope" ("world_id", "save_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("save_id")>0),
  CHECK (length("binding_id")>0),
  CHECK ("kind" IN ('ENGINE', 'PACK', 'RULE', 'FORMAT')),
  CHECK (length("kind")>0),
  CHECK (length("version")>0),
  CHECK (length("content_hash")>0),
  CHECK (length("dependency_id")>0)
) STRICT;

CREATE TABLE "link_ma_008_country_pack_manifest_reference_dataset" (
  "left_pack_id" TEXT NOT NULL,
  "left_version" TEXT NOT NULL,
  "right_dataset_id" TEXT NOT NULL,
  "right_version" TEXT NOT NULL,
  PRIMARY KEY ("left_pack_id", "left_version", "right_dataset_id", "right_version"),
  FOREIGN KEY ("left_pack_id", "left_version") REFERENCES "country_pack_manifest" ("pack_id", "version"),
  FOREIGN KEY ("right_dataset_id", "right_version") REFERENCES "reference_dataset" ("dataset_id", "version"),
  CHECK (length("left_pack_id")>0),
  CHECK (length("left_version")>0),
  CHECK (length("right_dataset_id")>0),
  CHECK (length("right_version")>0)
) STRICT;

CREATE TABLE "link_ma_037_territory_jurisdiction" (
  "left_pack_id" TEXT NOT NULL,
  "left_version" TEXT NOT NULL,
  "left_territory_id" TEXT NOT NULL,
  "world_id" TEXT NOT NULL,
  "right_jurisdiction_id" TEXT NOT NULL,
  PRIMARY KEY ("left_pack_id", "left_version", "left_territory_id", "world_id", "right_jurisdiction_id"),
  FOREIGN KEY ("left_pack_id", "left_version", "left_territory_id") REFERENCES "territory" ("pack_id", "version", "territory_id"),
  FOREIGN KEY ("world_id", "right_jurisdiction_id") REFERENCES "jurisdiction" ("world_id", "jurisdiction_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("left_pack_id")>0),
  CHECK (length("left_version")>0),
  CHECK (length("left_territory_id")>0),
  CHECK (length("world_id")>0),
  CHECK (length("right_jurisdiction_id")>0)
) STRICT;

CREATE TABLE "link_ma_063_party_decision_party" (
  "world_id" TEXT NOT NULL,
  "left_decision_id" TEXT NOT NULL,
  "right_party_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "left_decision_id", "right_party_id"),
  FOREIGN KEY ("world_id", "left_decision_id") REFERENCES "party_decision" ("world_id", "decision_id"),
  FOREIGN KEY ("world_id", "right_party_id") REFERENCES "party" ("world_id", "party_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("left_decision_id")>0),
  CHECK (length("right_party_id")>0)
) STRICT;

CREATE TABLE "link_ma_066_session_bill" (
  "world_id" TEXT NOT NULL,
  "left_session_id" TEXT NOT NULL,
  "right_bill_id" TEXT NOT NULL,
  "right_version" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "left_session_id", "right_bill_id", "right_version"),
  FOREIGN KEY ("world_id", "left_session_id") REFERENCES "session" ("world_id", "session_id"),
  FOREIGN KEY ("world_id", "right_bill_id", "right_version") REFERENCES "bill" ("world_id", "bill_id", "version"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("left_session_id")>0),
  CHECK (length("right_bill_id")>0),
  CHECK (length("right_version")>0)
) STRICT;

CREATE TABLE "link_ma_072_government_composition_mandate" (
  "world_id" TEXT NOT NULL,
  "left_formation_id" TEXT NOT NULL,
  "left_version" TEXT NOT NULL,
  "right_mandate_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "left_formation_id", "left_version", "right_mandate_id"),
  FOREIGN KEY ("world_id", "left_formation_id", "left_version") REFERENCES "government_composition" ("world_id", "formation_id", "version"),
  FOREIGN KEY ("world_id", "right_mandate_id") REFERENCES "mandate" ("world_id", "mandate_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("left_formation_id")>0),
  CHECK (length("left_version")>0),
  CHECK (length("right_mandate_id")>0)
) STRICT;

CREATE TABLE "link_ma_106_domain_fact_policy_impact" (
  "world_id" TEXT NOT NULL,
  "left_fact_id" TEXT NOT NULL,
  "right_impact_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "left_fact_id", "right_impact_id"),
  FOREIGN KEY ("world_id", "left_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  FOREIGN KEY ("world_id", "right_impact_id") REFERENCES "policy_impact" ("world_id", "impact_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("left_fact_id")>0),
  CHECK (length("right_impact_id")>0)
) STRICT;

CREATE TABLE "link_ma_121_infrastructure_project_public_asset" (
  "world_id" TEXT NOT NULL,
  "left_project_id" TEXT NOT NULL,
  "right_asset_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "left_project_id", "right_asset_id"),
  FOREIGN KEY ("world_id", "left_project_id") REFERENCES "infrastructure_project" ("world_id", "project_id"),
  FOREIGN KEY ("world_id", "right_asset_id") REFERENCES "public_asset" ("world_id", "asset_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("left_project_id")>0),
  CHECK (length("right_asset_id")>0)
) STRICT;

CREATE TABLE "link_ma_138_incident_crisis_state" (
  "world_id" TEXT NOT NULL,
  "left_incident_id" TEXT NOT NULL,
  "right_crisis_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "left_incident_id", "right_crisis_id"),
  FOREIGN KEY ("world_id", "left_incident_id") REFERENCES "incident" ("world_id", "incident_id"),
  FOREIGN KEY ("world_id", "right_crisis_id") REFERENCES "crisis_state" ("world_id", "crisis_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("left_incident_id")>0),
  CHECK (length("right_crisis_id")>0)
) STRICT;

CREATE TABLE "link_ma_154_replay_manifest_save_envelope" (
  "world_id" TEXT NOT NULL,
  "left_replay_id" TEXT NOT NULL,
  "right_save_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "left_replay_id", "right_save_id"),
  FOREIGN KEY ("world_id", "left_replay_id") REFERENCES "replay_manifest" ("world_id", "replay_id"),
  FOREIGN KEY ("world_id", "right_save_id") REFERENCES "save_envelope" ("world_id", "save_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("left_replay_id")>0),
  CHECK (length("right_save_id")>0)
) STRICT;

CREATE TABLE "link_ma_163_candidacy_election_option" (
  "world_id" TEXT NOT NULL,
  "left_candidacy_id" TEXT NOT NULL,
  "right_election_id" TEXT NOT NULL,
  "right_option_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "left_candidacy_id", "right_election_id", "right_option_id"),
  FOREIGN KEY ("world_id", "left_candidacy_id", "right_election_id") REFERENCES "candidacy" ("world_id", "candidacy_id", "election_052_election_id"),
  FOREIGN KEY ("world_id", "right_election_id", "right_option_id") REFERENCES "election_option" ("world_id", "election_id", "option_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("left_candidacy_id")>0),
  CHECK (length("right_election_id")>0),
  CHECK (length("right_option_id")>0)
) STRICT;

CREATE TABLE "link_ma_193_actor_observation_relationship_assessment" (
  "world_id" TEXT NOT NULL,
  "left_observation_id" TEXT NOT NULL,
  "right_assessment_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "left_observation_id", "right_assessment_id"),
  FOREIGN KEY ("world_id", "left_observation_id") REFERENCES "actor_observation" ("world_id", "observation_id"),
  FOREIGN KEY ("world_id", "right_assessment_id") REFERENCES "relationship_assessment" ("world_id", "assessment_id"),
  FOREIGN KEY ("world_id") REFERENCES "world_session" ("world_id"),
  CHECK (length("world_id")>0),
  CHECK (length("left_observation_id")>0),
  CHECK (length("right_assessment_id")>0)
) STRICT;

CREATE TABLE "character_psychology" (
  "world_id" TEXT NOT NULL,
  "character_id" TEXT NOT NULL,
  "model_version" TEXT NOT NULL,
  "initial_archetype" TEXT NOT NULL,
  "plasticity" INTEGER NOT NULL,
  "sensitivity" INTEGER NOT NULL,
  "resilience" INTEGER NOT NULL,
  "persistence" INTEGER NOT NULL,
  "inertia" INTEGER NOT NULL,
  "adaptability" INTEGER NOT NULL,
  "stress" INTEGER NOT NULL,
  "cooperation" INTEGER NOT NULL,
  "public_service_priority" INTEGER NOT NULL,
  "procedural_integrity_priority" INTEGER NOT NULL,
  "plastic_evidence" INTEGER NOT NULL,
  "last_revision_at" INTEGER NOT NULL,
  "last_fact_id" TEXT,
  "public_service_evidence" INTEGER NOT NULL,
  "public_service_carry" INTEGER NOT NULL,
  "procedural_integrity_evidence" INTEGER NOT NULL,
  "procedural_integrity_carry" INTEGER NOT NULL,
  PRIMARY KEY ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "character_id") REFERENCES "character" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "last_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  CHECK (length("world_id")>0),
  CHECK (length("character_id")>0),
  CHECK (length("model_version")>0),
  CHECK ("initial_archetype" IN ('INTJ', 'INTP', 'ENTJ', 'ENTP', 'INFJ', 'INFP', 'ENFJ', 'ENFP', 'ISTJ', 'ISFJ', 'ESTJ', 'ESFJ', 'ISTP', 'ISFP', 'ESTP', 'ESFP')),
  CHECK (length("initial_archetype")>0),
  CHECK ("plasticity" BETWEEN 20 AND 85),
  CHECK ("sensitivity" BETWEEN 0 AND 100),
  CHECK ("resilience" BETWEEN 0 AND 100),
  CHECK ("persistence" BETWEEN 0 AND 100),
  CHECK ("inertia" BETWEEN 0 AND 100),
  CHECK ("adaptability" BETWEEN 0 AND 100),
  CHECK ("stress" BETWEEN 0 AND 100),
  CHECK ("cooperation" BETWEEN 0 AND 100),
  CHECK ("public_service_priority" BETWEEN 5 AND 95),
  CHECK ("procedural_integrity_priority" BETWEEN 5 AND 95),
  CHECK ("plastic_evidence">=-12),
  CHECK ("plastic_evidence"<=12),
  CHECK ("last_revision_at">=0),
  CHECK (length("last_fact_id")>0),
  CHECK ("public_service_evidence">=-12),
  CHECK ("public_service_evidence"<=12),
  CHECK ("procedural_integrity_evidence">=-12),
  CHECK ("procedural_integrity_evidence"<=12)
) STRICT;

CREATE TABLE "character_trait_state" (
  "world_id" TEXT NOT NULL,
  "character_id" TEXT NOT NULL,
  "dimension" TEXT NOT NULL,
  "value" INTEGER NOT NULL,
  "evidence" INTEGER NOT NULL,
  "residual" INTEGER NOT NULL,
  PRIMARY KEY ("world_id", "character_id", "dimension"),
  FOREIGN KEY ("world_id", "character_id") REFERENCES "character_psychology" ("world_id", "character_id"),
  CHECK (length("world_id")>0),
  CHECK (length("character_id")>0),
  CHECK ("dimension" IN ('openness', 'conscientiousness', 'extraversion', 'agreeableness', 'neuroticism')),
  CHECK (length("dimension")>0),
  CHECK ("value" BETWEEN 5 AND 95),
  CHECK ("evidence">=-1200),
  CHECK ("evidence"<=1200)
) STRICT;

CREATE TABLE "character_appraisal_receipt" (
  "world_id" TEXT NOT NULL,
  "character_id" TEXT NOT NULL,
  "observation_id" TEXT NOT NULL,
  "rule_id" TEXT NOT NULL,
  "rule_version" TEXT NOT NULL,
  "applied_fact_id" TEXT NOT NULL,
  PRIMARY KEY ("world_id", "observation_id", "rule_id", "rule_version"),
  FOREIGN KEY ("world_id", "observation_id", "character_id") REFERENCES "actor_observation" ("world_id", "observation_id", "character_030_character_id"),
  FOREIGN KEY ("world_id", "character_id") REFERENCES "character_psychology" ("world_id", "character_id"),
  FOREIGN KEY ("world_id", "rule_id", "rule_version") REFERENCES "rule_version" ("world_id", "rule_id", "version"),
  FOREIGN KEY ("world_id", "applied_fact_id") REFERENCES "domain_fact" ("world_id", "fact_id"),
  CHECK (length("world_id")>0),
  CHECK (length("character_id")>0),
  CHECK (length("observation_id")>0),
  CHECK (length("rule_id")>0),
  CHECK (length("rule_version")>0),
  CHECK (length("applied_fact_id")>0)
) STRICT;

CREATE TRIGGER "unqualified_scheduled_event_insert" BEFORE INSERT ON "scheduled_event" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:scheduled_event'); END;
CREATE TRIGGER "unqualified_scheduled_event_update" BEFORE UPDATE ON "scheduled_event" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:scheduled_event'); END;
CREATE TRIGGER "immutable_command_receipt_update" BEFORE UPDATE ON "command_receipt" BEGIN SELECT RAISE(ABORT, 'IMMUTABLE:command_receipt'); END;
CREATE TRIGGER "immutable_command_receipt_delete" BEFORE DELETE ON "command_receipt" BEGIN SELECT RAISE(ABORT, 'IMMUTABLE:command_receipt'); END;
CREATE TRIGGER "immutable_command_receipt_insert" BEFORE INSERT ON "command_receipt" WHEN EXISTS (SELECT 1 FROM "command_receipt" AS prior WHERE prior."world_id"=NEW."world_id" AND prior."command_id"=NEW."command_id") BEGIN SELECT RAISE(ABORT, 'IMMUTABLE:command_receipt'); END;
CREATE TRIGGER "unqualified_domain_fact_insert" BEFORE INSERT ON "domain_fact" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:domain_fact'); END;
CREATE TRIGGER "unqualified_domain_fact_update" BEFORE UPDATE ON "domain_fact" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:domain_fact'); END;
CREATE TRIGGER "immutable_domain_fact_update" BEFORE UPDATE ON "domain_fact" BEGIN SELECT RAISE(ABORT, 'IMMUTABLE:domain_fact'); END;
CREATE TRIGGER "immutable_domain_fact_delete" BEFORE DELETE ON "domain_fact" BEGIN SELECT RAISE(ABORT, 'IMMUTABLE:domain_fact'); END;
CREATE TRIGGER "immutable_domain_fact_insert" BEFORE INSERT ON "domain_fact" WHEN EXISTS (SELECT 1 FROM "domain_fact" AS prior WHERE prior."world_id"=NEW."world_id" AND (prior."fact_id"=NEW."fact_id" OR prior."commit_sequence"=NEW."commit_sequence")) BEGIN SELECT RAISE(ABORT, 'IMMUTABLE:domain_fact'); END;
CREATE TRIGGER "unqualified_reference_dataset_insert" BEFORE INSERT ON "reference_dataset" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:reference_dataset'); END;
CREATE TRIGGER "unqualified_reference_dataset_update" BEFORE UPDATE ON "reference_dataset" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:reference_dataset'); END;
CREATE TRIGGER "unqualified_opinion_observation_insert" BEFORE INSERT ON "opinion_observation" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:opinion_observation'); END;
CREATE TRIGGER "unqualified_opinion_observation_update" BEFORE UPDATE ON "opinion_observation" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:opinion_observation'); END;
CREATE TRIGGER "unqualified_agent_intent_insert" BEFORE INSERT ON "agent_intent" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:agent_intent'); END;
CREATE TRIGGER "unqualified_agent_intent_update" BEFORE UPDATE ON "agent_intent" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:agent_intent'); END;
CREATE TRIGGER "unqualified_rule_version_insert" BEFORE INSERT ON "rule_version" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:rule_version'); END;
CREATE TRIGGER "unqualified_rule_version_update" BEFORE UPDATE ON "rule_version" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:rule_version'); END;
CREATE TRIGGER "unqualified_party_insert" BEFORE INSERT ON "party" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:party'); END;
CREATE TRIGGER "unqualified_party_update" BEFORE UPDATE ON "party" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:party'); END;
CREATE TRIGGER "unqualified_case_file_insert" BEFORE INSERT ON "case_file" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:case_file'); END;
CREATE TRIGGER "unqualified_case_file_update" BEFORE UPDATE ON "case_file" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:case_file'); END;
CREATE TRIGGER "unqualified_audit_finding_insert" BEFORE INSERT ON "audit_finding" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:audit_finding'); END;
CREATE TRIGGER "unqualified_audit_finding_update" BEFORE UPDATE ON "audit_finding" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:audit_finding'); END;
CREATE TRIGGER "unqualified_judgment_insert" BEFORE INSERT ON "judgment" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:judgment'); END;
CREATE TRIGGER "unqualified_judgment_update" BEFORE UPDATE ON "judgment" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:judgment'); END;
CREATE TRIGGER "unqualified_remedy_insert" BEFORE INSERT ON "remedy" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:remedy'); END;
CREATE TRIGGER "unqualified_remedy_update" BEFORE UPDATE ON "remedy" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:remedy'); END;
CREATE TRIGGER "unqualified_interest_disclosure_insert" BEFORE INSERT ON "interest_disclosure" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:interest_disclosure'); END;
CREATE TRIGGER "unqualified_interest_disclosure_update" BEFORE UPDATE ON "interest_disclosure" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:interest_disclosure'); END;
CREATE TRIGGER "unqualified_tax_assessment_insert" BEFORE INSERT ON "tax_assessment" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:tax_assessment'); END;
CREATE TRIGGER "unqualified_tax_assessment_update" BEFORE UPDATE ON "tax_assessment" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:tax_assessment'); END;
CREATE TRIGGER "unqualified_public_debt_insert" BEFORE INSERT ON "public_debt" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:public_debt'); END;
CREATE TRIGGER "unqualified_public_debt_update" BEFORE UPDATE ON "public_debt" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:public_debt'); END;
CREATE TRIGGER "unqualified_procurement_contract_insert" BEFORE INSERT ON "procurement_contract" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:procurement_contract'); END;
CREATE TRIGGER "unqualified_procurement_contract_update" BEFORE UPDATE ON "procurement_contract" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:procurement_contract'); END;
CREATE TRIGGER "unqualified_market_insert" BEFORE INSERT ON "market" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:market'); END;
CREATE TRIGGER "unqualified_market_update" BEFORE UPDATE ON "market" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:market'); END;
CREATE TRIGGER "unqualified_economic_indicator_insert" BEFORE INSERT ON "economic_indicator" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:economic_indicator'); END;
CREATE TRIGGER "unqualified_economic_indicator_update" BEFORE UPDATE ON "economic_indicator" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:economic_indicator'); END;
CREATE TRIGGER "unqualified_enterprise_insert" BEFORE INSERT ON "enterprise" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:enterprise'); END;
CREATE TRIGGER "unqualified_enterprise_update" BEFORE UPDATE ON "enterprise" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:enterprise'); END;
CREATE TRIGGER "unqualified_employment_contract_insert" BEFORE INSERT ON "employment_contract" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:employment_contract'); END;
CREATE TRIGGER "unqualified_employment_contract_update" BEFORE UPDATE ON "employment_contract" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:employment_contract'); END;
CREATE TRIGGER "unqualified_bank_insert" BEFORE INSERT ON "bank" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:bank'); END;
CREATE TRIGGER "unqualified_bank_update" BEFORE UPDATE ON "bank" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:bank'); END;
CREATE TRIGGER "unqualified_credit_contract_insert" BEFORE INSERT ON "credit_contract" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:credit_contract'); END;
CREATE TRIGGER "unqualified_credit_contract_update" BEFORE UPDATE ON "credit_contract" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:credit_contract'); END;
CREATE TRIGGER "unqualified_public_asset_insert" BEFORE INSERT ON "public_asset" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:public_asset'); END;
CREATE TRIGGER "unqualified_public_asset_update" BEFORE UPDATE ON "public_asset" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:public_asset'); END;
CREATE TRIGGER "unqualified_state_relation_insert" BEFORE INSERT ON "state_relation" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:state_relation'); END;
CREATE TRIGGER "unqualified_state_relation_update" BEFORE UPDATE ON "state_relation" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:state_relation'); END;
CREATE TRIGGER "unqualified_treaty_insert" BEFORE INSERT ON "treaty" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:treaty'); END;
CREATE TRIGGER "unqualified_treaty_update" BEFORE UPDATE ON "treaty" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:treaty'); END;
CREATE TRIGGER "unqualified_ratification_insert" BEFORE INSERT ON "ratification" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:ratification'); END;
CREATE TRIGGER "unqualified_ratification_update" BEFORE UPDATE ON "ratification" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:ratification'); END;
CREATE TRIGGER "unqualified_cross_border_contract_insert" BEFORE INSERT ON "cross_border_contract" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:cross_border_contract'); END;
CREATE TRIGGER "unqualified_cross_border_contract_update" BEFORE UPDATE ON "cross_border_contract" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:cross_border_contract'); END;
CREATE TRIGGER "unqualified_international_organization_insert" BEFORE INSERT ON "international_organization" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:international_organization'); END;
CREATE TRIGGER "unqualified_international_organization_update" BEFORE UPDATE ON "international_organization" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:international_organization'); END;
CREATE TRIGGER "unqualified_incident_insert" BEFORE INSERT ON "incident" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:incident'); END;
CREATE TRIGGER "unqualified_incident_update" BEFORE UPDATE ON "incident" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:incident'); END;
CREATE TRIGGER "unqualified_hazard_insert" BEFORE INSERT ON "hazard" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:hazard'); END;
CREATE TRIGGER "unqualified_hazard_update" BEFORE UPDATE ON "hazard" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:hazard'); END;
CREATE TRIGGER "unqualified_product_definition_insert" BEFORE INSERT ON "product_definition" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:product_definition'); END;
CREATE TRIGGER "unqualified_product_definition_update" BEFORE UPDATE ON "product_definition" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:product_definition'); END;
CREATE TRIGGER "unqualified_treaty_party_insert" BEFORE INSERT ON "treaty_party" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:treaty_party'); END;
CREATE TRIGGER "unqualified_treaty_party_update" BEFORE UPDATE ON "treaty_party" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:treaty_party'); END;
CREATE TRIGGER "unqualified_international_membership_insert" BEFORE INSERT ON "international_membership" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:international_membership'); END;
CREATE TRIGGER "unqualified_international_membership_update" BEFORE UPDATE ON "international_membership" BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:international_membership'); END;

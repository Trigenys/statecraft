# EC — modèle logique candidat v0.8

## incident
PK: world_id, incident_id

- `world_id` : ID / REQUIRED — MC-Incident.worldId
- `incident_id` : ID / REQUIRED — MC-Incident.incidentId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Incident.kind ; {"values":["SERVICE_DISRUPTION","DELIVERY_DELAY"],"rule":"P06 lab service and delivery incidents; no actual hazard model assumed","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `severity` : EXACT_NUMBER / TO_QUALIFY — MC-Incident.severity
- `occurred_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Incident.occurredAt ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `hazard_137_hazard_id` : ID / OPTIONAL_GROUP — MA-137
- `hazard_137_version` : VERSION_TOKEN / OPTIONAL_GROUP — MA-137

- FK MA-137: (world_id, hazard_137_hazard_id, hazard_137_version) → hazard(world_id, hazard_id, version) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## hazard
PK: world_id, hazard_id, version

- `world_id` : ID / REQUIRED — MC-Hazard.worldId
- `hazard_id` : ID / REQUIRED — MC-Hazard.hazardId
- `version` : VERSION_TOKEN / REQUIRED — MC-Hazard.version
- `model_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-Hazard.modelVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `exposure_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-Hazard.exposureRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## crisis_state
PK: world_id, crisis_id

- `world_id` : ID / REQUIRED — MC-CrisisState.worldId
- `crisis_id` : ID / REQUIRED — MC-CrisisState.crisisId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-CrisisState.status ; {"values":["OPEN","RESOLVED"],"rule":"EC local fixture; escalation policy still model-owned","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `period` : PERIOD_KEY / REQUIRED_CANDIDATE — MC-CrisisState.period ; {"rule":"explicit logical period key, start/end owner contract pending","source":"D03 candidate intrinsic logical domain"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## response_need
PK: world_id, need_id

- `world_id` : ID / REQUIRED — MC-ResponseNeed.worldId
- `need_id` : ID / REQUIRED — MC-ResponseNeed.needId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ResponseNeed.kind ; {"values":["SERVICE_RESTORATION"],"rule":"P06 lab repair need, quantity and unit separate","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `quantity` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-ResponseNeed.quantity ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-ResponseNeed.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `deadline` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-ResponseNeed.deadline ; {"rule":"Optional explicit deadline; absence does not imply immediate expiry","source":"MC-ResponseNeed","representation":"nonnegative exact logical instant"}
- `crisis_state_139_crisis_id` : ID / OPTIONAL_GROUP — MA-139
- `incident_140_incident_id` : ID / OPTIONAL_GROUP — MA-140

- FK MA-139: (world_id, crisis_state_139_crisis_id) → crisis_state(world_id, crisis_id) optionnelle
- FK MA-140: (world_id, incident_140_incident_id) → incident(world_id, incident_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## link_ma_138_incident_crisis_state
PK: world_id, left_incident_id, right_crisis_id

- `world_id` : ID / REQUIRED — MA-138
- `left_incident_id` : ID / REQUIRED — MA-138
- `right_crisis_id` : ID / REQUIRED — MA-138

- FK MA-138: (world_id, left_incident_id) → incident(world_id, incident_id) requise
- FK MA-138: (world_id, right_crisis_id) → crisis_state(world_id, crisis_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



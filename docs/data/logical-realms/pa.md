# PA — modèle logique candidat v0.8

## agenda
PK: world_id, agenda_id

- `world_id` : ID / REQUIRED — MC-Agenda.worldId
- `agenda_id` : ID / REQUIRED — MC-Agenda.agendaId
- `window_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Agenda.window
- `window_to` : LOGICAL_INSTANT / OPTIONAL — MC-Agenda.window
- `capacity` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-Agenda.capacity ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `character_073_character_id` : ID / REQUIRED — MA-073

- FK MA-073: (world_id, character_073_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : window_to absent ou strictement supérieur à window_from

## task
PK: world_id, task_id

- `world_id` : ID / REQUIRED — MC-Task.worldId
- `task_id` : ID / REQUIRED — MC-Task.taskId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Task.status ; {"values":["OPEN","OFFERED","ASSIGNED","RUNNING","BLOCKED","DONE","EXPIRED","CANCELLED"],"source":"docs/domain/state-machines.md"}
- `due_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-Task.dueAt ; {"rule":"Optional explicit deadline only when task type permits open-ended work","source":"LC-15/AG-PA02","representation":"nonnegative exact logical instant"}
- `authority_ref` : REFERENCE_PROJECTION / DERIVED_CANDIDATE — MC-Task.authorityRef ; {"discriminator":"authority_ref_kind","alternatives":[{"kind":"MANDATE","target":"mandate","columns":["world_id","authority_ref_mandate_mandate_id"]},{"kind":"ACT","target":"enacted_act","columns":["world_id","authority_ref_act_act_id","authority_ref_act_version"]},{"kind":"JUDGMENT","target":"judgment","columns":["world_id","authority_ref_judgment_judgment_id","authority_ref_judgment_version"]}],"optional":false,"rule":"Local slice candidate authority types; owner validates validity, competence and jurisdiction at command time; autonomous does not mean unauthorized"}
- `case_078_case_id` : ID / OPTIONAL_GROUP — MA-078
- `execution_plan_080_plan_id` : ID / OPTIONAL_GROUP — MA-080
- `execution_plan_080_version` : VERSION_TOKEN / OPTIONAL_GROUP — MA-080 ; {}
- `authority_ref_kind` : DOMAIN_CODE / REQUIRED — D03-v0.6 ; {"values":["MANDATE","ACT","JUDGMENT"]}
- `authority_ref_mandate_mandate_id` : ID / OPTIONAL_GROUP — D03-v0.6
- `authority_ref_act_act_id` : ID / OPTIONAL_GROUP — D03-v0.6
- `authority_ref_act_version` : VERSION_TOKEN / OPTIONAL_GROUP — D03-v0.6
- `authority_ref_judgment_judgment_id` : ID / OPTIONAL_GROUP — D03-v0.6
- `authority_ref_judgment_version` : VERSION_TOKEN / OPTIONAL_GROUP — D03-v0.6

- FK MA-078: (world_id, case_078_case_id) → case(world_id, case_id) optionnelle
- FK MA-080: (world_id, execution_plan_080_plan_id, execution_plan_080_version) → execution_plan(world_id, plan_id, version) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK D03-REF-task-authority_ref:MANDATE: (world_id, authority_ref_mandate_mandate_id) → mandate(world_id, mandate_id) optionnelle
- FK D03-REF-task-authority_ref:ACT: (world_id, authority_ref_act_act_id, authority_ref_act_version) → enacted_act(world_id, act_id, version) optionnelle
- FK D03-REF-task-authority_ref:JUDGMENT: (world_id, authority_ref_judgment_judgment_id, authority_ref_judgment_version) → judgment(world_id, judgment_id, version) optionnelle

- Contrainte candidate : MA-080 optional plan id/version both present or absent

## delegation
PK: world_id, offer_id

- `world_id` : ID / REQUIRED — MC-Delegation.worldId
- `offer_id` : ID / REQUIRED — MC-Delegation.offerId
- `offered_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Delegation.offeredAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"DC-07"}
- `expires_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Delegation.expiresAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"DC-07"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Delegation.status ; {"values":["OFFERED","ACCEPTED","REFUSED","EXPIRED","CANCELLED"],"source":"DC-07/LC-13; candidate separate offer lifecycle","transitions":[["OFFERED","ACCEPTED"],["OFFERED","REFUSED"],["OFFERED","EXPIRED"],["OFFERED","CANCELLED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `task_076_task_id` : ID / REQUIRED — MA-076
- `character_077_character_id` : ID / REQUIRED — MA-077

- FK MA-076: (world_id, task_076_task_id) → task(world_id, task_id) requise
- FK MA-077: (world_id, character_077_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, offer_id, task_076_task_id, character_077_character_id) — always ; RG-21 referenced superkey
- Contrainte candidate : offered_at < expires_at; no acceptance at/after expiry

## case
PK: world_id, case_id

- `world_id` : ID / REQUIRED — MC-Case.worldId
- `case_id` : ID / REQUIRED — MC-Case.caseId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Case.kind ; {"values":["SERVICE_REQUEST","PROJECT_FOLLOWUP"],"rule":"P07 V03 supported administrative cases; justice file separate","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Case.status ; {"values":["OPEN","CLOSED"],"rule":"AG-PA02; case closure not successful task","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `opened_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Case.openedAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"MC-Case"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## execution_plan
PK: world_id, plan_id, version

- `world_id` : ID / REQUIRED — MC-ExecutionPlan.worldId
- `plan_id` : ID / REQUIRED — MC-ExecutionPlan.planId
- `version` : VERSION_TOKEN / REQUIRED — MC-ExecutionPlan.version ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ExecutionPlan.status ; {"values":["DRAFT","AUTHORIZED","SUPERSEDED","CANCELLED"],"source":"MA-079/DC-08; candidate exact revision lifecycle","transitions":[["DRAFT","AUTHORIZED"],["DRAFT","CANCELLED"],["AUTHORIZED","SUPERSEDED"],["AUTHORIZED","CANCELLED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `enacted_act_079_act_id` : ID / REQUIRED — MA-079
- `enacted_act_079_version` : VERSION_TOKEN / REQUIRED — MA-079

- FK MA-079: (world_id, enacted_act_079_act_id, enacted_act_079_version) → enacted_act(world_id, act_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## task_outcome
PK: world_id, outcome_id

- `world_id` : ID / REQUIRED — MC-TaskOutcome.worldId
- `outcome_id` : ID / REQUIRED — MC-TaskOutcome.outcomeId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-TaskOutcome.status ; {"values":["VERIFIED","REJECTED"],"source":"SM-07/ES-30; immutable outcome attempt; correction new outcome","transitions":[],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `completed_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-TaskOutcome.completedAt ; {"rule":"Required for verified or rejected outcome occurrence; distinct from task deadline","source":"ES-30/SM-07","representation":"nonnegative exact logical instant"}
- `proof_ref` : REFERENCE_PROJECTION / DERIVED_CANDIDATE — MC-TaskOutcome.proofRef ; {"target":"domain_fact","columns":["world_id","proof_fact_fact_id"],"rule":"Owner-issued verified or rejected outcome fact for exact task; payment does not establish completion"}
- `task_081_task_id` : ID / REQUIRED — MA-081
- `proof_fact_fact_id` : ID / REQUIRED — D03-v0.6/task_outcome.proof_ref

- FK MA-081: (world_id, task_081_task_id) → task(world_id, task_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK D03-REF-task_outcome-proof_ref: (world_id, proof_fact_fact_id) → domain_fact(world_id, fact_id) requise

- Contrainte candidate : Evidence fact must be issued by task outcome owner for exact task; PF payment receipt insufficient

## agenda_reservation
PK: world_id, reservation_id

- `world_id` : ID / REQUIRED — MC-AgendaReservation.worldId
- `reservation_id` : ID / REQUIRED — MC-AgendaReservation.reservationId
- `interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-AgendaReservation.interval
- `interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-AgendaReservation.interval
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-AgendaReservation.status ; {"values":["RESERVED","RELEASED","CONSUMED"],"source":"DC-07/RG-10/RG-21; candidate occupancy lifecycle","transitions":[["RESERVED","RELEASED"],["RESERVED","CONSUMED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `agenda_074_agenda_id` : ID / REQUIRED — MA-074
- `task_075_task_id` : ID / OPTIONAL_GROUP — MA-075
- `task_assignment_173_assignment_id` : ID / OPTIONAL_GROUP — MA-173

- FK MA-074: (world_id, agenda_074_agenda_id) → agenda(world_id, agenda_id) requise
- FK MA-075: (world_id, task_075_task_id) → task(world_id, task_id) optionnelle
- FK MA-173: (world_id, task_assignment_173_assignment_id) → task_assignment(world_id, assignment_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : interval_to absent ou strictement supérieur à interval_from
- Contrainte candidate : Reservation interval has finite positive duration for booked slot; active non-overlap checked at PA boundary

## task_assignment
PK: world_id, assignment_id

- `world_id` : ID / REQUIRED — MC-TaskAssignment.worldId
- `assignment_id` : ID / REQUIRED — MC-TaskAssignment.assignmentId
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-TaskAssignment.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-TaskAssignment.validInterval
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-TaskAssignment.status ; {"values":["ACTIVE","ENDED","CANCELLED"],"source":"RG-21/DC-07; historical assignment, not task status","transitions":[["ACTIVE","ENDED"],["ACTIVE","CANCELLED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `task_170_task_id` : ID / REQUIRED — MA-170
- `character_171_character_id` : ID / REQUIRED — MA-171
- `delegation_172_offer_id` : ID / OPTIONAL_GROUP — MA-172

- FK MA-170: (world_id, task_170_task_id) → task(world_id, task_id) requise
- FK MA-171: (world_id, character_171_character_id) → character(world_id, character_id) requise
- FK MA-172: (world_id, delegation_172_offer_id, task_170_task_id, character_171_character_id) → delegation(world_id, offer_id, task_076_task_id, character_077_character_id) optionnelle ; optional delegation_172_offer_id
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, delegation_172_offer_id) — reference present ; MA-172
- Unique (world_id, task_170_task_id) — status = ACTIVE ; RG-21 candidate local slice max one active assignment; scope extension must revisit
- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from
- Contrainte candidate : Active assignment requires valid interval, maximum per task according to RG-21; historical assignment retained
- Contrainte candidate : Optional offer must be ACCEPTED and match same task and actor; active assignment and reservation committed atomically at PA boundary

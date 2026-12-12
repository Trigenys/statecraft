# SO — modèle logique candidat v0.7

## organization
PK: world_id, organization_id

- `world_id` : ID / REQUIRED — MC-Organization.worldId
- `organization_id` : ID / REQUIRED — MC-Organization.organizationId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-Organization.kind
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Organization.status

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## collective_demand
PK: world_id, demand_id

- `world_id` : ID / REQUIRED — MC-CollectiveDemand.worldId
- `demand_id` : ID / REQUIRED — MC-CollectiveDemand.demandId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-CollectiveDemand.status ; {"values":["OPEN","RESOLVED","WITHDRAWN","EXPIRED"],"rule":"ES-37; resolution may be refusal; no automatic effect","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `expires_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-CollectiveDemand.expiresAt ; {"rule":"Optional deadline; null means no declared deadline, not immediately expired","source":"MC-CollectiveDemand","representation":"nonnegative exact logical instant"}
- `organization_129_organization_id` : ID / REQUIRED — MA-129

- FK MA-129: (world_id, organization_129_organization_id) → organization(world_id, organization_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## organization_decision
PK: world_id, decision_id

- `world_id` : ID / REQUIRED — MC-OrganizationDecision.worldId
- `decision_id` : ID / REQUIRED — MC-OrganizationDecision.decisionId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-OrganizationDecision.kind
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-OrganizationDecision.status
- `decided_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-OrganizationDecision.decidedAt ; {"rule":"Present after decision; draft/undecided absent","source":"MC-OrganizationDecision","representation":"nonnegative exact logical instant"}
- `organization_128_organization_id` : ID / REQUIRED — MA-128

- FK MA-128: (world_id, organization_128_organization_id) → organization(world_id, organization_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## organization_membership
PK: world_id, organization_id, character_id, period_id

- `world_id` : ID / REQUIRED — MC-OrganizationMembership.worldId
- `organization_id` : ID / REQUIRED — MC-OrganizationMembership.organizationId
- `character_id` : ID / REQUIRED — MC-OrganizationMembership.characterId
- `period_id` : ID / REQUIRED — MC-OrganizationMembership.periodId
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-OrganizationMembership.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-OrganizationMembership.validInterval
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-OrganizationMembership.status

- FK MA-126: (world_id, organization_id) → organization(world_id, organization_id) requise
- FK MA-127: (world_id, character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

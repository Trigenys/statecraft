# IP — modèle logique candidat

Source MCD v0.2 ; D03 non accepté.

## public_asset
PK: world_id, asset_id

- `world_id` : ID / REQUIRED — MC-PublicAsset.worldId
- `asset_id` : ID / REQUIRED — MC-PublicAsset.assetId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-PublicAsset.kind
- `condition` : STRUCTURED_VALUE_PENDING / TO_QUALIFY — MC-PublicAsset.condition
- `territory_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-PublicAsset.territoryRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## public_service
PK: world_id, service_id

- `world_id` : ID / REQUIRED — MC-PublicService.worldId
- `service_id` : ID / REQUIRED — MC-PublicService.serviceId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-PublicService.kind
- `capacity_unit` : UNIT_CODE / TO_QUALIFY — MC-PublicService.capacityUnit

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## demand_estimate
PK: world_id, estimate_id

- `world_id` : ID / REQUIRED — MC-DemandEstimate.worldId
- `estimate_id` : ID / REQUIRED — MC-DemandEstimate.estimateId
- `quantity` : EXACT_NUMBER / TO_QUALIFY — MC-DemandEstimate.quantity
- `unit` : UNIT_CODE / TO_QUALIFY — MC-DemandEstimate.unit
- `period` : PERIOD_KEY / TO_QUALIFY — MC-DemandEstimate.period
- `public_service_119_service_id` : ID / REQUIRED — MA-119

- FK MA-119: (world_id, public_service_119_service_id) → public_service(world_id, service_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## infrastructure_project
PK: world_id, project_id

- `world_id` : ID / REQUIRED — MC-InfrastructureProject.worldId
- `project_id` : ID / REQUIRED — MC-InfrastructureProject.projectId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-InfrastructureProject.status
- `act_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-InfrastructureProject.actRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## delivery_milestone
PK: world_id, milestone_id

- `world_id` : ID / REQUIRED — MC-DeliveryMilestone.worldId
- `milestone_id` : ID / REQUIRED — MC-DeliveryMilestone.milestoneId
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-DeliveryMilestone.status
- `verified_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-DeliveryMilestone.verifiedAt
- `infrastructure_project_120_project_id` : ID / REQUIRED — MA-120

- FK MA-120: (world_id, infrastructure_project_120_project_id) → infrastructure_project(world_id, project_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## asset_capacity_contribution
PK: world_id, contribution_id

- `world_id` : ID / REQUIRED — MC-AssetCapacityContribution.worldId
- `contribution_id` : ID / REQUIRED — MC-AssetCapacityContribution.contributionId
- `capacity` : EXACT_NUMBER / TO_QUALIFY — MC-AssetCapacityContribution.capacity
- `unit` : UNIT_CODE / TO_QUALIFY — MC-AssetCapacityContribution.unit
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-AssetCapacityContribution.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-AssetCapacityContribution.validInterval
- `public_service_182_service_id` : ID / REQUIRED — MA-182
- `public_asset_183_asset_id` : ID / REQUIRED — MA-183

- FK MA-182: (world_id, public_service_182_service_id) → public_service(world_id, service_id) requise
- FK MA-183: (world_id, public_asset_183_asset_id) → public_asset(world_id, asset_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## asset_incident_impact
PK: world_id, impact_id

- `world_id` : ID / REQUIRED — MC-AssetIncidentImpact.worldId
- `impact_id` : ID / REQUIRED — MC-AssetIncidentImpact.impactId
- `delta` : EXACT_NUMBER / TO_QUALIFY — MC-AssetIncidentImpact.delta
- `unit` : UNIT_CODE / TO_QUALIFY — MC-AssetIncidentImpact.unit
- `effective_at` : LOGICAL_INSTANT / TO_QUALIFY — MC-AssetIncidentImpact.effectiveAt
- `model_version` : VERSION_TOKEN / TO_QUALIFY — MC-AssetIncidentImpact.modelVersion
- `public_asset_184_asset_id` : ID / REQUIRED — MA-184
- `incident_185_incident_id` : ID / REQUIRED — MA-185

- FK MA-184: (world_id, public_asset_184_asset_id) → public_asset(world_id, asset_id) requise
- FK MA-185: (world_id, incident_185_incident_id) → incident(world_id, incident_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


## link_ma_121_infrastructure_project_public_asset
PK: world_id, left_project_id, right_asset_id

- `world_id` : ID / REQUIRED — MA-121
- `left_project_id` : ID / REQUIRED — MA-121
- `right_asset_id` : ID / REQUIRED — MA-121

- FK MA-121: (world_id, left_project_id) → infrastructure_project(world_id, project_id) requise
- FK MA-121: (world_id, right_asset_id) → public_asset(world_id, asset_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


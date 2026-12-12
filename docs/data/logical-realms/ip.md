# IP — modèle logique candidat v0.8

## public_asset
PK: world_id, asset_id

- `world_id` : ID / REQUIRED — MC-PublicAsset.worldId
- `asset_id` : ID / REQUIRED — MC-PublicAsset.assetId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-PublicAsset.kind ; {"values":["SERVICE_EQUIPMENT"],"rule":"P07 V03 synthetic physical asset category; not a universal asset taxonomy","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `condition` : STRUCTURED_VALUE_PENDING / TO_QUALIFY — MC-PublicAsset.condition
- `territory_pack_id` : ID / REQUIRED — MC-PublicAsset.territoryRef
- `territory_version` : VERSION_TOKEN / REQUIRED — MC-PublicAsset.territoryRef
- `territory_territory_id` : ID / REQUIRED — MC-PublicAsset.territoryRef
- `country_instance_id` : ID / REQUIRED — RG-01/D03-X06

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-PublicAsset.territoryRef: (territory_pack_id, territory_version, territory_territory_id) → territory(pack_id, version, territory_id) requise
- FK PACK-PIN-public_asset: (world_id, country_instance_id, territory_pack_id, territory_version) → world_country(world_id, country_instance_id, country_pack_manifest_002_pack_id, country_pack_manifest_002_version) requise

- Contrainte candidate : RG-01: catalogue territory_pack_id/territory_version must equal pin of owner resolved through PACK-PIN-public_asset; no inference by matching pack alone

## public_service
PK: world_id, service_id

- `world_id` : ID / REQUIRED — MC-PublicService.worldId
- `service_id` : ID / REQUIRED — MC-PublicService.serviceId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-PublicService.kind ; {"values":["LOCAL_WATER_SERVICE"],"rule":"P06 lab water-service incident; fictional local service only","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `capacity_unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-PublicService.capacityUnit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## demand_estimate
PK: world_id, estimate_id

- `world_id` : ID / REQUIRED — MC-DemandEstimate.worldId
- `estimate_id` : ID / REQUIRED — MC-DemandEstimate.estimateId
- `quantity` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-DemandEstimate.quantity ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-DemandEstimate.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `period` : PERIOD_KEY / REQUIRED_CANDIDATE — MC-DemandEstimate.period ; {"rule":"explicit logical period key, start/end owner contract pending","source":"D03 candidate intrinsic logical domain"}
- `public_service_119_service_id` : ID / REQUIRED — MA-119

- FK MA-119: (world_id, public_service_119_service_id) → public_service(world_id, service_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## infrastructure_project
PK: world_id, project_id

- `world_id` : ID / REQUIRED — MC-InfrastructureProject.worldId
- `project_id` : ID / REQUIRED — MC-InfrastructureProject.projectId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-InfrastructureProject.status ; {"values":["PROPOSED","AUTHORIZED","EXECUTING","DELAYED","RECEIVED","REJECTED","CANCELLED"],"source":"docs/domain/state-machines.md"}
- `act_act_id` : ID / OPTIONAL_GROUP — MC-InfrastructureProject.actRef
- `act_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-InfrastructureProject.actRef

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-InfrastructureProject.actRef: (world_id, act_act_id, act_version) → enacted_act(world_id, act_id, version) optionnelle



## delivery_milestone
PK: world_id, milestone_id

- `world_id` : ID / REQUIRED — MC-DeliveryMilestone.worldId
- `milestone_id` : ID / REQUIRED — MC-DeliveryMilestone.milestoneId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-DeliveryMilestone.status ; {"values":["PENDING","VERIFIED","REJECTED"],"source":"RG-09/RG-24; candidate reception, not payment","transitions":[["PENDING","VERIFIED"],["PENDING","REJECTED"],["REJECTED","PENDING"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `verified_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-DeliveryMilestone.verifiedAt ; {"rule":"Present iff current verified receipt; rejected attempt recorded separately","source":"RG-09/RG-24","representation":"nonnegative exact logical instant"}
- `infrastructure_project_120_project_id` : ID / REQUIRED — MA-120

- FK MA-120: (world_id, infrastructure_project_120_project_id) → infrastructure_project(world_id, project_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : verified_at iff VERIFIED

## asset_capacity_contribution
PK: world_id, contribution_id

- `world_id` : ID / REQUIRED — MC-AssetCapacityContribution.worldId
- `contribution_id` : ID / REQUIRED — MC-AssetCapacityContribution.contributionId
- `capacity` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-AssetCapacityContribution.capacity ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-AssetCapacityContribution.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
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
- `delta` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-AssetIncidentImpact.delta ; {"rule":"Signed exact change in owner-defined asset condition unit; bounded by owner condition policy","source":"RG-24"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-AssetIncidentImpact.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `effective_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-AssetIncidentImpact.effectiveAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"RG-24"}
- `model_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-AssetIncidentImpact.modelVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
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



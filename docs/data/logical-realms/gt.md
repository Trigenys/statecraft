# GT — modèle logique candidat v0.5

## country_pack_manifest
PK: pack_id, version

- `pack_id` : ID / REQUIRED — MC-CountryPackManifest.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-CountryPackManifest.version
- `scenario_date` : CALENDAR_DATE / REQUIRED_CANDIDATE — MC-CountryPackManifest.scenarioDate ; {"rule":"calendar date separate from logical tick","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-CountryPackManifest.status
- `manifest_hash` : DIGEST / REQUIRED_CANDIDATE — MC-CountryPackManifest.manifestHash ; {"rule":"digest with explicit algorithm/version; format pending","source":"D03 candidate intrinsic logical domain"}





## territory
PK: pack_id, version, territory_id

- `pack_id` : ID / REQUIRED — MC-Territory.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-Territory.version
- `territory_id` : ID / REQUIRED — MC-Territory.territoryId
- `name` : TEXT / REQUIRED_CANDIDATE — MC-Territory.name ; {"rule":"nonempty label; not identifier","source":"D03 candidate intrinsic logical domain"}
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-Territory.kind
- `valid_interval_from` : REFERENCE_INSTANT / REQUIRED_CANDIDATE — MC-Territory.validInterval
- `valid_interval_to` : REFERENCE_INSTANT / OPTIONAL — MC-Territory.validInterval
- `territory_004_territory_id` : ID / OPTIONAL_GROUP — MA-004

- FK MA-003: (pack_id, version) → country_pack_manifest(pack_id, version) requise
- FK MA-004: (pack_id, version, territory_004_territory_id) → territory(pack_id, version, territory_id) optionnelle

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## boundary_version
PK: pack_id, version, boundary_id

- `pack_id` : ID / REQUIRED — MC-BoundaryVersion.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-BoundaryVersion.version
- `boundary_id` : ID / REQUIRED — MC-BoundaryVersion.boundaryId
- `valid_interval_from` : REFERENCE_INSTANT / REQUIRED_CANDIDATE — MC-BoundaryVersion.validInterval
- `valid_interval_to` : REFERENCE_INSTANT / OPTIONAL — MC-BoundaryVersion.validInterval
- `source_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-BoundaryVersion.sourceRef
- `territory_005_territory_id` : ID / REQUIRED — MA-005

- FK MA-005: (pack_id, version, territory_005_territory_id) → territory(pack_id, version, territory_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## constituency
PK: pack_id, version, constituency_id

- `pack_id` : ID / REQUIRED — MC-Constituency.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-Constituency.version
- `constituency_id` : ID / REQUIRED — MC-Constituency.constituencyId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-Constituency.kind
- `valid_interval_from` : REFERENCE_INSTANT / REQUIRED_CANDIDATE — MC-Constituency.validInterval
- `valid_interval_to` : REFERENCE_INSTANT / OPTIONAL — MC-Constituency.validInterval

- FK MA-006: (pack_id, version) → country_pack_manifest(pack_id, version) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## reference_dataset
PK: dataset_id, version

- `dataset_id` : ID / REQUIRED — MC-ReferenceDataset.datasetId
- `version` : VERSION_TOKEN / REQUIRED — MC-ReferenceDataset.version
- `as_of` : REFERENCE_INSTANT / REQUIRED_CANDIDATE — MC-ReferenceDataset.asOf ; {"rule":"Reference instant, distinct from simulated tick; dataset-specific precision/unknown date policy pending","source":"MC-ReferenceDataset"}
- `source_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-ReferenceDataset.sourceRef
- `license` : TEXT / TO_QUALIFY — MC-ReferenceDataset.license
- `quality` : EXACT_NUMBER / TO_QUALIFY — MC-ReferenceDataset.quality





## territorial_coverage
PK: pack_id, version, coverage_id

- `pack_id` : ID / REQUIRED — MC-TerritorialCoverage.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-TerritorialCoverage.version
- `coverage_id` : ID / REQUIRED — MC-TerritorialCoverage.coverageId
- `valid_interval_from` : REFERENCE_INSTANT / REQUIRED_CANDIDATE — MC-TerritorialCoverage.validInterval
- `valid_interval_to` : REFERENCE_INSTANT / OPTIONAL — MC-TerritorialCoverage.validInterval
- `coverage_ref` : TYPED_REFERENCE_PENDING / TO_QUALIFY — MC-TerritorialCoverage.coverageRef
- `territory_194_territory_id` : ID / REQUIRED — MA-194
- `constituency_195_constituency_id` : ID / REQUIRED — MA-195

- FK MA-194: (pack_id, version, territory_194_territory_id) → territory(pack_id, version, territory_id) requise
- FK MA-195: (pack_id, version, constituency_195_constituency_id) → constituency(pack_id, version, constituency_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## link_ma_008_country_pack_manifest_reference_dataset
PK: left_pack_id, left_version, right_dataset_id, right_version

- `left_pack_id` : ID / REQUIRED — MA-008
- `left_version` : VERSION_TOKEN / REQUIRED — MA-008
- `right_dataset_id` : ID / REQUIRED — MA-008
- `right_version` : VERSION_TOKEN / REQUIRED — MA-008

- FK MA-008: (left_pack_id, left_version) → country_pack_manifest(pack_id, version) requise
- FK MA-008: (right_dataset_id, right_version) → reference_dataset(dataset_id, version) requise



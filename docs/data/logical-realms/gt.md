# GT — modèle logique candidat v0.8

## country_pack_manifest
PK: pack_id, version

- `pack_id` : ID / REQUIRED — MC-CountryPackManifest.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-CountryPackManifest.version
- `scenario_date` : CALENDAR_DATE / REQUIRED_CANDIDATE — MC-CountryPackManifest.scenarioDate ; {"rule":"calendar date separate from logical tick","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-CountryPackManifest.status ; {"values":["DRAFT","QUALIFIED","REJECTED"],"rule":"ES-02; qualified content immutable, qualification changes recorded separately; new edition for corrections","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `manifest_hash` : DIGEST / REQUIRED_CANDIDATE — MC-CountryPackManifest.manifestHash ; {"rule":"digest with explicit algorithm/version; format pending","source":"D03 candidate intrinsic logical domain"}





## territory
PK: pack_id, version, territory_id

- `pack_id` : ID / REQUIRED — MC-Territory.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-Territory.version
- `territory_id` : ID / REQUIRED — MC-Territory.territoryId
- `name` : TEXT / REQUIRED_CANDIDATE — MC-Territory.name ; {"rule":"nonempty label; not identifier","source":"D03 candidate intrinsic logical domain"}
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Territory.kind ; {"values":["COUNTRY","LOCAL_ADMINISTRATIVE"],"rule":"NEW-01/04: normalized local category, actual administrative label and hierarchy from pack; not a legal equivalence","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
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
- `source_ref` : REFERENCE_PROJECTION / DERIVED_CANDIDATE — MC-BoundaryVersion.sourceRef ; {"target":"reference_dataset","columns":["source_dataset_dataset_id","source_dataset_version"],"rule":"Dataset edition must be in same pack's MA-008 manifest; exact source edition"}
- `territory_005_territory_id` : ID / REQUIRED — MA-005
- `source_dataset_dataset_id` : ID / REQUIRED — D03-v0.6/boundary_version.source_ref
- `source_dataset_version` : VERSION_TOKEN / REQUIRED — D03-v0.6/boundary_version.source_ref

- FK MA-005: (pack_id, version, territory_005_territory_id) → territory(pack_id, version, territory_id) requise
- FK D03-REF-boundary_version-source_ref: (source_dataset_dataset_id, source_dataset_version) → reference_dataset(dataset_id, version) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from
- Contrainte candidate : RG-01 source dataset must be listed under same pack/version in MA-008

## constituency
PK: pack_id, version, constituency_id

- `pack_id` : ID / REQUIRED — MC-Constituency.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-Constituency.version
- `constituency_id` : ID / REQUIRED — MC-Constituency.constituencyId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Constituency.kind ; {"values":["LOCAL_ELECTORAL"],"rule":"P07 V02: local electoral constituency, never assume identical boundary to municipality","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `valid_interval_from` : REFERENCE_INSTANT / REQUIRED_CANDIDATE — MC-Constituency.validInterval
- `valid_interval_to` : REFERENCE_INSTANT / OPTIONAL — MC-Constituency.validInterval

- FK MA-006: (pack_id, version) → country_pack_manifest(pack_id, version) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## reference_dataset
PK: dataset_id, version

- `dataset_id` : ID / REQUIRED — MC-ReferenceDataset.datasetId
- `version` : VERSION_TOKEN / REQUIRED — MC-ReferenceDataset.version
- `as_of` : REFERENCE_INSTANT / REQUIRED_CANDIDATE — MC-ReferenceDataset.asOf ; {"rule":"Reference instant, distinct from simulated tick; dataset-specific precision/unknown date policy pending","source":"MC-ReferenceDataset"}
- `source_ref` : STRUCTURED_CONTRACT / REQUIRED_CANDIDATE — MC-ReferenceDataset.sourceRef ; {"schema":"EXTERNAL_EVIDENCE_V1","fields":{"locator":"nonempty stable source locator","edition":"nonempty edition identifier","sha256":"64 lower-case hex digest"},"rule":"Evidence edition and digest are immutable; license is separate; locator is metadata, never executed"}
- `license` : TEXT / REQUIRED_CANDIDATE — MC-ReferenceDataset.license ; {"rule":"Explicit nonempty license expression or rights statement with edition provenance; no guessed license; activation blocked when rights unresolved","source":"ES-02/RG-01"}
- `quality` : EXACT_NUMBER / TO_QUALIFY — MC-ReferenceDataset.quality





## territorial_coverage
PK: pack_id, version, coverage_id

- `pack_id` : ID / REQUIRED — MC-TerritorialCoverage.packId
- `version` : VERSION_TOKEN / REQUIRED — MC-TerritorialCoverage.version
- `coverage_id` : ID / REQUIRED — MC-TerritorialCoverage.coverageId
- `valid_interval_from` : REFERENCE_INSTANT / REQUIRED_CANDIDATE — MC-TerritorialCoverage.validInterval
- `valid_interval_to` : REFERENCE_INSTANT / OPTIONAL — MC-TerritorialCoverage.validInterval
- `coverage_ref` : REFERENCE_PROJECTION / DERIVED_CANDIDATE — MC-TerritorialCoverage.coverageRef ; {"target":"reference_dataset","columns":["coverage_dataset_dataset_id","coverage_dataset_version"],"rule":"Exact dataset for coverage geometry/definition; must be listed in same pack MA-008; territorial identities remain MA-194/195"}
- `territory_194_territory_id` : ID / REQUIRED — MA-194
- `constituency_195_constituency_id` : ID / REQUIRED — MA-195
- `coverage_dataset_dataset_id` : ID / REQUIRED — D03-v0.6/territorial_coverage.coverage_ref
- `coverage_dataset_version` : VERSION_TOKEN / REQUIRED — D03-v0.6/territorial_coverage.coverage_ref

- FK MA-194: (pack_id, version, territory_194_territory_id) → territory(pack_id, version, territory_id) requise
- FK MA-195: (pack_id, version, constituency_195_constituency_id) → constituency(pack_id, version, constituency_id) requise
- FK D03-REF-territorial_coverage-coverage_ref: (coverage_dataset_dataset_id, coverage_dataset_version) → reference_dataset(dataset_id, version) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from
- Contrainte candidate : RG-25 coverage dataset must be listed in same pack/version in MA-008

## link_ma_008_country_pack_manifest_reference_dataset
PK: left_pack_id, left_version, right_dataset_id, right_version

- `left_pack_id` : ID / REQUIRED — MA-008
- `left_version` : VERSION_TOKEN / REQUIRED — MA-008
- `right_dataset_id` : ID / REQUIRED — MA-008
- `right_version` : VERSION_TOKEN / REQUIRED — MA-008

- FK MA-008: (left_pack_id, left_version) → country_pack_manifest(pack_id, version) requise
- FK MA-008: (right_dataset_id, right_version) → reference_dataset(dataset_id, version) requise



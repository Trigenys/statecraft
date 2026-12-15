# MAP Engineering — approved direction / candidate implementation

Scope: real world geography, offline rendering, no manual fictional polygons masquerading as production map. Cameroon is visual qualification area only, not a ratified playable country. Prior geometric C01 map retained only as historical layout prototype, superseded visually.

## MAP-01 options
- Geodot (https://github.com/boku-ilen/geodot-plugin): GIS import, raster/vector extraction, evaluate native dependency and Android burden.
- Terrain3D (https://tokisan.com/terrain3d/): heightmaps and 3D terrain, not a full political map engine.
- Godotiles (https://github.com/ziv/godotiles): Rust tile lifecycle, LOD/cache approach, check version/license/platform, avoid provider-runtime dependencies.
- Candidate: offline Python/GDAL-style compilation and lightweight Godot renderer, shared Rust geographical keys. No plugin adoption before actual prototype, Android and license audit. Reuse algorithms where qualified rather than fork by default.

## MAP-02/03 delivered candidate
sources.json lists real Natural Earth 50m/10m country/rivers/places archives, separate planned DEM/OSM. acquire.py clips to Central Africa bbox, validates geometry, records upstream versions where present, hashes sources/outputs and can replay locked offline. Display IDs are not authoritative territory IDs. Natural Earth de facto maps do not establish legal boundaries. CDN URLs mutable: first CI captures digests, commit approved source lock after review. The workflow renders two vector layers and uploads actual artifacts, not visual acceptance. No generated assets checked into git yet. Dependencies direct pinned, transitive lock open.

## MAP-04 actual local relief study
A separate real shaded-relief composition was generated locally using basemap 2.0.0, basemap-data 2.0.0, matplotlib 3.10.8, Pillow 12.3.0; source shadedrelief.com via Basemap with historical GSHHG/GMT lines. Source imagery SHA256 e52e46e82d14f7d321a287c9c323603cbe0fe9c25861e191eadfcad4129a39d0; output SHA256 034ee9aeea058ed18e1e061c98259f2f702fbcd1487bc365ba1599d9b7b6ba96. Preview distributed in conversation only; not checked into repository. No Copernicus data or OSM downloaded locally (network unavailable), dates/licences and source boundaries not qualified. This is a real-geography visual study, not final fidelity or Godot rendering.

## MAP-05/06/07/08
Tile manifest with projection, bbox, LOD, source provenance and stable mapping to qualified territorial pack; offline texture and vector import with view bounds, memory limits, zoom, labels and picking. Political, economic, demographic, infrastructure and electoral layers derived solely from read models; no UI mutation of canonical state. Require no network in play, PC and Android snapshots, measured frame/tile latency and peak memory, visual inspection at world/continent/country/locality scales. No expansion of playable legal scope. MAP work tracked as sublots of C01/C02/A03/F02/R01; re-estimation after measured evidence, no gate acceptance.

## Country selection implementation candidate

See [reuse audit](reuse-audit.md). Native Godot map lab consumes real generated world and regional political textures with lossless ID texture and camera transform. CI screenshots and picking tests pending. No claim of final art or adoption of upstream engine.

## MAP-04/05 terrain and selection refinement

Verified baseline fec6be372df6fa6feea48c7f3cdfd594b47feb65, run 49505378155 artifact 16860324411: 238 visible world display features, 20 unresolved at 4096×2048; 12 visible Central Africa features, zero unresolved; 13 picking fixtures including ocean; actual Godot screenshots. source-lock.json records six SHA-256 values from the verified artifact; subsequent acquisition fails on drift. New build_terrain.py aligns Natural Earth 50m cross-blended hypsometric shaded relief v3.2.0 (10800×5400, source page https://www.naturalearthdata.com/downloads/50m-cross-blend-hypso/50m-cross-blended-hypso-with-shaded-relief-and-water/) to the ID grid, draws actual Natural Earth rivers and city labels, inventories digest and dimensions. Shader preserves relief and highlights selected borders, toggles political/terrain view without changing picking. UI offers zoom controls and magnify gesture; no physical touch validation. Both modes capture actual Godot screenshots. Raster is generalized, not Copernicus local DEM; no administrative subdivisions, legal eligibility, dynamic layers or visual acceptance. Terrain source digest still to lock from CI. Android compilation succeeded; export failed with generic Godot configuration error, 4.3 source has silent failure for ETC2/ASTC disabled. Enable import and verbose export; hypothesis not confirmed until CI passes.

## MAP-05/06 palette reuse

Baseline 71eb01a: six green workflows, including MAP 49507930068 and Android 49507930188 (x86_64 emulator subset, both ABIs packaged). Actual [OpenGS MIT shader adaptation](godot/third_party/opengs/README.md) plus compact mutable palette and CPU SDF preprocessing, compatible-profile candidate. No production political writes. Physical Android ARM64, cartography mobile rendering, performance, real admin1 and local terrain open.

## MAP navigation and labels
Baseline d14f7a5 MAP 49517255281 green. Reused additional MIT OpenGS camera damping and country label regression, with true geographic label anchors and screen-space placement. Added deterministic integrator and anchor tests. No administrative pack yet; subsequent region work must preserve source provenance and visual/legal ID separation.

## MAP administrative hierarchy candidate
Baseline 0555f59 MAP run 49517710831 green, including imported OpenGS camera and label routines. New natural-earth Admin 1 Cameroon pack: 10 expected ISO 3166-2 region codes, explicit FR labels, parent reference to the locked Natural Earth ADM0 geometry, real rasterized shapes, no guesses for gaps/overlaps; coverage report and all-region pixel fixtures, four city anchors, outside test. New archive SHA256 observed, not locked until qualified. Reuse existing OpenGS-based palette, labels and camera for regional pack. Button drill-down from Cameroon selection, restore parent selection on return, other countries cannot open unavailable pack. Both modes generate Godot screenshots. Existing renderer uses 50m terrain, not local DEM; map is not qualified legal/institutional data. No production simulation writes, no arbitrary editor ownership changes. Upstream OpenGS editor reviewed at 8cf999c27912b22ca629811b6811e714ec7f1f99: ProvinceMutator changes owner/controller directly and refreshes map; ProvinceExporter writes res:// files. Do not copy these state mutations into Statecraft: canonical writes must pass Rust owner commands and editor should export separate scenario candidates. Editor adaptation remains open. New CI pending.

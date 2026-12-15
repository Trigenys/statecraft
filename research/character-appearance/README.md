# Character appearance — isolated lab

References: C01 #18, R01 #22, GDD and the character personalization workstream. This is an independent experimental contract, not production implementation, not a D03 schema, and not a gate acceptance.

## Run
Node 22 or later: `node research/character-appearance/appearance.test.mjs`.

The contract keeps physical appearance independent from OCEAN, relationships and political state. Six normalized morph controls; skin, hair, outfit and optional accessory slots; hair color; stable character ID; deterministic canonical JSON. Asset IDs are provider-neutral. Catalog metadata is a declared eligibility gate, not verification of the legal status of an asset.

The 30 assertions were executed against the authored functions in a JavaScript execution environment. Native GitHub CI and Godot integration remain unverified. Fixtures are synthetic and not usable visual assets.

## Next increment
Recover the prior Character Engine prototype and pin its exact revision. Reconcile this contract with its existing six-step flow and OCEAN model before integration. Audit asset-specific licenses and redistribution obligations for MPFB2 and Configura; do not assume all assets inherit the project license. Keep Neighborly isolated; appearance does not depend on it. Qualify morph mapping and provider asset IDs with a small approved real catalog, then render portrait previews and test PC/Android performance. GDD currently calls for 2D portraits; 3D authoring may generate 2D outputs but does not imply live 3D rendering. No external dependencies installed, no new spend.

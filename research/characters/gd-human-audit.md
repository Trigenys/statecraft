# GD-Human-Framework — selective reuse review
2026-12-15 · https://github.com/Yni-Viar/gd-human-framework/tree/cf0e05de95ddc2f5a371cb27eb4af72d016566d0
Actual files reviewed: README.md, README-ORIGINAL.md, src/addons/gd-human-framework/scripts/{character.gd,human_character.gd,char_edit_global.gd,importer/generate.gd}, material readme and recursive tree.

## Findings
- character.gd generate_mesh/reset_mesh/update_vertex/save_mesh implements CPU vertex-delta baking using shared shape data and recreates ArrayMesh. This is relevant for frozen NPC portraits: do not keep all morph arrays per rendered NPC. Original README's 80 MB to 700 KB and timing claims are upstream self-report, not Statecraft measurements.
- update_morph applies incremental delta, random_face_gen calls global randf(), save_mesh modifies positions while retaining existing normal arrays. Do not copy these behaviors into deterministic owner simulation. Test drift, normal recomputation, UV seams, skeleton binding and animation separately.
- take_on_clothes instantiates named scene and applies shared morphs; char_edit_global.gd lists male jeans, male shirt and mini dress. Does not demonstrate fitting our five exact official garment assets, full wardrobes or collision correction. Keep validated Statecraft proxy imports rather than replacing them blindly.
- Godot 4.5+ barrier removed by 4.8 candidate. README credits Go_MakeHuman_dot and two MIT skin shader projects; tree contains MicroDetail/License-CC-BY. Root CC0 declaration is not sufficient to clear all code/assets. Exact per-file rights, upstream lineage and attribution are still required. No source or asset copied.

## Decision (candidate)
LEARN now: compare shared sparse morph data and CPU baked static portraits with current interactive blend shapes. ADAPT only after provenance review. Prototype with existing CC0 source data and independently implemented baking: same identity and weighted geometry at fixed values, recompute normals, measure generation time and memory per 1/100/1000 cached portraits, leave expression animation separate. Adopt plugin only if measurable savings and complete licenses; no automatic replacement of existing Character Engine. Physical ARM64 budget, visual acceptance and clothing fit remain open.

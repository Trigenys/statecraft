# MAP-01/05 — reuse decision and country picking candidate

Inspected actual upstream trees and code on 15 Dec 2026:
- OpenGS MIT, tree 8cf999c27912b22ca629811b6811e714ec7f1f99: project.godot targets Godot 4.6 Forward+; map/map.gd uses pixel lookup, map/map_shaders/map2d.gdshader separates lookup/palette/SDF. Author license verified (Thomas-Holtvedt 2025). Not copied: GPU compute/SDF and scene/database coupling not qualified in 4.3 Compatibility or Android.
- GSG MIT, tree 85b5f247e12200ae8c24bff28ebe2361edec4444: game/gfx/shaders/map.gdshader combines flatmap, nearest lookup, palette, normals and selection. C++ module and newer engine make full adoption costly.
- OpenVic MIT main repo, tree 76cde685a86923877616fb7adae905e462a30aa4: game/src/Systems/Session/Map/ProvinceIndexSampler.gdshaderinc uses texture array subdivisions and packed 16-bit province index plus terrain byte. No proprietary Victoria game assets imported.
- Open Historia AGPL-3.0, tree a77e104fbc28c19379e1d6b5c2afb7ed67ffc8a5: docs/game-map.md uses MapLibre GL, PMTiles, event-driven world state, layered selection and popups. Architectural inspiration only; no AGPL code/data copied. Map asset licensing separate from engine licensing.

Decision candidate: implement equivalent independently using rasterized real Natural Earth polygons (two byte lossless ID texture), separate visual layer, selected ID shader and viewport transform. This is cheaper to qualify than upgrading engine or importing full game. No upstream code vendored or claimed reused verbatim. World 4096x2048 and Central Africa 2048x2048, both same 10m source index. Ocean zero, boundary sampling deterministic pixel center, source display identifiers not legal territory keys. Tiny features below resolution explicitly inventoried, not selectable until higher detail; no completeness claim. Fixtures test Cameroon, Nigeria, Gabon, Chad and worldwide France, Brazil, Japan plus ocean and zoom; real rendered screenshots on virtual display configured. No shaded relief, admin1, dynamic borders, touch/pinch, tile streaming, accessibility, actual country confirmation or connected simulation yet. Candidate, not accepted MAP-05. Previous geography CI 49503990810 green.
Android run 49503990702 failed on removed SDK tools package in setup-android v3; explicitly request platform-tools only, keeping existing SDK/NDK installs. Requalification pending.

## Actual MIT code reuse, phase 1

Supersedes earlier no-copy decision for this specific shader. See [import record](godot/third_party/opengs/README.md). Live adapted shader preserves OpenGS pixel-to-palette functions and boundary fade/highlight logic; upstream source/licence retained. Full engine migration not necessary for this component. New CI pending.

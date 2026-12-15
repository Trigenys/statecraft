# OpenGS import — Statecraft map lab

Upstream: https://github.com/Thomas-Holtvedt/opengs/tree/8cf999c27912b22ca629811b6811e714ec7f1f99
Source: map/map_shaders/map2d.gdshader, revision 8cf999c27912b22ca629811b6811e714ec7f1f99.
The exact upstream source is preserved as map2d.gdshader.upstream.txt; LICENSE is verbatim.
Live adapted file: ../../selection.gdshader. This is actual reuse of OpenGS code, not just an architecture reference.
Retained/adapted: cm_uv, lut_coords, three-bank palette sampling, smoothstep country fade, selection edge falloff. Reworked: single geographic ownership display (no invented controller); no checkerboard; secondary bank used as border color; unsigned offline distance from exact ID pixels (scipy EDT), not GPU JFA; terrain/label blend; live palette updates, no GPU compute and no upgraded engine dependency. All source/texture data remains Statecraft/Natural Earth. No OpenGS map assets imported.
Runtime tests cover recoloring, resetting selection, unchanged ID bytes, stable GPU palette instance, picking after zoom and mode switch. Actual screenshots in MAP CI artifact. Godot 4.3 lab candidate, no mobile rendering qualification yet. Full OpenGS 4.6/Forward+ migration remains unapproved; evaluate separately only if additional components require it. OpenVic/GSG are still candidates, not imported. No AGPL code imported.

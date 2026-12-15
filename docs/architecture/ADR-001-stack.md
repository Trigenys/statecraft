# ADR-001 — Candidate platform and simulation architecture

Status: proposed; implementation gate RD-12.

## Decision under evaluation
Shared Rust simulation library with a headless CLI and narrow Godot 4 GDExtension adapter. GDScript/2D interface. Python (Mesa, NumPy, SciPy) for experimental models; SQLite local persistence. Optional connected services not on MVP critical path.

## Alternatives
Unity/C# (mature tooling, commercial dependency); Godot/GDScript-only (simpler integration, uncertain simulation throughput); Flutter/Rust (data-oriented UI, less game tooling); Bevy/Rust (ECS and native control, more UI tooling work). Do not select by popularity.

## Gates
A minimal identical simulation runs headlessly on Windows/Linux and on Android through a Godot export; measure boundary overhead, memory, frame/tick latency, thermal impact, package size and determinism. Compare Godot-only prototype where credible. Record versions, lockfiles, seed and workloads; choose after evidence. No app stores or cloud accounts provisioned.

## Architecture
Modular monolith, ports/adapters, commands → institutional validation → deterministic state transitions → projections. Canonical state + snapshots + significant decision log; avoid logging every simulated microtransaction. Fixed-point/accounting precision, stable agent order, deterministic RNG and explicit tick scheduling. Generative text can describe verified events only; it is optional and cannot directly mutate world state.

## Reuse
Inspect AppFactory, Engineering OS, Project Registry and Virtual Learn for qualified reusable contracts; do not make connected shared services mandatory for offline play.

## A01 native contract evidence (candidate)

See [native wire and scheduling lab](../../research/native/a01-contract/README.md). Linux/Windows parity matrix configured; Godot/Android and remaining measurements open. No stack ratification.

## Headless Godot integration candidate

See [A01 GDExtension bridge](../../research/native/a01-godot/README.md). Actual loading and snapshot parity configured on Windows/Linux; Android and platform acceptance remain open.

## Android lab candidate

See [Android export and emulator protocol](../../research/native/a01-godot/ANDROID.md). APK and emulator CI pending; physical ARM64 qualification open.

## P0 modern-first platform candidate — 2026-12-15
User approved modernization before further feature development. Historical 4.3 / Rust 1.85.1 experiments remain evidence at their original commits; do not constrain new reuse to old platform releases. Target Godot 4.8 stable (2026-12-10), Rust 1.100.1 (2026-11-27), gdext 0.5.6 (latest stable at review, API 4.7 subset tested against 4.8; no 4.8-specific API claim), Android SDK 36, build-tools 36.1.0, NDK 29.0.14206865 and documented JDK 17. Keep GL Compatibility on PC/Android until renderer comparison demonstrates benefits. Verify official release archive digests. Source: https://godotengine.org/download/archive/ ; https://blog.rust-lang.org/2026/11/27/Rust-1.100.1/ ; https://github.com/godot-rust/gdext/releases/tag/v0.5.6 ; https://docs.godotengine.org/en/4.8/tutorials/export/exporting_for_android.html . Candidate migration not G2 acceptance; require native parity, actual extension load, map/avatar renders and Android APK/emulator before promotion. No production merge or physical device claim. Prefer current maintained stable releases, not prereleases; re-evaluate pins periodically through qualification, no automatic untested upgrades.

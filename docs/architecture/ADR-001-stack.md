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

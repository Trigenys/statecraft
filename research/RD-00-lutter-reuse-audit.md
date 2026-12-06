# RD-00 — Lutter reuse audit

Date: 2026-12-06. Static source review, no execution or modification of Lutter. Source: private EagleFox31/lutter, main a283039400fdbbf6598f3ab665b04da380418291. Links below point to pinned source. No source code or game content copied into Statecraft. Permission/IP and contributor/data provenance must be reviewed before transferring implementation between repositories; no LICENSE/COPYING file found in the enumerated tree.

## Inventory and evidence

Recursive Git tree: 761 entries, non-truncated; 174 engine files (78 *.test.ts), 72 YAML files under data/, 15 data-package files, 15 app-core files, 115 web files, 69 mobile files. Counts are file inventory, not passing tests. Mobile has real React Native routes/stores; its README reports historical Expo export (745 modules); device qualification not verified. Source revision last push CI failed ([run](https://github.com/EagleFox31/lutter/actions/runs/30715228963)); log retrieval returned HTTP 410, no cause confirmed. Historical [100-life report](https://github.com/EagleFox31/lutter/blob/a283039400fdbbf6598f3ab665b04da380418291/gestion-projet/RAPPORT-SIM-100-VIES.md) reports seeded anomaly reduction and zero crashes in its July run, not current-head results. [Debt register](https://github.com/EagleFox31/lutter/blob/a283039400fdbbf6598f3ab665b04da380418291/gestion-projet/DETTE-TECHNIQUE.md) records open test typing, circular imports, data timeout and decisions-test failure; current status unverified.

## Reuse decisions

Source root: https://github.com/EagleFox31/lutter/tree/a283039400fdbbf6598f3ab665b04da380418291

| Capability / source | Decision | Qualification gate |
|---|---|---|
| kernel/rng.ts, services/pool.ts | Reference algorithm and test oracle; do not make TS runtime a Rust dependency | RD-01: known-answer uint32 sequence, named streams, seed+position persistence, unbiased integer/weighted draws; reject NaN/negative or undefined weights by explicit policy |
| kernel/ids.ts | Adapt persistent ID allocation | RD-01: globally unique typed IDs, checked counter bounds, stable restore and deterministic allocation independent of worker ordering |
| kernel/scheduler.ts, tick.ts, eventBus.ts | Adapt delayed events and explicit phase order; no direct port of annual player tick | RD-01: world clock independent of player; daily/weekly/monthly/yearly boundaries, stable tie-break, past-due handling, cancellation, bounded dispatch and rollback |
| services/conditions.ts, effects.ts, systems/events.ts | Reuse declarative rules idea; typed AST, pure evaluation, validated domain commands rather than generic property mutation | RD-04/RD-11: strict schemas, reject unknown field/operator, authority and accounting checks, deterministic selection, command authorization and resource limits |
| systems/npc/npc-life-tick.ts, npc-generation.yaml, systems/npc/memories.ts | Adapt level-of-detail model and bounded event-linked memory | RD-02/RD-05: named actors vs representative cohorts, promotion/demotion preserves identity and resources, sparse directed relationships, factual source IDs and deterministic retention |
| kernel/serialize.ts, app-core/session.ts, platform.ts | Adapt versioned envelopes, input cursor, pending decisions and platform ports | RD-08: explicit schema/model/content versions, canonical state hashing, RNG streams, transactional saves and corruption/crash recovery |
| data compiler, reference-integrity tests | Reuse pipeline pattern YAML -> validated portable asset | RD-11: strict duplicate-key rejection (Lutter loader currently uniqueKeys:false), typed schema, cross-reference validation, canonical ordering, provenance/licensing |
| sim-batch.ts, historical QA | Reuse experiment design, not historical results | RD-09: exact commit/inputs, seeds, raw metrics, invariants, reproducible reports and regression seeds |
| wallet-ledger.ts, career/business/land modules | Domain examples only; not national accounts | RD-03: double-entry, stocks and flows, sector accounts, balancing and fixed-point arithmetic |
| regions/cities/jobs/enterprises/land/education YAML | Candidate reference taxonomy, not calibrated statistics | RD-02/03/07: audit provenance, date, license and coverage; use fictional synthetic scenario first; no sensitive-trait political profiling or direct import of real individuals |
| family, romance, personal health, avatar, life UI | Exclude from Statecraft | Keep Lutter product-specific |

All kernel paths relative to packages/engine/src unless otherwise noted. Data paths relative to repository data/. No literal source transfer approved by this ADR.

## Key architecture findings

- Lutter has a mutable player-centric GameState (~30 KB source definition) with an annual tick and a single RNG handed through ordered domain calls. A change in one subsystem can shift later random outcomes. Statecraft needs isolated deterministic streams and a world-level scheduler, not a global player's age clock.
- Scheduler drains exact dueAge only and scans pending list; a missed time boundary is not handled by that implementation. A generic time queue must specify overdue and same-time event policies.
- Mulberry32 is a 32-bit stream; Gaussian uses JS floating transcendental functions. Do not equate reproducible local tests with cross-platform deterministic Rust floats. Lutter's app stores persist seed and rngStep, deriving a stream from seed + rngStep * 9973; engine envelope itself does not store RNG internal state. Existing round-trip and ID tests do not establish uninterrupted-vs-restored equivalence across all platforms.
- weightedPick falls back to uniform when total <= 0; a zero-weight item at an exact zero draw can be selected. Specify strict selection semantics and test boundary cases.
- Conditions convert missing/non-numeric values to zero; effects accept generic keys. Appropriate for some narrative gameplay but not for authority/ledger invariants.
- NPC config max_tracked:40, spotlight tiers core/active/fading/ghost; retention is player-centric, not evidence of population-scale simulation. Memory bounded to 8 per link, dedup by source/year, order by importance/year. Political memory requires observer/subject/event identity, visibility and stable tie-break, not unrestricted social graphs.
- Wallet journal capped at 100 entries with direct balance mutations, no counterparty/double-entry guarantee. National economy must be built separately.
- Source YAML weights, qualitative population tiers and salary bands are not census or accounting data. Synthetic world first; no sensitive demographics as determinants of political views.
- Preserve Lutter's web/mobile architecture. No forced migration, common runtime or cross-product dependency now.

## Experiments and gates before shared library

E01 exact known-answer RNG vector (Lutter TS reference vs Rust candidate), compare integer outputs and document any intentional differences; test independent streams and restore/replay.
E02 scheduler differential trace: 100 seeds, same-time events, missed deadlines, cancellation, snapshot/restore; 10/30/100-year synthetic horizons; canonical hashes.
E03 rule evaluation: valid/invalid typed fixtures, unknown symbols, atomic rejected commands; ensure rule evaluation cannot mutate authority or finances.
E04 population LOD: 1k/10k/100k representative agents plus named actors; conservation and stable identity, memory cap and sparse links; benchmark rather than infer scalability.
E05 source compiler: versioned schema, strict YAML, malformed/duplicate keys, dangling IDs, canonical build hashes and no runtime file dependency.
E06 persistence: uninterrupted vs restored at multiple checkpoints and pending decisions; corruption/interruption and migration tests. Separate timestamps from canonical state.

Acceptance: raw results tied to source revision and toolchain; failing cases retained; no numerical performance promises before measured results. Keep Rust/Godot as candidate, compare small TS reference and Rust core before freezing stack. Create shared library only after two independent consumers demonstrate a stable language-neutral contract and approved reuse rights. No dependency from Statecraft to private Lutter repo by default.

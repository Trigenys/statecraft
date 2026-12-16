# Statecraft — Transversal engine reuse audit v0.1
Date: 2026-12-15 · baseline 48ffcd43ad797825efccf09c50c6b31363ba3c30 · DISCOVERY_CANDIDATE

16 proposed functional/technical workstreams, not 16 independently deployed services. 20 canonical realms remain unchanged; this grouping is a planning hypothesis, not G2 acceptance. 5 existing Git repositories actually used in research (3 engines), 15 new repositories inspected at discovery level (including one reference-only AGPL project). 20 unique main sources. No new upstream code imported, compiled or qualified in this change. See machine-readable [registry](engine-reuse.json).

## Decisions and boundaries
ADOPT_CANDIDATE: library integration subject to tests. ADAPT: narrow component or algorithm with explicit license and ownership. LEARN: comparative experiment/reference, not dependency. BUILD: Statecraft owns gaps; do not implement from scratch until alternatives evaluated. Existing labs and tests preserved. Canonical Rust owner commands, SQLite transactions and country packs remain authoritative; Godot is a read/interaction layer. Python stays offline research; no runtime network or external inference dependency.

## Engine review

### ENG-01 — World (P1)
- Candidate realms: WT, SP (non-exhaustive ownership mapping).
- LEARN: [asynchronics/nexosim](https://github.com/asynchronics/nexosim/tree/4aa826ab876391deb48a7aca9ad160e7d1f75e7f).
- Scope: Existing Rust scheduler and SQLite save ownership remain; compare deterministic ordering and snapshot/replay, no second clock.
- Qualification: Same seed and schedule → identical event stream on Windows/Linux/Android; no regression on existing parity.

### ENG-02 — Map (P0)
- Candidate realms: GT (non-exhaustive ownership mapping).
- ADAPT: [Thomas-Holtvedt/opengs](https://github.com/Thomas-Holtvedt/opengs/tree/8cf999c27912b22ca629811b6811e714ec7f1f99).
- Scope: Maintain actual shader/camera/labels reuse and Natural Earth source pins; no second map engine.
- Qualification: Country selection, zoom, labels, offline render and physical ARM64 checks.

### ENG-03 — Character (P0)
- Candidate realms: CA (visual) (non-exhaustive ownership mapping).
- ADAPT: [makehumancommunity/mpfb2](https://github.com/makehumancommunity/mpfb2/tree/232321450cb8f1090efb30dd70465c6749dc94d6), [makehumancommunity/makehuman](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482), [Team-Figoose/Configura](https://github.com/Team-Figoose/Configura/tree/0a7b08b74a5a7e684d3242cf3f1140cffed023cb), [microsoft/Microsoft-Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox/tree/0943055db6ec570bcef9f2c8b41c9e5467c808f9), [Yni-Viar/gd-human-framework](https://github.com/Yni-Viar/gd-human-framework/tree/cf0e05de95ddc2f5a371cb27eb4af72d016566d0).
- Scope: Compare existing pipeline against compatible GD-Human subset before duplicating garment/rig work; check licenses; do not upgrade Godot automatically.
- Qualification: Same identity across edits, wardrobe, age, animation; actual screenshot review and device budget.

### ENG-04 — Social (P0)
- Candidate realms: CA, MO (relationships) (non-exhaustive ownership mapping).
- ADAPT: [ShiJbey/neighborly](https://github.com/ShiJbey/neighborly/tree/1303cee0b8c404b1e3cf439e5c1a4b74d5e4ffe3).
- Scope: Reuse isolated social fixtures and life events; Rust retains facts, directed relations and memory.
- Qualification: Asymmetric relationships, stable identity, bounded memory and deterministic replay.

### ENG-05 — Personality (P1)
- Candidate realms: CA (traits/intents) (non-exhaustive ownership mapping).
- ADAPT: [Sollimann/bonsai](https://github.com/Sollimann/bonsai/tree/fa3d2ce378bac510622c52bac14838ca9f4ae9cb).
- Scope: Keep ratified OCEAN profile and utility scoring; evaluate behavior-tree execution only, no psychological calibration claim.
- Qualification: Same observations and traits produce repeatable intentions; no autonomous unauthorized effects.

### ENG-06 — Demographic (P1)
- Candidate realms: PD (non-exhaustive ownership mapping).
- ADAPT: [UDST/synthpop](https://github.com/UDST/synthpop/tree/6fb13991c9d3ede2d8cf80512bd1102e37b98971), [mesa/mesa](https://github.com/mesa/mesa/tree/6b454320e256c2fd137c7bf4222ef773262d6cdb).
- Scope: Offline synthetic cohorts and household distributions; port only useful methods; no real person profiling.
- Qualification: Population conservation, named/residual reconciliation, seed reproducibility.

### ENG-07 — Political (P1)
- Candidate realms: EP (non-exhaustive ownership mapping).
- ADAPT: [voting-tools/pref_voting](https://github.com/voting-tools/pref_voting/tree/a39f43d72cc149658bdff40e3a86287044ea98fd), [OpenVicProject/OpenVic-Simulation](https://github.com/OpenVicProject/OpenVic-Simulation/tree/9abb9e0e154dc215157695eacd95182295db72d7).
- Scope: Python reference election algorithms and MIT party/issue code; country-specific electoral law remains owner rules.
- Qualification: Known ballots, seat reconciliation, tie cases, election certification separate from investiture.

### ENG-08 — Career (P2)
- Candidate realms: CA, PA (career) (non-exhaustive ownership mapping).
- ADAPT: [ShiJbey/neighborly](https://github.com/ShiJbey/neighborly/tree/1303cee0b8c404b1e3cf439e5c1a4b74d5e4ffe3).
- Scope: Inspect business roles, skill components and life events; build education/civil-service/mandate progression; O*NET/ESCO are separately licensed data candidates.
- Qualification: Career transitions, appointments and skills stay distinct; no role grants legal authority.

### ENG-09 — Institutional (P1)
- Candidate realms: CL, LG, PA (non-exhaustive ownership mapping).
- ADAPT: [cedar-policy/cedar](https://github.com/cedar-policy/cedar/tree/207437a0c3fe2a75901945f424846831ebc54bff), [OpenVicProject/OpenVic-Simulation](https://github.com/OpenVicProject/OpenVic-Simulation/tree/9abb9e0e154dc215157695eacd95182295db72d7).
- Scope: Policy evaluation for permissions and selected government/rule structure; institutional workflows remain Statecraft.
- Qualification: Authority by office/jurisdiction/date, quorum, denial default and audit; no policy bypass.

### ENG-10 — Legal (P2)
- Candidate realms: JA, CL (non-exhaustive ownership mapping).
- ADAPT: [cedar-policy/cedar](https://github.com/cedar-policy/cedar/tree/207437a0c3fe2a75901945f424846831ebc54bff).
- Scope: Authorization condition oracle only. Build legal lifecycle, precedence, appeal, remedies and versioned country packs.
- Qualification: Known legal fixtures, conflict rules and no enforcement before valid judgment.

### ENG-11 — Economic (P1)
- Candidate realms: MM, EE, BM (non-exhaustive ownership mapping).
- ADAPT: [OpenVicProject/OpenVic-Simulation](https://github.com/OpenVicProject/OpenVic-Simulation/tree/9abb9e0e154dc215157695eacd95182295db72d7), [econ-ark/HARK](https://github.com/econ-ark/HARK/tree/33b7aca7e353758f870878148125f06d826a7be5), [mesa/mesa](https://github.com/mesa/mesa/tree/6b454320e256c2fd137c7bf4222ef773262d6cdb).
- Scope: Market/production algorithm comparison and research agent models; C++→Rust selective port, accounting and local data independent.
- Qualification: Conservation, stock/flow, settlement, scarcity; no arbitrary money creation.

### ENG-12 — Financial (P1)
- Candidate realms: PF (non-exhaustive ownership mapping).
- ADOPT_CANDIDATE: [paupino/rust-decimal](https://github.com/paupino/rust-decimal/tree/e50f9eada3f43994a829b44b6ab81aa2db5c2f57).
- Scope: Use exact arithmetic only if consistent with existing integer contract. Keep double-entry, budget authority, taxation and debt in Rust.
- Qualification: Balanced journals, exact round-trip, rounding policy, bounds, no unauthorized spending.

### ENG-13 — Infrastructure (P2)
- Candidate realms: IP (non-exhaustive ownership mapping).
- ADOPT_CANDIDATE: [petgraph/petgraph](https://github.com/petgraph/petgraph/tree/926546ca7a02c4c9d4cc8608ca9fa708816f5db7).
- Scope: Graph connectivity and shortest paths; Statecraft owns service capacities and project lifecycle.
- Qualification: Deterministic graph ordering, service outages, no delivery-before-acceptance.

### ENG-14 — Diplomacy (P2)
- Candidate realms: DT (non-exhaustive ownership mapping).
- ADAPT: [OpenVicProject/OpenVic-Simulation](https://github.com/OpenVicProject/OpenVic-Simulation/tree/9abb9e0e154dc215157695eacd95182295db72d7), [diplomacy/diplomacy](https://github.com/diplomacy/diplomacy/tree/1fa7c124750ee5182d7e3aee83795640d247c6c8).
- Scope: MIT relation/action/alliance history candidates; AGPL board-game reference only, no code transfer.
- Qualification: Treaty signatures, versioned obligations, time and authority, breach/cancellation replay.

### ENG-15 — Narrative (P1)
- Candidate realms: MO, CN (non-exhaustive ownership mapping).
- ADOPT_CANDIDATE: [nathanhoad/godot_dialogue_manager](https://github.com/nathanhoad/godot_dialogue_manager/tree/29e53fdd1e23ec675c032554e382a4da6b2643ac).
- Scope: Godot 4.3 dialogue plugin; render only authorized observation projections. Disable direct game-state writes and uncontrolled RNG.
- Qualification: Branching/translation/save-resume offline; unobserved facts hidden; effects via owner commands.

### ENG-16 — Playtesting (P0)
- Candidate realms: Cross-cutting QA (non-exhaustive ownership mapping).
- ADOPT_CANDIDATE: [proptest-rs/proptest](https://github.com/proptest-rs/proptest/tree/70cf37d46b7d83393b6ed94c611f8c52209f585d), [mesa/mesa](https://github.com/mesa/mesa/tree/6b454320e256c2fd137c7bf4222ef773262d6cdb).
- Scope: Dev-only invariant fuzzing and simulation harness; existing deterministic CI retained.
- Qualification: Reproducible failing seeds, minimized counterexamples, no runtime dependency.

## Source register
| Repository | Revision | License (preliminary) | State | Scope |
|---|---|---|---|---|
| [Thomas-Holtvedt/opengs](https://github.com/Thomas-Holtvedt/opengs/tree/8cf999c27912b22ca629811b6811e714ec7f1f99) | `8cf999c27912` | MIT | EXISTING | Adapted shader, camera damping and labels in map lab. |
| [makehumancommunity/mpfb2](https://github.com/makehumancommunity/mpfb2/tree/232321450cb8f1090efb30dd70465c6749dc94d6) | `232321450cb8` | CC0-1.0 assets; GPL-3.0 code | EXISTING | Data-only base mesh, targets, region maps; no GPL logic. |
| [makehumancommunity/makehuman](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482) | `a8bc2d54ff0a` | CC0-1.0 bundled assets; AGPL code | EXISTING | Eye proxy, texture; separate system archive locked SHA256 b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107. |
| [Team-Figoose/Configura](https://github.com/Team-Figoose/Configura/tree/0a7b08b74a5a7e684d3242cf3f1140cffed023cb) | `0a7b08b74a5a` | MIT | EXISTING | Adapted state and blendshape operation; provenance in character lab. |
| [ShiJbey/neighborly](https://github.com/ShiJbey/neighborly/tree/1303cee0b8c404b1e3cf439e5c1a4b74d5e4ffe3) | `1303cee0b8c4` | MIT | EXISTING | Archived; isolated Python social fixture, not runtime. |
| [asynchronics/nexosim](https://github.com/asynchronics/nexosim/tree/4aa826ab876391deb48a7aca9ad160e7d1f75e7f) | `4aa826ab8763` | MIT OR Apache-2.0 | CANDIDATE | Rust discrete-event framework; compare scheduler ordering, replay, concurrency, MSRV. |
| [Sollimann/bonsai](https://github.com/Sollimann/bonsai/tree/fa3d2ce378bac510622c52bac14838ca9f4ae9cb) | `fa3d2ce378ba` | MIT | CANDIDATE | Behavior tree, bonsai/src/behavior.rs and tests; not an OCEAN psychometric model. |
| [UDST/synthpop](https://github.com/UDST/synthpop/tree/6fb13991c9d3ede2d8cf80512bd1102e37b98971) | `6fb13991c9d3` | BSD-3-Clause | CANDIDATE | Synthetic population from census aggregates; qualify dataset rights separately. |
| [mesa/mesa](https://github.com/mesa/mesa/tree/6b454320e256c2fd137c7bf4222ef773262d6cdb) | `6b454320e256` | Apache-2.0 | CANDIDATE | Python ABM experimental harness; no shipped Python runtime. |
| [voting-tools/pref_voting](https://github.com/voting-tools/pref_voting/tree/a39f43d72cc149658bdff40e3a86287044ea98fd) | `a39f43d72cc1` | MIT | CANDIDATE | Reference voting methods and profile generation; country law separate. |
| [cedar-policy/cedar](https://github.com/cedar-policy/cedar/tree/207437a0c3fe2a75901945f424846831ebc54bff) | `207437a0c3fe` | Apache-2.0 | CANDIDATE | Rust authorization policies; not institutional or legal rule semantics. |
| [OpenVicProject/OpenVic-Simulation](https://github.com/OpenVicProject/OpenVic-Simulation/tree/9abb9e0e154dc215157695eacd95182295db72d7) | `9abb9e0e154d` | MIT | CANDIDATE | C++ production, market, political and diplomatic modules observed in source tree; no Victoria assets or historical rules. |
| [econ-ark/HARK](https://github.com/econ-ark/HARK/tree/33b7aca7e353758f870878148125f06d826a7be5) | `33b7aca7e353` | Apache-2.0 | CANDIDATE | Research economics reference; no national calibration claim. |
| [paupino/rust-decimal](https://github.com/paupino/rust-decimal/tree/e50f9eada3f43994a829b44b6ab81aa2db5c2f57) | `e50f9eada3f4` | MIT | CANDIDATE | Compare exact decimal arithmetic with existing scaled integers; no implicit canonical migration. |
| [petgraph/petgraph](https://github.com/petgraph/petgraph/tree/926546ca7a02c4c9d4cc8608ca9fa708816f5db7) | `926546ca7a02` | MIT OR Apache-2.0 | CANDIDATE | Network paths, connectivity and graph algorithms; deterministic tie-break wrapper. |
| [diplomacy/diplomacy](https://github.com/diplomacy/diplomacy/tree/1fa7c124750ee5182d7e3aee83795640d247c6c8) | `1fa7c124750e` | AGPL-3.0 | REFERENCE_ONLY | Board-game adjudication concepts only; no source incorporation without separate legal decision. |
| [nathanhoad/godot_dialogue_manager](https://github.com/nathanhoad/godot_dialogue_manager/tree/29e53fdd1e23ec675c032554e382a4da6b2643ac) | `29e53fdd1e23` | MIT | CANDIDATE | v3.3.3 Godot 4.3; restrict mutation and randomness, route all effects as validated commands. |
| [proptest-rs/proptest](https://github.com/proptest-rs/proptest/tree/70cf37d46b7d83393b6ed94c611f8c52209f585d) | `70cf37d46b7d` | MIT OR Apache-2.0 | CANDIDATE | Dev-only property tests, reproducible seeds and shrinking. |
| [microsoft/Microsoft-Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox/tree/0943055db6ec570bcef9f2c8b41c9e5467c808f9) | `0943055db6ec` | MIT declared; per-animation provenance pending | CANDIDATE | Archived avatar rig library; evaluate asset-specific rights, retargeting and offline size first. |
| [Yni-Viar/gd-human-framework](https://github.com/Yni-Viar/gd-human-framework/tree/cf0e05de95ddc2f5a371cb27eb4af72d016566d0) | `cf0e05de95dd` | CC0-1.0 declared; MIT shader components; lineage review required | CANDIDATE | Godot 4.5+ MakeHuman-based creator; no import until upstream fork lineage and 4.3 compatibility verified. |

## Key source evidence and priorities
OpenVic-Simulation tree at pinned revision contains src/openvic-simulation/economy/production/FactoryProducer.cpp, economy/trading/GoodMarket.cpp, MarketInstance.cpp, politics/Government.hpp, PartyPolicy.hpp, Reform.hpp, diplomacy/CountryRelation.cpp, DiplomaticAction.cpp and history/diplomacy/AllianceHistory.hpp. Inspect algorithm-level dependencies before any C++ port; do not import historical content, game assets or wholesale simulation. Bonsai has bonsai/src/behavior.rs, bonsai/tests/behavior_tests.rs and dynamic_behavior_tests.rs. Neighborly contains components/business.py, components/skills.py and life_event.py; career usage not yet qualified. Dialogue Manager v3.3.3 has addons/dialogue_manager/dialogue_manager.gd and separate LICENSE. Latest Dialogic requires 4.5; prefer the compatible candidate. GD-Human-Framework README explicitly targets 4.5+, derives from Go_MakeHuman_dot, mentions MIT shader components; investigate code provenance and compare to current lab before selection. Rocketbox archived, per-animation provenance needs explicit review. No AGPL code reuse planned.

## Qualification sequence
P0: Proptest invariant harness; current Character CI blocker, compare GD-Human and Rocketbox; consolidate Map and Neighborly. P1: Bonsai, election reference, population fixture, Cedar, OpenVic market slice, decimal parity, Dialogue Manager, scheduler comparison. P2: career, legal, infrastructure and diplomacy. Separate PR per executable experiment, exact revision, license notices, lockfile, minimal fixture, runtime/device budgets, no hidden state mutation. Use AppFactory existing project workflow; do not mark a gate accepted just because audit is complete.

## Open architecture decisions
Full 20-realm ownership mapping (including unlisted cross-cutting/security/content scopes), exact MVP subsets, staffing/estimates and adoption decisions still open. No promise of 75% code reuse or 16 production-ready engines. Check asset-specific rights, transitive licenses, MSRV, Android ARM64, memory, offline behavior, deterministic state, maintenance and replacement cost. Existing Character Engine workflow at baseline failed wardrobe import; A01 native, Android lab and other workflows succeeded; this audit does not change those results. Existing source pin citations are inherited from research labs; new metadata/commits were retrieved from GitHub and selected source trees examined, not exhaustive source or security review.

## v0.2 — Compatibility corrections and coverage closure
Primary evidence: pinned manifests, not inferred compatibility. NeXosim 1.0.0 needs Rust 1.88; evaluate 0.3.0 (1.77). Cedar 4.16 requires 1.89; evaluate 4.4.0 (1.81). Proptest 1.12 requires 1.88; evaluate 1.6.0 (1.65). Rust Decimal head is alpha; prefer stable 1.36.0 (1.60). Bonsai 0.14 declares 1.80. Dialogue Manager v3.3.3 project actually declares Godot 4.4; v3.0.0 declares 4.3. Previous compatibility assertion withdrawn. Petgraph head uses mutable git branch; stable pin unresolved, hold. GD-Human requires 4.5+, derivative provenance not cleared. Configura exact revision and addon MIT license recovered at hatmix/Configura fork of original Team-Figoose. See structured registry for exact candidate revisions. Mesa/HARK need Python 3.12+, pref_voting 3.10+; offline research only.

All 20 MLD realms now mapped exactly once to planning lead engines in registry, including SO, EC and SP; this is not domain owner reassignment. Character appearance, personality and career are sub-capabilities and QA is cross-cutting. Added isolated Rust reuse lab with three exact git revisions, candidate API tests, license declaration allowlist, CI Linux/Windows execution, offline replay and Android ARM64 compile-only. Lockfile is generated during CI, not committed; first run must be reviewed, then pin exact transitive resolutions. Cargo metadata declaration checks are not legal clearance or CVE scan. Device performance, security, full license text review and integration of remaining candidates open. Existing wardrobe failure still present: male_worksuit01 retained residual 3.197; do not lower guard or misrepresent the issue. No new production dependencies.

## v0.3 — Modern-first platform correction
User explicitly approved moving the platform forward rather than downgrading candidates. Godot 4.8 stable / Rust 1.100.1 / gdext 0.5.6 API 4.7 / Android SDK 36 NDK 29 now target the executable labs. Earlier version barriers for Cedar, NeXosim, Proptest, Dialogue Manager and GD-Human no longer justify rejection solely on minimum versions. Re-evaluate the exact reviewed revisions; stable release pins, API behavior, dependency lock, provenance and measured performance remain gates. Keep stable Rust Decimal candidate until newer stable release is independently selected; alpha head remains rejected. Petgraph mutable dependency remains blocked independent of platform. Existing CI 49544389879 failed on wasi dual licensing including Apache-2.0 WITH LLVM-exception; recognize only this exact SPDX exception pair, not arbitrary WITH expressions. This is declaration validation, not legal clearance. Proptest modern revision is now selected in isolated lab; other candidates not yet executed. Prior historical results retained.

## v0.3.1 — First migration regressions
Run 49546261634: Rust parity/storage passed on Linux/Windows; gdext 0.5.6 compiled and initialized API 4.7 against Godot 4.8, then headless editor import exited -6 / Windows access violation. Direct runtime test registers explicit extension list in asset-free lab; not an editor crash fix. Reuse run 49546261777 rejected r-efi 7.2.0's OR expression; choose MIT for exact declaration, retain all other controls. Character run 49546261695 passed native head and hair on 4.8 but work suit still 3.197 retained residual. Quarantine precisely that resource and retain four valid candidates, strict threshold, provenance, explicit reject record; no five-garment success claim. GD-Human source-level findings recorded separately. No production merge.

## v0.5 — Demographic reference
Prior revision 47dec406 all nine workflows green. New source evidence: SynthPop actual synthpop/ipf/ipf.py is self-contained NumPy/Pandas; setup.py targets old Python and unrelated Census dependencies, so execute only pinned BSD function and retain license. Mesa development branch is alpha; latest verified stable v3.5.4 (ff4951c78ed738a25fd6686562605a21eb00fe29), Python >=3.12, actual Model/Agent reviewed. Compare exact Rust residual cohort transitions with actual Mesa agents, using IPF-fitted fictional counts and balanced 2x2 integerization. No dataset ingestion, production wiring, or population forecasts. OpenVic Pop/PopsAggregate source tree noted for further selective economic/demographic audit, no code imported. See [demography lab](reuse/demography.md). New CI pending.

## v0.6 — Market and named population consolidation
At b7e62ac all nine workflows green, demographic proof run 49555228574: 9 IPF iterations, [436,564,264,736], all six snapshots matched Mesa/Rust, 2000 to 2009. Nine of sixteen workstreams with qualified reuse. New OpenVic market selective adaptation from pinned GoodMarket.cpp; exact LICENSE.md retained, no full C++ runtime, no proprietary assets. Budget-aware capacity, proportional allocation with integer remainder and stable order IDs, bounded price, balanced proposed money movement; actual owner settlement remains separate. Named household registry, cross-border household move, aging, retained deceased identity, exact named reconciliation and rate carry candidate tests. No statistical household generation, national parameter calibration, or persistent production owner wiring. See reuse/economy.md. New CI pending.

## v0.7 — Complementary reuse closure
Three pinned sources added (23 total); PopulationSim, WPP-derived data and Beankeeper. See [closure candidates](reuse/closure.md). Prior market/household test CI successful; new exact household controls, demographic data import, SQLite cash/stock settlement and named population snapshot tests prepared. No new qualification claim until CI succeeds.

## v0.8 — Finance extension and verified baseline
Domain CI 49560113384 all five jobs green. See [closure candidates](reuse/closure.md) for proof and scope of new Beankeeper amortization, company sale/tax and FX journal tests. UN 2026 household data source located but actual workbook ingestion pending. OpenFisca reference candidate only. No new repo counted or production qualification implied.

## v0.9 — Production and market/finance interaction
Finance extension verified in 49561104963. See [production slice](reuse/production.md) for new OpenVic-inspired input/workforce bottleneck and exact integrated journal, inventory, payroll, sale, replay and rollback tests. No new dependency or complete engine claim.

## v0.10 — Interconnected supply chain
See [production slice](reuse/production.md): prior ten settlement tests verified, new four-firm chain, cohort-bound employment and input-credit VAT candidate tests. Stockpyl investigated for future shipment and procurement modeling, no import. No new reuse-qualified engine count or production acceptance.

## v0.11 — Logistics
Prior supply CI 49562953588 green. Stockpyl 1.0.2 selective base-stock adaptation adds 24th registered source. See [production slice](reuse/production.md). New procurement and termination tests pending CI.

## v0.12 — Infrastructure
Prior Stockpyl adaptation qualified in domain CI 49565378966. Petgraph stable version pin resolved; actual reverse Dijkstra plus routed procurement, freight, dispatch capacity and closure pause candidate. See [infrastructure](reuse/infrastructure.md). New CI pending.

## v0.13 — Infrastructure closure
IP-01 green domain and reuse CI; 11 partial reuse-qualified workstreams. New IP-02/03 candidates documented in infrastructure.md; Petgraph actual max-flow reuse, no PyPSA import. No production acceptance.

## v0.14 — Lifecycle closure
1190e36 all nine workflows green. See infrastructure.md for new energy/industrial coupling, freight reconciliation, compatibility and maintenance/duration candidate scope. No new dependency or production acceptance.

## v0.14.1 — Corrective pass
Domain run 49569870627 failed compilation on Rust 2024 reserved gen keyword; corrected and regression scope extended to legacy project schedule and wear rollback. New CI pending. RAIDER failure memory recorded in infrastructure.md.

## v0.15 — Institution
Infrastructure corrective revision b6bfba2 all nine workflows green. Reuse D05 authority for proposal and approval/appropriation reference; isolated stable Cedar 4.15.0 candidate, see reuse/institution.md. CI pending.

## v0.16 — Administrative workflows
Prior institution and Cedar reference green, 12 partial reuse-qualified workstreams. pytransitions pinned stable 0.9.3, actual state machine candidate and explicit scoped administrative lifecycle; see reuse/institution.md. CI pending.

## v0.17 — Multichannel information
Prior administrative CI 49581449392 green. Existing MO and WT reference reused, PROV 3.3.1 candidate for visible provenance export; 26 registered sources. See government-reporting-contract.md. New CI pending.

## v0.17.1 — Corrective appraisal
MO unique recipient failure in 49584100455 fixed by reusing existing character recipient identity. Existing CA profile reused for optional bounded appraisal, no new dependency. Tests pending.

## v0.17.2 — Incentives and review
Correct WT validation to literal Boolean, preserve unique MO recipient identity. Reuse existing CA career/goal/relationship and observed reports; independent review comparison candidate. CI pending.

## v0.18 — Justice procedure
9bedc52 all nine workflows green. Catala 1.3.2 actual precedence fixture reviewed (LEARN, no import); OpenFisca and Concerto screened. JA research procedure uses D05, MO observation and existing case/judgment/finding, transitions and PROV. CI pending. See reuse/justice.md.

## v0.19 — Legal norms and discipline
Prior justice domain green. Catala conflicting exception fixture reviewed; effective CL rule editions, acknowledgment and compliance, separate disciplinary hearing and final judgment, CL owner suspension with history. See justice.md. CI pending.

## v0.20 — Civil restitution
Prior legal discipline all nine workflows green. PF journal generalized with backwards-compatible world/currency defaults and actual balanced collection, debt and replay. Beankeeper already-qualified accounting pattern reused, no new dependency. See justice.md. CI pending.

## v0.21 — Criminal office restriction
Prior civil restitution nine workflows green. Catala duration fixture reviewed, existing JA and D05 reused for distinct criminal allegation, appeal, final time-limited office restriction and rehabilitation. No prison simulation or full election integration. CI pending.

## v0.22 — Electoral continuity
Existing CL/EP references and D05 authority reused; OpenVic Government.hpp reviewed for government-specific appointment and term structure. Explicit judicial vacancy, bounded succession and candidacy restriction. Prior criminal CI still running, new CI pending.

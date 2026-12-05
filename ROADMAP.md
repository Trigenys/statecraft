# Statecraft — Engineering roadmap

## Milestones
- M0 — product & research baseline: reviewed GDD, SRS, domain map, literature register, ADR, traceability.
- M1 — experimental kernel: deterministic CLI, balanced ledger and institutional rule spike; candidate stack smoke tests on PC/Android.
- M2 — playable vertical slice: one fictional republic, executive role, election, legislature, budget, policy consequences, save.
- M3 — commercial MVP: expanded political career, 2D adaptive UI, FR/EN, offline solo, measured performance and playtests.
- M4 — post-MVP: deeper diplomacy, multiple regimes/countries, modding; multiplayer and cloud only after explicit decision.

## Workstreams
| Phase | Scope | Gate |
|---|---|---|
| 00 | Product discovery | Scope and competitor evidence reviewed |
| 01 | Scientific R&D | Models and test protocols defined |
| 02 | Architecture | ADR, DDD, threat model and platform qualification |
| 03 | Simulation kernel | Determinism, scheduler and invariants |
| 04 | Institutions | Validated elections, authority and laws |
| 05 | Economy | Balanced ledger, markets and fiscal effects |
| 06 | Population & agents | Bounded behavior and cohort reconciliation |
| 07 | Territories | Region and service model |
| 08 | Career & narrative | Political progression and fact-grounded events |
| 09 | UX/UI | Playable accessible PC and Android interfaces |
| 10 | Persistence | Durable, recoverable, migratable saves |
| 11 | Vertical slice | Measured playability and performance |
| 12 | Commercial MVP | Release, quality and distribution evidence |
| 13 | Expansion | Separately approved scope and economics |

Critical path: M0 → deterministic kernel → institutional/economic integration → playable loop → platform and save qualification → playtests → release. Research and UI spikes can run in parallel. Initial estimate: 2–3 months prototype and 6–12 months commercial MVP, conditional on staffing and scope; not a committed schedule.

Every implementation issue tracks requirements, acceptance criteria, dependencies and evidence. Use existing AppFactory Project Automation; close only on verified delivery. No new cloud resources or product runtime assumed.

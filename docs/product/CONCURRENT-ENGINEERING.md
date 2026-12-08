# Statecraft — Concurrent Engineering
2026-12-08 · baseline design 8f60b3442c404be8428242b737962b8cc2c2637d · six logical workstreams. This document materializes user-approved parallel organization without implying six workers, running sessions, or extra capacity. Existing gates and 35 lots remain canonical.

## L01 — Domain & Data
Issues : #16. Lots : D01, D02, D03, D04, D05.
Branch conventions : docs/d01-domain-engineering.
Owned paths : docs/domain/, docs/data/, db/.
Status : ACTIVE_DRAFT.
Start now : D01 conventions and flow reconciliation now.
Qualification dependency : D02 draft by realm after shared conventions; D03 after accepted D02; D04 after D03/A01; D05 after D04/R02.

## L02 — Art Direction
Issues : #18. Lots : C01, C02, C03.
Branch conventions : docs/c01-art-direction.
Owned paths : docs/art/, assets/concepts/.
Status : READY_PREPARATION.
Start now : C01 visual exploration.
Qualification dependency : C02 requires C01/F01/A03; no final production before approvals.

## L03 — UX Engineering
Issues : #19. Lots : F01, A03, F02, F03.
Branch conventions : docs/f01-ux-research.
Owned paths : docs/ux/.
Status : READY_PREPARATION.
Start now : F01 wireframes and user research with provisional P07.
Qualification dependency : A03 requires P07/A01/F01; F02 integration only after contracts and G2.

## L04 — Country Packs
Issues : #20. Lots : P01, P06, R03.
Branch conventions : docs/cp01-country-packs.
Owned paths : docs/country-packs/.
Status : READY_PREPARATION.
Start now : CP01 comparative sourcing and pilot recommendation.
Qualification dependency : No country pack release before critical legal rules, provenance, licenses and acceptance tests; CP01 sublot not an extra roadmap lot.

## L05 — Architecture & qualification
Issues : #22, #23, #25. Lots : R01, R02, A01, A02.
Branch conventions : research/r01-stack; research/r02-storage; docs/a01-architecture.
Owned paths : research/stack/, research/storage/, docs/architecture/.
Status : READY_PREPARATION.
Start now : R01 evidence/interop protocol, R02 workload preparation, A01 comparative matrix.
Qualification dependency : R01 qualification requires P03; R02 representative qualification D03/P03; A01 selection P05/P07/R01; A02 after D01/D05/A01/R03.

## L06 — Scientific Modeling
Issues : #21, #24. Lots : P03, R03.
Branch conventions : research/p03-prior-art; research/r03-models.
Owned paths : research/evidence-register.md, research/prior-art.md, research/models/.
Status : READY_PREPARATION.
Start now : P03 evidence register and source analysis; R03 ODD/units/sensitivity preparation.
Qualification dependency : R03 final qualification P06/D01; P03/G0 remains open.

## Coordination contract
- Read main and open PRs; pin the source SHA and record scope, issue, outputs, evidence, remaining blockers. One branch per lot; do not overwrite another session's paths.
- Shared registries are coordinated separately. Propose stable-ID changes rather than mutate common manifests independently. No force pushes; verify expected head and exact revision. Record contradictions, not silently rewrite.
- Early drafts can be produced before formal predecessor acceptance; final qualification follows BACKLOG dependencies. Product code remains blocked until G2. Art/UX design, sourcing, scientific evidence and comparative protocols can run now. MCD drafts per realm begin only against shared identity/time/ownership conventions; global consolidation validates cardinalities and all references.
- P01/P02 and P07 remain open review; P03 and CP01 fill missing evidence. No implicit acceptance of P04–06 beyond PD-22 design approval. No automatic task closure or progress based on number of issues.
- Sessions must hand off a reproducible status: source SHA, branch/PR, exact scope and deliverables, checks executed, failed/unknown checks, next dependencies. Integrator updates canonical Studio manifest only after review on main.
- Keep 35 lots and historic 3040 h estimate; CP01 sublot of P01/P06/R03, no double-count. Actual humans/AI sessions and available hours not assigned. No purchase authorized.

# R03 exit review — research-to-production reconciliation

Status: BLOCKED FOR ACCEPTANCE. Baseline db2b43fe9679d01ce70308ba456dad0caade5dd5, [SQLite run 49191020625](https://github.com/Trigenys/statecraft/actions/runs/49191020625), [Lab run 49191020652](https://github.com/Trigenys/statecraft/actions/runs/49191020652), both green. Fourteen R03 dossiers; 23 research-only tables in ten modules, 150 canonical candidate relations, 39 field gates (11 foundation/slice and 28 extension), 32 direct blocked tables, 86 open owner contracts. These counts describe the source, not a percent-complete estimate.

## Decision
Stop adding isolated feature slices until reconciliation. Do not copy fixture tables into candidate physical schema. [Machine-readable disposition ledger](../../docs/data/r03-reconciliation-ledger.json) classifies every research table as concept proposal, extension of existing relation, or split/reconcile. All are unratified. The verifier parses actual Python DDL, checks same-world keys, reference targets, canonical isolation, owner/review scope and baseline counts. It cannot certify domain semantics. Existing D02/MLD/D04 and owner ledger remain unchanged.

## ODD working specification (not calibrated)
**Overview:** one fictional world and country, named actors, representative upstream sectors, competing food enterprises, public budget and bank, associations and institutions. State: fixed-point minor currency, integer physical units, logical ticks/phases, observed facts, contracts, skills, opinions and receipts. Scope is selected local MVP, not a nationwide forecasting model.
**Design concepts:** bounded rationality (configured preferences/thresholds), emergence through constrained resource flows, incomplete information, local agent decisions, deterministic ordered scheduler. No automatic knowledge or generative mutation. No empirical claim. **Details:** initialize from explicitly synthetic seeds; normal and matched shock scenarios; update due authority, autonomous intent, owner execution, publication/observation, narrative selection. Actual cash and stock conservation per committed period. Preserve failed decisions, idempotent terminal receipts and delayed causal effects.

### Population
Named workers, synthetic age origin and retirement age, course gains, residence membership and skills. Migration moves one named person between cohorts; total invariant, no births/deaths or weighted household labor yet. Wage is piece rate; unemployment only registered jobseekers. Need cohort transition matrices, calendar and data-quality/licensing evidence before generalizing.

### Economy
Physical recipes use input units, cash minor units, prices minor units/unit, turnover taxes in basis points. One period supplies fuel/transport then competitive food clearing; stock closing = opening + output - use - sales, all monetary transfers balanced, loan draw is financing, tax assessment differs from cash collection. Still fixed markup/demand, transport service stock abstraction, upstream wages not individually allocated, no fully integrated investment/debt/grants or GDP/CPI. Separate research slices are not all installed together.

### Institutions and society
Observation -> appraisal -> association -> petition -> authority -> verified reporting -> personal reputation -> fictional two-option poll. Thresholds, trust +/- and retirement age are synthetic gameplay choices. Mandate/appropriation must be checked at actual operation; current fixtures cover bounded cases only. Collective ballots and named voter preferences are sensitive game state; do not expose them as public projections. Verified commitment is not economic recovery. No claims of actual legal validity or predictive political behavior.

## Parallel exit lanes
1. Data: ratify proposals individually, preserve D02 concept IDs and regenerate MLD/D04 only after review; prioritize foundation semantics and avoid duplicate state.
2. Scientific: document each equation, dimensions and provenance, calibrate from licensed public sources after country selection or label purely fictional; seeded 3x3x3 sensitivity for population, economy, institutions, report distributions and failure cases. Existing tests are verification, not validation of reality.
3. Architecture: A01 native Windows/Linux/Android + Godot boundary evidence, deterministic Rust reference parity, versioned fixed-point and persistence contracts. ADR-001 remains proposed.
4. Integration: close owner boundaries and legal scope; add actual lifecycle/funding interactions to one recurrent period, test multi-year semantics only after calendar definition.

## Exit criteria
All six ledger criteria remain OPEN. G2 additionally requires D02–D05, A01–A03, R01–R03 and F01 accepted under ROADMAP. B01/B02/B03 production work is downstream. Do not mark any gate accepted automatically; no production feature implementation in this change.

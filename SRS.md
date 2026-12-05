# SC-SRS-001 — Initial software requirements

Status: proposed baseline, not implementation acceptance. P0 = MVP, P1 = later extension, P2 = advanced. Vertical slice is a smaller subset, tracked separately.

| ID | Priority | Requirement |
|---|---|---|
| SC-FR-001 | P0 | Generate versioned scenario and seed |
| SC-FR-002 | P0 | Advance independent simulation clock |
| SC-FR-003 | P0 | Reproduce logical state for identical inputs and version |
| SC-FR-004 | P0 | Save and restore world |
| SC-FR-005 | P0 | Schedule events and dependencies |
| SC-FR-006 | P0 | Run headless |
| SC-FR-007 | P0 | Load configurable institutional regime |
| SC-FR-008 | P0 | Assign offices and mandates |
| SC-FR-009 | P0 | Validate institutional authority |
| SC-FR-010 | P0 | Run elections and allocate seats |
| SC-FR-011 | P0 | Simulate legislation |
| SC-FR-012 | P0 | Form government and appoint officials |
| SC-FR-013 | P1 | Model constitutional and judicial review |
| SC-FR-014 | P0 | Maintain balanced financial accounts |
| SC-FR-015 | P0 | Collect taxes and execute public expenditure |
| SC-FR-016 | P0 | Manage debt and repayments |
| SC-FR-017 | P0 | Model goods and labor markets |
| SC-FR-018 | P0 | Model household income and consumption |
| SC-FR-019 | P0 | Model firm production and costs |
| SC-FR-020 | P0 | Calculate macro indicators |
| SC-FR-021 | P1 | Model banking and monetary policy |
| SC-FR-022 | P1 | Model public procurement |
| SC-FR-023 | P1 | Model supply chains and external trade |
| SC-FR-024 | P0 | Generate synthetic population |
| SC-FR-025 | P0 | Assign goals and preferences to political characters |
| SC-FR-026 | P0 | Persist political relationships |
| SC-FR-027 | P0 | Update opinions from events |
| SC-FR-028 | P0 | Support autonomous bounded agent decisions |
| SC-FR-029 | P1 | Model social organizations |
| SC-FR-030 | P1 | Model media and reporting |
| SC-FR-031 | P1 | Optional grounded generated dialogue |
| SC-FR-032 | P0 | Create playable political character |
| SC-FR-033 | P0 | Progress through political roles |
| SC-FR-034 | P0 | Contest elections and exercise mandates |
| SC-FR-035 | P0 | Consult reports, maps and indicators |
| SC-FR-036 | P0 | Provide agenda and contextual decisions |
| SC-FR-037 | P0 | Continue after election defeat |
| SC-FR-038 | P1 | Generate emergent narrative events |
| SC-FR-039 | P2 | Optional political disclosures and conflicts of interest, not life management |
| SC-FR-040 | P2 | Optional political legacy across mandates, not family simulation |
| SC-FR-041 | P0 | Represent administrative territories |
| SC-FR-042 | P1 | Manage territorial budgets and services |
| SC-FR-043 | P1 | Plan infrastructure projects |
| SC-FR-044 | P1 | Model multiple states and relations |
| SC-FR-045 | P1 | Negotiate and ratify treaties |
| SC-FR-046 | P2 | Model international organizations |
| SC-FR-047 | P2 | Model environmental and humanitarian crises |
| SC-FR-048 | P0 | Support offline solo |
| SC-FR-049 | P0 | Adapt UI to PC and Android |
| SC-FR-050 | P0 | Import and export saves |
| SC-FR-051 | P0 | Localize FR and EN |
| SC-FR-052 | P1 | Optional cross-device save sync |
| SC-FR-053 | P1 | Scenario editor |
| SC-FR-054 | P1 | Sandboxed declarative extensions |
| SC-FR-055 | P2 | Institutional multiplayer |
| SC-FR-056 | P2 | Educational mode |

## Non-functional requirements (qualification targets)
- NFR-01: deterministic canonical state and replay across qualified platforms; specify RNG, ordering, numeric policy and version.
- NFR-02: 10,000 representative agents on MVP reference hardware.
- NFR-03: monthly tick p95 <500 ms on reference Android device.
- NFR-04: Android active memory <350 MiB; NFR-05: 30 FPS mobile; NFR-06: 60 FPS PC.
- NFR-07: load reference scenario <5 s; NFR-08: atomic, versioned, recoverable saves.
- NFR-09: Android initial download <150 MB; NFR-10: offline all solo MVP functions.
- NFR-11: balanced ledger invariants; NFR-12: no mandatory personal telemetry.
- NFR-13: adjustable text and keyboard navigation; NFR-14: explainable key indicator changes.
- NFR-15: crash/interruption tests preserve last valid save.

Thresholds need hardware, workload, sampling and measurement protocols; no benchmark result claimed. Each requirement receives executable acceptance criteria, traceability to an issue and evidence before closure.

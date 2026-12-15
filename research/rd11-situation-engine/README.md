# RD-11A — situation graph experiment

Independent bounded research under RD-11 (scenario/modding); complements RD-04 institutions and RD-06 narrative. Main at 8f60b344 is documentation-only; prior session runtime and branches were not recoverable. Do not treat this experiment as a replacement, production code, approved stack, or a closure of a roadmap gate.

## Hypothesis
A declarative scenario pack can drive deep hierarchical transitions and multiple independent regions using a single event and a frozen pre-event view. Cross-region guards and explicit event IDs permit reproducible replay without exposing arbitrary scripts. The domain engines remain the authority for legal/economic commands.

## Reuse decisions
- ADOPT experimentally: pytransitions/transitions 0.9.3 (MIT), HierarchicalMachine; six 1.17.0 dependency. No custom FSM implementation. https://github.com/pytransitions/transitions ; https://pypi.org/project/transitions/0.9.3/
- ADAPT candidate: statig (MIT), native hierarchical state machines; topology defined in code, not automatically interchangeable with arbitrary data packs. Native comparison required. https://github.com/mdeloof/statig
- LEARN: XState (MIT), statecharts and actor composition; avoid a second runtime until differential evidence. https://github.com/statelyai/xstate
- LEARN / evaluate adaptation: govSim MIT code (assets separate CC BY 4.0); previous Rust simulator at rust-final. https://github.com/brbrainerd/govSim
- EXCLUDE code: AHDGame PolyForm Noncommercial 1.0.0, incompatible with intended commercial reuse absent separate permission. https://github.com/lakesidegamedev/AHDGame/blob/development/LICENSE.md
- LEARN later: Sismic for model checking; Ink for narrative branches; neither imported.

## Run
Python 3.11 or 3.12:
    python -m pip install transitions==0.9.3 six==1.17.0
    python research/rd11-situation-engine/experiment.py -v

Ten acceptance tests: seven-level hierarchy, parallel regions, cross-guard transaction, repeat cycle, idempotency/conflict, snapshot replay, unknown event atomicity, guard rejection, region order, generated 32-level hierarchy, invalid pack (parallel/depth combined in one test).

## Boundaries
No fixed business-depth limit is imposed; implementation still constrained by recursion/memory. Explicit leaf-to-leaf rules only; one rule per event and source per region; no automatic event chains, priorities or arbitrary predicates. Separate region machines use immutable pre-event snapshots; world commands not executed. Snapshot is trusted experiment data, not a production save format; event journal unbounded in this experiment. No claim of production performance or interoperability. Next compare against native kernel once recovered, qualify guarded alternatives, causality/event routing, persistent audit, validation and country-specific packs. Stop this increment after test evidence; do not declare product acceptance.

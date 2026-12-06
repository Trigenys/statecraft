# RD-01F — Typed institutional command kernel
Synthetic fictional institution, not a real constitution. Refs #3 and #4.
 
## Contract
Typed person IDs, role registry, proposed appropriation bills, majority of the three eligible legislators, executive enactment, treasurer spending, executive appointment. Every request carries a stable ID and expected world version. Exact duplicate returns the original receipt (including refusals); same ID with different request returns conflict. New requests are applied to a copy; only accepted commands commit world changes and increment version. Rejected requests append a receipt without changing world state. Check integer overflow, treasury funds and enacted appropriation ceiling. Canonical order uses BTreeMap. This is a serial, in-memory model, not an authorization implementation or a durable transaction.

## Protocol
Compile with rustc --edition=2021 -O commands.rs -o commands.exe and execute. 100 seeds; each scenario includes 100 generated spending commands and fixed institutional commands, a separate arithmetic oracle, rejection-state equality, duplicate receipt and conflict checks, money conservation, full command-input replay, and replay from a cloned checkpoint at command 50. Additional version overflow fixture. TSV output per seed and final summary. Native CI on private personal branch with exact source Git blob verification.
 
First native attempt https://github.com/EagleFox31/project-registry/actions/runs/47704428602 exposed a test fixture error: setting actor=999 did not alter a request whose actor was already 999. Changed collision fixture to toggle expected-version bit, guaranteeing a distinct request; no institutional semantics changed. Corrected source blob 06343c2797b4191a6e2c98c9ab45a16241813c41; rerun commit 54754b745d76599385cfaf8fbf1938f1d0e4c710. Results separate from this protocol.
 
## Limits / subsequent gates
No durable serialized checkpoint in this test, only clone + replay; RD-01D/E demonstrate separate Python persistence prototypes. No multiwriter, real identity authentication, constitutional completeness, tax model, economic realism, or production performance claims. Copy-on-write is experimental and can be costly. Need versioned canonical serialization/command journal, authoritative domain event outputs, capacity and concurrency tests, configurable institutional policies and native persistence. Role assignments deliberately simplified; no term/office lifecycle, population registry or separation-of-powers guarantees beyond fixture. RD-01 remains open.

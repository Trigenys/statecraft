# RD-01A — Independent kernel differential lab

Refs #3. This is a deliberately small qualification harness, not a game engine or an agent benchmark. No Lutter code imported. Lutter's seeded draws, deferred events and persistent IDs motivate the experiment; the LCG is an independently implemented simple portable reference, not Mulberry32 parity and not a production RNG. Its low-bit correlations and overlapping stream design require replacement/qualification before use in gameplay. Separate state prevents draw-count coupling, not statistical independence.

## Protocol
- Node 22.16.0 and Rust 1.85.1; Python 3 standard library.
- Run `python research/rd01/compare.py` from root.
- 100 cases at 1,000 accounts/120 synthetic months; 10 at 10,000/360; 3 at 100,000/1,200. 32 scheduled transfers/month, with cancellations, pending events and stable (time,id) ties. A synthetic month is 30 days.
- Each case runs twice per language, with a mid-run serialization checkpoint in one run; final pending queue empty, conserved total, no negative balances. Compare SHA-256 of exact canonical state. Known-answer LCG vectors, stream draw isolation, rejection of past due events, tie-order and cancellation.
- CI captures raw per-case hashes and toolchain/source identifiers. Wall times include different I/O and hashing costs; not a fair throughput comparison. No Android, Godot, autonomous agents, real economy, durable persistence or institutional logic measured.

## Remaining RD-01 gates
Mulberry32 independent compatibility oracle, statistically qualified named RNG streams, unbiased weighted sampling tests, event audit/rejected-command traces, scheduler performance/overflow, missed deadlines and dynamic dispatch policy, checkpoint corruption/atomic storage, real cross-platform targets and representative workload benchmarks. No production architecture freeze on this lab alone.

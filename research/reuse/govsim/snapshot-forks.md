# Same-world counterfactual snapshots (research)

Base: PR #36, merged at 7d96f0da1f0fefbb264257eaf97d0b5b2059e119, three workflows successful. This extends its matched-rerun experiment to actual forks.

## RAIDER reuse-first decision

- ADOPT [SQLite online backup](https://github.com/sqlite/sqlite/blob/master/src/backup.c), exposed by the existing Python sqlite3 connection. SQLite's upstream backup implementation was inspected; no new storage dependency or copied upstream code. This is a committed main database copy, not an SQL reconstruction.
- ADAPT existing reference kernel, owner handlers, crisis classifier and exact Fraction counterfactual comparator. Callback after a committed economic period is optional and existing callers are unchanged.
- LEARN GovSim matched counterfactuals, already recorded in counterfactual-influence.md. No archived code copied.
- Reusable snapshot interface independent of world IDs or political scenario. No source mutation, no reset, no production guard changes.

## Contract

The source must be quiescent for capture, out of transaction, with foreign keys and check constraints enabled; attached databases and temporary objects are rejected. Native backups retain schema, triggers and data, including committed WAL contents. Connection protections are restored on children; integrity and FK checks run on every copy. Read-only anchor and fresh branches are isolated; a SHA-256 of SQL dump records same-layout local snapshot identity (not a portable canonical state hash across SQLite versions). Branches are disposable in-memory databases, not persistent player saves. Caller is responsible for deterministic/stateless owner adapters and synchronization during capture; process-local callbacks, external effects and attached state are outside this contract.

## Local evidence

- One committed tick-22 fixture copied into three arms; source untouched and fresh sibling identical after every branch.
- Actual fiscal decision, not a fabricated outcome: fictional budget 12.00 passes, 1.00 and 11.99 reject. The appropriation edit is explicitly a research input within each fork, not an institutional bypass or an in-game command.
- Existing fiscal owner and causality checks execute; funded branch price 189 versus 213 in both constrained branches, subsidy 1200 minor units. Food units remain zero and unmet demand remains ten in that final period; do not claim the subsidy resolves the shortage.
- Reversed branch sequence produces identical evidence and terminal digests; normal no-shock placebo has zero difference for every metric. Fault/replay, cash conservation, same-save unrelated world clock, foreign keys and disk WAL source reopening tested.
- Existing political economy qualification: 63 checks passed. Existing exact counterfactual qualification passed. Snapshot qualification passed locally using pinned pytransitions sources.
- CI artifact contains snapshot origin, arm terminal fingerprints and comparisons. CI not yet confirmed at this revision.

These are fictional reference fixtures only, not empirical forecasts, multiseed estimates or qualified production saves. Persistent social mutations and integration with playable runtime remain separate.

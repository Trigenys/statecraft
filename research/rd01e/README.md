# RD-01E — Transactional persistence and command replay
Executed 2026-12-06 on Linux x86_64, Python 3.13.5, SQLite 3.46.1. Run python research/rd01e/lab.py. Source Git blob 010d6e10c2f6462b2cab8b370acc7d742c6013df verified against local file, SHA-256 620e1e9a8b43ae462986553d1ab597f7784f50b7c30d7af1b63719e89cc65084. Raw report generated locally, copied as JSON into report.json. 3 sizes (1k/10k/100k accounts), 5,000 identical commands per strategy per size, 100 commits of 50 commands, seed 42. Each workload includes 4,285 accepted and 715 rejected transfers. All nine final states match reference; all 36 intermediate reopen checks match, including replay with nonempty tail.

## Compared
- files: alternating full snapshots with fsync, atomic replace and POSIX directory sync; two prior/latest generations.
- sqlite: full snapshot each batch, SQLite WAL synchronous FULL, latest checkpoint only.
- journal: 50 commands durably committed per transaction, snapshot every 500 commands; deletes covered journal rows in the same transaction. Compact replay journal, NOT permanent political audit log.

At 100k accounts, total measured commit time: files 1052.71 ms, SQLite full 1054.03 ms, SQLite journal 173.11 ms (6.08x faster than files on this fixture). Median 9.82 / 10.16 / 0.63 ms, p95 14.38 / 12.92 / 10.58 ms. Peak observed total storage including WAL and SHM: 1,000,398 / 6,136,808 / 6,124,160 bytes. Final after connection close: 992,313 / 1,015,808 / 1,064,960 bytes. Final reopen 21.93 / 10.40 / 10.69 ms; final sequence is aligned with checkpoint, so this is not worst-case journal replay. Single run per workload; no process RSS, no tail latency across repeated runs, no physical power interruption. Different redundancy properties (rotating files retain previous snapshot, SQLite fixture does not). Do not infer direct production superiority.

## Correctness
8/8 actual child process exits before/after commit across both SQLite designs and ordinary/checkpoint batches. Reopened state corresponds to last committed transaction. Schema migration v1->v2 transactional rollback tested (injected error), successful schema change and old reader rejecting v2 tested. New v2 reader and migration across real releases not qualified. No multiwriter, corrupt page, disk-full, hostile save, filesystem-level failure, complete command history, Android or native Rust storage validation.

## Decision
Prefer SQLite WAL + compact command journal as candidate for large state, preserve separate recoverable snapshots/export and political decision audit trail. Validate checkpoint policy, independent backups and bounded journal replay before architecture freeze. SQLite official atomic commit and PRAGMA references: https://www.sqlite.org/atomiccommit.html and https://www.sqlite.org/pragma.html and https://www.sqlite.org/wal.html . RD-01 remains open; next qualify native replay RD-01A, then typed institutional commands and deterministic cross-platform state fixtures.

# RD-01B — RNG and future event set comparison

Status: PARTIAL experimental qualification, Linux x86_64, Python 3.13.5. Run `python research/rd01b/lab.py`; report.json contains raw repetitions, hashes and source identity. Executed locally 2026-12-06. Source Git blob b090b228f0dc4e0023dd8f3c56ff0aeb17db9134; SHA-256 61c908bb94561f55c40353a82507d676918df2267821f98e635d5fbdf6f5daa2. Local raw report SHA-256 9e4054673afecd63362d04d20fcbc7bd53e94d0c87a7783e0f767633bec9c52a (timings are environment-dependent).

## RNG
Three seeds (1,42,2026), 200k uint32 outputs per seed and algorithm, 1.8m total. PCG32 and Philox4x32-10 known-answer tests passed. LCG alternates the low bit exactly (no 00 or 11 transitions); PCG/Philox do not exhibit that pattern. For seed 42, transitions [00,01,10,11]: LCG [0,99999,100000,0], PCG [50285,50016,50016,49682], Philox [49656,50078,50078,50187]. The low-byte chi-square of LCG is artificially close to zero (0.06), illustrating why a histogram alone is misleading. PCG and Philox low-byte values across seeds 231.68–274.34. No statistical acceptance threshold or comprehensive battery claimed. 2048 counter coordinates remain invariant under shuffle and removal of one domain. This is not a parallel execution test or proof of stream independence.

Candidate: Philox counter-based RNG for named actor/domain/time coordinates, PCG32 alternative. Define injective versioned coordinate encoding, range/overflow policy, draw ordinal, rejection sampling with independent subcounter, weighted sampling and cross-language vectors. Retain LCG only as previous experimental reference. Lutter Mulberry32 parity still pending. TestU01/PractRand or comparable battery, independent implementation, PC/Android qualification still pending.

## Scheduler
Three event distributions (uniform, bursty, long-tail), 1k/10k/100k total arrivals, 10% cancellations at insertion; 1152 integer ticks, arrival over first 128; three repetitions of each scan/heap/deadline-bucket implementation = 81 executions. All three algorithms and repeats match SHA-256 of ordered executed event IDs/times for all nine workloads. All queues drain; 90% executed, cancelled entries excluded. Bucket implementation is a heap of distinct deadlines plus append-only FIFO per deadline; NOT a Brown calendar queue. FIFO tie correctness relies on monotonic event IDs in this workload.

Median elapsed ms (includes trace hashing, excludes workload generation):
| arrivals | distribution | scan | binary heap | deadline buckets |
|---:|---|---:|---:|---:|
|1000|uniform|3.36|0.72|0.58|
|1000|bursty|1.40|0.87|0.57|
|1000|long-tail|3.76|0.86|0.66|
|10000|uniform|32.92|8.68|4.71|
|10000|bursty|13.09|7.53|4.58|
|10000|long-tail|37.21|8.38|5.46|
|100000|uniform|379.11|123.78|48.74|
|100000|bursty|131.94|88.15|41.38|
|100000|long-tail|467.76|94.99|45.93|

Maximum observed live non-cancelled backlog: 45,484 (100k uniform); not 100k simultaneously pending. Bucket candidate promising for discrete time and concentrated deadlines; heap remains generic baseline. Add high-cardinality sparse deadlines, arbitrary ID/tie ordering, cancellations after insertion, compaction, dynamic event generation, memory, p95/p99 and concurrent deterministic merge. No game-agent throughput or Android performance inferred. Only three repetitions, not a statistically robust performance claim.

## Literature and next gates
- Salmon et al., SC11, Parallel Random Numbers: As Easy as 1,2,3: https://random123.com/ and https://thesalmons.org/john/random123/papers/random123sc11.pdf
- O'Neill, PCG family: https://www.pcg-random.org/paper.html
- Brown, 1988, Calendar Queues: https://doi.org/10.1145/63039.63045 (alternative for comparison, not implemented).
- RD-01A Rust CI still failed (run 47647207671); no local rustc. Maintain issue #3 open and AppFactory #267 separate. Next RD-01C: portable Rust implementation and full trace/checkpoint invariants with evidence, no premature production selection.

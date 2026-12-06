# RD-01A local evidence — 2026-12-06

Status: PARTIAL QUALIFICATION — TypeScript/Python Linux only; Rust and Windows unqualified.

Executed in assistant's Linux x86_64 environment, AMD EPYC 9V74, 5 visible CPUs, Node 22.16.0, Python 3.13.5. Exact source Git blob hashes checked against this PR:
- reference.mts: 75324ae900e9fdbb4e7c9f9cf32556f2c7b74203
- oracle.py: 55edc6e4a2434ef99a9a5c99479cb36c90a89f12

Commands from lab directory:
```sh
node --experimental-strip-types reference.mts > ts-results.tsv
python oracle.py > python-results.tsv
cmp ts-results.tsv python-results.tsv
sha256sum ts-results.tsv python-results.tsv
```

Actual outcome: both commands and cmp exited 0; 113 rows each, byte-identical. Both TSV SHA-256: ed2c48e665e56d4c5abee4f787522e98f690f3dfe2aa426dbf8f815dd506f545. Reference ran 226 experiments (uninterrupted and midpoint restored), independent Python heap oracle ran 113 uninterrupted experiments. 100 cases at 1k accounts/10 synthetic years, 10 at 10k/30 years, 3 at 100k/100 years. All local assertions passed. First canonical state hash ca984ed14bd44f7a81324a25173ff7e202f29b9cddcbbb6e38829f48b037147e; final row (100000,1200,3) 36cc4c3396f219bdf2fd8c8598d682cc97379c5e519ac1c1c4ab679d9e844939.

Observed single-run wall times (including process and I/O): TS 0.71 s, max RSS 97904 KiB; Python 2.02 s, max RSS 103708 KiB. Different workloads (TS twice per case); not comparable throughput measurements. Fixed 32 scheduled events per synthetic month; 100k accounts is not a 100k autonomous-agent workload. No economic realism, statistical PRNG quality, full ledger, crash recovery or mobile performance established.

Rust unavailable in local environment. GitHub [run 47647086179](https://github.com/Trigenys/statecraft/actions/runs/47647086179) returned failure for Windows and Ubuntu, with no job steps and log retrieval BlobNotFound on both. Cause unconfirmed; not a proven code failure or runner-policy failure. Similar symptoms as AppFactory #267. Do not mark RD-01 complete. Next: obtain successful Rust differential run and diagnose CI separately, then qualify RNG, event traces and full-scale workloads.

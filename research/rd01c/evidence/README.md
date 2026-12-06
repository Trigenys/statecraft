# RD-01C native qualification — 2026-12-06

Personal private runner pilot: EagleFox31/project-registry, branch research/qualification-runner-smoke-20261206, head e1eaf93eb7eb1e64be48174390d697d5b25b172e. Smoke run 47675597094 succeeded on Linux and Windows; full run https://github.com/EagleFox31/project-registry/actions/runs/47675658057 succeeded on both. Only three synthetic lab fixtures copied. Git blob identities checked in both jobs: candidate.rs 0fdb6f9dcf6b65be0ea2f6a279c3257f8d3e6079, qualify_rust.py f905cdfeb45cc4684bdd1488bb80ae98757d7913, report.json 898594dcd1a81e19463ce99ab1d693b4beb21178. No deployment, no production secrets, read-only checkout token not persisted.

Both reports parsed directly from successful job logs and retained here: 12/12 each, exact trace SHA-256 and executed/cancelled/peak counts versus the Python baseline. Rust 1.100.1, Linux x86_64 and Windows Server 2025. Working-tree byte hashes differ across OS; Git blob checks passed (consistent with checkout line-ending normalization, not independently established). Preserve explicit LF policy for future byte-level reproducibility. The raw report copies are JSON reserialized from logs, not byte-identical copies of the artifact archive.

At 1 million arrivals, elapsed seconds including process launch and trace-file I/O:
- Linux dense heap 0.229165 / buckets 0.109110; sparse heap 0.467322 / buckets 0.640904.
- Windows dense heap 0.208750 / buckets 0.134502; sparse heap 0.537670 / buckets 0.706861.

One run per configuration, no native memory/tail-latency comparison, no Android target, no full engine qualification. Retain generic heap baseline; buckets candidate for concentrated deadlines. RD-01C native differential gate satisfied for this fixture; RD-01A Rust replay and broader gates remain open. No confirmation of billing quota; provider pilot is bounded and not a production remote execution service.

# Research programme

Status: initial literature and experiment register. Primary sources must be read and assessed before final evidence claims. The benchmark is desk research, not a practical competitor playtest.

## Vertical market research
Democracy 4 (policy influence graph); Suzerain (narrative consequences); Lawgivers II (legislative institutions); The Political Process (career progression); Modern Age (mobile national management); GovSim (citizen simulation). Horizontal analogues: Victoria 3 (economic population cohorts), Crusader Kings III (political actors), Football Manager (career and dashboard), Dwarf Fortress (emergence), Factorio (supply chains). Validate current availability, prices, reviews, playtime, retention proxies and feature claims separately.

## Scientific starting points
- ODD protocol (Grimm et al., 2020): https://www.usgs.gov/publications/odd-protocol-describing-agent-based-and-other-simulation-models-a-second-update
- Generative Agents (Park et al., 2023): https://arxiv.org/abs/2304.03442 — memory and planning; not proof of valid societal simulation.
- Eurace@Unibi: agent-based macroeconomic modeling; https://www.uni-bielefeld.de/fakultaeten/wirtschaftswissenschaften/lehrbereiche/etace/eurace%40unibi/the-eurace%40unibi-model/
- UN System of National Accounts 2025: https://unstats.un.org/unsd/econstats/national-accounts/sna2025 — accounting reference, not a game calibration.
- Mesa documentation: https://mesa.readthedocs.io/ — research prototypes.

Research axes: ABM, stock-flow consistency, discrete-event simulation, system dynamics, institutional rule engines (IAD), utility AI/GOAP, multiscale aggregation, computational political science, sensitivity analysis and model validation.

## Work packages
RD-01 deterministic kernel; RD-02 population/cohorts; RD-03 economy and ledger; RD-04 institutions; RD-05 agent behavior; RD-06 narrative; RD-07 performance/ECS; RD-08 persistence; RD-09 validation/calibration; RD-10 game experience; RD-11 scenario/modding; RD-12 cross-platform stack.

For each: hypothesis, competing baselines, dataset/license, versioned parameters, seeds, experimental design, raw measurements, analysis, limitations, acceptance criteria and independent reproduction. Preserve negative results. No claim of experimental success before execution.

## Internal reuse discovery (RD-00)
See [Lutter reuse audit](RD-00-lutter-reuse-audit.md) for pinned source evidence, transfer boundaries, and six qualification experiments. No Lutter code copied; RD-01 uses a language-neutral comparison, not a shared runtime commitment.

## Transversal engine reuse audit (2026-12-15)
See [16-engine candidate audit](engine-reuse-audit.md) and [machine-readable source register](engine-reuse.json). Discovery only, no adoption gate or change to 20 realm owners. Prioritize reuse before new implementation.

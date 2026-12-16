# P06 — Qualification transversale des trois labs
Source e89594fb65fd0aeb7078bce77bc2a825c9ffc02a. Experiments only. No expansion of PR #4, no gate acceptance.

## Evidence executed
Exact rules extracted from LAB01 HTML and imported LAB02/03 rules, executed in JS authoring runtime. Reproducible Node entry point qualify.mjs; native Node/CI not run in this pass. 36 LAB01 histories; 2304 LAB01→02 scalar projection checks; 65664 terminal LAB02 paths; 768 LAB03 trajectories with 64 seeds, 2 histories, 6 policies (including adaptive and alternating), replay for each. 454 distinct scene sequences; 128/128 seed/history combinations show policy-dependent order; 62/64 seeds change order with past history under respond. 8233 scenes traced to prior initiative; 983 quiet months in 9216. External incidents unchanged across policies/history for same seed.

## Five pillars — evidence and gaps
- Agency: options and conditional paths verified. LAB03 accepts repeated wait after decision and skipping a quiet phase: explicit month phase/receipt guard required. NPC agency is heuristic, not validated player perception.
- Emergence: prior history and action affect scene order, not physical service in LAB03. Causal chain in LAB01/02 is bounded and scripted; LAB03 no multi-domain feedback qualification. Need REL/CD cases rather than claims of general emergence.
- Replayability: deterministic replay and multiple orders demonstrated; distinct meaningful trajectories and enjoyment still untested.
- Balance: LAB01 budget conservation and alternative outcomes verified; LAB03 budget constant and end service independent of choice. Cannot assess strategic tension from LAB03 alone. No numerical balancing claim.
- Game feel: no automated proxy accepted. Reuse existing LAB01 A/B and LAB02/03 history counterfactual, with human observations.

## Protocol defects (negative probes)
- duplicate-action-same-month: ACCEPTED, expected REJECTED.
- skip-quiet-month-action: ACCEPTED, expected REJECTED.
- tick-with-pending-scene: REJECTED, expected REJECTED.
- action-before-first-tick: REJECTED, expected REJECTED.
- tick-after-terminal: REJECTED, expected REJECTED.
- action-after-terminal: REJECTED, expected REJECTED.
Quiet-month action semantics are a candidate contract: either require exactly one receipt per month or automatically commit a quiet month on tick; do not allow both paths to duplicate/omit accounting. Correct before expanding lab. No change to rules in this pass.

## Playtest (reuse existing prototypes)
Use 3 formative participants (anonymous IDs, no identifying information), existing LAB01 presentation A/B counterbalanced; same actions for presentation comparison, free play recorded separately. Then LAB02 same seed alternate past, LAB03 same seed adaptive/free policy. Ask participant to explain one consequence without debug data; record comprehension, perceived control, surprise with explanation, repetition, resource tension, desire to continue, and actual elapsed time. Record observed action and comment rather than invent a score. A session is not successful solely because a trace differs. No participants recruited; no results asserted. Fix protocol defects before formal comparisons. Q01 external slice testing remains separate.

## D03 linkage
RG-04/05/12/18/21/23 and DC-09 require explicit phase and command receipt, provenance and history identity; no new persistent relation justified by scene-order counts alone. Keep actor memory and modifier identity sparse; do not store synthesized opinion gauge. Complete D03 outstanding owner contracts in parallel; no change to contractual roadmap.

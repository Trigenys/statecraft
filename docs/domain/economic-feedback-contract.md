# Economic feedback contract — Statecraft (candidate, B03/B04/R03)

Decision context: economic consequences of public infrastructure failures, fiscal feedback, government investment, trade opening, external support and bank funding. Extends the existing D01–D05 owner contracts; no new realm, production activation or country-specific rule is accepted here. D05 integrated crisis slice passed at 953fcca699af2088d256801cff1240aa81eab9ec. The canonical roadmap remains unchanged.

## 1. Ownership and model scale

Use stock-flow-consistent (SFC) monetary accounting plus physically constrained microeconomic agents. Households/cohorts (PD), named characters (CA), enterprises and employment (EE), market clearing and economic indicators (MM), public finance (PF), banking/monetary regime (BM), infrastructure (IP), trade/diplomacy (DT), institutional authority (CL/LG), execution (PA), crisis (EC) and information (MO) keep their existing ownership. WT handles logical time, command receipts, committed facts and causal links. Macro aggregates are versioned derived indicators, not independently mutable balances. Named agents must not be double-counted with represented households/cohorts. Persist owner transactions, not a second universal economic balance table.

Micro agents: household income, taxes, transfers, budget, consumption, saving and credit; firms: production inputs, inventories, wage bill, sales, taxes, investment, insolvency. At scale, representative cohorts/enterprises with explicit weights and separate named actors. Aggregate by world, country, period, product, sector and currency/price base. Stable deterministic ordering, seeded stochastic choices where qualified.

Macro: GDP/value added (not sum of gross sales), consumption, gross investment, public expenditure, exports/imports, inflation baskets, unemployment, fiscal cash flow, debt and service, external position. Compute consistently from scoped flows; real/nominal distinction and base period are explicit. Transfers/loan proceeds are not GDP production. Tax assessment is not collection; borrowing is financing, not ordinary revenue. No tax rate, budget regime, currency scale or price-control mechanism is globally assumed.

## 2. Causal propagation and policy

Physical asset loss -> capacity constraint -> production and inventory -> feasible imports/delivery -> unmet demand/market price or controlled-price shortage -> input costs, household real purchasing power and firm margins -> employment and tax bases -> tax assessments and collections -> budget headroom -> political/administrative decisions. Each arrow is a conditional, versioned owner contract with units, delays, bounds, source facts and no-effect path. An automatic price increase is not universal: regulated prices require authorized decisions; subsidy, inventory release, substitution, import capacity, rationing, and free prices are separate mechanisms. Market prices can move without a government decision in liberalized regimes.

Government decision set (subject to competence, law, appropriations, cash, debt constraints and implementation capacity): repair; new project/investment; change tax rates/base; change subsidies; use reserves; import/open a restricted market; negotiate aid/grants; sign a trade/investment agreement; request bank credit or sovereign borrowing; defer or reprioritize spending. Decision availability is separate from success, and state finances do not imply unilateral authority of a player in a lesser office.

External grant vs credit vs private investment vs import: distinct flows. A grant is a conditional transfer, not automatic consequence of opening markets. A loan requires lender decision/terms, credit exposure/constraints, drawdown and debt service; banks may refuse. Foreign currency funding requires explicit FX contract or matched currency, reserves, conversion and debt valuation. Foreign direct investment has equity/ownership, risk/return and productive capacity implications, not automatic state receipts. An import agreement does not create physical stock until delivery. A treaty or market-opening policy does not bypass negotiation or legal constraints. No cash/debt from an announced commitment alone.

## 3. Shared period protocol (candidate)

1. WT schedules due legal/contractual events and EC shocks.
2. EE/PD/BM/DT generate feasible demands, production plans, lending/trade offers, subject to physical and financial constraints; agent intent is not a committed effect.
3. MM clears markets under the pinned regime and capacity. Inventory reservations, deliveries, settlements and shortages are distinguished.
4. PF/BM settle exact balanced owner transactions, assess/collect taxes on eligible realized bases, reserve appropriations, issue/draw debt only after approvals, pay service. Treasury cash, appropriations, commitments, obligations, debt principal and interest are distinct. Within-currency balance; explicit FX.
5. MM derives aggregates at coherent watermark; government and NPCs observe authorized information only. Policy commands take effect on lawful phase/date; autonomous institutions may act independently.
6. Reconcile balances, quantities, ownership and chronology; schedule future effects. Never recursively execute an unbounded same-tick causal loop; use a strictly later phase/tick and bounded convergence. Replays are deterministic by command identity, versions and seed.

A crisis can become a feedback loop, but no direct writes from a causal graph to owner balances. Coefficients and rules are data/versioned contracts; owners execute validated commands. Structural causal links explain what actually happened, not proof of statistical causation. Scenario forecasts are non-authoritative; they cannot mutate the live world.

## 4. Illustrative acceptance scenario (not calibrated, not real country law)

One country and one currency, base currency integer minor units, one fuel unit. Initial production 100, demand 100, no buffer; disruption loses 40. Compare counterfactuals on same seed: import 40 at extra unit cost; release existing reserves; keep a controlled retail price with funded subsidy; authorize a price revision; inadequate import capacity -> shortage. Track real deliveries, consumer spending and firm input costs. Base tax receipts depend on actual taxable sales, wage income, profit and applicable rule, not arbitrary event effects. For a stylized fiscal period: opening treasury cash 100, collected tax 30, other paid outflows 20, paid subsidy 15 -> 95 closing pre-financing cash; bank loan 40 drawn -> 135 cash and 40 additional principal; grant 10 actually received -> 145 cash with no loan principal. Project payments of 60 -> 85 cash, not merely project announcement. If taxes are only assessed, or bank/grant approval is not followed by settlement, those sums must not enter cash. Figures are synthetic, independent of the prior water slice. Reserve commitments reduce available appropriation but not cash until payment.

Required extensions to qualify under R03/B03/B04: unit/scales and price-regime registry; taxpayer/base/collection identity and due schedules; bank borrower/lender and sovereign debt/credit linkage, terms and debt service; external transfer/grant and investor ownership provenance; foreign currency and import/settlement linkage; household consumption/budget weights, enterprise recipes and sector input-output dependencies. Existing relation names alone do not prove these contracts or exhaust the required data model. Prefer extending existing owner models where necessary; evaluate gaps against MCD/MLD and ADR before schema changes.

## 5. Acceptance and implementation order

- R03: SFC equations, physical balance, units, initial conditions, parameter calibration and sensitivity; compare policy counterfactuals with same initial state/seed.
- B01/B02: reusable command, schedule, owner transaction and fact propagation runtime, authority and phase boundaries.
- B03: executable small closed-loop sector with fuel supply, firm/household spending, actual tax collection, fiscal headroom, lawful project reservation, import and loan/grant paths with rejected/no-effect outcomes. Use real candidate persistence, reconciliation, replay and failure/rollback; no second independent ledger. Integrate with existing crisis slice rather than duplicate it.
- B04: broaden micro agents, labor, production recipes, debt service, bank liquidity, multiple sectors/markets, macro aggregation, longer horizon and stress tests per canonical roadmap. Real country packs and calibration are separate qualification.
- Gates: stock conservation; no negative inventory unless explicit modeled backorder; balanced money entries per currency; tax base/collection reconciles; loans create paired claims/liabilities with actual funding; public funds cannot be spent twice; aid and import not guaranteed; budget reservation vs settlement separated; exact scopes and no double population counting; deterministic replay; no omniscient NPC; scenario consequences explainable.

Status: proposed domain contract, not implemented model; no thresholds or numeric policy parameters ratified. Preserve D04 blockers and D05 open contracts pending evidence.

## 6. Sectoral attractiveness and territorial development

User-approved product direction: autonomous government interventions when sectors or territories lack attractiveness, competitive entrepreneur funding calls, targeted tax relief, local projects and investment incentives. See [Sectoral attractiveness and territorial development](sectoral-attractiveness-contract.md) for instrument distinctions, ownership, lifecycle, model gaps and acceptance scenarios. Parameters, legal applicability and MVP depth remain to qualify.

## 7. First executable R03 reference

See [fuel-sector reference](../../research/models/r03-fuel-reference.md) for exact integer equations, synthetic counterfactuals and candidate journal reconciliation. This is not a calibrated economic engine.

## 8. Multisector reference

See [recipe network reference](../../research/models/r03-multisector-reference.md) for conditional physical constraints, input price transmission, multi-period carry and candidate journal/inventory/tax settlement.

## 9. Productive investment reference

See [investment reference](../../research/models/r03-investment-reference.md) for commitment, verified delivery, payment and commissioned capacity in the recipe network. Synthetic, gate not accepted.

## 10. Funded sovereign debt reference

See [debt reference](../../research/models/r03-debt-reference.md) for request, approval, draw, scheduled debt service, arrears and actual project funding. Guarantees and external financing remain separate contracts.

## 11. Consolidated economic period

See [single period reference](../../research/models/r03-consolidated-reference.md) for the actual upstream-to-competitive market connection, deterministic recurrence and rollback. Other research slices are not yet all integrated.

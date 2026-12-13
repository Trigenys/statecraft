# Sectoral attractiveness and territorial development — candidate owner contract

Status: product direction explicitly requested by user; design and calibration pending. Extends economic-feedback-contract.md, R03/B03/B04. Not a new realm, production implementation, ratification of universal fiscal rules or change to roadmap gates.

## Scope and diagnosis

Government and subnational authorities may autonomously diagnose weak sectoral or territorial attractiveness, insufficient entry, investment, innovation, employment, skills, logistics, market demand or credit access. Use versioned, country/sector/territory/time scoped indicators: entry/exit, survival, productivity, margins, wage and vacancy rates, demand, input prices, imports, credit terms/rejection, infrastructure access, administrative burden, tax burden and risk. Distinguish low attractiveness, low demand, public-service necessity, and temporary shock. No universal threshold or guaranteed intervention; allow no-action, delay, rejection, alternative policy, conflicting priorities and uncertainty. Compare baseline and counterfactual on matched seed and initial state, not naive before/after causal attribution. Existing governance and legal powers constrain national and local decision makers; authority is not inferred from cash or player rank.

## Policy instrument catalog (candidate, jurisdiction dependent)

- Competitive entrepreneur/innovation calls: grants, seed competitions, research prizes, incubation, challenge procurement (distinct from grants), sector-specific funding rounds.
- Tax instruments: targeted reduced rates, temporary holidays, credits, allowances, depreciation or eligible customs relief with explicit tax base, taxpayer, period, legal effective date, cap and sunset. No automatic tax relief for unrelated firms, no retroactive rule unless explicitly authorized.
- Funding: direct grants, co-financing, subsidized loans, loan guarantees, public equity stakes, research funds. Separate award, commitment, obligation, payment, loan drawdown, ownership, contingent guarantee and actual economic outcome.
- Local development: equalization or earmarked transfers to municipalities, rural access, utilities, industrial zones, schools, logistics, connectivity, training, local co-financing and maintenance. Local authorities may propose and execute within delegated competences; national authority may allocate transfers according to qualified rules.
- International competitiveness: market access, qualified FDI, partnerships, technology transfer, qualified economic zones and trade facilitation. No automatic grant/investor response.
- Public procurement and workforce programs: transparent tender and contract, vocational training, scholarships, apprenticeships, demand-side incentives. Distinguish procurement for deliverables from financial assistance.

## Executable lifecycle

1. MM/GT/IP/EE/PD/BM publish scoped diagnostic evidence at coherent watermark; MO exposes only authorized observations. Government actor may propose intervention from goals, perceived evidence, competence, fiscal room and political preferences; player can propose according to office. 
2. CL/LG validate competence, rule/version, fiscal scope, territory/sector eligibility, period and required approvals. PF checks appropriations, commitments, cash-flow forecasts and funding constraints; announcement alone is not expenditure. Multiple programs competing for same appropriation cannot double-reserve.
3. For competitive financing, specify program ID/version, owner, objective, eligible applicants and locations, funding envelope/currency, dates, eligibility, scoring rubric and weights, conflict-of-interest disclosure, reviewer assignment, tie policy, publication and review/appeal rules. Calls may be cancelled or amended only via applicable versioned process. Application submission, eligibility review, scoring, award decision and disbursement are separate states; unsuccessful applications and reasons retained. Entrepreneurs autonomously decide whether to apply given costs, probabilities, capacity and alternatives. Do not equate score with guaranteed success or grant with procurement.
4. Qualified selection evaluates actual application evidence and rule version, not hidden traits or NPC/player favoritism as a default. In a jurisdiction/model permitting misconduct, represent the deviation as an explicit action with authority/access constraints, trace, complaint/audit/investigation risk; no automatic omniscient detection.
5. PF atomically reserves award capacity and creates eligible obligations; BM validates bank agreements/guarantees and lending decisions where relevant. Aggregate reserved awards cannot exceed appropriations; failed payment produces no cash transfer. Conditional tranches depend on verified milestones. A guarantee is contingent exposure, not immediate grant. Tax relief changes assessment under the effective rule and is tracked against a clearly defined benchmark; do not post fictitious cash expense for tax expenditure. Public equity and credit create appropriate ownership/claims.
6. EE/PD/BM/DT/IP/PA implement investment, hiring, training, production and territorial projects subject to resource constraints; actual physical capacity requires delivery and verification. Firms may relocate, reject funding, fail, misuse funds or displace existing firms. Disbursement does not prove delivery, employment or growth. Local transfer has matching payer/recipient accounting; do not count twice in consolidated public sector aggregates.
7. MM derives sector and territorial outcomes from realized flows: survival, jobs, value added, price, tax base, service coverage, productivity and distribution. Model timing, deadweight, crowding out, leakage, displacement, geographic spillovers, administrative capacity, maintenance costs, public debt and feedback. NPC/party reaction depends on observed outcomes, stakes and information. Government may renew, reform, suspend or end policy; sunsets and clawbacks obey qualified rule and actual recovery settlement.

## Ownership and model gaps

Reuse PF ledger/appropriation/commitment/obligation/payment, tax_assessment/procurement_contract, EE enterprise/inventory/employment/production, MM market/economic_indicator/policy_impact, BM bank/credit_contract, GT territory/coverage, IP project/milestone/asset, PA task/assignment, CL/LG rules and decisions, JA audit/judgment and WT receipt/fact/schedule. No duplicate treasury or economic ledger. Candidate MCD/MLD gap audit must cover: versioned sector classification and enterprise activities/locations; policy program and eligibility/rule targets; call/application/evaluation/award/appeal, grant terms/tranches/recovery; fiscal incentive schedules and tax base/taxpayer link; grant/transfer vs procurement vs loan/guarantee/equity; subnational budget authority/account ownership, transfer provenance and consolidation; geographic allocation and beneficiary linkage; evidence, metric targets and policy evaluation. These concepts are candidate extensions, not assertion that current DDL supports them. Reuse typed wrappers where semantically correct, do not encode financial authority in opaque free-text or reuse procurement as grant. Review MCD/MLD and ADR before migrations.

## Minimum acceptance scenarios

SAT-01: sector entry falls, government observes delayed qualified diagnostic, may choose no intervention or open an authorized call; publication not expenditure.
SAT-02: applicants compete under pinned eligibility and rubric; reject late/ineligible/duplicate; deterministic tie policy; award cap and no double funding; interruption and replay preserve one decision.
SAT-03: tax relief only affects eligible sector/territory/tax period, expires at sunset; assessed vs collected tax and net cash reconcile; compare same-seed policy/no-policy outcomes without assuming uplift.
SAT-04: grant award commits funds but disbursement requires conditions, cash and settlement; verified milestones unlock tranches; failed settlement no beneficiary cash; cancellation/recovery preserve history.
SAT-05: bank rejects applicant despite program announcement; approved guarantee creates contingent exposure, actual credit draw creates claims/liabilities; no automatic state cash transfer.
SAT-06: two localities compete for limited funds; transparent allocation or explicit legally permitted discretion; transfer reconciles in both accounts and cancels in consolidation; funded infrastructure contributes capacity only after verified delivery.
SAT-07: sector grows or fails depending on demand, input supply, skills, financing and behavior; lagged tax base, displacement, subsidy costs and debt service reflected in later periods; expiry/review possible.
SAT-08: subsidy, incentive and project policies interact with an infrastructure shock and budget stress; constrained choices, alternative financing and no-effect routes, replay, causal trace and no omniscient actor.
SAT-09: failed or captured program can trigger complaint/audit subject to available evidence and proper authority; corrective action is versioned and settlement tracked.

B03 minimal: one sector, two locations, one competitive instrument, one tax instrument and one local funding route subject to scope gate; B04 deepen sectoral agents, multilevel finance, bank/FDI/guarantee instruments and longer horizon after R03 calibration. Proposed slice selection, not an accepted MVP expansion. Parallelize diagnostic/calibration, legal/fiscal contract audit and workflow implementation when dependencies permit. No physical guards removed.

## Institutional reporting

See [Government reporting and ministerial autonomy](government-reporting-contract.md) for diagnostic reporting, escalation and authority before sectoral interventions.

## Executable research reference

See [competitive grants and targeted tax relief](../../research/models/r03-attractiveness-reference.md). Partial SAT-02/03/04 only, research extension distinct from production DDL.

## Enterprise competition reference

See [enterprise lifecycle experiment](../../research/models/r03-enterprise-reference.md) for funded entry, price competition, paid expansion and dormancy. SAT-07 partial research only.

## Labor reference

See [named labor market and paid work](../../research/models/r03-labor-reference.md) for recruitment, work-constrained production, wage settlement and unemployment within the registered test workforce.

## Human capital and mobility reference

See [human capital experiment](../../research/models/r03-human-capital-reference.md) for course completion, named internal migration, retirement and actual work. Research only.

# Integrated prospective management comparison — 2026-12-03
Status: protocol only; implementation and activation pending. Do not modify existing prospective Fixed/Corr60/Down70 trial, main, private repository or operational alerts.
## Frozen comparison
Earliest start 2026-12-04, but only after implementation verification; no retroactive enrollment. Common timestamped discovery universe and candidate snapshot, same strict EUR150 net potential / net RR2, EUR3500 reference, EUR50000 separate virtual cash each, max six positions, whole shares, no orders.
A: historical 80th percentile 15-session return target, one ATR invalidation, fixed 15-session exit.
B: identical discovery, target, entry and size; exit on two consecutive closes with 5-session stock-peer relative return below -1 percentage point plus close below previous five lows and previous close below preceding close; execute next available regular-session open after signal, otherwise fixed 15-session exit.
C: same as B but candidate-specific 5/10/15 horizon and fixed vs relative-structure exit selected from 30 nearest matured historical analogues with 20 global shrinkage, minimum 60 labels. If insufficient history use A, record fallback. Experimental, not expected superior.
D: separate paired observational cohort of initially rejected candidates, monitor up to five sessions for higher-low/reclaim and fresh strict financial revalidation; compare with matched accepted and rejected candidates; do not treat as randomized comparison or pool into A-C.
Discovery source attribution: event/repricing, sector/market context, independent ChatGPT or scanner, first seen time, data availability, timestamp and reason. Record all rejected and capacity-blocked signals. No retroactive timestamps or future-dependent inclusion.
## Execution and evaluation
Use completed regular-session bars, point-in-time prices and FX; if next-open revalidation uses opening print, execution must be later independently observable quote/bar, not same print. If unavailable mark unexecutable; no invented fills. Costs EUR20 round trip plus modeled 10bps each side, distinguish actual broker verification from proxy. No automatic orders. Missing data quarantine. Record candidate, features, model/version, decision, position lifecycle, cash, exposure, equity, MFE/MAE, cost, capital-days and source. Persist append-only records, idempotent keys and audit checks. Compare net return, daily MTM drawdown, trade count, hit EUR150, opportunity capture, capital efficiency and matched differences. Freeze parameters before first enrollment. Minimum 60 trading sessions and 50 closed trades per portfolio before comparative conclusion; report uncertainty and ongoing positions. No interim tuning. Prior 2026 results are exploratory, not independent validation.
## Implementation gates
Verify replay determinism, calendar/DST, no lookahead, no duplicate positions, capital reconciliation, quote timing, restart persistence and separate workflow/state before activation. Existing risk sizing result run 47169994736: fixed EUR7001 net, risk EUR7359, volatility EUR2397, concentration EUR3481 across reset periods; fixed retained for capital efficiency. No actual correlation test yet. Prospective execution not yet implemented.


## Independent professional trading diagnostics (2026-12-03)
Approved planning extension; observational only, no changes to frozen A-D decision rules.
1. Before activation where feasible: capture timestamped market/sector regime inputs, observed MFE/MAE (sampling coverage explicit), benchmark returns and entry/exit FX provenance. Freeze definitions before collecting results.
2. Record signal age at 5/15/30/60 minutes and 1/2 sessions using actual observations; missing observations remain missing, never interpolate fills. Assess net economics and manual execution feasibility.
3. Track all rejected candidates, including those without recovery, using separate hypothetical outcomes and explicit executable-price assumptions. Distinguish avoided losses from missed opportunities.
4. Measure market/sector excess return and beta-adjusted return using strictly pre-signal beta estimates; record coverage and uncertainty.
5. Record all tested variants including failures; preserve chronological holdout and prospective sample, no retrospective registration or mid-trial optimization. Compare regime subgroups descriptively until adequate samples.
6. Report observed excursion, realized capture, capital-days, drawdown and execution shortfall; do not treat sampled extrema as executable exits.
Use existing isolated scheduler and append-only storage; no extra paid services or orders. Implement and verify separately, do not delay baseline trial unnecessarily; mark unavailable fields and effective dates. Existing activation gates remain unchanged.


## Whole-scanner critical review and integration gates (2026-12-03)
Code inspection of discovery, features, runner, monitor and metrics identifies:
- Restricted SAMPLE universe and end-of-session discovery: quantify missed coverage and latency against original scanner and independent discovery; test broader intraday discovery separately.
- Candidate allocation currently follows iteration order: compare explicit opportunity ranking and cash/no-trade baseline, with simultaneous causal candidate sets, no future information.
- Target and invalidation are economic reference levels, not enforced exits in current A-C: report realized loss beyond estimated risk, gap risk and target capture; test explicit manual-executable exit variants separately.
- Historical path probability has small effective sample and is not calibrated; report uncertainty, validate calibration and incremental feature value, avoid double counting correlated inputs.
- Daily marks may be stale; report coverage, drawdown, profit factor, expectancy, recovery duration and capital efficiency. Never present incomplete valuations as current equity.
- Compare portfolio concentration, correlation, common factor exposure and cash retention; timestamp known earnings/macro events without hindsight. No-trade policy and portfolio constraints are separate frozen variants.
- End-to-end funnel: universe -> discovery -> timely review -> executable proxy -> financial eligibility -> ranking -> capacity -> outcome. Record stage counts, latency, failures, false negatives and missed opportunities. Distinguish no signal from unavailable data.
- Require ablation and out-of-sample evidence for added complexity; observational diagnostics do not become mandatory filters by default.
- Keep original A-D rules frozen; repair implementation defects transparently before activation, version subsequent policy experiments. Compare against original scanner and independent ChatGPT research under equal opportunity and execution assumptions.


## Professional benchmark first — binding research workflow (2026-12-03)
User priority: avoid further hours of speculative construction; compare the whole scanner with professional systematic swing-trading methods before new implementation. Target methodological quality, not unsupported claims of institutional performance parity.
Sources: https://www.aqr.com/Learning-Center/Systematic-Equities ; https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/active-equity-investing-portfolio-construction ; https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/trade-strategy-execution ; https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/backtesting-and-simulation ; https://escholarship.org/uc/item/4w1110bb .
Initial comparison: economic hypotheses and stock-specific analysis exist; restricted universe, allocation by iteration order, incomplete portfolio risk, execution proxies and unproven prospective operation are material gaps. Next audit original and research scanners together, map shared inputs and dependencies, distinguish production from experiments, and prioritize only demonstrable end-to-end bottlenecks. Compare simple momentum/relative-strength baseline, cash and market benchmark, original scanner and independent discovery on matched costs and opportunities. No new strategy modules before audit decision. Define bounded experiments and stop criteria; do not claim professional parity from code or backtests. No extra costs or automatic orders.

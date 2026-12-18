# ML methods and honest evaluation for a small intraday setup-scoring model (NSE, ~2,000 setups over 40-60 days)

Scope note: notes compiled 17 Dec 2026. Sources are a mix of fetched primary papers (FINSABER, Gençay 2026, Dehkordi et al. 2026, Groww docs), search-result abstracts (Arian et al. 2024, Waudby-Smith & Ramdas, Auguste et al.), and canonical references cited by URL/DOI without being re-read in this session (marked "canonical, not re-fetched"). Items under "Inferences" are my reasoning applied to the system described in the brief (32 features, GBT 60 trees depth 2, Platt, walk-forward 5-day blocks, AUC ~0.55, top-30% +0.08-0.09R, all buckets negative after costs, LLM veto 214/216).

## 1. Meta-labelling, triple-barrier labels, and classification vs regression target

### Takeaway
The current setup (rule generators propose; a GBT scores whether to take) already is meta-labelling in Lopez de Prado's sense; the published evidence says meta-labelling mostly improves precision and bet sizing on a primary signal that has some edge, and does not create edge where the primary signal has none. The fixed stop/target/15:05 label is already a triple-barrier label; the open choice is whether to predict the sign (classification) or net R (regression), and for sizing the probability must be calibrated.

### Cited Findings
- Meta-labelling was introduced in Lopez de Prado's *Advances in Financial Machine Learning*; the design is a high-recall primary model plus a secondary model that filters the primary model's false positives to raise precision while keeping most recall — [Hudson & Thames toy example](https://hudsonthames.org/meta-labeling-a-toy-example/)
- Hudson & Thames' 2019 research update reported that event-based sampling + triple-barrier + meta-labelling improved out-of-sample performance of trend-following and mean-reverting strategies (practitioner report, not peer-reviewed; exact numbers not verified) — [Hudson & Thames Research Update, March 2019](https://hudsonthames.org/?p=3448)
- Formal framework papers: Joubert, "Meta-Labeling: Theory and Framework", *Journal of Financial Data Science* 4(3):31-44 (2022); Meyer, Barziy & Joubert, "Meta-Labeling: Calibration and Position Sizing", *JFDS* 5(2):23-40 (2023). The latter compares sizing methods: ECDF (rank the probability by its percentile in training data), Sigmoid Optimal Position Sizing (SOPS), and isotonic calibration; calibration matters less for sizing methods that estimate parameters directly from training data (ECDF, SOPS) — bibliographic details via [Wikipedia: Meta-Labeling](https://en.wikipedia.org/wiki/Meta-Labeling) (unreviewed draft; not verified against publisher)
- Practitioner scepticism: "having a meta model correctly sizing the trades … is as difficult as having a model generating the right signals"; the main value is in bet sizing rather than raw performance — [QuantConnect forum, "why meta labeling is not a silver bullet"](https://www.quantconnect.com/forum/discussion/14706/why-meta-labeling-is-not-a-silver-bullet/)
- A crypto practitioner write-up reported accuracy gains of ~1-4.5 points with coverage falling as the threshold rose, and that removing the primary model's confidence as a feature made meta-labelling "drop significantly" (informal) — [DEV Community](https://dev.to/nydartrading/meta-labeling-filtering-bad-trades-before-they-happen-2jbn)
- Triple-barrier labelling (profit-take, stop-loss, vertical/time barrier) is described in AFML ch. 3 — [Hudson & Thames 3.4 Triple-Barrier Labeling](https://hudsonthames.org/?p=3502)
- Selective prediction: a model that can abstain trades coverage for accuracy (Geifman & El-Yaniv 2017), and whether confidence is a useful guide depends on calibration — cited in [Dehkordi et al. 2026, arXiv 2611.03985](https://arxiv.org/abs/2611.03985)

### Inferences
- Your label (fixed stop, fixed target, forced exit 15:05) is a triple-barrier label already; switching "to triple-barrier" is not a change. What could change: (a) volatility-scaled barriers (stop/target as multiples of ATR, which you partly have via stop %), and (b) the target variable.
- Classification vs regression for small samples: with binary "made money after costs", a winner at +0.1R and a winner at +3R carry the same label, and a filter that improves win rate can still lower average R. Because your objective is average net R of the selected set, a practical compromise that stays sample-efficient is: keep the binary classifier (lower-variance target; better for ~2,000 rows) but evaluate and pick the threshold on mean net R of the selected bucket, not AUC. Option B: fit a regression on net R clipped to [stop, target] (e.g. -1R..+RR), since the barrier structure bounds the target and limits outlier influence; with depth-2 trees and 60 trees, compare by walk-forward on *mean R of top-k*, the decision-relevant metric. There is no published head-to-head for this exact small-sample intraday setting (see Gaps); treat it as an experiment, and count it as one more trial in the trial ledger (Section 2).
- The most important meta-labelling lesson for this system: meta-labelling cannot rescue a primary signal with zero gross edge. If every bucket of the score is negative after costs, the model is ranking "less bad" setups. The productive moves are upstream (generators with gross edge, cost reduction, fewer/larger trades), with the model as a filter/sizer on top.
- For sizing, use an ECDF/percentile mapping of the score fitted on the training window (robust to calibration drift) rather than raw Platt probability; and size to zero below the bucket where walk-forward mean net R is <= 0.

### Gaps
- No peer-reviewed study found comparing classification vs regression meta-labels on a few thousand intraday events; Joubert/Meyer papers' numerical results were not fetched.
- Hudson & Thames' quantitative out-of-sample gains were not verified.

## 2. Purged/embargoed CV, CPCV, Deflated Sharpe Ratio, PBO with ~40-60 days and correlated samples

### Takeaway
CPCV has the best published evidence among out-of-sample schemes for limiting false discoveries (lower PBO, better DSR statistic than walk-forward in a synthetic controlled study), but with ~40-60 days the binding constraint is statistical power, not CV design: the effective sample size is closer to the number of days than the number of setups, and the trial count (every window length, threshold and feature set tried) must be logged and deflated.

### Cited Findings
- Arian, Norouzi Mobarekeh & Seco (Knowledge-Based Systems, 2024, DOI 10.1016/j.knosys.2024.112477) compared out-of-sample testing methods in a synthetic controlled environment: CPCV showed lower probability of backtest overfitting and a superior DSR test statistic; walk-forward showed "notable shortcomings in false discovery prevention" with greater temporal variability; Purged K-Fold vs K-Fold performed comparably; they propose Bagged CPCV and Adaptive CPCV — [search-result abstract; ScienceDirect via Scribd preprint](https://www.scribd.com/document/725401650/SSRN-id4778909) (full text not read)
- Purged CV removes training observations whose label horizon overlaps the test fold, and embargo drops a buffer after each test fold — [Wikipedia: Purged cross-validation](https://en.wikipedia.org/wiki/Purged_cross-validation)
- DSR = PSR evaluated at the benchmark SR0 = sqrt(V)·[(1-γ)·Φ⁻¹(1-1/N) + γ·Φ⁻¹(1-1/(N·e))], where N = number of trials, V = variance of the trials' Sharpe ratios, γ = Euler–Mascheroni; PSR = Φ[(SR-SR*)·sqrt(T-1) / sqrt(1 - γ3·SR + ((γ4-1)/4)·SR²)] — [Gençay 2026, arXiv 2608.27734](https://arxiv.org/abs/2608.27734); original: Bailey & López de Prado, JPM 40(5) 2014 (canonical, [SSRN 2460551](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551), not re-fetched)
- Implementation pitfalls: γ4 is Pearson kurtosis (normal=3); with excess kurtosis the term becomes (κ+2)/4; use non-annualised per-period SR (annualised SR saturates DSR near 1); supply the empirical variance of trial Sharpes rather than a default of 1.0 — [mql5 article](https://www.mql5.com/en/articles/24150); [fynance docs](https://fynance.readthedocs.io/en/v2.10.1/generated/fynance.research.deflated_sharpe_ratio.html)
- Some implementations estimate an effective number of independent trials (clustering/eigenvalue decorrelation) rather than the raw configuration count — [Wikipedia: Deflated Sharpe ratio](https://en.wikipedia.org/wiki/Deflated_Sharpe_ratio)
- Gençay (Aug 2026) logged every strategy evaluation an LLM agent made and deflated by that count: across a 453-stock US universe and 39 ETFs, honest evaluation rejected every LLM-discovered strategy (two frontier models, up to 100 candidates, five runs) while certifying passive benchmarks; a deliberately leaky look-ahead oracle with Sharpe 35 *passed* DSR and PBO, so leakage must be prevented structurally (point-in-time feature registry), not caught statistically — [arXiv 2608.27734](https://arxiv.org/abs/2608.27734)
- Same paper: PBO of 0.80 computed on design data alone correctly predicted that the in-sample winner (+0.37) would degrade out of sample (−0.23); "a t-statistic on a Sharpe ratio grows as SR·sqrt(years)": a true SR 0.6 needs ~11 years of OOS data for t≈2; high-frequency operations accumulate power in months because of trade count; "pre-registration earns a lower bar, not a free pass" — [arXiv 2608.27734](https://arxiv.org/abs/2608.27734)
- PBO via combinatorially symmetric cross-validation (CSCV): Bailey, Borwein, López de Prado & Zhu, "The Probability of Backtest Overfitting" (canonical, [SSRN 2326253](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253), not re-fetched)
- Dehkordi et al. (Nov 2026) used a frozen, hash-committed analysis plan, validation-only selection, a test period unblinded once, and deflated by the 545 trials in their ledger; no pre-registered strategy survived costs + DSR — [arXiv 2611.03985](https://arxiv.org/abs/2611.03985)

### Inferences
- Effective sample size: setups on the same day share the Nifty move (you even use Nifty return/range as features), so outcomes are positively correlated within a day. Treat the *day* as the unit of independent evidence. 50 days ≈ 50 effective observations for any "does the filter add R" question; a 0.08R/trade improvement on ~600 selected trades has a naive iid SE of roughly 0.04R if R-std ≈ 1, but day-clustering can inflate that 2-3x, making 0.08R plausibly within noise. Compute SEs by day-block bootstrap (Section 5).
- CPCV on ~50 days: group by day (never split a day across train/test), e.g. N=10 groups of ~5 days, k=2 test groups → C(10,2)=45 splits and 9 backtest paths; purge = drop training setups whose label window overlaps the test day (intraday labels end at 15:05, so overlap only exists if features use next-day info — a 1-day embargo after each test group is a cheap safety margin for multi-day features like prior-day high/low). Pure numpy, ~45 fits of a 60-tree depth-2 model is trivial compute.
- Caveat: CPCV trains on data *after* the test block, which violates the "only past data" constraint of live trading and is mismatched to a model whose AUC depends on recency (8-12 days > 25 days). Use CPCV as an *overfitting diagnostic* (distribution of OOS AUC/mean-R across paths, PBO across model variants), and keep walk-forward as the *deployment-faithful* estimate.
- The "8-12 days gave 0.59-0.60 vs 25 days 0.57" result is itself a selection over a hyperparameter on ~50 days. Log it as trials (each window length = 1 trial) and compute PBO across the window-length variants with CSCV before acting on it. A 0.02-0.03 AUC gap on ~2,000 correlated samples is likely within noise (AUC SE for n≈2,000 iid at AUC≈0.57 is ~0.013; day-clustering widens it).
- Keep a trial ledger table (date, variant, metric) in the DB; every evaluated variant increments N for DSR. DSR on 50 daily P&L points will almost never certify anything; that is a correct answer, not a bug.

### Gaps
- No published application of CPCV/PBO to an intraday setup-filter with ~50 days found; the Arian et al. results are synthetic + daily S&P data, and the full text was not read.

## 3. Sample-efficiency techniques (monotone constraints, feature reduction, regularisation, pooling, longer daily history, recency weighting, online learning)

### Takeaway
With ~2,000 noisy, day-correlated rows, the best-supported levers are variance reduction (fewer features, stronger shrinkage, monotone constraints where the sign is known a priori, pooling across stocks) and more data (more days). Recency weighting is supported in the concept-drift literature but there is no direct evidence for GBTs on intraday stock setups; online learning is equivalent to frequent walk-forward refits at this scale.

### Cited Findings
- Monotone constraints in gradient-boosted trees: LightGBM offers "basic", "intermediate" (fast) and "advanced" (slow) constraint methods, from Auguste, Smirnov & Malory, "A better method to enforce monotonic constraints in regression and classification trees"; one method gives better results than the original LightGBM implementation at similar compute, the other better still but much slower — [arXiv 2011.00986](https://arxiv.org/abs/2011.00986); [Monotonic Constraints in LightGBM (blog)](https://yimingzhang.netlify.app/project/lightgbm_monotonic_constraint)
- A 2025 multi-dataset benchmark ("What's the Price of Monotonicity?") studies the accuracy cost of monotone-constrained gradient boosting in credit PD models — [arXiv 2512.17945](https://arxiv.org/pdf/2512.17945) (not read; domain is credit, not trading)
- Recency weighting: DDG-DA notes recency-based weighting assumes recent data resembles upcoming data and states this is valid in most datasets, with experiments including stock price trend forecasting — [arXiv 2201.04038](https://arxiv.org/pdf/2201.04038)
- Exponential/linear instance weighting (ETS-style decay) has been tested for concept drift in global time-series forecasting — [arXiv 2304.01512](https://arxiv.org/pdf/2304.01512)
- Dynamic model ensembling that selects models with good recent performance improved out-of-sample Sharpe and Calmar on Numerai (daily) data — [Wong & Barahona, arXiv 2301.00790](https://arxiv.org/pdf/2301.00790v4.pdf)
- Streaming GBT variants usually handle drift by detecting it and replacing/pruning trees rather than weighting samples — search summary of [Springer MLJ 2024](https://rd.springer.com/article/10.1007/s10994-024-06517-y)
- Intraday commonality: in multi-asset intraday volatility forecasting, pooled ML models exploiting cross-sectional commonality improved OOS performance, with neural nets beating linear/tree models — [arXiv 2202.08962](https://arxiv.org/pdf/2202.08962) (volatility, not returns)

### Inferences
- Monotone constraints (implementable in a numpy GBT: when choosing a split on a constrained feature, reject splits whose child values violate the order, and clip leaf values to bounds inherited from parent — the "basic" method) are only worth applying where the sign is genuinely known a priori. Candidates for this system: reward:risk (higher RR → lower win probability for a binary win label, so monotone decreasing for classification; ambiguous for net R), stop % relative to ATR. Do *not* constrain RSI, VWAP distance etc.; their sign depends on setup type (breakout vs mean-reversion). Evidence of benefit in trading is theoretical; benchmark it as one trial.
- Interaction with setup type/side: with depth 2, the model can only learn one interaction per tree. Sign-flipping features by side (e.g. multiply return/VWAP-distance features by +1 for long, −1 for short) is a cheap, well-founded way to halve the needed interactions ("direction-aligned features").
- Feature reduction: 32 features on ~2,000 rows with depth-2 trees is not extreme, but many are collinear (returns over several windows, EMA spread, RSI, VWAP distance). Use walk-forward permutation importance (computed on OOS blocks, grouped by day) and drop features whose importance is not reliably > 0; or collapse correlated groups. Each pruning variant is a trial.
- Regularisation knobs that matter most here: learning-rate × n_trees (shrinkage), min samples per leaf (e.g. ≥ 50-100, i.e. several days' worth), and row subsampling by *day* (stochastic GBT with day-bagging reduces reliance on single days).
- Pooling: you already pool across stocks (one model for all). Extend by normalising every feature cross-sectionally per timestamp (rank or z-score across the universe at that bar) so a single model transfers across volatility regimes; this is cheap and reduces non-stationarity.
- Recency: the 8-12 day > 25 day result suggests drift, but it is weak evidence (Section 2). A principled alternative to a hard short window is exponential decay weights w = 0.5^(age_days / half_life) on a longer window, with the half-life chosen by walk-forward on a pre-registered grid (e.g. {5, 10, 20, ∞}) — this keeps more data for the slowly-changing parts while emphasising recent days. Count the grid as trials.
- Online/incremental learning: at ~40 setups/day, refitting the whole 60-tree model nightly on the decayed window is cheap in numpy and equivalent to online learning; incremental tree-appending is not needed.
- More data beats all of the above: the single biggest sample-efficiency gain is extending history past Yahoo's 60 days (Section 7).

### Gaps
- No study found that tests time-decay sample weights or monotone constraints for GBT on intraday equity setups; evidence is theoretical or from other domains (credit, demand forecasting, Numerai daily data).

## 4. Regime conditioning (index-trend vs range days)

### Takeaway
I found no published intraday ML study showing that separate trend-day/range-day models improve out-of-sample setup selection; regime-awareness is recommended in LLM-agent and daily-frequency studies, but with ~50 days, splitting the data into regimes halves an already tiny sample. Regime should enter as features (already partly present: Nifty return and range position) and as an evaluation slice, not as separate models.

### Cited Findings
- FINSABER: LLM strategies "too conservative in bull markets and too aggressive in bear markets"; authors argue regime-awareness and adaptive risk management matter more than architectural complexity — [Li, Kim, Cucuringu & Ma, arXiv 2505.07078 (KDD 2026)](https://arxiv.org/html/2505.07078v5)
- Intraday market-return predictability from lagged high-frequency factor returns gave sizeable OOS Sharpe ratios and alphas after costs for liquid ETFs (no regime conditioning mentioned in the abstract) — [Aleti, Bollerslev & Siggaard, Management Science 2025](https://pubsonline.informs.org/doi/epdf/10.1287/mnsc.2023.01657)
- Dynamic ensembling by recent performance (a soft form of regime adaptation) improved OOS Sharpe/Calmar on daily Numerai data — [arXiv 2301.00790](https://arxiv.org/pdf/2301.00790v4.pdf)
- A 2026 preprint combines regime-dependent volatility forecasting with walk-forward XGBoost return prediction (horizon not confirmed intraday) — [arXiv 2606.09478](https://arxiv.org/html/2606.09478v1) (not read)

### Inferences
- The regime is only known in hindsight at the end of the day; at setup time you only know the regime-so-far (Nifty return since open, Nifty range position, opening-range break state). Those are already features; depth-2 trees can form "regime × feature" interactions. Adding one or two explicit regime-so-far features (e.g. Nifty |return since open| / Nifty ATR; whether Nifty has broken its opening range) is the sample-efficient version.
- Separate models: with ~50 days and maybe 15-20 trend days, a trend-day model would train on a few hundred highly correlated rows — high variance. Only consider if a pre-registered evaluation slice shows the single model's ranking flips sign between regimes.
- Do report all metrics sliced by regime-so-far bucket; that is where FINSABER-style failures (over-caution in up markets) would show.

### Gaps
- No primary intraday-equity ML study comparing pooled vs regime-split models was found in this search budget.

## 5. Evaluating a selection filter correctly (random-selection nulls, day-block bootstrap, anytime-valid monitoring)

### Takeaway
The correct null for a filter is "random selection of the same number of setups from the same days," not "take everything" and not zero; test it with a within-day permutation test, put day-block bootstrap intervals on mean-R uplift, and monitor live with a betting-based confidence sequence that stays valid under continuous peeking.

### Cited Findings
- Dehkordi et al. compare each strategy book with 100 books built on random signals over the same events (5th-95th percentile placebo band); no book reached the 95th percentile of its random-signal placebo gross of costs; they also report 95% intervals from the stationary bootstrap — [arXiv 2611.03985](https://arxiv.org/abs/2611.03985)
- Gençay: "Raw out-of-sample profit is not evidence. The random-weights null made +23% over the nine evaluation years" (design Sharpe −0.57, DSR 0.0008) — [arXiv 2608.27734](https://arxiv.org/abs/2608.27734)
- Betting-based confidence intervals and time-uniform confidence sequences for a bounded mean: a candidate mean m stays in the 1−α set while the bettor's wealth against m has not crossed 1/α; valid at all stopping times; claimed state of the art for bounded means — [Waudby-Smith & Ramdas, arXiv 2010.09686 (JRSS-B)](https://arxiv.org/pdf/2010.09686.pdf)
- Follow-up: the betting CI of Waudby-Smith & Ramdas dominates other methods and its variance-adaptive intervals beat Hoeffding on low-variance data — [arXiv 2310.01547](https://arxiv.org/pdf/2310.01547)
- Time-uniform foundations: Howard, Ramdas, McAuliffe & Sekhon, "Time-uniform, nonparametric, nonasymptotic confidence sequences" (Annals of Statistics 2021) — canonical, [arXiv 1810.08240](https://arxiv.org/abs/1810.08240), not re-fetched
- Stationary (block) bootstrap for dependent data: Politis & Romano (JASA 1994) — canonical, [DOI 10.1080/01621459.1994.10476870](https://doi.org/10.1080/01621459.1994.10476870), not re-fetched; data-snooping-robust comparison of many rules vs a benchmark: White's Reality Check (Econometrica 2000, [DOI 10.1111/1468-0262.00152](https://doi.org/10.1111/1468-0262.00152)) and Hansen's SPA test (JBES 2005, [DOI 10.1198/073500105000000063](https://doi.org/10.1198/073500105000000063)) — canonical, not re-fetched

### Inferences (concrete numpy recipes)
- **Selection-uplift statistic**: U = mean R_net(selected) − mean R_net(all eligible), computed per day then averaged over days (day-weighted) to avoid busy days dominating.
- **Within-day permutation test** (the correct "random selection of same count" null): for b in 1..B (B=2,000), on each day d independently choose k_d setups uniformly at random, where k_d is the number the model selected that day; compute U_b. p-value = (1 + #{U_b ≥ U_obs}) / (B + 1). This preserves daily market effects and the model's daily selection count, so only within-day ranking skill is tested.
- **Day-block bootstrap CI**: resample days with replacement (stationary/moving block over consecutive days if you suspect multi-day dependence), recompute U and mean R of the selected set; report the 5th/95th percentiles. Report both "uplift vs random" and "absolute mean net R of selected" — the filter is only deployable if the latter's lower bound > 0.
- **Ranking metrics with honest SEs**: per-day AUC (or Spearman IC between score and R_net) averaged over days with a t-stat across days; this treats days as the independent unit. Also report a decile/quintile table of mean net R by score bucket with day-bootstrap error bars.
- **Live monitoring (anytime-valid)**: clip per-trade (or per-day) R_net into a known range [a, b] (e.g. [−1.5, RR_max]), rescale to [0,1], and run the Waudby-Smith–Ramdas betting confidence sequence on (i) the mean net R of model-selected trades and (ii) the paired difference selected-minus-random-matched. You may look every day and stop (promote or kill) as soon as the CS excludes 0, without inflating error. Simple numpy implementation: maintain wealth K_t(m) = Π(1 + λ_i (x_i − m)) on a grid of m with a predictable λ_i (e.g. clipped to ±0.5/(m or 1−m) and set from running mean/variance); the CS is {m : K_t(m) < 1/α}. Use per-day aggregates as x_i to respect within-day dependence.
- Because every bucket is negative after costs, the filter's real promotion bar is "selected bucket mean net R lower bound > 0", not "uplift > 0".

### Gaps
- No published intraday-specific study applying confidence sequences to live strategy monitoring was found; the method's validity is theoretical (but non-asymptotic and assumption-light).

## 6. LLM-as-filter evaluation: counterfactual baselines, over-veto evidence, promotion criteria

### Takeaway
The current delta = (w−1)·R_net − cost score rewards any policy that vetoes more when the base rate is negative; a blanket veto earns −Σ R_net, which is pure "rate effect" with zero skill. The fix is to decompose the LLM's score into a coverage effect and a selection (covariance) effect, benchmark against a random veto at the same rate within the same days and against the model's own rule at the same coverage, and require a minimum number of takes before anything counts. Published LLM-trading evaluations find LLM agents tend to be over-conservative in rising/low-volatility markets and do not generate significant alpha.

### Cited Findings
- FINSABER (2004-2024 backtests, survivorship-bias-adjusted): previously reported LLM advantages "deteriorate significantly" under broader cross-section and longer horizons; FinMem and FinAgent produced no significant alpha (all p > 0.34); FinAgent "became highly conservative in low-volatility environments, which reduced performance"; agents were "too conservative in bull markets and too aggressive in bear markets" (bull-year Sharpe: Buy&Hold 0.61, FinAgent 0.12, FinMem −0.19); recommends evaluation across regimes, against simple benchmarks, with costs reported — [Li, Kim, Cucuringu & Ma, arXiv 2505.07078v5, KDD 2026](https://arxiv.org/html/2505.07078v5)
- Gençay: LLM-discovered strategies all rejected under trial-count deflation; the same instruments certified passive benchmarks, i.e. an honest framework must be able to say "yes" to something as well as "no" — [arXiv 2608.27734](https://arxiv.org/abs/2608.27734)
- Dehkordi et al.: commercial LLM readings of news correlate with the overnight move (IC 0.074-0.077) but not the tradable move after the open; no pre-registered strategy survives costs + DSR; strategies benchmarked against 100 random-signal placebo books on the same events; selective prediction (abstaining) trades coverage for accuracy — [arXiv 2611.03985](https://arxiv.org/abs/2611.03985)
- Selective-classification framing (coverage vs risk): Geifman & El-Yaniv 2017, cited in [arXiv 2611.03985](https://arxiv.org/abs/2611.03985)

### Inferences (concrete design)
- **Decomposition of the current score.** With weight w_i ∈ [0,1] (0 = skip, 1 = full size) over n setups and ignoring the small LLM cost term: Σ(w_i − 1)·r_i = n·(w̄ − 1)·r̄ + n·Cov(w, r). The first term (coverage effect) is what a blanket veto earns when r̄ < 0 — 214/216 skips earns ≈ −(214/216)·Σr. Only the second term (selection effect, Cov(w, r)) measures skill. Report both, and only the selection effect can count toward promotion.
- **Baselines to report, all on the same setups and days:**
  1. Random veto at the LLM's realised rate, drawn within each day (permutation null) — the skill test. p-value from ≥ 2,000 draws.
  2. The ML model's own rule at the same coverage (take the LLM's number of takes per day, chosen by model score) — tests whether the LLM adds anything beyond the existing model; the LLM must beat this to justify its cost and latency.
  3. "No trading" (all zero) — the absolute floor; an LLM-filtered book that is still negative should never be promoted even if it beats (1) and (2).
  4. "Take everything" — kept only as context, never as the benchmark for skill.
- **Minimum coverage / information requirement.** Skill cannot be estimated from 2 takes. Require the LLM to take at least a pre-registered minimum (e.g. ≥ 30 takes and ≥ 10 distinct days) before its selection effect is evaluated; alternatively elicit a probability or a 0-100 confidence per setup rather than a binary take/skip, and score it with ranking metrics (per-day AUC/IC vs R_net) plus a proper scoring rule (Brier/log loss vs outcome), which a constant "skip" answer cannot game because a constant has zero ranking power (AUC 0.5) and no resolution.
- **Forced-ranking protocol.** Ask the LLM to rank the day's setups (or pick its best k with k fixed in advance, e.g. k = the model's daily take count). This removes the rate choice entirely, so the test is purely selection skill and directly comparable to baseline (2).
- **Promotion criteria that a blanket veto cannot pass:** (a) selection effect > 0 with within-day permutation p < 0.05 vs random veto at matched rate; (b) mean net R of LLM-taken trades ≥ that of model-selected trades at the same coverage, with day-bootstrap 90% CI of the difference excluding 0; (c) mean net R of LLM-taken trades > 0 after costs (anytime-valid CS lower bound > 0 in live shadow); (d) minimum takes/days met; (e) all thresholds and sample sizes pre-registered and the number of prompt/model variants tried logged as trials (deflate as in Section 2). A policy that vetoes everything fails (a), (c) and (d) automatically.
- **Calibration of the veto role.** If the LLM is to be a veto layer on top of the model, its authority should be capped by evidence: e.g. it can only reduce size by ≤ 50% until (a)-(d) hold, mirroring FINSABER's finding that LLM agents are systematically over-cautious in benign regimes.
- The fact that every setup loses is itself the key finding of the shadow test; it should feed back to the generators/costs, not to LLM authority.

### Gaps
- No paper found that specifically measures LLM "veto rate" in a trade-filter role or proposes a benchmark for it; the decomposition and baselines above are derived from standard selective-prediction and permutation-test reasoning, not from a published LLM-filter study.

## 7. Data: longer free intraday history for NSE stocks; can daily-bar features substitute?

### Takeaway
Groww's Trade API serves 5-minute candles for NSE equities and indices back to 2020 (30 days per request), which removes the 60-day bottleneck if the account has API access; Zerodha Kite Connect also has minute history (paid add-on, 60 days per request). Independently, start archiving your own 5-minute bars and every generated setup (with features at decision time) daily, so the training set grows permanently.

### Cited Findings
- Groww Trade API backtesting/historical candles: intervals 1, 2, 3, 5, 10, 15, 30 min, 1h, 4h, 1d, 1w, 1M; maximum duration per request 30 days for 1-5 minute candles, 90 days for 10-30 minute, 180 days for 1h+; "Data of Equities, Indices and FNO instruments are available from 2020"; rate limits and fees not stated on that page — [Groww API docs: Backtesting](https://groww.in/trade-api/docs/python-sdk/backtesting)
- Groww's older historical-range endpoint is deprecated in favour of GET https://api.groww.in/v1/historical/candles with a candle_interval parameter — [Groww API docs: Historical data](https://groww.in/trade-api/docs/curl/historical-data)
- Zerodha Kite Connect historical API: minute candles available "from 2015 onwards, subject to instrument availability" (staff, forum), 60 days per request for minute data, 2,000 days for daily; historical data is a paid add-on to Kite Connect; forum posts 2019-2023 may be out of date — [Kite forum](https://kite.trade/forum/discussion/comment/53245/); [Kite forum on per-request limits](https://kite.trade/forum/discussion/9129/how-many-past-days-historical-data-can-be-fetched-for-minute-candle)
- Other broker APIs with historical candle endpoints exist (Fyers, HDFC Sky) with their own limits — [Fyers historical data docs](https://fyers.in/api-docs/v3/api/market-data/historical-data/); [HDFC Sky blog](https://hdfcsky.com/blogs/trading-strategies/historical-candle-data-intervals-limits-hdfc-sky-api)

### Inferences
- Priority 1: if the project already uses Groww, backfill 5-minute bars for the universe + Nifty from 2020 in 30-day chunks into the DB, then regenerate setups and labels with the same rule generators over ~6 years. That turns ~50 days into ~1,400 days and makes every evaluation in Sections 2 and 5 meaningfully powered (days are the unit of evidence). Respect rate limits (unspecified; throttle and checkpoint).
- Priority 2 (zero-cost, regardless of broker): archive each day's 5-minute bars and the full setup ledger (features as computed at decision time, not recomputed later) so future training is point-in-time faithful; this also prevents the leakage class Gençay shows DSR cannot catch.
- NSE bhavcopy is end-of-day only; it cannot replace intraday bars but is a free source of long daily history (OHLC, volume, delivery) for daily-bar features.
- Daily-bar features can complement but not substitute: features like prior-day high/low distance, multi-day returns, daily ATR %, gap size, and relative volume vs 20-day average come from daily bars and are available for years, but the label and the intraday state features (VWAP distance, opening-range position, time-of-day relative volume) require intraday bars. Longer daily history helps feature *normalisation* (e.g. percentile of today's ATR vs the stock's 1-year distribution), not the number of labelled setups.
- Check survivorship: backfilling only today's universe overstates past performance if names were added after rallies; use a fixed rule (e.g. Nifty 100 membership as of each date) where possible.

### Gaps
- Groww's API access conditions, fees and rate limits for historical candles were not confirmed; actual availability of 5-minute bars for all NSE cash equities back to 2020 should be spot-checked.
- Current Kite Connect historical add-on pricing was not confirmed.
- No free official NSE intraday archive was found.

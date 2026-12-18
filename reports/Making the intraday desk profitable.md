# Fix the yardstick, then hunt for edge

Thunderbot's intraday desk will not become profitable by tuning what it already has. Across 934 setups in its own journal, the four rule generators earned **-0.04R before costs**. The desk pays about **0.29R a trade** in charges and assumed slippage, so a signal with no edge becomes a steady loss of -0.33R. No filter, exit rule, scoring model or LLM placed on top can pick a profit out of setups that, taken together, make none. Four changes give it a realistic chance, in this order. First, repair the yardsticks. The LLM gate as written rewards a model for vetoing everything, and in a simulation built on the journal's own outcome mix it promotes a blanket "skip" in 9 runs out of 10. Filters and training windows chosen on 18-60 days have already failed out of sample. Second, replace Yahoo's 60 days of 5-minute bars with Groww's history back to 2020. That turns about 60 test days into about 1,400 and settles within weeks whether any generator has gross edge. Third, cut the cost of a trade from 0.29R to about 0.1-0.2R with wider ATR-based stops, more notional per trade, slippage that is measured rather than assumed, a later exit and fewer trades. Fourth, look for gross edge where the evidence puts it: the day's "stocks in play" chosen by relative volume from about 200 F&O stocks, fades of very large opening gaps, trades with the index held into the last half-hour, and, beyond intraday, the price drift after quarterly results held for 5-20 days. All of that evidence is thin: much of it comes from practitioners or US markets, and the academic intraday effects are worth 2-6 bps a day against a hurdle of about 23 bps a trade. The honest expectation is that most of these ideas will fail. The plan is built so that they fail cheaply, on historical data in weeks, not on paper over months.

## Zero gross edge and 0.29R of cost explain the whole loss

The starting point is the desk's own journal in Supabase, covering 13 November to 17 December 2026. These are Thunderbot's measurements, not published figures.

| Thunderbot journal, 13 Nov – 17 Dec 2026 | Value |
|---|---|
| Live trading days / setups / paper trades | 18 / 934 / 62 |
| Paper P&L on the 62 trades | +Rs 134 (gross Rs 3,410, charges Rs 3,276: costs took 96% of gross) |
| All 934 setups, followed to stop, target or 15:05 | -0.04R gross, -0.33R net (cost about 0.29R) |
| How setups ended | 15:05 time exit 69%, stop 26%, target (~2R) 5% |
| Net R by setup type | EMA pullback -0.38, VWAP reversion -0.31, ORB -0.30, momentum burst -0.25 |
| Scoring model | live forward AUC 0.54; best-scored 30% -0.24R vs -0.33R for all |
| With / against the Nifty's direction that day | live -0.27R / -0.43R; 40-day backtest -0.13R / -0.37R |
| Filters that collapsed out of sample | high-volatility stocks +0.10R → -0.56R; entries before 10:30 -0.11R → -0.37R |
| Exit-rule grid (120 rules) | none profitable out of sample; best (stop ≥ 2%) -0.18R |
| Training window | 8-12 days AUC 0.59-0.60 vs 25 days 0.57 on a 15-day holdout |
| LLM in shadow (216 setups asked) | 214 skip, 2 errors; gate scoring never ran until two migrations were applied |

The arithmetic follows directly from these numbers. Stops sit at least 0.8% from entry, so 1R is at least 80 bps of the position. A gross result of -0.04R is therefore about **minus 3 bps of notional a trade**. Breaking even needs about **+0.29R, or roughly 23 bps of gross edge per trade**: about 13 bps of Groww's explicit charges on a Rs 50,000 position plus 10 bps of assumed slippage (own arithmetic from the [Groww stocks pricing page](https://groww.in/pricing/stocks)). The setups are about 26 bps short of that. Every other result in the table follows from this gap.

The exit mix shows what the desk is really trading. Seven setups in ten end at 15:05 without touching their stop or their target, so the stop and target rarely decide the result. What decides it is where the stock is at 15:05 relative to the entry price. Each setup is in effect a bet on the rest of the day's drift. That drift has been unfavourable to long positions. A practitioner study of the Nifty 50 from March 2015 to March 2026 found overnight returns compounding at about **18.3% a year while the open-to-close leg lost about 55% cumulatively**, with intraday returns negative in 9 of 11 years ([Substack](https://theschrodingercat.substack.com/p/the-market-gives-during-the-night)). That source is low-confidence, but an earlier practitioner study of 2011-2020 found the same pattern ([LinkedIn](https://www.linkedin.com/pulse/overnight-vs-intraday-returns-indian-equity-markets-praveen-kumar)). A desk that lives entirely between the open and the close starts from a drift that is zero or negative.

The exit grid tells the same story from another side. Its best rule, a stop of at least 2%, lost -0.18R. At that stop width the cost of a trade at Rs 1 lakh of capital with 5 bps slippage is about 0.16R (own arithmetic, interpolated from the cost table in the next section), which leaves the gross close to zero. So the grid traced the cost curve, losing less where trading is cheaper in R. It did not find an exit that captures anything.

The **+Rs 134 paper profit** is noise. It works out to Rs 55 of gross gain against Rs 53 of charges per trade. A QuantInsti analysis of opening-range breakouts estimates that detecting an edge of 0.13R takes about **1,100 trades** ([QuantInsti](https://www.quantinsti.com/articles/opening-range-breakout-strategy/)), and 62 trades over 18 days cannot tell +0.1R from -0.1R.

The model does rank setups slightly: its best 30% lose 0.09R less than the average. But they still lose -0.24R net, about +0.05R gross. That is the expected limit of meta-labelling, where a secondary model decides which of a primary rule's signals to take. The approach raises the precision of a primary signal that already has edge. Practitioners warn that sizing trades well with a meta-model "is as difficult as having a model generating the right signals" ([QuantConnect forum](https://www.quantconnect.com/forum/discussion/14706/why-meta-labeling-is-not-a-silver-bullet/); [Hudson & Thames](https://hudsonthames.org/meta-labeling-a-toy-example/)).

Only one slice held up in both periods: trades against the Nifty's direction were worse. Assuming similar cost, with-index trades are about **+0.02R gross** and counter-index trades about **-0.14R gross**. That marks where the loss is concentrated. It is not a source of profit.

None of this is unusual. SEBI found that **71% of individual intraday cash traders lost money in FY2022-23**. Their trading costs equalled 57% of their losses, and among those making more than 500 trades a year, 80% lost ([SEBI press release](https://www.sebi.gov.in/media-and-notifications/press-releases/jul-2024/sebi-study-finds-that-7-out-of-10-individual-intraday-traders-in-equity-cash-segment-make-losses_84948.html)). Thunderbot's earlier 39-day backtest of three of the same rule families found profit factors of 0.18-0.40.

## Structure can cut the cost per trade from 0.29R to about 0.1R, but only multiplies an edge

Cost is worth attacking because it is the one part of the equation the desk controls. On Groww, intraday brokerage is min(Rs 20, 0.1%) per order. STT is 0.025% on the sell side, stamp duty 0.003% on buys, the NSE transaction charge 0.00307% (up from 0.00297% on 1 March 2026), and GST is 18% on brokerage and fees ([Groww pricing](https://groww.in/pricing/stocks); [NSE circular FA73061](https://nsearchives.nseindia.com/content/circulars/FA73061.pdf)). The statutory part has a floor of about 3.4 bps a round trip. Everything above that is the flat Rs 40 of brokerage spread over the position.

Cost in R is therefore roughly (fixed rupee fees ÷ R) + (percentage costs ÷ stop distance). It falls in two ways: when the stop widens, and when the account is big enough that a 0.5% risk buys a large position. At Rs 1 lakh, the desk's 50%-of-capital cap on intraday notional already binds at a 0.8% stop. The position stops at Rs 50,000 and only Rs 400 is actually risked.

| Cost per trade in R (own arithmetic from Groww's schedule; 0.5% of capital risked) | Stop 0.8% | Stop 1.5% | Stop 3.0% |
|---|---|---|---|
| Rs 1 lakh, 5 bps slippage per leg | 0.29R | 0.19R | 0.12R |
| Rs 1 lakh, 2 bps slippage per leg | 0.21R | 0.15R | 0.10R |
| Rs 5 lakh, 5 bps / 2 bps | 0.19R / 0.12R | 0.11R / 0.07R | 0.06R / 0.04R |
| Rs 20 lakh, 5 bps / 2 bps | 0.18R / 0.10R | 0.10R / 0.06R | 0.05R / 0.03R |

The slippage assumption is the largest single input, and it has never been measured. NSE puts the impact cost of the whole Nifty 50 basket at **0.02% for a Rs 50 lakh portfolio**, measured from the mid-price ([NSE Nifty 50 page](https://www.nseindia.com/static/products-services/indices-nifty50-index)). A Rs 25,000-2 lakh marketable order in a Nifty 50 name should pay about 1-3 bps a leg in normal hours. The 5 bps the desk assumes is conservative for entries. It is closer to right for stop-market exits and for the first and last 15 minutes, when Nifty volatility, and with it spreads, is highest ([MPRA 89689](https://mpra.ub.uni-muenchen.de/89689/1/MPRA_paper_89689.pdf)). Lowering the assumption to 2 bps would move the headline from -0.33R to about -0.25R. It should not be lowered on paper until a measured touch-to-fill gap supports it.

Passive limit orders save the half-spread. The US literature finds that their fills are skewed toward losers (adverse selection) and their non-fills toward winners. An Oxford latency study found that a failure to fill is followed by positive short-term returns ([Oxford ORA](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76/files/rs4655j600)). Marketable limit orders, priced a tick or two through the touch, cap the worst case without losing fills.

Other routes save little. Zerodha's intraday brokerage is the same as Groww's above about Rs 67,000 of notional ([Zerodha charges](https://zerodha.com/charges)). Futures stopped being cheaper when Budget 2026 raised futures STT from 0.02% to 0.05% ([Business Standard](https://www.business-standard.com/markets/news/markets-fm-hikes-stt-on-fo-trades-surprise-move-126020100888_1.html)). A Nifty lot is also sized at Rs 15-20 lakh by SEBI design, which is far too large for 0.5% risk on an account under about Rs 20 lakh ([Zerodha Z-Connect](https://zerodha.com/z-connect/business-updates/sebis-new-rules-for-index-derivatives-heres-whats-changing)).

Groww's API can already do what a lower-cost MIS desk needs. It accepts SL and SL-M orders, and its OCO orders place a stop and a target together to exit an MIS position ([Groww Trade API smart orders](https://groww.in/trade-api/docs/python-sdk/smart-orders)).

Holding period matters as much as stop width. Moves grow roughly with the square root of time, while cost per round trip is fixed. The table is a rough model (own arithmetic, not measured data). It assumes India VIX of about 15, near its December 2026 level ([HDFC Sky](https://hdfcsky.com/news/india-vix-rises-1-08percent-to-15-01-as-inflation-concerns-and-sectoral-selling-drive-volatility-dec-14-2026)), and a single-stock volatility of 1.4-1.9 times the index, which is an assumption.

| Horizon | Typical 1σ move | Product | Move ÷ cost at Rs 50k | Move ÷ cost at Rs 2 lakh |
|---|---|---|---|---|
| 1 hour intraday | 0.5-0.7% | MIS | 3-4x | 5-7x |
| Open to close | 1.3-1.8% | MIS | 8-10x | 13-18x |
| One night (BTST) | 1.3-1.8% | CNC | 3-4.5x | 4-6x |
| 5-10 day swing | 2.9-5.7% | CNC | 7-14x | 10-19x |

Two things follow. A full-session hold and a 5-10 day swing are the cost-efficient horizons, while scalps and BTST are the worst; BTST pays full delivery STT for a one-day move. And because 69% of setups already run to the time exit, the desk is already a full-session bet in practice. Its fixed 15:05 exit cuts off the last 25 minutes, which is where the literature locates the few intraday effects that exist (next section). Groww charges Rs 50 plus GST for positions still open at 3:20 PM ([Groww help](https://groww.in/help/stocks,-f&o,-ipo-&-mtf/sx-pricing/what-are-intraday-charges)), so a 15:15 flatten time is the practical limit.

The caution belongs here. At zero cost a -0.04R signal still loses. Cost reduction can roughly halve the hurdle, but it pays only once something earns a gross profit.

## Documented intraday edge lives in stocks in play, big gaps and results days, not in a fixed list of 24 names

The academic intraday effects are real but small:

- **Market intraday momentum** (the first half-hour predicts the last half-hour) earned about **6.3% a year** from one SPY trade a day, a few bps per trade, before costs ([Alpha Architect on Gao, Han, Li & Zhou](https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/)). It is strongest on volatile, high-volume days. Across 60+ futures markets it appears only when options dealers are short gamma, meaning their hedging buys into rises and sells into falls ([Baltussen, Da, Lammers & Martens](https://pure.eur.nl/en/publications/hedging-demand-and-market-intraday-momentum/)). In Asia–Pacific it is "not as pervasive" as in the US ([Limkriangkrai et al.](https://researchmgt.monash.edu/ws/files/519509174/494419119_oa.pdf)). No peer-reviewed Indian estimate was found.
- **End-of-day reversal** (stocks that fell during the day bounce in the last 30 minutes) is robust in US data back to 1993, but it is worth only **3.6-5.8 bps a day** on a long-short portfolio. Its authors concede it "might not be exploitable by many investors after accounting for transaction costs" ([Baltussen, Da & Soebhag](https://www3.nd.edu/~zda/EOD.pdf)).

Both are an order of magnitude below a 23 bps hurdle. They can justify filters, never a strategy on their own. Market momentum is the plausible mechanism behind the desk's one robust slice: the index's direction tends to persist on active days, so fading it costs money. That makes "with the index only" a hard rule worth adopting. Together with the move to a 15:15 exit, it lets with-index trades collect any late-day persistence.

**Opening-range breakout works only after a selection step the desk does not have.** Zarattini, Barbon and Aziz report about 41.6% a year net of US commissions, Sharpe 2.81, from a 5-minute ORB. But they trade only the **top 20 "stocks in play"** each day out of 7,000+ US names, those whose opening-range volume is at least double normal, usually because of company news. They use a stop at 10% of ATR and hold to the close ([CXO Advisory](https://www.cxoadvisory.com/individual-investing/intraday-trading-of-overactive-stocks-via-opening-range-breakout/)). A QuantConnect replication confirmed the importance of selection: shorter ranges and bigger universes did better, and hard-coding mega-caps hurt ([QuantConnect](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/p1)). Plain ORB on liquid index products made **+0.131R gross but +0.002R net** in an independent 2026 replication ([QuantInsti](https://www.quantinsti.com/articles/opening-range-breakout-strategy/)). That matches the desk's ORB result: on 24 fixed large caps, roughly zero gross.

The closest Indian translation: at 09:20, scan the roughly 200 F&O stocks for 5-minute volume against the same window over the past 14 days, take the top 3-5, and run ORB with an ATR stop held to 15:15. No Indian replication exists. Indian costs are also proportionally far above $0.0035 a share. That rules out copying the US stop: 10% of ATR on a stock with a 1.5% daily ATR is a 0.15% stop, against which a 23 bps round trip costs about 1.5R. An Indian version needs stops near a full ATR, and that changes the strategy.

**Very large opening gaps fade on NSE, and this is the one family with reported gross moves above the hurdle.** A practitioner study of NSE F&O stocks covered 11,212 gap days and charged a 0.20% round trip. It found small gaps uninformative and 1-3% gaps continuing by only +0.12-0.40%, too little to survive slippage. Past 3%, gaps "reliably went the wrong way": gap-ups over 5% averaged -0.87% from the open, and **79% of gap-downs over 5% closed above the open**, with an average fade of 1.85% ([Strota](https://strota.in/stories/big-gaps-don-t-sustain-indian-stocks-that-open-far-from-the-last-close-506841)). Zerodha Varsity's 2026 study of 500 stocks found slightly more than half of 2%+ gaps reversing by the close, and only about **20% of large-cap gaps filling completely** ([Zerodha Varsity](https://zerodhavarsity.substack.com/p/how-traders-find-stocks-worth-watching)). Both are practitioner-grade, the buckets are thin (some as small as 33 events), and gaps of 3% or more are rare in Nifty 50 names. Only the wider F&O universe gives a usable trade count.

**Expiry days add volatility, not drift.** Indian studies find higher volatility in the last half-hour of expiry day, especially in stocks with single-stock futures ([IIMA working paper](https://iima.ac.in/sites/default/files/rnpfiles/19191060542012-11-03.pdf)), and no directional effect on the Nifty ([EconWPA](https://econwpa.ub.uni-muenchen.de/econ-wp/fin/papers/0411/0411035.pdf)). For a stop-and-target desk that is noise without edge, so expiry afternoons are better skipped.

The market's close has also changed. NSE's closing auction for F&O stocks changes what "the last half-hour" means and moves the MIS square-off time. Sources conflict on its start date: Zerodha gives 7 December 2026 with an MIS cut-off of 15:25, and Dhan gives 3 August 2026 ([Zerodha support](https://support.zerodha.com/category/trading-and-markets/trading-faqs/general/articles/closing-auction-session); [Dhan](https://dhan.co/blog/stock-market/how-is-closing-price-calculated-after-cas.md)). Any late-day test needs the exchange circular checked, and it should not mix data from before and after the change.

**The best-documented short-horizon pattern is not intraday at all.** In India, the top decile of earnings surprise beat the bottom decile by about **6% over the 64 days after results** (2002-2017, whole market) ([Theoretical Economics Letters 2018](https://www.scirp.org/pdf/tel_2018102515432009.pdf)). The large-cap evidence is weaker: a study of 67 large caps found returns concentrated before announcements ([Cogent Economics & Finance](https://ideas.repec.org/a/taf/oaefxx/v9y2021i1p1898112.html)).

A free version needs no analyst forecasts. It uses the earnings-announcement return: the stock's move against the Nifty from the close before results to the close after. Buy the top bucket, enter at the close, and hold 10-20 days as delivery, where a 3% stop costs about 0.12-0.23R. That yields about 60-80 signals in a Nifty 100 results season, enough to paper-test within a single season. Entering at the close also collects the overnight return.

Three ideas are ruled out:

- **Nightly BTST.** The Nifty's overnight premium averages only about 7 bps a night (own arithmetic from the 18.3% CAGR above), against 25-30 bps of delivery cost.
- **Short-term reversal in large caps.** The one Indian study puts it in low-turnover stocks and finds momentum among high-turnover names such as the Nifty 50 ([Pacific-Basin Finance Journal 2023](https://www.sciencedirect.com/science/article/abs/pii/S0927538X23002640)).
- **Stock-level RSI(2).** It lost 15-17 points a year against an equal-weight benchmark across 40 US large caps at 5 bps a side ([Tickfloor](https://tickfloor.com/research/claims/rsi2-mean-reversion)).

## Eighteen days are eighteen observations; six years of Groww bars change that

The desk's evaluation problem is statistical power, not method. Setups on the same day share the Nifty's move, so their outcomes are correlated, and the **day, not the setup, is the unit of independent evidence**. The live record is about 18 observations, and the whole history about 60.

At that size, the AUC improvement from an 8-12 day training window (0.59-0.60 against 0.57) is within noise. For about 2,000 independent rows at AUC 0.57 the standard error is about 0.013, and day-clustering widens it. The comparison is also a choice among window lengths made on the same data. The high-volatility and before-10:30 filters show what happens next. They looked good in sample and collapsed live, the same pattern as an Indian study of 74 Nifty rules: the best in-sample Nifty Bank rule's Sharpe fell from 1.08 to 0.37 out of sample, and 1,000 random rules produced an in-sample Sharpe of 1.17 ([Yadav & Shewale, IRE Journals 2026](https://www.irejournals.com/formatedpaper/1725814.pdf)).

**More data is the single biggest lever.** Groww's Trade API serves 5-minute candles for NSE equities and indices "from 2020", 30 days per request ([Groww API docs: backtesting](https://groww.in/trade-api/docs/python-sdk/backtesting)). Historical candles need the paid tier, about Rs 499 a month ([Groww blog](https://groww.in/blog/api-trading-on-groww)), and one month is enough to backfill everything. `worker/thunderbot/data.py` already contains a Groww candle source that respects the per-request window.

Re-running the four generators and the label code in `ai/dataset.py` over about 1,400 days answers the central question with real power: does any generator, in any pre-registered slice, have gross edge above 0.29R? The backfill should be stored in Supabase. From now on, every day's bars and every setup's features should also be archived as computed at decision time, so that training stays point-in-time and cannot leak future information. A 2026 study showed why that matters: a deliberately leaky look-ahead strategy with a Sharpe of 35 *passed* both the deflated Sharpe ratio and the probability-of-overfitting tests ([Gençay, arXiv 2608.27734](https://arxiv.org/abs/2608.27734)). Leakage has to be designed out; statistics will not catch it.

Thunderbot already has the right statistical tools and should make them the headline:

- `stats/confseq.py` implements Waudby-Smith and Ramdas' confidence sequence, which stays valid however often the result is checked ([arXiv 2010.09686](https://arxiv.org/pdf/2010.09686.pdf)).
- `stats/overfit.py` implements the deflated Sharpe ratio (DSR) and the probability of backtest overfitting (PBO).

What is missing is the discipline around them:

- **A trial ledger in the database.** Every training window, threshold, exit rule and filter evaluated adds to the trial count that DSR deflates by. The 120-rule exit grid alone counts as 120 trials.
- **The right headline metric.** Report the mean net R of the top-k setups, not AUC, with intervals from resampling whole days ([Politis & Romano](https://doi.org/10.1080/01621459.1994.10476870)).
- **The right null.** Each day, choose the same number of setups the model chose, at random, about 2,000 times. This preserves that day's market move and isolates ranking skill.

A study that frozen-hashed its analysis plan, selected only on validation data and deflated by its 545 logged trials found that no strategy survived. It also benchmarked every strategy against 100 random-signal books on the same events, and none beat the 95th percentile of its placebo even before costs ([Dehkordi et al., arXiv 2611.03985](https://arxiv.org/abs/2611.03985)). That is the bar: the desk's evaluation should be able to say "no" convincingly, and say "yes" only when a lower bound clears zero after costs.

Combinatorial purged cross-validation (CPCV), which tests on many combinations of held-out day blocks, showed a lower probability of overfitting than walk-forward testing in a controlled comparison ([Arian et al., 2024](https://www.scribd.com/document/725401650/SSRN-id4778909)). It is a good diagnostic: group by day, use 10 groups and 2 test groups, which gives 45 splits. But it trains on days after the test block, so walk-forward should remain the deployment-faithful estimate.

The model itself needs modest changes, and only after the backfill; on 60 days each one is just another trial.

- **Regularise for day-correlated, noisy rows.** Require at least 50-100 samples per leaf and sample training rows by whole days.
- **Normalise features across stocks.** Rank or z-score each feature across the universe at each bar, so one model carries across volatility regimes.
- **Weight recent days by decay, not a hard window.** Replace the hard 8-12 day window with weights that halve every 5, 10 or 20 days, or never, chosen walk-forward from that fixed grid. Recency weighting is supported in the concept-drift literature but untested on intraday setups ([arXiv 2201.04038](https://arxiv.org/pdf/2201.04038)).
- **Constrain features whose direction is known in advance.** Monotone constraints suit only those, such as reward-to-risk ([arXiv 2011.00986](https://arxiv.org/abs/2011.00986)).
- **Treat market regime as features.** Add the Nifty's absolute move since the open against its ATR, and whether it has broken its opening range, rather than splitting into separate trend-day and range-day models that would train on a few hundred rows.
- **Test a regression on net R.** A regression on net R clipped to the stop and target could replace the binary win label, since the desk's objective is average R. A +0.1R winner and a +3R winner currently carry the same label. It counts as one more trial.
- **Size from the score's rank.** Map the score to its percentile in the training window, and size to zero below the score band where walk-forward net R is at or under zero ([Meyer, Barziy & Joubert, via Wikipedia](https://en.wikipedia.org/wiki/Meta-Labeling)). That is what Strict mode already does.

Strict mode taking no trades is the correct output, not a fault. Learning mode's 62 paper trades add almost nothing that the 934 followed setups do not already record. A bigger model would add only overfitting: the desk's notes already say a larger one scored worse than chance. Deep-learning order-book models "exhibit a significant performance drop when exposed to new data" ([LOBCAST](https://arxiv.org/abs/2308.01915)).

## The LLM's score pays it for saying no, and would promote a model that never trades

The shadow score for an LLM role is `delta = (w - 1) × R_net - cost` (`harness/gates.py`), where w is the share of normal size the LLM asked for. It can be split in two. Summed over n setups, Σ(w_i − 1)·r_i = n·(w̄ − 1)·r̄ + n·Cov(w, r).

- **The first term is a coverage effect.** It is what a blanket veto earns whenever the average setup loses. With 214 skips out of 216 and an average setup of -0.33R, the LLM scores about **+0.33R per setup** without showing any skill.
- **Only the second term measures selection.** It asks whether the LLM vetoed the worse setups more often.

The gate promotes a role to "active" once 100 setups are scored and the lower confidence bound is above zero. A simulation used the gate's own code and synthetic outcomes matching the journal's mix: 26% stops near -1.3R, 5% targets near +1.7R, the rest time exits averaging about -0.12R. A "skip everything" policy reached promotion in **181 of 200 runs, after a median of 156 setups** (own calculation). The LLM has been asked 216 times. Now that the missing migrations are applied, the gate is on course to label a blanket veto "Proven". That would cost no money, since a promoted veto only stops trades, but it would put a false claim on the dashboard.

The over-veto is also predictable from the prompt. `roles/trader.md` shows the LLM the model's `track_record`, whose verdict says that no score level has been profitable, and tells it to "weigh it honestly". Skipping is the rational answer to that input. The published evidence points the same way: across 20 years of bias-controlled backtests, LLM agents were "too conservative in bull markets and too aggressive in bear markets", and FinAgent "became highly conservative in low-volatility environments" ([FINSABER, arXiv 2505.07078](https://arxiv.org/html/2505.07078v5)).

The fix is small and should come first.

1. **Score the selection effect alone.** Replace (w − 1) with (w − w̄_d), where w̄_d is the role's average weight on day d, computed when the day's outcomes are scored. A constant answer, whether always skip or always take, then scores exactly zero. Only ranking within a day earns credit.
2. **Require a minimum number of takes.** Set it in advance, say 30 takes on 10 distinct days, before any verdict, so a role that almost never says "take" cannot be judged on two trades.
3. **Report three baselines.** The baselines are a random veto at the same rate within each day, the scoring model's own choice at the same number of takes, and no trading at all.
4. **Promote only when all of these hold:**
   - the selection effect beats the random veto with p below 0.05;
   - the LLM's takes beat the model's at matched coverage, with a day-resampled interval that excludes zero;
   - the LLM's takes are themselves profitable after costs, on a confidence-sequence lower bound.

   A blanket veto fails all three by construction.
5. **Ask for a ranking, not a verdict.** At day end, have the LLM rank the day's setups, or give each a 0-100 score, and judge it by per-day rank correlation with net R. A constant answer has no ranking power, so it cannot game this measure. Drop the track record from the prompt, or show it only after the LLM has ranked.

Even fixed, the LLM is unlikely to add measurable edge in this role. Commercial LLM readings of news correlated with the overnight move but not with the tradable move after the open ([Dehkordi et al.](https://arxiv.org/abs/2611.03985)). LLM-discovered strategies were all rejected once deflated by trial count ([Gençay](https://arxiv.org/abs/2608.27734)). Model quality as measured by LMArena correlated only 0.054 with live US trading returns ([LiveTradeBench](https://arxiv.org/html/2511.03628v1)). LLMs also forecast well only before their training cutoff: GPT-4o's error on S&P 500 levels rose from 0.61% before its cutoff to 16.87% after ([Lopez-Lira, Tang & Zhu](https://arxiv.org/html/2504.14765v2)). So no backtest that asks today's LLM about past Indian setups can be trusted. Only the forward shadow log counts.

The LLM's defensible jobs are reading, explaining and journalling: the end-of-day review, now within Groq's 7,000 input-tokens-per-minute limit, and, if the results-drift test goes ahead, turning NSE results filings into dated facts for a deterministic rule. Its authority should stay capped at shrink or veto, and it should never originate a trade ([TradeTrap, arXiv 2512.02261](https://arxiv.org/abs/2512.02261v1)).

## What to change, in order

Each item says where it lives, why, and what result on history or paper would confirm or refute it. Thresholds should be written into the trial ledger *before* each test runs.

| # | Change (where) | Evidence for it | Confirms | Refutes |
|---|---|---|---|---|
| 1 | **Score LLM roles on within-day selection:** (w − w̄_day)·R, a minimum of 30 takes on 10 days, and promotion only against the random-veto and model-at-matched-coverage baselines (`harness/gates.py`, `gates.toml`) | Blanket skip earns +0.33R under the current formula and passed the gate in 181/200 simulations | Re-scoring the 216 logged decisions gives about 0 for the veto pattern; the gate shows "too few takes" | Any constant policy still scores above 0 |
| 2 | **Ask the LLM to rank or score 0-100, not take or skip;** hide the track record until after it ranks (`roles/trader.md`, `llm/trader.py`) | Track record says nothing was profitable, so skip is rational; FINSABER over-caution | Per-day rank correlation with net R above 0 with a CS lower bound above 0 after 30+ days; beats the model at matched k | Correlation near 0 after 30 days: drop the LLM from the trade path and keep it for the review |
| 3 | **Evaluation harness:** trial ledger table; top-k mean net R with day-bootstrap CI; within-day permutation p-value; PBO via `stats/overfit.py` on every sweep; AUC demoted to a diagnostic (`ai/train.py`, report) | Collapsed filters; Yadav & Shewale; Dehkordi placebo books; Gençay | Re-run on the 40-day backtest: the high-volatility and before-10:30 filters show PBO ≥ 0.5, so the tool would have caught them | The tool certifies a random-signal placebo (then it is miscalibrated) |
| 4 | **Backfill Groww 5-minute bars from 2020** for the universe and the Nifty; archive daily bars and decision-time features from now on (`data.py`, new backfill job, Supabase) | The 60-day limit is the binding constraint; Groww serves 5-minute bars from 2020 | Any generator × pre-registered slice with gross ≥ +0.3R and a day-bootstrap lower bound above the cost line in 2020-24 that holds in 2025-26 | All four generators gross ≤ 0 over about 1,400 days: retire them and stop tuning |
| 5 | **Measure slippage:** log the quote at signal and at simulated fill (needs Groww live quotes); keep 5 bps until measured (`broker/paper.py`, `ai/runner.py`) | NSE impact cost 0.02% suggests 1-3 bps for entries; stops and the open are worse | Median touch-to-fill of 2-3 bps on entries: cost falls to about 0.21R at today's size | Over 5 bps: costs are worse than modelled; raise the assumption |
| 6 | **Hard rule: trade only in the Nifty's direction so far that day** (`strategy/ai.py` or the risk manager) | Held in both samples: -0.43R vs -0.27R live, -0.37R vs -0.13R backtest; market intraday momentum | Counter-index gross below with-index gross in every year of the backfill | The gap vanishes in the backfill |
| 7 | **Cut cost per R:** minimum stop 1.5% or 1-1.5× daily ATR; at most 1-3 trades a day; marketable-limit entries; revisit the 50% notional cap so risk is not silently Rs 400 (`DEFAULT_MIN_STOP_PCT`, risk limits) | Cost table: 0.29R → 0.15-0.19R at Rs 1 lakh, about 0.1R at Rs 5 lakh; SEBI's high-frequency losers | On the backfill, net R improves by about the cost saved without gross falling | Gross falls as much as the cost saved (the edge was all in tight stops) |
| 8 | **Flatten at 15:15, not 15:05; skip expiry afternoons** (`config.py` `flatten_at`, entry window) | 69% already exit on time; late-day momentum and reversal live in the last 30 minutes; Groww's 15:20 penalty; expiry adds volatility only | With-index trades' gross rises by a measurable amount on the backfill; check data before and after the closing auction separately | No change, or worse once the closing auction began |
| 9 | **New generator: stocks in play.** Scan about 200 F&O stocks at 09:20 by 5-minute relative volume against the same window over 14 days; top 3-5; ORB with an ATR stop held to 15:15 (`strategy/`, universe config) | Zarattini et al.; QuantConnect; plain ORB on large caps is about 0 net | Backfill: pre-registered rule net above 0 with DSR ≥ 0.95 given the trial count; then 30+ paper days with a positive CS lower bound | Net ≤ 0 on the backfill: do not paper-trade it |
| 10 | **New generator: fade 3%+ opening gaps** in F&O stocks, entering after 5-15 minutes, held to 15:15 | Strota: 79% of 5%+ gap-downs closed above the open; 0.5-1.85% fades | Backfill: average fade ≥ 0.5% net of costs, and sign stable by year | Fades under 0.3% or a sign flip after 2024 |
| 11 | **Model hygiene, after #4:** at least 50-100 samples per leaf, day-bagging, cross-sectional ranks, a decay half-life from {5, 10, 20, ∞} days, a clipped-R regression as one trial (`ai/gbm.py`, `ai/train.py`) | Sample-efficiency literature; the 8-12 day result is unproven | Top-k net R uplift over the random null with p < 0.05 across about 1,400 days | Uplift within the placebo band: keep the model as a sizer only, or drop it |
| 12 | **Results-drift swing (CNC), paper signal log:** Nifty 100, top bucket of the earnings-announcement return against the Nifty, enter at the close, hold 10-20 days, 3% stop; NSE filings for dates (a new daily job, not the 5-minute desk) | Indian PEAD about 6% over 64 days; 7-14x move-to-cost at the swing horizon | A historical test net of 35 bps with t > 2 and a positive 2023-26 sub-period; then about 60-80 signals in a results season | Negative or insignificant historically: do not paper-trade it |

What first: items 1-3 cost hours and protect against false conclusions. Item 4 is the decisive experiment. Until it runs, every other change is tested on 18-60 days and can only add noise.

The **decision rule after the backfill** should be written down now. If no pre-registered generator and slice shows a net-of-cost lower bound above zero, with DSR of at least 0.95 at the logged trial count, the intraday desk stays a research instrument with no live capital, and attention goes to items 12 and the ETF plan. A paper-trading period never replaces this test: 30-60 paper days have the power to reject a large loss, not to confirm a small edge.

| Do not | Why |
|---|---|
| Lower the slippage assumption before measuring it | It moves the headline by 0.08R at a keystroke and proves nothing |
| Pick more filters or exits from the existing 18-60 days | The two filters chosen this way collapsed (+0.10R → -0.56R; -0.11R → -0.37R), and the exit grid traced only the cost curve |
| Adopt the 8-12 day training window as a finding | A 0.02-0.03 AUC gap is within noise and was selected on the same data |
| Switch back to Learning mode to "get data" | Every setup is already followed to its outcome; paper trades add no new information |
| Let any LLM role gain authority on the current delta | A blanket veto passes it |
| Backtest the LLM on past setups or news | Its knowledge of the past is memorised, and prompts cannot remove it |
| Call an LLM on every bar | Cost and latency, with no evidence of edge |
| Move to Nifty or stock futures, or options | No cheaper after Budget 2026; lot sizes break 0.5% risk below about Rs 20 lakh; 87.7% of individual F&O traders lost in FY26 ([SEBI FY25-26 study](https://www.sebi.gov.in/sebi_data/attachdocs/aug-2026/1787233506209.pdf)) |
| Add nightly BTST, large-cap weekly reversal or stock RSI(2) | Each loses to delivery costs or runs against the Indian evidence |
| Grow the model (more trees, LSTM, transformers) | More degrees of freedom on the same information |
| Go live on any result below the decision rule | Real fills will be worse than paper, not better |

## Conclusion

The desk's 18 days have already produced their most useful result. The opportunity it was built on, rule-based setups on a fixed list of large caps, has no gross edge in this data. That changes the question from "which filter, model or prompt makes this profitable?" to "is there any population of intraday trades on NSE with a gross edge of about 25 bps that a retail account can reach?" The second question can be answered in weeks with six years of Groww bars and an evaluation that knows how many things it has tried. The likeliest answer is no, or only in rare events (news-driven stocks in play, very large gaps) that a fixed 24-stock list never sees. If so, the move that most improves expected profit is to shift the horizon: results drift and close-entry timing on daily bars, where costs are a smaller share of the move.

The second lesson concerns the AI layers themselves. Both of Thunderbot's learning components, the gradient-boosted scorer and the LLM gate, were scored on yardsticks that a do-nothing policy could pass or that noise could flatter: AUC differences on correlated rows, and a delta that pays for vetoes when everything loses. The gate's confidence sequence is sound. What it averaged was the wrong quantity. Fixing what is measured before changing what is learned is the cheapest improvement available, and the one that makes every later result believable.

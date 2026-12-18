# Short-horizon (overnight to ~10 trading days) systematic strategies on Indian large caps and the Nifty: documented edges after costs (as of December 2026)

Scope note: research pass of about 18 search and fetch calls. Several primary sources were not readable (the ScienceDirect paper and the SSRN abstract returned 403, and the NSE research PDF returned 503), so some findings rest on abstracts or search snippets. Those are flagged. Practitioner sources are labelled "practitioner, lower confidence". Global evidence is labelled "global comparison".

Cost baseline used throughout (cited). Zerodha delivery charges: brokerage Rs 0; STT 0.1% on buy and on sell; NSE transaction charge 0.00307%; SEBI Rs 10 per crore; stamp duty 0.015% on the buy side; GST 18% on (brokerage + SEBI + transaction charges); DP charge Rs 15.34 per scrip on each sell — [Zerodha charges](https://zerodha.com/charges/). On a Rs 1 lakh round trip the statutory part comes to about 0.20% STT + 0.015% stamp + about 0.007% exchange and GST + 0.015% DP, or about 0.24% before spread and slippage. That agrees with the desk's 0.25-0.35% all-in estimate (this sum is my arithmetic from the cited schedule). The DP charge is fixed, so it weighs more on small tickets: 0.077% on a Rs 20,000 position.

---

## 1. Short-term reversal (1-week / 1-month losers rebound) in India: evidence after costs in large caps; news vs no-news

### Takeaway
Short-term reversal exists in India, but the Indian evidence puts it in low-turnover (illiquid) stocks. High-turnover stocks, which includes most Nifty 50 names, show short-term momentum instead. Global evidence says the anomaly's gross return is usually consumed by trading costs. It is a poor candidate for a Nifty 50 long-only daily system at roughly 25-35 bps per round trip.

### Cited Findings
- An Indian study, "Momentum, reversals and liquidity: Indian evidence" (Pacific-Basin Finance Journal, 2023, S0927538X23002640), reports that short-term reversal is significant in India, citing Griffin et al. (2010). It finds short-term momentum among high-turnover stocks and short-term reversal among low-turnover stocks. Only the search snippet was available; the full text returned 403 — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0927538X23002640)
- Global comparison: Frazzini, Israel and Moskowitz find that short-term reversal requires turnover of about 300% per month, and that realised trading costs made it unprofitable at the trade sizes in their institutional execution data — [Frazzini, Israel, Moskowitz, "Trading Costs of Asset Pricing Anomalies"](http://spinup-000d1a-wp-offload-media.s3.amazonaws.com/faculty/wp-content/uploads/sites/3/2021/08/Trading-Cost-of-Asset-Pricing-Anomalies.pdf)
- Global comparison: Medhat and Schmeling ("Short-term Momentum") report that STREV's average monthly transaction cost of 1.94% subsumed its average gross return. They also find that among high-turnover stocks the one-month return continues rather than reverses — [Alpha Architect summary](https://alphaarchitect.com/short-term-momentum/); [ResearchGate](https://www.researchgate.net/publication/336997808_Short-Term_Momentum_Almost_Everywhere)
- Global comparison: de Groot, Huij and Zhou conclude that short-term reversal is the anomaly most constrained by trading costs, although concentrating on large, liquid stocks and lowering turnover helps (as summarised in search results) — [Another look at trading costs and short-term reversal profits](https://scispace.com/pdf/another-look-at-trading-costs-and-short-term-reversal-sk5jw1wlhp.pdf)
- The NSE research paper on Indian momentum and reversal frames Indian returns as short-to-medium-term momentum (3-12 months) followed by long-term reversal. That is not a one-week reversal result — [NSE research paper](https://nsearchives.nseindia.com/content/research/res_paperfinal223.pdf)
- No Indian study was found that tests weekly-loser reversal in Nifty 50 / Nifty 100 names net of delivery costs. Broker "weekly losers" pages (for example, Dhan lists stocks down more than 10% over 5 days) are screens, not tests — [Dhan weekly losers](https://dhan.co/stocks/market/weekly-losers/)

### Inferences
- For Nifty 50 names (high turnover), the Indian liquidity split implies that a 1-week or 1-month loser basket is the wrong side of the effect. Prior-week winners among high-turnover names may continue instead. This fits the desk's finding of no fade edge intraday.
- A large-cap reversal signal would need a gross edge well above 30 bps per trade. Global gross STREV is roughly 1-2% per month on a long-short portfolio with 300% monthly turnover, which works out to only a few bps per unit traded. The math does not work for a retail long-only book paying 0.1% STT each side.
- News vs no-news: the global literature (not retrieved in this pass) is generally summarised as "no-news moves reverse, news moves continue". If tested, condition on the absence of a results or corporate filing in the move window. The PEAD section below covers the news-driven side.
- Implementation, if tested anyway: daily bars, rank the Nifty 100 by 5-day return, buy the bottom 3 only if above the 200-DMA and with no filing in the past 5 days, hold 5 days, and charge 30 bps per round trip. Expect a small or negative result.

### Gaps
- No India-specific net-of-cost large-cap weekly reversal estimate found. The Indian 2023 paper's effect sizes (bps per month by turnover tercile) could not be read (403).
- India-specific news vs no-news reversal evidence (Chan 2003-style splits) was not found in this pass.

---

## 2. Overnight return anomaly (close-to-open vs open-to-close) and BTST in Nifty stocks; BTST cost under T+1

### Takeaway
The Nifty's return comes almost entirely overnight, and the open-to-close leg has been negative on average for about a decade. This is the strongest and most consistent short-horizon pattern found, and it directly explains why a 5-minute intraday long desk on Nifty stocks finds no gross edge. However, the average overnight return is only about 6-7 bps per night, so a stock BTST that pays about 25-30 bps of delivery cost every night loses. The pattern is usable as an execution and timing rule (enter near the close, exit near the open) rather than as a stand-alone nightly round-trip strategy.

### Cited Findings
- Nifty 50, March 2015 to March 2026 (2,704 days; close and open proxied by 3:25 PM and 9:25 AM prices): overnight +531% cumulative (about +18.3% CAGR), intraday about -55% cumulative. Overnight returns were positive in 10 of 11 full years with a win rate of at least 55% every year. Intraday returns were negative in 9 of 11 years, and 2023 (+0.2%) and 2025 (+0.6%) were barely positive. The source does not discuss costs. Practitioner, lower confidence — [Substack: "The market gives during the night and takes during the day"](https://theschrodingercat.substack.com/p/the-market-gives-during-the-night)
- Same source, top 10 Nifty stocks, November 2023 to March 2026: 8 of 10 had overnight returns above intraday returns, with average overnight +31.2% vs intraday -5.5% (for example, SBIN about +133% overnight vs about -10% intraday). The author notes mild survivorship bias — [Substack](https://theschrodingercat.substack.com/p/the-market-gives-during-the-night)
- Nifty, 2011 to April 2020: overnight returns positive in almost every year and intraday mostly negative; 92% of the total up move came overnight across 21 up and down legs. The author says trading costs would likely eliminate direct gains and suggests using a first 5-10 minute VWAP rather than the official open. A commenter attributes negative open-to-close returns in Indian stocks to the lack of overnight shorting in the cash segment. Practitioner, lower confidence — [LinkedIn, Praveen Kumar](https://www.linkedin.com/pulse/overnight-vs-intraday-returns-indian-equity-markets-praveen-kumar)
- An SSRN paper (Tejas Kamath, "Exploiting the Overnight Market Anomaly in Indian Markets: Can Excess Returns Survive Market Frictions") backtests holding Nifty futures only overnight and asks whether the excess returns survive costs. The abstract page returned 403, so the result and numbers could not be verified — [SSRN 7010198](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7010198)
- Nifty options, 2017-2020: selling options overnight earned positive returns, while intraday selling earned negative or insignificant returns. The day-night gap shrinks on large-jump days — [vLex / journal abstract](https://law-journals-books.vlex.com/vid/the-asymmetry-in-day-1115554990)
- Global comparison: strongly positive overnight and negative intraday returns across many major indices, with China the exception — [Knuteson, arXiv 2010.01727](https://arxiv.org/pdf/2010.01727.pdf)
- An IIMB student essay finds that an "overnight return predicts daytime return" rule worked in stable markets but failed in high-volatility regimes — [IIMB essay (search result)](https://www.iimb.ac.in/imr/previous-issues/Inefficiencies-march-2005.php)
- Delivery cost schedule (STT 0.1% each side, stamp 0.015% buy, DP Rs 15.34 per sell scrip). The Zerodha page has no BTST-specific treatment — [Zerodha charges](https://zerodha.com/charges/)

### Inferences
- Edge vs cost: 18.3% CAGR over about 245 nights a year is about ln(1.183)/245, or about 6.9 bps per night on average (my arithmetic). Against about 25-30 bps per delivery round trip, a nightly BTST in cash stocks loses about 20 bps per trade on average. It is not tradable as a nightly round trip in cash equities.
- The real use is timing. (a) For the ETF portfolio and any swing system, place buys near the close (or in the last 15 minutes) and avoid buying at the open. Where an exit is discretionary, sell near the open rather than the close. On average this captures about 7 bps a day that open-entry or close-exit gives away. (b) The desk's -0.04R gross result is what you would expect from a long-biased 5-minute desk that lives entirely in the open-to-close window, which has been negative on average. This is a structural reason, not bad parameter choice.
- BTST under T+1: with T+1, shares bought on day T settle on T+1, so a sale on T+1 is BTST (sold before the shares reach the demat). It still pays delivery STT on both legs, not the intraday rate (inference from the STT schedule above; confirm with the broker). It also carries short-delivery or auction risk if the seller of the purchased shares fails to deliver. Some brokers waive the DP charge on BTST because the shares never hit the demat — verify per broker.
- A cheaper vehicle for the index overnight premium would be Nifty futures (no 0.1% delivery STT). However, the user excludes derivatives selling, and current Nifty lot notional (lot size multiplied by about 25,000) is likely too large for a Rs 1-20 lakh account to size sensibly — unverified, see gaps.

### Gaps
- Kamath's SSRN results (net-of-cost CAGR or Sharpe for overnight-only Nifty futures) could not be read.
- No peer-reviewed India study of overnight vs intraday returns on individual Nifty 50 stocks with costs was found. Both detailed numbers come from blogs.
- BTST specifics under T+1 (DP charge waiver, auction penalty frequency) and the current Nifty futures lot size were not verified from primary sources.
- Whether ETF (NIFTYBEES) delivery STT is much lower than equity-share STT (commonly stated as 0.001% on sale only for equity-oriented fund units) was not verified this pass. If true, the overnight premium on the index ETF would be much cheaper to harvest than on stocks and is worth checking with the broker's contract note.

---

## 3. Post-earnings announcement drift (PEAD) in Indian large caps

### Takeaway
PEAD is documented in India: the top minus bottom SUE decile earned about 6% over 64 trading days (2002-2017, whole market). For large caps the evidence shifts toward a pre-announcement premium, with post-announcement drift concentrated in poor performers. The drift horizon (about 60 days) is longer than 10 days, and the top-decile long leg earns about 3.4-3.7% over 64 days, so a 5-10 day long-only hold would earn only a fraction of that. It plausibly clears 30 bps per trade, but large-cap-specific net evidence is absent.

### Cited Findings
- India, 2002-2017, SUE-sorted deciles: stocks with the highest SUE earn about 6% more PEAD than the lowest over 64 days after the announcement. Median-SUE stocks show about 1% significant drift. Two versions of the paper differ: P1 -0.005 vs P10 0.037 in one, P1 -0.014 vs P10 0.034 in the other — [Theoretical Economics Letters 2018](https://www.scirp.org/pdf/tel_2018102515432009.pdf); [ResearchGate](https://www.researchgate.net/publication/328500162_Post-Earnings-Announcement_Drift_Anomaly_in_India_A_Test_of_Market_Efficiency)
- Large caps: a study of 67 large-cap stocks (2010-2018) finds pre-announcement return premiums. Post-announcement, prices adjust to the disclosed information and only non-performers see price drops (abstract-level) — [Cogent Economics & Finance 2021 (IDEAS)](https://ideas.repec.org/a/taf/oaefxx/v9y2021i1p1898112.html)
- An NSE-listed 100-firm study (2014-2018) examines drift across value and glamour stocks and notes heterogeneity by liquidity — [Trends Economics & Management (VUT)](https://journals.vutbr.cz/index.php/trends/article/view/541)
- NSE-IGIDR insider-trading work argues Indian insiders profit by exploiting PEAD (under-reaction). A related NYU Stern-NSE paper finds that pre-announcement insider purchases mitigate the drift — [NSE-IGIDR WP4 14-15](https://nsearchives.nseindia.com/research/content/NSE-IGIDR-WP4-14-15.pdf); [NSE research 1516_BS3](https://nsearchives.nseindia.com/research/content/1516_BS3.pdf)
- Global comparison: Bernard and Thomas (1989) find most US drift occurs in the first 60 trading days — [Scribd copy](https://www.scribd.com/document/650177304/1-1-Bernard-and-Thomas-1989-PEAD)
- Global decay: Katz's paper discusses PEAD as an "anomalous anomaly", and US PEAD is widely reported to have weakened in large caps — [Katz, Caltech](https://jkatz.caltech.edu/documents/28622/peads.pdf)

### Inferences
- A daily-bar proxy that needs no analyst-estimate data is the earnings announcement return (EAR): the return from the close before results to the close after results, relative to the Nifty. Buy Nifty 100 names in the top bucket of EAR (for example, above +3% excess with above-average volume), enter at the next close (which also captures overnight returns per section 2), and hold 10 days, or test 20 and 40 days. With about 100 names times 4 quarters, that gives about 400 events a year. Taking the top 15-20%, that is about 60-80 trades a year — enough to paper-test over one results season (2-3 months covers most of a quarter).
- With an expected 10-day long-leg drift of perhaps 1% or less (pro-rating 3.5% over 64 days), net of 30 bps this is marginal but positive. That rests on 2002-2017 all-cap data and the large-cap study suggests weaker positive drift. Treat it as a hypothesis to test, not an established edge.
- Free data for results dates: NSE corporate filings (board meeting intimations and financial results feeds) and Yahoo earnings calendars. Surprises: no free consensus data, so use EAR or year-on-year EPS change (SUE vs four quarters ago, from NSE result filings) instead.

### Gaps
- No study found that isolates Nifty 50 / Nifty 100 with a SUE or EAR-based drift over 5-10 days, net of costs, post-2018.
- Free, machine-readable historical results dates for a 10-year backtest were not verified. The NSE board-meetings archive is the likely source; this needs checking.

---

## 4. Turn-of-the-month, pre-holiday and F&O expiry-week effects on the Nifty (post-2020)

### Takeaway
Academic work finds a significant positive first-trading-day-of-month return in Nifty 50 / Sensex. A 22-year study implies prices on monthly expiry days have tended to be lower than on the first trading day (about 0.5-2.5% per year SIP advantage). Recent out-of-sample practitioner evidence for turn-of-the-month in Nifty futures is negative but tiny (13 trades). No post-2020 pre-holiday evidence was found. These calendar effects are cheap to test on the index ETF, but the expected edge per trade is a few tens of bps at best.

### Cited Findings
- A study of NIFTY 50 and SENSEX finds a statistically significant positive return on the first trading day of the month; most other days, including month-end days, are insignificant (period per paper) — [IJMEC](https://ijmec.org.in/index.php/ijmec/article/view/143)
- An Indian study attributes turn-of-the-month to large institutional trading patterns (liquidity) — [Finance Research Letters/IRFA 2013, IDEAS](https://ideas.repec.org/a/eee/finana/v28y2013icp57-69.html)
- A month-of-the-year study of the Indian market (2012 era) finds month effects (March and May 1991-2001, October 2002-2011) rather than a stable turn-of-month effect — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8742668/)
- Nifty 50, 2003-2024: monthly SIPs invested on F&O expiry day beat first-trading-day SIPs by about 0.5-2.5% per year over 1-5 year horizons. The advantage fades to negligible over 10-20 years — [arXiv 2507.04859](https://arxiv.org/abs/2507.04859)
- Practitioner backtest (QuantsApp), turn-of-month long Nifty futures, October 2025 to September 2026: net loss, 46% win rate, average loss larger than average win. The author notes 13 trades is too few to conclude anything. Practitioner, lower confidence — [QuantsApp](https://www.quantsapp.com/backtesting/strategies/turn-of-month-long-futures)
- An options-education blog claims a positive turn-of-month bias in Nifty and Bank Nifty futures with no rigorous test (marketing, weight lightly) — [OptionX](https://optionx.trade/blogs/turn-of-month-effect-fno-trading-strategies)

### Inferences
- The expiry-vs-first-day SIP result implies index weakness into expiry and strength into the month start. A testable rule is: buy NIFTYBEES at the close of the monthly expiry day (or the last 2-3 days of the month) and sell around trading day +3 of the new month, holding 4-7 days with 12 trades a year. Use the ETF to minimise STT (see section 2 gaps).
- The SEBI-driven expiry-day changes for Nifty (2024-2025 rationalisation of weekly expiries and the move of the expiry weekday) mean pre-2024 expiry-week patterns may not carry over. Re-anchor any test to the actual expiry calendar in each period.
- This is best used as an overlay on the existing ETF portfolio (shift monthly rebalancing buys to expiry day or month-end) rather than as a separate trading strategy. It costs nothing extra.

### Gaps
- No post-2020 study of the pre-holiday effect in Nifty was found.
- No study of expiry-week returns after SEBI's 2024-2025 F&O changes (weekly expiry cuts, weekday shifts) was found. The exact current expiry weekday was not verified in this pass.

---

## 5. Index rebalancing: Nifty 50 / Nifty Next 50 inclusion and exclusion, announcement-to-effective-date returns

### Takeaway
Indian academic evidence is mixed. One study finds no announcement-day abnormal return and an effective-day bump that fades. An older study finds permanent gains. A third calls the effect short-lived. Recent commentary says rebalancing is now front-run within hours of announcement, and anecdotes (for example, BSE in 2026) show added stocks falling after the announcement. With only a handful of Nifty 50 changes per semi-annual review, this is an event calendar, not a system, and should not be traded without your own event study.

### Cited Findings
- Joshipura and Janakiramanan (2015): no significant positive abnormal returns around the announcement day for inclusions; significant positive abnormal returns on the effective day that do not persist; negative price effect for exclusions in the announcement window — [IDEAS (AAFA 2015)](https://ideas.repec.org/a/ids/afasfa/v5y2015i1p21-36.html); [Inderscience](https://www.inderscience.com/filter.php?aid=67824)
- Parthasarathy (1999-2010 sample): significant, positive permanent abnormal returns around announcement and inclusion, with little support for permanent abnormal volume — [IDEAS (AJFA 2010)](https://ideas.repec.org/a/mth/ajfa88/v2y2010i2p55-80.html)
- Selvam et al. (2012): inclusion and exclusion are a short-lived event with no permanent valuation effect — [IDEAS (Global Business Review 2012)](https://ideas.repec.org/a/sae/globus/v13y2012i1p39-50.html)
- NSE working paper, 1996-2003: no significant announcement-day price effects for stocks; price effects only in the Nifty index on the announcement or effective day — [NSE comp paper 90](https://nsearchives.nseindia.com/content/research/comppaper90.pdf) (PDF returned 503; findings from search snippet)
- Current process: NSE reviews every six months. The March 2026 rebalance had a cut-off after the March 27 close and was effective March 30. Commentary says the market "typically reacts within hours" of the announcement, and anecdotal 15-30% moves are cited without data. Practitioner, lower confidence — [DSIJ](https://insights.dsij.in/dsijarticledetail/index-inclusion-and-exclusion-why-getting-added-to-nifty-moves-a-stock-more-than-its-quarterly-numbers-id010-56121)
- An NSE Indices press release (December 1, 2025) shows the effective-date convention: inclusion effective December 31, 2025, at the close of December 30, 2025 — [NSE Indices press release](https://www.niftyindices.com/Press_Release/ind_prs01122025.pdf)
- Anecdote: BSE was down 14% after its Nifty 50 inclusion announcement (and 30% off its May high), per a rebalance preview — [Smartkarma](https://www.smartkarma.com/insights/nifty50-next50-index-rebalance-preview-announcement-today-after-market-close)
- F&O-segment additions (late 2024, 45 stocks): an IIFL analyst says 70% delivered positive returns from announcement to inclusion. This is a single broker's figure and covers F&O eligibility, not index membership — [Business Standard](https://www.business-standard.com/markets/news/45-new-stocks-in-f-o-segment-expected-to-trigger-churn-in-nifty-sensex-124111400808_1.html)
- NSE Indices revised the rebalancing methodology for Nifty variable stock indices in May 2026 (headline only, not read) — [Business Standard](https://www.business-standard.com/markets/capital-market-news/nse-indices-revises-rebalancing-methodology-for-nifty-variable-stock-indices-126051800233_1.html)

### Inferences
- Sell-side analysts publish inclusion predictions weeks ahead (for example, Smartkarma previews), so much of the move is likely priced before the official announcement. The tradable window has shifted to "predicted candidate" rather than "announced name". That needs predicted-inclusion lists and is hard to backtest with free data.
- A possibly cleaner pattern from the 2015 study: effective-day bump then fade. This suggests avoiding buying inclusions into the effective date. A short-side expression is not possible in cash beyond intraday, so for a long-only retail account the useful rule is a negative one: do not buy newly added names in the 1-2 days before effective date.
- At 2-6 Nifty 50 changes per review, the sample is too small for a 2-3 month paper test.

### Gaps
- No post-2015 academic event study of Nifty 50 / Next 50 announcement-to-effective returns was found.
- Historical announcement dates and change lists exist in NSE Indices press releases but were not compiled in this pass.

---

## 6. Pullback-in-uptrend swing patterns (Connors RSI(2), 2-5 day pullbacks above the 200-DMA): Indian evidence, costs, decay

### Takeaway
No Indian (Nifty stocks, NSE costs) backtest of RSI(2) or pullback-in-uptrend rules was found. Global evidence shows clear post-publication decay. It also shows that single-stock RSI(2) versions with about 5 bps per side of costs underperformed buy-and-hold by about 15-17 percentage points a year (2016-2025, US). Low-frequency index versions survive small costs. Indian delivery costs (about 12-15 bps per side before slippage) are 2-3 times the US assumptions, so the stock-level version is unlikely to survive. An index-ETF version with few trades is the only variant worth testing.

### Cited Findings
- SPY rebuild of Connors RSI(2): Sharpe 0.97 before the book, 0.68 since publication. About 8 trades a year; 5.3% per year at zero cost, 4.4% at 6 bps per side, 3.7% at 10 bps per side. Practitioner, lower confidence — [EmpiricaLab Substack](https://empiricalab.substack.com/p/connors-rsi2-spy)
- 40 large US stocks, September 2016 to March 2025, 0.05% per side: RSI(2) mean reversion -16.6 pts/yr vs equal-weight benchmark (5,937 trades); Cumulative RSI(2) -14.9 pts/yr (2,198 trades). Neither is significant after multiple-testing correction (q = 1.000). No Indian stocks or Nifty were tested. Practitioner, lower confidence — [Tickfloor](https://tickfloor.com/research/claims/rsi2-mean-reversion)
- Russell 3000 RSI-2 with 0.05% commission plus 0.1% spread: profit factor 0.92 over 1,027 trades (loss). Practitioner, lower confidence — [MarketInOut](https://www.marketinout.com/stock-screener/backtest/backtest_strategy.php?strategy=larry-connors-rsi-2)
- QuantifiedStrategies describes the rules and reports US results. One write-up concludes there is a "mild, plausible" short-term pullback edge on single stocks that is "practically invisible on ETFs" (conflicts with the SPY result above) — [QuantifiedStrategies](https://www.quantifiedstrategies.com/rsi-2-strategy/)
- An Indian RSI-2 guide shows cost mechanics only (flat brokerage, GST, transaction charges) with no backtest. Low quality — [OneTradeJournal](https://onetradejournal.com/strategies/rsi-2-strategy)

### Inferences
- With an Indian delivery round trip of about 25-30 bps (versus 10-20 bps in the US tests), and the Indian liquidity result in section 1 (high-turnover stocks show continuation rather than reversal), a Nifty 50 stock-level RSI(2) system is unlikely to clear costs. Expect it to fail in a properly costed backtest.
- An index-level version is a cheap test: NIFTYBEES (or Nifty 50 TRI as the signal) above its 200-DMA and RSI(2) below 10; buy at the close; exit when the close is above the 5-DMA or after 5-10 days. About 6-12 trades a year. It overlaps with the trend filter the ETF portfolio already uses, so measure it as an incremental overlay.
- Decay: the 0.97 to 0.68 Sharpe drop is consistent with general post-publication decay of about one-third. Apply that haircut to any in-sample Indian result.

### Gaps
- No Indian backtest with NSE costs was found for RSI(2), 2-5 day pullbacks, or IBS-type rules on Nifty stocks or the index.
- The global sources conflict on whether the edge is stronger on ETFs or on single stocks.

---

## 7. Which is most robust, simplest with free daily data, and best for a 2-3 month paper test?

### Takeaway
Ranked by evidence quality and fit to a small long-only account paying 25-35 bps per round trip:
1. Overnight timing (enter at close, not open) as an execution rule for the existing ETF portfolio and any swing entries. This is the strongest and most consistent pattern, but it is an execution improvement, not a stand-alone BTST strategy, because the average nightly premium (about 7 bps) is well below stock delivery cost.
2. Results-day drift (PEAD via the earnings-announcement return) in Nifty 100, 5-20 day hold, entered at the close. Documented in India (about 6% decile spread over 64 days, 2002-2017), it has enough events per quarter to paper-test within one results season. Large-cap net evidence is thin.
3. Index-ETF calendar and pullback overlays (expiry-to-month-start window; RSI(2) on NIFTYBEES above the 200-DMA). These are cheap and simple, but expected edges are small and the evidence is mixed or decayed.

Avoid as stand-alone systems: large-cap short-term reversal (the Indian evidence points the wrong way for high-turnover stocks, and costs kill it globally), stock-level RSI(2) (fails after costs in recent US tests and has no Indian support), and index-inclusion trading (front-run, mixed evidence, too few events).

### Cited Findings
- Overnight dominance in Nifty, 2015-2026 (+18.3% CAGR overnight vs about -55% cumulative intraday) — [Substack](https://theschrodingercat.substack.com/p/the-market-gives-during-the-night); 2011-2020 (92% of up moves overnight) — [LinkedIn](https://www.linkedin.com/pulse/overnight-vs-intraday-returns-indian-equity-markets-praveen-kumar)
- Indian PEAD: about 6% top minus bottom SUE over 64 days, 2002-2017 — [TEL 2018](https://www.scirp.org/pdf/tel_2018102515432009.pdf)
- Short-term reversal in India sits in low-turnover stocks; high-turnover stocks show short-term momentum — [ScienceDirect 2023](https://www.sciencedirect.com/science/article/abs/pii/S0927538X23002640); costs subsume short-term reversal globally — [Frazzini, Israel, Moskowitz](http://spinup-000d1a-wp-offload-media.s3.amazonaws.com/faculty/wp-content/uploads/sites/3/2021/08/Trading-Cost-of-Asset-Pricing-Anomalies.pdf)
- RSI(2) decay and cost failure — [EmpiricaLab](https://empiricalab.substack.com/p/connors-rsi2-spy); [Tickfloor](https://tickfloor.com/research/claims/rsi2-mean-reversion)
- Index inclusion evidence mixed and short-lived — [Joshipura & Janakiramanan 2015](https://ideas.repec.org/a/ids/afasfa/v5y2015i1p21-36.html); [Selvam et al. 2012](https://ideas.repec.org/a/sae/globus/v13y2012i1p39-50.html)
- Delivery cost schedule — [Zerodha charges](https://zerodha.com/charges/)

### Inferences
- Implementation notes for a daily-bar Python system (Yahoo or NSE bhavcopy):
  - Bhavcopy gives OPEN, HIGH, LOW, CLOSE and PREVCLOSE per symbol per day. The overnight leg is OPEN/PREVCLOSE - 1 and the intraday leg is CLOSE/OPEN - 1. Use adjusted prices (Yahoo adjusted, or apply NSE corporate-action factors) so splits and bonuses do not look like overnight moves. The official NSE open comes from the 9:00-9:08 pre-open call auction, which is cleaner than a 9:15 print.
  - Cost model per round trip: 0.1% STT buy + 0.1% STT sell + 0.015% stamp + about 0.007% exchange and GST + Rs 15.34 per sell (scale by position) + about 5 bps per side slippage for Nifty 50 names. Charge 30-35 bps in backtests and verify against real contract notes during paper trading.
  - Survivorship: use point-in-time Nifty 100 membership (NSE Indices press releases list changes). Do not use today's constituents for 2015-2026 tests.
  - Results-day signal: build an announcement-date table from NSE corporate filings (board meeting and financial results). EAR = stock return minus Nifty return from the close at t-1 to the close at t+1. Trade only when EAR is in the top bucket and volume is above the 20-day average.
  - Paper test: run all candidates in parallel as signal logs, recording intended entry at the close and exit times. Compare realised fills against assumed close prices to measure slippage. A results season of about 6-8 weeks gives roughly 60-80 PEAD signals in the Nifty 100. Calendar and RSI(2) ETF overlays produce only 2-6 signals in 3 months, so judge them on the historical backtest, not the paper period.
- Decision rule (suggested): adopt a candidate only if the 2015-2026 backtest net of 35 bps shows positive mean bps per trade with t > 2. The 2023-2026 sub-period must also be positive (decay check), and paper-trade slippage must stay within the assumed 5 bps per side.

### Gaps
- No single India-specific, peer-reviewed, post-2020, net-of-cost study exists for any of these effects in Nifty 50 names. Every recommendation above needs the desk's own backtest before paper trading.
- ETF STT treatment and BTST DP or auction treatment were not verified from primary sources in this pass.

# Intraday signals on large, liquid NSE cash stocks: is there a documented gross edge big enough to survive retail costs? (as of Dec 2026)

Framing used throughout: the desk's measured round-trip cost is about 0.29R per trade. At 0.5% of Rs 1 lakh risked (Rs 500) with stops at least 0.8% away, notional is at most about Rs 62,500. That puts the cost at roughly 20-25 bps of notional, which is the hurdle a signal's GROSS edge per trade must clear. The target is 30-50 bps. This conversion is the desk's own arithmetic, not a sourced figure.

Bottom line across all questions: none of the academic intraday patterns found (market intraday momentum, end-of-day reversal, intraday periodicity) has a documented gross edge anywhere near 20-50 bps per trade on large caps. They are worth 2-6 bps per day and need near-zero costs. The only patterns with reported gross moves of 50-185 bps are (a) fading very large opening gaps (3% or more, and especially 5% or more) on NSE F&O stocks, and (b) ORB restricted to "stocks in play" with extreme relative volume (US). Both are rare events that the desk's 24-stock Nifty 50 universe seldom produces. The evidence behind (a) is practitioner-grade only.

---

## 1. Market intraday momentum (first half-hour predicts last half-hour): evidence for India / Nifty?

### Takeaway
I found no peer-reviewed study quantifying market intraday momentum for Nifty or NSE stocks with costs. The US and international effect is real but tiny: about 6% a year from one trade per day, i.e. low single-digit bps per trade. It is concentrated on high-volatility, high-volume and negative-dealer-gamma days, and it is not pervasive in Asia. Even if it holds in India, it cannot clear a 20-25 bps retail cost per trade on the index, and it is a market-level (not stock-level) signal.

### Cited Findings
- Gao, Han, Li & Zhou (JFE 2018), SPY 1993-2013: the first half-hour return (measured from the previous close) predicts the last half-hour return. In-sample R² is 1.6%, rising to 2.6% when the 12th half-hour is added. The effect is stronger on more volatile days, higher-volume days, recession days and some macro-news days. Backtest; no Indian data. — [Alpha Architect summary](https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/); [paper PDF](https://c.mql5.com/forextsd/forum/173/intraday_momentum_-_the_first_half-hour_return_predicts_the_last_half-hour_return.pdf)
- The simple timing strategy (take the sign of the first half-hour, trade the last half-hour) earned about 6.34% a year in the US sample. That is a few bps per day, before costs. — [Alpha Architect](https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/)
- Limkriangkrai, Chai & Zheng (Pacific-Basin Finance Journal 80, 2023), APAC ETFs to April 2021 (China, Japan, HK, Singapore, Korea; India NOT included):
  - Intraday momentum is mainly evident in China and Japan, weak in South Korea, and absent in Hong Kong and Singapore.
  - Volatility conditions the effect more than volume does.
  - The effect was weaker during the COVID crisis.
  - "Not as pervasive in the APAC markets when compared to the US evidence."
  - Their US replication found an in-sample R² of 1.7% (r1 alone) and an out-of-sample R² of 1.7% (2.3% with r1 + r(n-1)). In-sample R² was 2.3-5.5% in China and 0.6-1.5% in Japan.
  - [Monash repository PDF](https://researchmgt.monash.edu/ws/files/519509174/494419119_oa.pdf)
- A cross-country study found significant first-to-last half-hour predictability in 12 of 16 developed markets (India not in the sample). — [Nottingham repository](https://nottingham-repository.worktribe.com/OutputFile/5273196)
- Baltussen, Da, Lammers & Martens (JFE 2021, vol. 142, pp. 377-403):
  - Covers 60+ futures (equities, bonds, commodities, FX) from 1974 to 2020.
  - The rest-of-day return predicts the last 30 minutes. The predictability reverts over the next days.
  - The mechanism is dealer short-gamma hedging. Momentum is present when dealers' net gamma exposure is negative, grows stronger the more negative it is, and is insignificant on positive-gamma days.
  - [EUR repository](https://pure.eur.nl/en/publications/hedging-demand-and-market-intraday-momentum/); [Alpha Architect summary](https://alphaarchitect.com/2021/02/01/hot-topic-does-gamma-hedging-actually-affect-stock-prices/); [PDF](https://www3.nd.edu/~zda/intramom.pdf)
- India-specific:
  - A ResearchGate paper, "Hedging Demand and Intraday Momentum within the Indian Stock Market", tests the Baltussen et al. regression strategy on Indian equity futures including the Nifty 50. Its results could not be retrieved (403). — [ResearchGate listing](https://www.researchgate.net/publication/383567351_Hedging_Demand_and_Intraday_Momentum_within_the_Indian_Stock_Market)
  - A Scribd-hosted document on Indian stocks (30-minute data, roughly six months) reports "strong intraday momentum towards the last half hour", with dependence on the prior-day and first-half-hour returns. It is low quality: no venue, a short sample, and no costs. — [Scribd](https://www.scribd.com/document/670520471/MomentumTrading)
- Practitioner: Quantsapp lists a "Last Half Hour Momentum (Intraday)" strategy page for Indian markets. No verified performance numbers were retrieved. — [Quantsapp](https://www.quantsapp.com/backtesting/strategies/last-half-hour-intraday-momentum)

### Inferences
- The effect is a few bps per day on an index. Our 20-25 bps per-trade cost is roughly 5-10x the documented gross edge, so it cannot be a standalone retail cash-equity signal. It would only make sense as a low-cost filter or tilt, such as "on days the Nifty's first hour is strongly directional, only take with-index entries late in the day".
- The negative-gamma mechanism matters for India. Nifty options volume is huge, so dealer-gamma-driven momentum plausibly exists on Nifty expiry and near-expiry days. That is an untested hypothesis, not a finding.
- Structural change (see Q7): NSE's new closing auction for F&O stocks changes what "the last half-hour" is. Any Indian IMOM evidence from before December 2026 may not transfer.

### Gaps
- No accessible, peer-reviewed India/Nifty estimate of IMOM effect size, R², or strategy return after costs was found.
- Whether the effect strengthens on high India VIX days in India is not documented in sources I could access.

---

## 2. Overnight vs intraday decomposition, gap fade / gap continuation on NSE

### Takeaway
The Indian evidence on overnight-vs-intraday reversal is mixed and thin. The most decision-relevant numbers come from recent practitioner studies of NSE F&O stocks:
- Small gaps (under 1-2%) are noise. Continuation in 1-3% gaps is +0.12-0.40% and is marginal against a 0.20% round-trip cost.
- Large gaps (3% or more) fade, with average open-to-close giveback of about 0.5-1.85%. Gap-downs of 5% or more finished above the open 79% of the time.
- Large-cap gaps fully fill only about 20% of the time, and big gaps are rare in Nifty 50 names.
This is the one family where the reported gross move clears 30-50 bps, but only on infrequent, extreme events.

### Cited Findings
- Lou, Polk & Skouras (JFE 2019), "A Tug of War", US: returns on many strategies (momentum, reversal) accrue entirely overnight or entirely intraday, typically with opposite signs. This reflects persistent clientele demand pressure. — [LSE PDF](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf)
- India, academic:
  - A 2024 study on Indian firm-level data finds that overnight returns in India do NOT reverse over time, which conflicts with earlier transient-mispricing results. — [CiteDrive listing, DOI 10.1177/09722629241281021](https://www.citedrive.com/en/discovery/make-some-noise-tonightovernight-return-as-investor-sentiment-index-indian-evidence)
  - A 2025 Indian study finds a significant positive relation between intraday overreaction and next-day returns. — [IDEAS/RePEc, J. Asset Management 2025](https://ideas.repec.org/a/pal/assmgt/v26y2025i5d10.1057_s41260-025-00418-y.html)
  - An NSE research paper on the topic exists, but the server returned 503 so it could not be read. — [NSE](https://nsearchives.nseindia.com/content/research/res_paperfinal223.pdf)
- Strota (practitioner; NSE derivatives-eligible stocks; six months, 11,212 gap days; entry at the official 09:15 open; 0.20% round-trip cost used as the hurdle):
  - Blind: about half of gaps continue, averaging +0.06%.
  - Gap-up 2-3% (n=533): 54% continued, average +0.27%.
  - Gap-down 1-2% (n=1,607): 57% continued, average +0.40%.
  - Gap-up over 5%: average −0.87% (fade). Gap-down 2-3%: average −0.25%.
  - Gap-down over 5% (n=84): average −1.85% for continuation, i.e. a fade; 79% finished above the open.
  - "Past three percent… gaps reliably went the wrong way."
  - Gaps under 1% "say nothing."
  - Correlation of the US overnight move with the Indian open-to-close move: 0.05 overall, 0.07 on real-gap days. Gaps of 2% or more faded whether they agreed with the US close (−0.29%) or not (−0.28%).
  - Sector conditioning: 86% of gaps moved with their sector. Small gaps (2% or less) not shared by the sector ended underwater (−0.26% to −0.52%).
  - Caveats stated by the author: continuation results (0.12-0.40%) could be erased by slippage, while the fade side (about 0.5-1.85%) has more margin. Buckets are thin (as few as 33 observations), the window is short, and the year studied was net mean-reverting.
  - [Strota](https://strota.in/stories/big-gaps-don-t-sustain-indian-stocks-that-open-far-from-the-last-close-506841)
- Zerodha Varsity (practitioner; 500 stocks across Nifty 100, Midcap 150 and Smallcap 250; daily data Jan to 3 Nov 2026; gaps of 2% or more; three market-wide gap days excluded):
  - Slightly more than half of gaps reversed by the close in every size group, so continuation is close to a coin flip.
  - Full gap fills: about 20-21% for large caps, 23-26% for midcaps, 31-35% for small caps.
  - [Zerodha Varsity](https://zerodhavarsity.substack.com/p/how-traders-find-stocks-worth-watching)
- GitHub study (practitioner; about 90 Nifty-100 stocks; about 2,020 gaps of 2.5% or more; 5-year daily data; 3-day close-to-close hold, so not intraday; 10 bps round-trip cost; out-of-sample split at 2025):
  - Low-RVOL (under 1.2x) gap-ups: +0.88% average, t=3.72.
  - Low-RVOL gap-downs: +0.81% average, t=3.75 (reversion), but a −44.7% basket max drawdown in selloffs.
  - High-RVOL (2x or more) gap-ups: +0.05%, p=0.85, i.e. no edge.
  - [GitHub](https://github.com/atharvakadge/nse-gap-volume-alpha-study)
- Blog: from March 2015 to March 2026, overnight returns contributed 178% of the Nifty's total return, against −78% intraday (cumulative and unverified). — [Substack](https://theschrodingercat.substack.com/p/the-market-gives-during-the-night)

### Inferences
- Taken together (practitioner-grade), the Indian data says big gaps get faded intraday. This is the opposite of the US "stocks in play" continuation logic.
- For the desk, a "fade gaps of 3% or more in liquid F&O stocks, entering after the first 5-15 minutes" signal has a reported gross of 50-185 bps, which is enough to clear costs. But in a 24-stock Nifty 50 universe, gaps of 3% or more probably occur only a handful of times a month (unverified). Widening the universe to all about 200 F&O stocks would be needed to get trade count.
- The Nifty's index-level overnight-positive / intraday-negative split, if real, means a structural intraday short bias in the index. That is consistent with the desk's finding that the index-direction filter matters.

### Gaps
- No peer-reviewed NSE study gives gap-fade effect sizes with costs and an out-of-sample test.
- No source split the gap results by Nifty 50 vs other F&O stocks, or measured realistic fills rather than the official open.
- The Strota sample is six months to one year. Its decay status is unknown.

---

## 3. Opening range breakout: evidence on NSE, and what made the US version work

### Takeaway
I found no rigorous NSE/Nifty ORB study with costs. The US evidence says plain ORB on liquid large caps or index ETFs has about +0.13R gross per trade, and that this goes to roughly zero net of spread and slippage in an independent 2026 replication. The profitable variant (Zarattini, Barbon & Aziz) depends on:
- restricting to the top 20 "stocks in play" by opening-range relative volume (at least 100% above normal, usually because of company news);
- a very short 5-minute range;
- a tight stop (10% of ATR) and holding to the close;
- very low US per-share commissions.
That selection logic is the opposite of a fixed 24-stock Nifty 50 list.

### Cited Findings
- Zarattini, Barbon & Aziz, "A Profitable Day Trading Strategy for the U.S. Equity Market" (SSRN 4729284; Swiss Finance Institute RP 24-98):
  - Universe and sample: 7,000+ US stocks, 2016-2023, 5-minute ORB.
  - Filters: price above $5; 14-day average daily volume of at least 1M shares; ATR above $0.50; opening-range relative volume (vs the last 14 days) of at least 100%; top 20 by relative volume each day.
  - Entry and exit: enter in the direction of the first 5-minute candle on a break of its high or low; stop at 10% of ATR; exit at the close.
  - Sizing and costs: 1% risk per trade, 4x leverage cap, $0.0035/share commission.
  - Result: about 41.6% annualised net of commissions, Sharpe 2.81 (vs 0.78 for the S&P), annualised alpha 36%, total net return over 1,600%. Backtest only.
  - [CXO Advisory](https://www.cxoadvisory.com/individual-investing/intraday-trading-of-overactive-stocks-via-opening-range-breakout/); [IDEAS/RePEc](https://ideas.repec.org/p/chf/rpseri/rp2498.html)
- QuantConnect replication (practitioner, no costs):
  - The top-20 stocks in play from the 1,000 most liquid US stocks gave Sharpe 2.40 vs 0.84 for SPY.
  - 17 of 25 parameter combinations (5-25 minute ranges, 500-1,500 stock universes) beat the benchmark. Shorter ranges and bigger universes did better.
  - Commenters note win rates around 17% and big dependence on stock selection. Restricting to stocks above $50 or hard-coding mega-caps hurt or crashed (2008).
  - [QuantConnect](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/p1)
- QuantInsti critique (practitioner, US):
  - The earlier Zarattini & Aziz QQQ study (2016-2023) used a first-candle-direction entry, not a true breakout: 24% win rate, +0.13R per trade, no slippage.
  - Krueger's 2026 replication on five index CFDs (2015 to mid-2026), with spread and slippage: Nasdaq was +0.131R gross but +0.002R net, and four of five markets were negative.
  - The author's 43-session QQQ test: 5-minute ORB was +0.18R net, but 15-minute was −0.25R and 30-minute −0.15R. The result was dominated by one day, and shifting the window by four sessions flipped the sign.
  - Detecting a 0.13R edge needs about 1,100 trades.
  - [QuantInsti](https://www.quantinsti.com/articles/opening-range-breakout-strategy/)
- India: no NSE ORB study with costs and out-of-sample testing was found. Only TradingView scripts and blogs, with no verified results. — [Lemonn](https://lemonn.co.in/blog/technical-analysis/opening-range-breakout-strategy/); [TradingView Nifty Futures ORB](https://in.tradingview.com/script/CDhXq8DM-Nifty-Futures-ORB-Smart-Trail/)
- Related Indian overfitting evidence (daily rules, not intraday), Yadav & Shewale, IRE Journals, Nov 2026:
  - Setup: 74 long-or-cash rules on the Nifty 50 and Nifty Bank, in-sample 2012-2019 and out-of-sample 2020 to 13 Nov 2026, at 0.10% cost per side.
  - Nifty Bank: the best in-sample rule's Sharpe fell from 1.08 to 0.37, and only 7 of 74 rules beat buy-and-hold out of sample.
  - 1,000 random rules produced an in-sample Sharpe of 1.17.
  - Cites Mitra (2011): Indian technical-rule gains become small after realistic costs.
  - [IRE Journals PDF](https://www.irejournals.com/formatedpaper/1725814.pdf)

### Inferences
- The desk's ORB result (zero gross) matches the US evidence for unfiltered liquid large caps: the edge, where it exists, comes from selecting the day's abnormal-news, abnormal-volume names. The closest Indian translation is to scan all F&O stocks (about 200) at 09:20 for 5-minute relative volume vs a 14-day same-window average, take only the top few, and use a tight ATR-based stop held to the close.
- Win rates of 17-24% with large right tails mean 40-60 day samples cannot statistically confirm or reject an edge. About 1,000+ trades are needed.
- The desk's "filters collapsed out of sample" experience matches Yadav & Shewale: with many variants tried, in-sample winners are largely noise.

### Gaps
- No Indian replication of the stocks-in-play ORB was found.
- Indian retail costs (STT, stamp duty, exchange fees and GST on top of brokerage) are proportionally much higher than $0.0035/share. No source re-ran the US strategy at Indian cost levels.

---

## 4. Index-relative / sector-relative conditioning

### Takeaway
No source directly measured "trade only with the Nifty's direction" for Indian intraday stock trades. The adjacent evidence:
- Market-level intraday momentum (Q1) implies index direction persists into the close on volatile, negative-gamma days.
- At the single-stock level, the US end-of-day reversal says individual intraday losers bounce in the last 30 minutes (cross-sectional, i.e. relative to other stocks).
- Strota's sector data shows that gaps not shared by the sector do worse.
The desk's own finding (counter-index trades −0.43R vs with-index −0.27R, consistent in both periods) is directionally supported but is a cost-saving filter, not a positive edge.

### Cited Findings
- Baltussen, Da & Soebhag, "End-of-Day Reversal" (working paper, Sept 2026; US CRSP/TAQ, Jan 1993 to Dec 2024):
  - Signal: an individual stock's return from the previous close to 15:00 (ROD) negatively predicts its last-half-hour return in the cross-section.
  - Size: low-minus-high ROD long-short earns 3.55 bps/day value-weighted (about 8.9% a year) and 5.81 bps/day equal-weighted (about 14.6% a year), with t-statistics above 10. Six-factor alpha for the most extreme bucket is about 13 bps/day.
  - Robustness: present in almost every 5-year window and in the largest, most liquid stocks. It is driven by intraday losers being bought (retail "buy-the-dip" near the close, plus short-seller risk management), not by gamma hedging.
  - The authors concede it "might not be exploitable by many investors after accounting for transaction costs."
  - [Notre Dame PDF](https://www3.nd.edu/~zda/EOD.pdf)
- Heston, Korajczyk & Sadka (J. Finance 2010; NYSE 2001-2005):
  - A stock's return in a given half-hour predicts its return in the same half-hour on subsequent days, for up to 40 days. The effect is strongest in the first and last half-hours.
  - There is short-run (under one hour) reversal from liquidity imbalances and bid-ask bounce.
  - [Kellogg](https://www.kellogg.northwestern.edu/academics-research/research/detail/2010/intraday-patterns-in-the-cross-section-of-stock-returns/); [arXiv](https://arxiv.org/pdf/1005.3535.pdf)
- NSE gaps: 86% moved with their sector, and small gaps not shared by the sector ended negative (−0.26% to −0.52% open-to-close). — [Strota](https://strota.in/stories/big-gaps-don-t-sustain-indian-stocks-that-open-far-from-the-last-close-506841)

### Inferences
- Combine market IMOM (index direction persists late on volatile days) with stock-level EOD reversal (individual laggards bounce late). This predicts that the desk's late-day losses on counter-index trades come from fighting the index, while "relative strength" long entries late in the day are fighting the cross-sectional reversal. Both effects are a few bps a day, so they argue for filtering (skip counter-index setups, avoid chasing late-day relative strength), not for a new signal.
- The EOD reversal is 3.5-6 bps/day gross on a long-short portfolio, versus the desk's 20-25 bps cost. It is not exploitable at retail Indian costs.

### Gaps
- No Indian study of end-of-day reversal or same-half-hour periodicity was found.
- No study quantified the bps value of an index-direction filter for NSE intraday stock trades.

---

## 5. Volatility-regime conditioning (India VIX, range-expansion days)

### Takeaway
Across the literature, intraday momentum is concentrated on high-volatility, high-volume and negative-dealer-gamma days. In APAC, volatility matters more than volume. No India VIX-specific intraday-signal study was found.

### Cited Findings
- US: IMOM is stronger on more volatile, high-volume, recession and macro-news days. — [Alpha Architect](https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/)
- APAC: volatility has a stronger influence than volume, and the effect is weaker in the COVID crisis. — [Limkriangkrai et al. 2023](https://researchmgt.monash.edu/ws/files/519509174/494419119_oa.pdf)
- Global futures: IMOM appears only on negative-gamma days and is insignificant on positive-gamma days. — [Baltussen et al. 2021](https://pure.eur.nl/en/publications/hedging-demand-and-market-intraday-momentum/)
- QuantConnect commenters report US ORB-in-play collapsing in the dot-com era, doing well in 2007-08 and drawing down about 10% in COVID, i.e. regime-dependent (anecdotal). — [QuantConnect](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/p1)

### Inferences
- If any momentum-type intraday signal works for the desk, it is most likely to show up on days with an elevated India VIX or a large first-hour Nifty range. A pre-registered test of "trade only when the first-hour Nifty range is in the top tercile of the last 60 days" is consistent with the literature. The desk's earlier volatility filters collapsing out of sample warns that the effect will be small.

### Gaps
- No India VIX-conditioned intraday return study was found.
- The NSE dealer-gamma (GEX) proxy and intraday momentum have not been studied in accessible sources.

---

## 6. Event-driven intraday: results days, block deals, index rebalancing, F&O expiry

### Takeaway
Indian expiry-day studies consistently find higher volatility and volume, especially in the last half-hour of expiry and in stocks with single-stock futures, but no reliable directional return effect. No accessible Indian evidence quantified intraday drift after results announcements, block deals or index rebalances for this search.

### Cited Findings
- IIM Ahmedabad (Agarwalla et al.): volatility of stocks with derivatives rises in the last half-hour of expiry day, more so for stocks with single-stock futures. — [IIMA working paper](https://iima.ac.in/sites/default/files/rnpfiles/19191060542012-11-03.pdf)
- Maniar, Bhatt & Maniyar (Nifty, high-frequency GARCH): "no pressure - downward or upward - on index returns", but volatility is significantly affected by expiration. The effect is not visible in daily data. — [EconWPA](https://econwpa.ub.uni-muenchen.de/econ-wp/fin/papers/0411/0411035.pdf)
- Other Nifty and sectoral studies found no significant difference in mean returns or price reversals at expiration. — [RePEc, Review of Economics & Finance 2009](https://econpapers.repec.org/RePEc:eee:reveco:v:18:y:2009:i:3:p:381-391); [IIMB repository](https://repository.iimb.ac.in/handle/2074/21032?mode=full)
- Gupta, Metia & Trivedi (2003, NSE tick data): position square-offs raise volume on expiry, and there is a tendency to approach the strike price (pinning). — [IDEAS](https://ideas.repec.org/p/wpa/wuwpfi/0411035.html)

### Inferences
- Expiry days are volatility events, not drift events, for the underlying cash stocks. For a stop/target desk that adds noise without adding gross edge. Excluding or downsizing on expiry afternoons is the evidence-consistent choice.
- Results days are the Indian analogue of US "stocks in play". The US ORB evidence suggests that is where intraday edge lives, but no Indian quantification was found.

### Gaps
- No accessible NSE study of intraday post-earnings drift, block-deal price impact or index-rebalance-day intraday returns with effect sizes was found.
- SEBI's 2024-2025 changes to weekly index expiries (one weekly benchmark per exchange, and NSE's expiry day moving to Tuesday) were not verified in this session's sources.

---

## 7. Intraday seasonality, the closing session, and structural changes on NSE

### Takeaway
The biggest recent structural change is NSE/BSE's Closing Auction Session (CAS) for F&O stocks. It changes what "the close" and "the last half-hour" mean, and the intraday square-off time. Sources conflict on its dates and timings, so check the exchange circular. US evidence says the first and last half-hours carry the most persistent intraday return patterns. No Indian quantification of lunch-hour drift or U-shape returns was found.

### Cited Findings
- Traditional NSE close: the VWAP of trades from 15:00 to 15:30. — [Kotak Securities](https://kotaksecurities.com/support/why-is-there-a-difference-between-last-traded-price-and-closing-price-on-nse); [Angel One](https://www.angelone.in/knowledge-center/share-market/closing-price)
- Zerodha support (summarising the SEBI circular):
  - CAS effective 7 December 2026, Phase 1 for F&O stocks only; non-F&O stocks keep the 15:00-15:30 VWAP close.
  - Continuous trading runs to 15:30, then a 15:30-15:31 halt.
  - Order entry 15:31-15:40, with a random close between 15:38 and 15:40; matching 15:40-15:45; post-close session 15:50-16:00.
  - The reference price is the 15:15-15:30 VWAP.
  - MIS square-off for equities moves to 15:25.
  - [Zerodha support](https://support.zerodha.com/category/trading-and-markets/trading-faqs/general/articles/closing-auction-session)
- Conflict: a Dhan blog snippet says the CAS starts on 3 August 2026, with continuous trading for F&O stocks stopping at 15:15 and a 15:00-15:15 VWAP reference. — [Dhan](https://dhan.co/blog/stock-market/how-is-closing-price-calculated-after-cas.md). Treat Zerodha's later, more detailed article as more current, but check the NSE circular.
- US: intraday periodicity is strongest in the first and last half-hours (Heston et al. 2010), and EOD reversal concentrates in the last 30 minutes (Baltussen et al. 2026). — [Kellogg](https://www.kellogg.northwestern.edu/academics-research/research/detail/2010/intraday-patterns-in-the-cross-section-of-stock-returns/); [EOD PDF](https://www3.nd.edu/~zda/EOD.pdf)
- Practitioner: the first and last half-hours together often carry about a quarter of the day's NSE volume. — [Accelpix blog](https://accelpix.com/blog/best-time-for-intraday-trading-india/)

### Inferences
- The desk's 15:05 forced exit means it never captures the last 25 minutes, which is where both IMOM and EOD reversal pay off. If a late-day signal is tested, the exit should move to about 15:20-15:25 (within the new 15:25 MIS limit, per Zerodha).
- Daily "close" data for Nifty 50 F&O stocks after the CAS start is an auction price, not the last 5-minute bar. Any close-based signal or backtest spanning the change needs care.

### Gaps
- No NSE-specific estimate of lunch-hour drift, intraday return seasonality or U-shaped returns (as opposed to volume) with effect sizes was found.
- The NSE CAS circular itself was not retrieved.

---

## 8. Decay post-2020 and the retail/algo boom in India

### Takeaway
I found no study directly measuring decay of intraday anomalies on NSE after 2020. Indirect evidence:
- Retail intraday participation exploded and most retail intraday traders lose, mainly to costs.
- Simple Indian rules selected in-sample degrade out of sample.
- Intraday momentum weakened in APAC during COVID.

### Cited Findings
- SEBI (24 July 2024), equity cash intraday traders in FY2022-23:
  - 71% of individual intraday traders made net losses; 80% of those with more than 500 trades a year lost; 76% of young traders lost.
  - Loss-makers' trading costs equalled 57% of their losses, and profit-makers' costs equalled 19% of their profits.
  - Intraday trader numbers rose more than 300% vs FY2018-19.
  - [SEBI press release](https://www.sebi.gov.in/media-and-notifications/press-releases/jul-2024/sebi-study-finds-that-7-out-of-10-individual-intraday-traders-in-equity-cash-segment-make-losses_84948.html); [Business Standard](https://www.business-standard.com/markets/news/7-in-10-intraday-traders-in-equity-cash-suffered-losses-in-fy23-sebi-study-124072400975_1.html)
- SEBI FY26 F&O study, as cited by Yadav & Shewale: 82.1% of individual traders lost before costs and 87.7% after; total losses were Rs 91,685 crore. Algorithms now place most NSE trades, and SEBI's retail algo framework applies to all brokers from 1 April 2026. — [IRE Journals PDF](https://www.irejournals.com/formatedpaper/1725814.pdf)
- Indian simple rules, 2012-19 in-sample vs 2020-26 out-of-sample: in-sample selection was unreliable on Nifty Bank. — [Yadav & Shewale 2026](https://www.irejournals.com/formatedpaper/1725814.pdf)
- APAC IMOM was weaker in the COVID period. — [Limkriangkrai et al. 2023](https://researchmgt.monash.edu/ws/files/519509174/494419119_oa.pdf)
- In contrast, the US EOD reversal is reported to persist through 2024 in almost every 5-year window. — [Baltussen, Da & Soebhag 2026](https://www3.nd.edu/~zda/EOD.pdf)

### Inferences
- SEBI's numbers say costs, not just a lack of signal, are the main destroyer of retail intraday P&L in India. This is consistent with the desk's 0.29R cost drag. Lowering trade count and trading only higher-variance events (large gaps, stocks in play) is the direction the evidence points.
- The sources do not support claiming that a specific intraday edge decayed after 2020 in India. The honest statement is that there is no good India-specific baseline to decay from.

### Gaps
- No NSE-specific pre/post-2020 comparison of any intraday anomaly (IMOM, ORB, gap fade, EOD reversal) was found.
- The share of NSE cash volume from algos and the retail intraday share after 2024 were not retrieved from primary NSE sources.

# Trading costs, slippage and holding horizon for a Rs 1-20 lakh Groww NSE account (as of Dec 2026)

Note on method: the bps and R tables below are my own arithmetic, using the charge schedule cited in Q1. The script is at /tmp/claude-0/s/419113603471/scratchpad/cost.py; the scratchpad may be cleared. Brokerage per leg follows Groww's rule: min(Rs 20, 0.1%), with a floor of min(Rs 5, 2.5%). Statutory rates are as cited. GST is 18% on brokerage, exchange, IPFT and SEBI charges, and on DP charges for delivery. "R" means the rupee loss if the stop is hit, i.e. notional x stop %.

## Q1. Current Groww charges for MIS intraday and CNC delivery (late 2026), and 2024-26 changes

### Takeaway
Groww still charges a flat min(Rs 20, 0.1%) brokerage on each executed order, and STT on cash equities is unchanged at 0.025% (intraday sell) and 0.1% (delivery, both sides). Two inputs in the desk model are out of date. The NSE cash transaction charge rose from 0.00297% to 0.00307% from 1 March 2026. An IPFT charge of 0.0001% per side also applies. Both changes are tiny. Brokerage dominates at our order sizes: at Rs 50k notional, Rs 40 + GST makes up about 9.4 of the ~13 bps explicit round-trip cost.

### Cited Findings
- Groww stocks pricing page, all as stated on the page:
  - Brokerage is Rs 20 or 0.1% per executed order, whichever is lower, with a minimum of Rs 5.
  - STT: intraday 0.025% on the sell side only; delivery 0.1% on both buy and sell.
  - Stamp duty: intraday 0.003% on buys; delivery 0.015% on buys.
  - Exchange transaction charge: NSE 0.00307%, BSE 0.00375%.
  - SEBI turnover fee 0.0001%; NSE IPFT 0.0001%.
  - 18% GST on brokerage, DP, exchange, IPFT and SEBI charges.
  - DP charges apply on delivery sells only: depository Rs 3.5 (male) or Rs 3.25 (female), plus a Groww fee of Rs 16.5 (Rs 0 when the debit value is under Rs 100).
  - MTF: brokerage 0.1% per order, interest 14.95% p.a.
  - Auto square-off: Rs 50 per position.
  - [Groww pricing – stocks](https://groww.in/pricing/stocks)
- Groww's intraday help page states the minimum-charge rule: "if the brokerage per trade is less than ₹5, then the minimum charge will be the lower of ₹5 or 2.5% of your trade value". The same page says intraday positions not squared off before 3:20 PM incur Rs 50 + GST each. It still shows the old NSE charge of 0.00297%, which conflicts with the 0.00307% on the pricing page. [Groww help – intraday charges](https://groww.in/help/stocks,-f&o,-ipo-&-mtf/sx-pricing/what-are-intraday-charges); conflicts with [Groww pricing – stocks](https://groww.in/pricing/stocks)
- NSE circular NSE/FA/73061, dated 27 Feb 2026, revised transaction charges from 1 March 2026. The cash market charge is Rs 306.99 per crore per side plus Rs 0.01 IPFT, about 0.00307%. NSE rolled trading-member IPFT contributions back to pre-April-2023 levels and set transaction charges so that members' total outflow stays the same. The rate before this, from Oct 2024, was Rs 2.97 per lakh (0.00297%), the flat structure SEBI mandated. [NSE circular FA73061 (PDF)](https://nsearchives.nseindia.com/content/circulars/FA73061.pdf); [circular mirror/summary](https://rhnvrm.github.io/stock-market-circulars/circulars/nse/2026/nse-2026-02-27-f0042baf6ef37ea8-revision-in-transaction-charges); [Business Standard on the Oct 2024 flat fee](https://www.business-standard.com/markets/stock-market-news/nse-and-bse-revise-their-transaction-fees-to-comply-with-sebi-circular-124092701207_1.html)
- Union Budget 2026, presented 1 Feb 2026, effective 1 April 2026:
  - STT on futures rose from 0.02% to 0.05% (sell side).
  - STT on options premium rose from 0.10% to 0.15%.
  - Exercised options moved to 0.15%.
  - Delivery STT (0.1%) and intraday STT (0.025%) were unchanged. The tax department clarified that STT rates other than F&O stay the same.
  - [Business Standard](https://www.business-standard.com/markets/news/markets-fm-hikes-stt-on-fo-trades-surprise-move-126020100888_1.html); [Upstox explainer](https://upstox.com/news/personal-finance/tax/explained-how-the-stt-hike-on-equity-futures-and-options-affects-traders-and-investors/article-189260); [Angel One](https://www.angelone.in/news/taxation/union-budget-2026-securities-transaction-tax-stt-raised-on-futures-and-options)
- Groww F&O pricing:
  - Brokerage Rs 20 per executed order.
  - STT: equity futures 0.05% on sells; options 0.15% of premium on sells.
  - NSE transaction charge: futures 0.00173%; options 0.03503% of premium.
  - Stamp duty: futures 0.002% on buys; options 0.003% on buys.
  - IPFT: futures 0.0001%; options 0.0005%.
  - [Groww pricing – F&O](https://groww.in/pricing/futures-and-options)

### Inferences
Groww round-trip explicit cost, with no slippage:

| Notional per leg | MIS intraday | CNC delivery (incl. Rs 23.6 DP) | Stock/index futures (post-Budget-2026 STT) |
|---|---|---|---|
| Rs 25k | 22.5 bps | 50.6 bps | 24.5 bps |
| Rs 50k | 13.0 bps | 36.4 bps | 15.1 bps |
| Rs 1 lakh | 8.3 bps | 29.4 bps | 10.4 bps |
| Rs 2 lakh | 5.9 bps | 25.8 bps | 8.0 bps |
| Rs 5 lakh | 4.5 bps | 23.7 bps | 6.6 bps |
| Rs 10 lakh | 4.0 bps | 23.0 bps | 6.1 bps |

- Intraday cost has a floor of about 3.4 bps. It is made up of STT 2.5, stamp 0.3, and exchange + IPFT + SEBI + GST about 0.8. Everything above that floor is the flat Rs 20 brokerage spread over notional. Brokerage reaches the Rs 20 cap from Rs 20k notional, so the 0.1% rate only applies below Rs 20k.
- Delivery cost has a floor of about 21.5 bps (STT 20, stamp 1.5, exchange about 0.8), plus Rs 63.6 fixed: Rs 47.2 brokerage incl. GST and Rs 23.6 DP.
- The desk's measured 0.23%/0.29R is consistent with this. With Rs 1 lakh capital and a 0.8% stop, notional is capped at Rs 50k. That gives about 13 bps explicit + 10 bps assumed slippage = 23 bps, or 0.288R (see Q3).
- Updating the model to 0.00307% plus 0.0001% IPFT adds about 0.03 bps per round trip, which is negligible.

### Gaps
- I could not open the full NSE FA73061 PDF to confirm the figure from the source; it is confirmed through Groww's and Zerodha's pricing pages, both of which show 0.00307%.
- Groww's handling of DP charges on BTST sells (selling before T+1 delivery) is unverified.
- Whether Groww charges anything extra for orders placed through the API is unverified. Its pricing page lists "API charges" only as subject to GST.

## Q2. Realistic slippage and spread for Nifty 50 stocks at Rs 25k-2 lakh: is 5 bps per leg right?

### Takeaway
NSE's published impact cost for the whole Nifty 50 basket is about 0.02% (2 bps) for a Rs 50 lakh portfolio. Impact cost is measured from the mid-price, so it is essentially the half-spread plus a little depth. A Rs 25k-2 lakh order in a Nifty 50 name is far smaller than that, so its expected cost for a marketable order in normal conditions is roughly 1-3 bps per leg. The 5 bps per leg assumption is therefore conservative for entries. It is roughly right or even optimistic for stop-market exits in fast markets, and for the first or last 15 minutes of the session.

### Cited Findings
- NSE's Nifty 50 index page: "Impact cost of the Nifty 50 for a portfolio size of Rs.50 lakhs is 0.02%" (Sept 2024). The Nifty Next 50 figure is 0.03% for Rs 25 lakh (March 2026). [NSE Nifty 50 page](https://www.nseindia.com/static/products-services/indices-nifty50-index); [NSE Nifty Next 50 page](https://www.nseindia.com/static/products-services/indices-niftynext50-index)
- NSE defines impact cost as "the percentage degradation that is experienced vis-à-vis the ideal price [mid], when shares are bought or sold", and notes that it rises with transaction size. To enter the Nifty 50, a stock needs an impact cost of 0.50% or less at Rs 10 crore in 90% of observations. [NSE Indices FAQ/impact cost](https://www.nseindia.com/products-services/indices-impact-cost); [Nifty 50 methodology whitepaper 2026](https://niftyindices.com/docs/default-source/indices/nifty-50/nifty-50-whitepaper_2026.pdf)
- Older per-stock data (March 2019): HDFC Bank 0.02% and Reliance 0.01% impact cost. These figures are dated. [freefincal](https://freefincal.com/impact-cost/)
- Pan & Misra (2021) used tick-by-tick data on CNX 500 stocks (Jun-Aug 2016). Spread determinants differ by size: for high market-cap stocks, the number of trades and quote returns are positively related to spread. I could not access bps levels by size bucket (403). [Pan & Misra, Cogent Econ & Fin](https://www.tandfonline.com/doi/full/10.1080/23322039.2021.1898735)
- NSE Research Paper 128 estimated the average spread across all NSE-listed stocks at about 3.2% of price. It used trade prices, not quotes, so the figure is dominated by illiquid small caps and has no bearing on Nifty 50. [NSE WP 128](https://nsearchives.nseindia.com/content/research/comppaper128.pdf)
- Intraday Nifty volatility is U-shaped: higher at the open and the close, using 1-minute Nifty futures data from 2011-2018. Spreads and slippage are typically widest when volatility is highest. [MPRA 89689](https://mpra.ub.uni-muenchen.de/89689/1/MPRA_paper_89689.pdf)

### Inferences
- 2 bps per leg is a reasonable central estimate for marketable entries in the top ~30 Nifty names during 9:30-15:00. 3-5 bps is right for stop-market exits, for the 9:15-9:30 window, and for lower-priced or less liquid Nifty 50 names. One tick of Rs 0.05 is 5 bps on a Rs 100 stock but 0.5 bps on a Rs 1,000 stock, so a stock's price level matters for its spread floor.
- Effect on the desk: at Rs 1 lakh capital and a 0.8% stop, cutting the slippage assumption from 5 to 2 bps per leg moves cost from 0.288R to 0.213R (Q3).
- Measure actual slippage from the paper desk's simulated fills against the live bid/ask, rather than assuming it. Log the touch at signal time and at fill time.

### Gaps
- I found no current (2025-26) NSE per-stock impact cost table and no study of quoted spreads in bps for Nifty 50 names. The NSE impact-cost page returned 503.
- I did not verify whether NSE's 2025 tick-size changes apply.

## Q3. Do limit or passive orders cut cost for 5-minute-bar strategies? How does cost per R scale with stop width and horizon?

### Takeaway
Passive limit orders at the touch save about the half-spread (1-3 bps in Nifty 50 names). They pay for it with non-fills that are skewed toward the winning trades. The literature consistently finds that the opportunity cost of a non-fill plus adverse selection on fills offsets much of the spread saved. For a strategy with near-zero gross edge, the larger and more certain levers are:
1. Larger notional per order, to spread the Rs 20 flat fee.
2. Wider stops, because cost per R falls roughly in proportion to stop width once notional is above about Rs 1-2 lakh.
3. Marketable-limit orders, which cap slippage without giving up fills.

### Cited Findings
- Peterson & Sirri (JFQA 2002), using NYSE data: unconditionally, marketable limit orders cost more than market orders. Much of the difference is selection bias, because traders pick the order type based on conditions. [Peterson & Sirri](https://faculty.babson.edu/wp-content/uploads/2024/01/limit-orders-JFQA-june-2002.pdf)
- An Oxford study on latency: taker orders face adverse selection, and marketable limit orders often fail to fill immediately. Orders that turn out profitable tend to get worse-than-expected outcomes, and a failure to fill is associated with positive short-term returns afterwards. [Oxford ORA](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76/files/rs4655j600)
- Handa & Schwartz (1996), as cited: unfilled limit orders carry opportunity cost, and filled limit orders carry adverse-selection cost. This is a secondary citation, from a patent document. [cited in USPTO doc](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6493682)
- A study of 27M+ orders across 19 US retail brokers found that retail limit orders often sit behind the best quote, stay open longer, and fill more often than market-level statistics suggest. [AFA paper](https://afajof.org/management/viewp.php?n=154140)
- A 2025 survival-analysis paper frames limit-order fills as "favourable" versus "toxic", where informed flow fills the order just before an adverse move. [arXiv 2612.12087](https://arxiv.org/pdf/2612.12087)

### Inferences
Cost in R on Groww, from my own calculation:
- R is 0.5% of capital. Intraday notional = min(R/stop, 50% of capital); delivery notional = min(R/stop, 100%).
- s2 and s5 mean 2 or 5 bps of slippage per leg.

| Capital | Stop | MIS notional | Intraday s2 | Intraday s5 | CNC s2 | CNC s5 |
|---|---|---|---|---|---|---|
| Rs 1 L | 0.8% | 50k (capped; risk Rs 400) | 0.21R | 0.29R | 0.47R | 0.55R |
| Rs 1 L | 1.5% | 33k | 0.15R | 0.19R | 0.32R | 0.36R |
| Rs 1 L | 3.0% | 17k | 0.10R | 0.12R | 0.21R | 0.23R |
| Rs 5 L | 0.8% | 2.5 L | 0.12R | 0.19R | 0.36R | 0.43R |
| Rs 5 L | 1.5% | 1.67 L | 0.07R | 0.11R | 0.20R | 0.24R |
| Rs 5 L | 3.0% | 83k | 0.04R | 0.06R | 0.12R | 0.14R |
| Rs 20 L | 0.8% | 10 L | 0.10R | 0.18R | 0.34R | 0.41R |
| Rs 20 L | 1.5% | 6.7 L | 0.06R | 0.10R | 0.18R | 0.22R |
| Rs 20 L | 3.0% | 3.3 L | 0.03R | 0.05R | 0.10R | 0.12R |

How cost per R behaves:
- Cost per R is approximately (fixed rupee fees / R) + (proportional bps / stop bps).
  - At fixed rupee risk, widening the stop shrinks notional. The fixed Rs 47 brokerage then stays roughly constant in R terms (Rs 47 / R), while the STT, stamp and slippage share falls as 1/stop.
  - At Rs 1 lakh capital, the fixed part alone is about 0.09-0.12R per trade, whatever the stop. Rs 500 risk is too small relative to a Rs 47 fixed fee.
- Account size matters about as much as stop width. Moving from Rs 1 L to Rs 5 L roughly halves intraday cost per R at the same stop.
- Delivery costs about 2.5-3x intraday in R at the same stop. Delivery only wins if the swing stop is about 3x wider, which a multi-day hold naturally needs (see Q4).
- Practical order handling for 5-minute bars:
  - Use marketable limit orders for entries: limit = touch + 1-2 ticks, or about 3-5 bps through. This caps the worst case while filling almost always.
  - Use SL (stop-limit with a buffer) rather than SL-M for stops, but only where a gap-through is tolerable. Otherwise keep SL-M and accept 3-5 bps.
  - Try passive entries at the touch only as an A/B test with fill-rate logging. If the passive fill rate on eventual winners is much lower than on losers, the half-spread saved is illusory.

### Gaps
- I found no India-specific study quantifying fill rates or adverse selection of passive limit orders for retail-sized orders. The magnitudes above come from US literature.
- I did not read the full text of the cited papers; the findings come from abstracts and summaries.

## Q4. Typical move size versus round-trip cost by horizon for liquid Indian large caps: which horizon is best?

### Takeaway
Typical moves grow with roughly the square root of time, but the cost of holding overnight rises in a single jump: delivery STT of 0.2% round trip plus DP charges. That makes the move-to-cost ratio worst for BTST/overnight. Intraday full-session and 5-10 day swings are roughly comparable. Swing horizons improve as notional rises, and are best for accounts of Rs 5 lakh and above. Short intraday holds of 1 hour or less have the lowest move/cost of the intraday options.

### Cited Findings
- India VIX traded about 14-16 in December 2026: 15.75 on 1 Dec, 14.41 on 8 Dec, 15.01 on 14 Dec. This implies annualised Nifty volatility of about 15%. [HDFC Sky 14 Dec](https://hdfcsky.com/news/india-vix-rises-1-08percent-to-15-01-as-inflation-concerns-and-sectoral-selling-drive-volatility-dec-14-2026); [HDFC Sky 8 Dec](https://hdfcsky.com/news/india-vix-falls-3-61percent-to-14-41-amid-nifty-options-expiry-and-sensex-recovery-dec-8-2026); [Kotak Neo 1 Dec](https://www.kotakneo.com/news/market-news/india-vix-falls-despite-stock-market-decline-ahead-of-rbi-monetary-policy-meeting/)
- The standard deviation of Nifty 50 daily returns was 1.1987% over May 2019-May 2024. [IJFMR paper](https://www.ijfmr.com/research-paper.php?id=22025)
- One glossary gives liquid large caps a typical ATR of about 1-3% of price. It is not a sourced study. [Lemonn ATR glossary](https://lemonn.co.in/blog/glossary/atr-average-true-range/)
- Intraday volatility is U-shaped: most of the day's range happens near the open and the close. [MPRA 89689](https://mpra.ub.uni-muenchen.de/89689/1/MPRA_paper_89689.pdf)

### Inferences
The table below is a rough model, not measured data. A typical Nifty 50 stock is assumed to have a daily return sigma of about 1.3-1.8%. That is index volatility of about 0.95% (VIX 15 / √252) times a single-stock multiplier of about 1.4-1.9x, and the multiplier is my assumption. Moves scale with √t; one hour is about 0.4 of a 6.25-hour day, ignoring the U-shape. Cost is shown at Rs 50k notional (the Rs 1 L account) and Rs 2 L notional, both including 2 bps per leg slippage.

| Horizon | Typical 1σ move | Product | RT cost @50k | Move/cost @50k | RT cost @2L | Move/cost @2L |
|---|---|---|---|---|---|---|
| 1 hour intraday | ~0.5-0.7% | MIS | ~17 bps | ~3-4x | ~10 bps | ~5-7x |
| Open to close | ~1.3-1.8% | MIS | ~17 bps | ~8-10x | ~10 bps | ~13-18x |
| BTST / 1 night | ~1.3-1.8% | CNC | ~40 bps | ~3-4.5x | ~30 bps | ~4-6x |
| 5-day swing | ~2.9-4.0% | CNC | ~40 bps | ~7-10x | ~30 bps | ~10-13x |
| 10-day swing | ~4.1-5.7% | CNC | ~40 bps | ~10-14x | ~30 bps | ~14-19x |

- At Rs 50k-2 lakh notionals, the best move/cost ratios are a full-session intraday hold and a 5-10 day swing. BTST is the worst, because it pays full delivery STT for a one-day move.
- The most cost-efficient intraday design holds to near the close, or uses targets of at least 1x daily ATR, rather than scalping 1-hour moves.
- Converting the swing case to R: with a 3% stop (about 1 weekly σ), delivery cost is 0.12-0.23R depending on account size. That matches or beats a 0.8% intraday stop at 0.18-0.29R.
- Moving the desk's 0.8% intraday stop to about 1.5% (roughly one daily σ × 1) cuts cost from about 0.29R to about 0.19R at Rs 1 lakh capital.
- Caveat: move size is not edge. A larger move per unit of cost only helps if the setup's win rate and payoff hold up at that horizon.

### Gaps
- I found no source tabulating current ATR% for individual Nifty 50 constituents. Compute it from your own OHLC data: 14-day ATR / close, and 60-minute range distributions.
- The single-stock volatility multiplier over the index is my assumption, not a sourced figure.

## Q5. Cheaper product or broker choices, and Groww Trade API capability

### Takeaway
For delivery or swing trading, a zero-delivery-brokerage broker saves about 11 bps per round trip at Rs 50k notional: Zerodha's 25.3 bps against Groww's 36.4 bps. The saving shrinks to about 1 bps at Rs 5 lakh. For intraday, Zerodha's 0.03%-or-Rs-20 brokerage saves about 2.4 bps at Rs 50k and nothing at Rs 67k or more.

Groww's Trade API covers what is needed for an intraday MIS system:
- Regular SL and SL-M orders.
- OCO with an SL or SL-M stop leg, for exiting MIS positions.
- GTT for CNC, with one-year validity.

There are gaps:
- No OCO for CNC delivery positions.
- No GTT for MIS.
- No native bracket order on entry through the API.
- The API is a paid subscription of about Rs 499 per month, per third-party sources.

### Cited Findings
- Zerodha:
  - Equity delivery brokerage Rs 0.
  - Intraday 0.03% or Rs 20 per executed order, whichever is lower.
  - Futures 0.03% or Rs 20.
  - NSE transaction charge 0.00307% (cash), 0.00183% (futures).
  - DP Rs 15.34 per scrip on sale, including GST: Rs 3.5 CDSL + Rs 9.5 Zerodha + Rs 2.34 GST.
  - Kite Connect costs Rs 500 per month; a free "Personal" tier is also listed.
  - [Zerodha charges](https://zerodha.com/charges)
- Dhan: Rs 0 delivery brokerage; intraday 0.03% or Rs 20; zero AMC. These figures are from third-party comparison sites. [Chittorgarh Zerodha vs Dhan](https://www.chittorgarh.com/comparebroker/zerodha-vs-dhan/18/176/)
- Groww Trade API smart orders:
  - GTT triggers a single order when the price crosses the trigger. It supports CASH (use CNC) and F&O (NRML). API-created GTTs default to one-year validity.
  - OCO places target and stop-loss legs together. It supports CASH with MIS only, and F&O with NRML. "OCO orders are meant to exit an existing position."
  - The target leg can be LIMIT or MARKET; the stop leg can be SL or SL_M.
  - The commodity segment is not supported.
  - [Groww Trade API – smart orders](https://groww.in/trade-api/docs/python-sdk/smart-orders)
- Order-type constants in the Groww SDK include SL and SL_M. [Groww Trade API annexures](https://groww.in/trade-api/docs/python-sdk/annexures)
- Groww API pricing and limits:
  - About Rs 499 + taxes per month, or Rs 4,999 per year, with a free trial that includes order APIs but no live data. These are third-party figures; one was checked 13 Oct 2026.
  - Rate limits: 250 order requests and 300 market-data requests per minute, according to Groww's blog.
  - SEBI's retail algo framework applies to all broker APIs from 1 April 2026. It requires static IP registration and daily 2FA login. This is also a secondary source.
  - [Chittorgarh Groww API review](https://www.chittorgarh.com/broker/groww/api-for-algo-trading-review/173/); [Groww blog – API trading](https://groww.in/blog/api-trading-on-groww); [onetradejournal algo charges](https://onetradejournal.com/trading-apis/algo-trading-charges)

### Inferences
- Staying on Groww for MIS intraday is close to cost-neutral against Zerodha at notionals of Rs 67k or more.
- If the desk moves to 2-10 day swings, a zero-delivery-brokerage broker is worth about 0.05-0.1R per trade at Rs 1-2 lakh capital, and little at Rs 10 lakh or more.
- For CNC swings on Groww, stops would have to be GTT single-trigger orders: one GTT for the stop and a separate one for the target. Because OCO does not support CNC, the code must cancel the other GTT itself after one triggers. Otherwise there is a risk of a double sell.

### Gaps
- I could not confirm Groww's API subscription price or WebSocket limits on a Groww-owned page. Sources conflict on WebSocket limits: 1000 subscriptions versus 25 connections.

## Q6. Index and stock futures as a cheaper vehicle for intraday direction

### Takeaway
After Budget 2026, futures round-trip explicit cost is about 6 bps at Rs 10 lakh or more notional, against about 4 bps for MIS at the same size. Futures are no longer cheaper than cash intraday for a long-only liquid-stock trade, and they only help through leverage and the ability to go short. The Nifty lot of 65 has a contract value of about Rs 15-20 lakh by SEBI design. A single lot with a 0.8% stop risks about Rs 12-16k, which is 12-16% of a Rs 1 lakh account. Futures only become usable with 0.5% risk per trade at about Rs 20 lakh or more.

### Cited Findings
- SEBI's 1 Oct 2024 circular requires index derivatives to have a contract value of at least Rs 15 lakh at introduction, with lot sizes reviewed so that the value stays between Rs 15 and 20 lakh. [Zerodha Z-Connect on SEBI index derivative rules](https://zerodha.com/z-connect/business-updates/sebis-new-rules-for-index-derivatives-heres-whats-changing); [Business Standard](https://business-standard.com/markets/capital-market-news/nse-raises-minimum-contract-value-for-index-derivatives-124101900299_1.html)
- Index lot sizes were revised down, based on September 2025 average index prices:
  - Nifty 75 → 65.
  - Bank Nifty 35 → 30.
  - FinNifty 65 → 60.
  - Midcap Nifty 140 → 120.
  - Nifty Next 50 stayed at 25.
  - The first Nifty weekly expiry on the new lot was 6 Jan 2026.
  - A November 2026 source still lists Nifty at 65 and Bank Nifty at 30.
  - [Kotak Securities](https://www.kotaksecurities.com/news/index-derivative-lot-size-revision-2026); [Business Standard](https://www.business-standard.com/amp/markets/news/key-f-o-changes-from-today-lower-nifty-bank-nifty-lots-swiggy-3-more-to-debut-125123100084_1.html); [Lemonn](https://lemonn.co.in/blog/fno/new-sebi-fno-rules/)
- Futures STT has been 0.05% on sells since 1 April 2026, up from 0.02%. Groww's NSE futures transaction charge is 0.00173%. [Groww pricing – F&O](https://groww.in/pricing/futures-and-options); [Upstox explainer](https://upstox.com/news/personal-finance/tax/explained-how-the-stt-hike-on-equity-futures-and-options-affects-traders-and-investors/article-189260)

### Inferences
- Futures cost on Groww (my calculation): about 6.1 bps round trip at Rs 10 lakh notional, versus about 3.1 bps under the pre-April-2026 STT of 0.02%.
- One Nifty lot (about Rs 16 lakh) with a 0.6% stop risks about Rs 10k, or 0.5% of a Rs 20 lakh account.
  - Cost is about 6 bps explicit + about 1 bp slippage for index futures, which are deeply liquid. That is about 0.1R.
  - This is similar to MIS on a Rs 20 lakh account with a 0.8% stop (0.10-0.18R), so it is not a decisive advantage.
- Below about Rs 10 lakh capital, one Nifty lot forces either oversized risk or a stop too tight to survive noise. Index futures are not sensible for a Rs 1-5 lakh account at 0.5% risk per trade.
- Single-stock futures also carry SEBI minimum contract sizes, typically several lakh per lot, so the same issue applies.

### Gaps
- I found no sourced figure for current Nifty futures margin per lot (SPAN + exposure). Check Groww's or NSE's margin calculator.
- I did not find the current minimum contract value rule for single-stock futures, or whether stock lot sizes changed after the March 2026 NSE stock-lot revision. [NSE stock lot revision Mar 2026 summary](https://rhnvrm.github.io/stock-market-circulars/circulars/nse/2026/nse-2026-03-30-0840cf7155688f08-revision-in-market-lot-of-derivative-contracts-on-individual-stocks)
- I did not find the current Nifty index level, so the lot notional is given as the SEBI design band of Rs 15-20 lakh rather than a computed value.

# The AI desk

Intraday trading on NSE cash, decided by a machine-learning model and an LLM, under fixed risk limits.
It trades **on paper** from the Vercel function that already runs the daily investing worker. Real orders
through Groww need one more machine; see [Going live](#going-live).

![The AI desk](screenshots/ai-desk.png)

## What changed on 18 December 2026

Eighteen days of paper trading (934 setups) and a research pass (`reports/Making the intraday desk profitable.md`)
showed the setups have no edge before costs: -0.04R gross against about 0.29R of charges and slippage at a
0.8% stop. These changes follow from that:

- **The LLM is scored on what it picks, not on how much it skips.** Its score is now `(w - w_day) x R - c`:
  how the setups it takes compare with the ones it skips that day. Skipping everything scores zero, and it
  needs 30 takes on 10 days before it can gain any say. Under the old score a role that skipped everything
  looked skilful whenever setups lost, and would have been promoted. See `docs/harness.md`.
- **The trader no longer sees the model's overall track record.** When that record says nothing has been
  profitable, skipping every setup is the only sensible answer, and the answers say nothing about the setup
  in front of it.
- **Stops are at least 1.5% away** (was 0.8%), which cuts the cost of a trade from about 0.29R to 0.19R.
- **Setups against the Nifty's move so far today are skipped.** They were the worst slice in both the
  backtest (-0.37R vs -0.13R) and live (-0.43R vs -0.27R). Switch off with `with_index = 0`.
- **The desk flattens at 15:15** (was 15:05), the latest allowed before Groww's square-off.
- **A fifth setup: the opening-gap fade.** It fades a stock that opened 2% or more from the previous close
  and has not filled most of the gap by 09:30. On 40 days of Nifty 100 bars it was close to break-even after
  costs (-0.05R over 117 setups), the best of the five, and not yet evidence of an edge.
- **The desk watches the Nifty 100** (was 24 names), so rarer setups such as large gaps show up at all.
- **Every training run keeps the bars it fetched** in a `bar_archive` table, so the model's history grows
  past the 60 days Yahoo serves.
- **The model's report tests its picks against chance the way the desk trades**: against picking the same
  number of setups at random on each day, with a range from resampling whole days. On the Nifty 100 the
  picks were no better than chance (p = 0.31).

Strict mode stays the right setting: it trades only a score level that has been profitable, and none has.
The report's decisive next step needs money: a month of Groww's API (about Rs 499) to download 5-minute
bars back to 2020, which would test each setup on about 1,400 days instead of 40.

## What it found on its first run

Read this before anything else. On 12 November 2026 the desk was trained on every setup its four
generators produced in 24 liquid Nifty 50 stocks over the previous 60 days (2,186 setups), and judged
only on days the model had not seen:

| | Trades | Won | Each, after costs |
|---|---|---|---|
| Every setup, taken blindly | 1,288 | 37% | −0.24R |
| The model's best-scored 30% | 387 | 35% | −0.26R |

1R is the amount risked on a trade. The model's ranking skill was AUC 0.49, where 0.50 is a coin toss.
No setup type made money, and the model could not tell good setups from bad ones. Almost all of the loss
is costs: Groww's charges and slippage come to about 0.2% of a position per round trip and the setups have
no edge before costs. With the generators' original stops (about 0.3% away) the loss across all 2,186
setups was −0.73R a trade; widening every stop to at least 0.8% cut it to −0.26R, which is why the desk
does that.

This matches the published evidence collected in `reports/`: no study shows a retail intraday system,
with or without ML or an LLM, making money after costs on data like this. The desk is built so that
you can watch that question being answered with your own numbers and no money at risk. Its report says
in words whether an edge has appeared, and it retrains every evening.

## How a trade is decided

```
every 5 minutes, 09:30-14:30 IST
  4 generators ──► setup (entry, stop, target fixed here)
                     │  opening-range breakout · VWAP reversion · EMA pullback · momentum burst
                     ▼
  model ──────────► probability of a profit after costs, from 32 features of that bar
                     │  below the floor: skipped, but still followed to its outcome
                     ▼
  LLM trader ─────► take or skip, and a size from 0 to 1 (never above 1, never a price)
                     ▼
  risk manager ───► size from the risk per trade; daily loss limit; max positions; entry window
                     ▼
  paper fill at the last price, stop and target checked on every later bar, flat by 15:05
```

- **Generators** (`worker/thunderbot/strategy/`) are plain rules. Each fires at most once per stock per
  day. Stops closer than 0.8% are widened and the target moved to keep the same reward-to-risk.
- **Features** (`ai/features.py`) use only bars that had closed: recent returns, distance from VWAP,
  volatility, volume against the same time on earlier days, RSI, the opening range, yesterday's high and
  low, the Nifty's move and the stock's strength against it, time of day. Directional features are
  signed so that positive means "in the direction of the trade".
- **The model** (`ai/gbm.py`) is 60 gradient-boosted trees of depth 2, written out in this repository:
  numpy to train, plain Python to predict, stored as JSON in the `models` table. It is small on purpose;
  a larger one scored worse than chance out of sample.
- **Training** (`ai/train.py`) is walk-forward: fit on all days before a block of five, score that block,
  move on. Labels are real outcomes with the backtester's fills (next bar's open, stop before target in
  the same bar, flat at 15:05), slippage and charges. The saved model is then fitted on every day.
- **The LLM** (`llm/trader.py`) is any OpenAI-compatible chat endpoint. It sees the setup, the model's
  score and track record, the market so far today, the last hour of bars, the account's day, and the
  lessons from earlier sessions. Its prompt and reply are stored with every decision. If the call fails
  the trade is skipped (`TB_LLM_FAIL_MODE=reject`).
- **Every setup is followed** to its stop, target or the close whether or not it was taken, so the tape
  shows what each skip was worth.
- **After the close** the desk records the day, asks the LLM for a short review and up to four lessons
  (kept in the control row `ai_memory`, the newest eight shown to the trader), and queues a retrain.

### Learning and Strict

- **Learning** (default): trade the best-scored 30% of setups whatever the report says, so that there is
  a paper record. Expect it to lose about a quarter of the risk on each trade until an edge appears.
- **Strict**: trade only setups the model expects to make money. On the first report no score level was
  profitable, so Strict would not have traded at all.

## Set it up

Nothing new to deploy: the desk runs inside `/api/worker` on each scheduled call.

1. Apply `supabase/migrations/20261112000000_ai_desk.sql` (a `models` table and the `train` job kind) and
   `20261113000000_secrets.sql` (the encrypted key store).
2. Connect an LLM (optional; without it the model decides alone). Open **Setup → LLM** on the dashboard,
   pick a provider, paste a key, press **Check key**, choose a model from the list the provider returns,
   and press **Save and test**. The key is stored encrypted in your own database and the worker uses it
   from its next pass.

   The same thing can still be done with environment variables where the worker runs: `LLM_API_KEY`,
   `LLM_BASE_URL` (for example `https://api.x.ai/v1` or `https://api.groq.com/openai/v1`) and `LLM_MODEL`.
   A key saved in Setup takes precedence. `TB_LLM_ENABLED=false` switches the LLM off while leaving the
   key in place. `TB_AI_SYMBOLS` changes the stocks watched (the default is the Nifty 100).
3. Open the dashboard's **Desk** and press **Start paper trading**. The first call trains a model (under a
   minute). Risk limits are under **Setup → Desk limits**.

Supabase's scheduler calls the worker every five minutes in market hours, which is what the desk needs.
Vercel's own 15-minute schedule is too coarse by itself; keep the Supabase scheduler connected.

## Going live

The desk on Vercel cannot place real orders. Since 1 April 2026 brokers accept API orders only from a
static IP registered to the account, and a serverless function has no address of its own
(`docs/no-server.md`, "What needs a static IP").

For real orders, run the trading engine on a machine with such an address (a small Mumbai VPS, or a
home line with a static IP). It uses the same generators, the same model (read from Supabase at the
start of each day) and the same LLM:

```bash
# /etc/thunderbot.env on that machine (see worker/.env.example)
TB_STRATEGY=ai
GROWW_API_KEY=...            GROWW_TOTP_SECRET=...
TB_EXPECTED_STATIC_IP=...    TB_LIVE_TRADING_ENABLED=true
LLM_API_KEY=...              LLM_BASE_URL=...            LLM_MODEL=...
SUPABASE_URL=...             SUPABASE_SERVICE_ROLE_KEY=...

thunderbot paper                              # first: the engine on Groww's live prices, simulated orders
thunderbot live --i-understand-the-risks      # real MIS orders, each with a stop order at the broker
```

`docs/runbook.md` has the staged rollout. The dashboard's "Before real money" list shows where you
stand: an out-of-sample edge in the model's report, and at least 100 paper trades with a profit after
costs. Neither is true yet. The engine does not enforce that list; the three live-trading switches
above are yours to turn.

## What to check when it looks wrong

| Symptom | Likely cause |
|---|---|
| "No LLM connected" | No key is saved in Setup and the three `LLM_*` variables are not all set where the worker runs. |
| Every decision says "LLM error" | Wrong key, base URL or model id; the message is in the tape row. |
| No setups all day | Normal on quiet days. The generators fire a couple of hundred times a day across the Nifty 100; in Strict mode none pass until a score level has been profitable. |
| "No prices from Yahoo" | Yahoo refused the function's address for a while. The desk tries again on the next bar. |
| The model card says training failed | Open Activity for the error. Fewer than 20 trading days of history, or Yahoo returned nothing. |

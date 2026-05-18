# SIGNAL DECK FUTURES

An AI-powered paper-trading analysis engine for **MES / ES** (and any other futures symbol you point it at). It takes a single instruction — *"give me today's signal"* — and runs a structured **6-step framework** with live web data, then returns a fully formatted trade plan with entry, stop, targets, scorecard, and source URLs.

> **Educational tool only. Not financial advice. Paper trading only.**
> Futures are leveraged instruments. ~70–90% of retail traders lose money. Never trade real money based solely on AI-generated signals.

---

## What it does

For every request, the model:

1. **Pulls real-time data** — current price, ON high/low, prior day H/L/C, session, volume.
2. **Scans MACD momentum** — multi-timeframe trend alignment.
3. **Checks RSI + VWAP** — overbought/oversold + intraday bias.
4. **Looks at CVD divergence** — does flow agree with price?
5. **Matches historical patterns** — has this setup played out before?
6. **Scans news + macro** — Fed, CPI, NFP, geopolitics, bond yields, VIX.

Output is the structured `MES/ES FUTURES SIGNAL` block with:

- `ACTION: LONG / SHORT / WAIT`
- Entry / Stop / T1 / T2 with $-risk in MES *and* ES terms
- Key levels, scorecard, exit triggers, risk rules
- News impact + sentiment
- Source URLs for every data point

The full system prompt lives in [`prompts/system_prompt.md`](prompts/system_prompt.md) — read it, tweak it, make it yours.

---

## Three ways to run it

### Option A — Web app (recommended)

```bash
git clone https://github.com/manuzz22/trading.git
cd trading
pip install -r requirements.txt
cp .env.example .env
# edit .env and paste your OpenAI API key
uvicorn app:app --reload --port 8000
```

Open <http://localhost:8000>, pick an instrument, click **Run Analysis**.

The frontend posts to `POST /api/signal` and renders the result. Health check at `GET /health`.

### Option B — Command line

```bash
pip install -r requirements.txt
cp .env.example .env  # add your API key

python cli.py                                    # default: MES
python cli.py --instrument ES
python cli.py --instrument CL --question "I'm long crude at 103.05, what's my plan?"
```

Easy to drop into a cron job, e.g. *"every weekday at 9:25 ET, send me a pre-open signal."*

### Option C — Use it as a ChatGPT Custom GPT (no code)

If you don't want to host anything:

1. Go to <https://chatgpt.com/gpts/editor> → **Create**.
2. **Name:** `SIGNAL DECK FUTURES`
3. **Instructions:** paste the entire contents of [`prompts/system_prompt.md`](prompts/system_prompt.md).
4. **Capabilities:** enable **Web Browsing**.
5. Save → done. You now have the same plugin as a chat-based GPT, no API key required (uses your ChatGPT subscription).

---

## Architecture

```
trading/
├── app.py                  # FastAPI server (POST /api/signal)
├── cli.py                  # Same flow, terminal version
├── prompts/
│   └── system_prompt.md    # The brains — edit this to tune behavior
├── static/
│   └── index.html          # Minimal dark-mode UI
├── requirements.txt
├── .env.example
└── README.md
```

Everything routes through the **OpenAI Responses API** with the built-in `web_search` tool enabled. The system prompt is loaded fresh on every call, so editing `prompts/system_prompt.md` takes effect immediately on the next request — no rebuild needed.

---

## Configuration

| Env var               | Default     | Notes |
|-----------------------|-------------|-------|
| `OPENAI_API_KEY`      | *(required)* | Get from <https://platform.openai.com/api-keys> |
| `SIGNAL_DECK_MODEL`   | `gpt-4.1`   | Any Responses-API + web_search-capable model (`gpt-4.1`, `gpt-4o`, `gpt-5`, etc.) |

---

## API reference

### `POST /api/signal`

```json
{
  "instrument": "MES",
  "user_question": "Run the full 6-step analysis and give me today's signal."
}
```

Response:

```json
{
  "signal": "═══════════════════════════════════════\nMES/ES FUTURES SIGNAL\n...",
  "model": "gpt-4.1",
  "sources": ["https://www.cnbc.com/...", "https://www.tradingview.com/..."]
}
```

A single call typically takes **15–45 seconds** because the model performs multiple live web searches.

### `GET /health`

```json
{ "status": "ok", "model": "gpt-4.1", "key_configured": true }
```

---

## Customizing

- **Different instrument focus** (e.g. crude oil, gold, NQ) → just change the symbol in the request; the system prompt's framework generalizes. For deeper specialization, fork `prompts/system_prompt.md` and adapt the contract specs / dollar math.
- **Tighter risk rules** → edit the `RISK MANAGEMENT RULES` section of the prompt.
- **Different output format** → edit the `OUTPUT FORMAT` section.
- **Different model** → set `SIGNAL_DECK_MODEL` in `.env`.

---

## Cost notes

Each request fires roughly **3–6 web_search calls** plus one chat completion. On `gpt-4.1` expect **~$0.05–$0.20 per signal** depending on how chatty the model is. Watch your usage at <https://platform.openai.com/usage>.

---

## Disclaimer

This software is provided for educational and paper-trading practice only. It does not constitute financial, investment, legal, or tax advice. Past patterns do not predict future results. The author and contributors accept no liability for any losses incurred from using this tool. **Do not trade real money based solely on AI-generated signals.**

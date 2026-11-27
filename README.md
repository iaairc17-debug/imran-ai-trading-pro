# Imran AI Trading Pro — starter v1.0

This is a personal-use Flask web app with:
- Live public Binance spot candles for BTC/ETH/SOL/BNB/XRP/ADA/DOGE (USDT pairs)
- Gold XAU/USD candles through Twelve Data (API key required)
- Screenshot upload + candle data sent to an OpenAI vision-capable model
- BUY / SELL / WAIT analysis report, risk notes, invalidation and targets when defensible

## Important
- This app does NOT place trades or connect to your Exness/Binance account.
- AI outputs are not guaranteed. Always verify prices, spreads, contract specifications and risk.
- Binance spot candles are not the same as Binance futures or Exness CFD prices.
- Gold data availability, latency and API limits depend on your Twelve Data plan.
- The OpenAI API key is a separate API credential and may incur usage charges.
- Never put API keys in browser code or share them in chat.

## Run on a computer/server
1. Install Python 3.10+.
2. Unzip this folder and open a terminal inside it.
3. Install dependencies: `pip install -r requirements.txt`
4. Set environment variables:
   - `OPENAI_API_KEY` = your OpenAI API key
   - `TWELVEDATA_API_KEY` = your Twelve Data API key (for Gold)
   - Optional `OPENAI_MODEL` = a vision-capable model available to your API account
5. Start: `python app.py`
6. Open `http://127.0.0.1:5000`

For deployment, use a private service on a trusted host with start command:
`gunicorn app:app`

Set the same environment variables in the hosting provider's secret/environment settings.
Use HTTPS and add authentication before exposing this personal dashboard publicly.

import os
import base64
import requests
from flask import Flask, request, jsonify, render_template_string
from openai import OpenAI

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

HTML = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Imran AI Trading Pro</title>
<script src="https://unpkg.com/lightweight-charts@4.2.2/dist/lightweight-charts.standalone.production.js"></script>
<style>
:root{--bg:#0b1220;--panel:#121d2e;--line:#26364d;--muted:#9fb0c7;--txt:#edf4ff;--blue:#3b82f6}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:15px system-ui,Arial}
header{padding:18px 16px;background:#101a2a;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:2}
h1{font-size:20px;margin:0}header p{color:var(--muted);font-size:12px;margin:4px 0 0}
main{max-width:1000px;margin:auto;padding:14px;display:grid;gap:14px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px}
.controls{display:grid;grid-template-columns:1fr 1fr;gap:10px}
label{display:block;color:var(--muted);font-size:12px;margin-bottom:5px}
select,input,button{width:100%;border-radius:9px;padding:11px;background:#0d1727;color:var(--txt);border:1px solid #344761;font-size:14px}
button{background:var(--blue);border:0;font-weight:700;cursor:pointer}
button:disabled{opacity:.5}
#chart{height:340px;width:100%;margin-top:12px}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.small{color:var(--muted);font-size:12px}.full{grid-column:1/-1}
#result{white-space:pre-wrap;line-height:1.55;font-size:14px}
.pill{display:inline-block;padding:5px 10px;border-radius:99px;background:#243650;color:#cfe0fa;font-size:12px}
.warning{color:#fbbf24}.price{font-size:20px;font-weight:750}
@media(min-width:700px){.controls{grid-template-columns:repeat(4,1fr)}}
</style></head>
<body>
<header><h1>IMRAN AI TRADING PRO</h1><p>Personal chart analysis • Gold + Major Crypto • Scalping & Intraday</p></header>
<main>
<section class="panel">
 <div class="controls">
  <div><label>Market</label><select id="symbol">
   <option value="XAUUSD">Gold — XAU/USD</option><option value="BTCUSDT">BTC/USDT</option>
   <option value="ETHUSDT">ETH/USDT</option><option value="SOLUSDT">SOL/USDT</option>
   <option value="BNBUSDT">BNB/USDT</option><option value="XRPUSDT">XRP/USDT</option>
   <option value="ADAUSDT">ADA/USDT</option><option value="DOGEUSDT">DOGE/USDT</option>
  </select></div>
  <div><label>Timeframe</label><select id="interval">
   <option>1m</option><option selected>5m</option><option>15m</option><option>1h</option><option>4h</option><option>1d</option>
  </select></div>
  <div><label>Trading style</label><select id="style"><option>Scalping</option><option>Intraday</option><option>Both</option></select></div>
  <div><label>Refresh</label><button id="refresh">Refresh live chart</button></div>
 </div>
 <div class="row" style="margin-top:12px"><span class="pill" id="marketStatus">Waiting for market data</span><span class="price" id="lastPrice">—</span></div>
 <div id="chart"></div>
 <p class="small">Crypto data: Binance public market feed. Gold data: Twelve Data API (requires your API key). Chart feed may be delayed depending on provider/plan.</p>
</section>
<section class="panel">
 <h3 style="margin:0 0 10px">AI analysis</h3>
 <label>Optional chart screenshot (PNG/JPG/WEBP)</label>
 <input id="image" type="file" accept="image/png,image/jpeg,image/webp">
 <p class="small">Screenshot upload ke sath live candle data bhi AI ko bheja jayega, agar live feed available ho.</p>
 <button id="analyze">ANALYZE MARKET</button>
 <p class="small warning">Analysis educational hai, guaranteed signal nahi. AI ke result ko independently verify karein.</p>
</section>
<section class="panel">
 <div class="row" style="justify-content:space-between"><h3 style="margin:0">Analysis report</h3><span class="pill" id="signal">WAIT</span></div>
 <div id="result" style="margin-top:12px">Select a market and tap “Analyze Market”.</div>
</section>
</main>
<script>
let chart, candleSeries, currentCandles=[];
function initChart(){
 const el=document.getElementById('chart');
 chart=LightweightCharts.createChart(el,{layout:{background:{color:'#121d2e'},textColor:'#c8d5e6'},
  grid:{vertLines:{color:'#1e2b3d'},horzLines:{color:'#1e2b3d'}},
  rightPriceScale:{borderColor:'#344761'},timeScale:{borderColor:'#344761',timeVisible:true,secondsVisible:false}});
 candleSeries=chart.addCandlestickSeries({upColor:'#16a36a',downColor:'#e05260',borderUpColor:'#16a36a',borderDownColor:'#e05260',wickUpColor:'#16a36a',wickDownColor:'#e05260'});
 new ResizeObserver(()=>chart.applyOptions({width:el.clientWidth})).observe(el);
}
async function loadMarket(){
 const symbol=document.getElementById('symbol').value, interval=document.getElementById('interval').value;
 const status=document.getElementById('marketStatus'); status.textContent='Loading…';
 try{
  const r=await fetch(`/api/market?symbol=${encodeURIComponent(symbol)}&interval=${encodeURIComponent(interval)}`);
  const d=await r.json(); if(!r.ok) throw new Error(d.error||'Market data error');
  currentCandles=d.candles; candleSeries.setData(currentCandles);
  chart.timeScale().fitContent();
  document.getElementById('lastPrice').textContent=d.price ? Number(d.price).toLocaleString(undefined,{maximumFractionDigits:5}) : '—';
  status.textContent=`${d.source} • ${d.candles.length} candles`;
 }catch(e){status.textContent='Feed unavailable';document.getElementById('result').textContent=e.message;}
}
async function analyze(){
 const btn=document.getElementById('analyze'), result=document.getElementById('result');
 btn.disabled=true;btn.textContent='ANALYZING…';result.textContent='AI market analysis is running…';
 try{
  const fd=new FormData(); fd.append('symbol',document.getElementById('symbol').value);
  fd.append('interval',document.getElementById('interval').value);fd.append('style',document.getElementById('style').value);
  fd.append('candles',JSON.stringify(currentCandles.slice(-100)));
  const file=document.getElementById('image').files[0];if(file)fd.append('image',file);
  const r=await fetch('/api/analyze',{method:'POST',body:fd});const d=await r.json();
  if(!r.ok) throw new Error(d.error||'Analysis failed');
  result.textContent=d.analysis;document.getElementById('signal').textContent=d.signal||'REVIEW';
 }catch(e){result.textContent=e.message;}
 finally{btn.disabled=false;btn.textContent='ANALYZE MARKET';}
}
initChart();loadMarket();
document.getElementById('refresh').onclick=loadMarket;
document.getElementById('analyze').onclick=analyze;
document.getElementById('symbol').onchange=loadMarket;
document.getElementById('interval').onchange=loadMarket;
</script></body></html>
"""

@app.get("/")
def home():
    return render_template_string(HTML)

@app.get("/api/market")
def market():
    symbol = request.args.get("symbol", "BTCUSDT").upper()
    interval = request.args.get("interval", "5m")
    allowed = {"1m","5m","15m","1h","4h","1d"}
    if interval not in allowed:
        return jsonify(error="Unsupported timeframe"), 400
    try:
        if symbol == "XAUUSD":
            key = os.getenv("TWELVEDATA_API_KEY")
            if not key:
                return jsonify(error="Gold feed ke liye TWELVEDATA_API_KEY configure karein. Crypto feed bina key chal sakti hai."), 503
            iv = {"1m":"1min","5m":"5min","15m":"15min","1h":"1h","4h":"4h","1d":"1day"}[interval]
            resp = requests.get("https://api.twelvedata.com/time_series",
                params={"symbol":"XAU/USD","interval":iv,"outputsize":150,"apikey":key}, timeout=20)
            data = resp.json()
            if "values" not in data:
                return jsonify(error=data.get("message","Gold provider returned no candles")), 502
            values = list(reversed(data["values"]))
            candles = [{"time":int(__import__("datetime").datetime.fromisoformat(v["datetime"]).replace(tzinfo=__import__("datetime").timezone.utc).timestamp()),
                        "open":float(v["open"]),"high":float(v["high"]),"low":float(v["low"]),"close":float(v["close"])} for v in values]
            return jsonify(candles=candles,price=candles[-1]["close"],source="Twelve Data")
        if not symbol.endswith("USDT") or len(symbol) > 15:
            return jsonify(error="Unsupported crypto symbol"), 400
        resp = requests.get("https://data-api.binance.vision/api/v3/klines",
            params={"symbol":symbol,"interval":interval,"limit":150},timeout=20)
        data=resp.json()
        if not isinstance(data,list):
            return jsonify(error=data.get("msg","Binance feed error")),502
        candles=[{"time":int(x[0]/1000),"open":float(x[1]),"high":float(x[2]),"low":float(x[3]),"close":float(x[4])} for x in data]
        return jsonify(candles=candles,price=candles[-1]["close"] if candles else None,source="Binance")
    except Exception as e:
        return jsonify(error=f"Market feed error: {str(e)}"),502

@app.post("/api/analyze")
def analyze():
    api_key=os.getenv("OPENAI_API_KEY")
    if not api_key:
        return jsonify(error="AI analysis ke liye server par OPENAI_API_KEY set karna zaroori hai."),503
    symbol=request.form.get("symbol","Unknown")
    interval=request.form.get("interval","5m")
    style=request.form.get("style","Both")
    candles=request.form.get("candles","[]")[:30000]
    prompt=f"""You are a cautious technical market analyst. Analyze {symbol} on {interval}, trading style {style}.
Use the provided candle data and optional chart screenshot. Do not invent exact prices or claim certainty.
Return concise sections:
1) Decision: BUY / SELL / WAIT (WAIT unless evidence is sufficiently clear)
2) Trend and market structure (BOS/CHoCH only if visible/derivable; distinguish confirmed from possible)
3) Support/resistance and liquidity observations
4) Entry zone, invalidation/stop loss, TP1/TP2/TP3 only if defensible; otherwise say not enough data
5) Risk/reward and what would invalidate the idea
6) Confidence: Low/Medium/High with a short reason
Mention screenshot/data mismatch or insufficient context. Never guarantee profit. This is analysis, not execution.
Candle data JSON (oldest to newest): {candles}"""
    content=[{"type":"input_text","text":prompt}]
    image=request.files.get("image")
    if image:
        if image.mimetype not in ("image/png","image/jpeg","image/webp"):
            return jsonify(error="Please upload PNG, JPG or WEBP image."),400
        raw=image.read()
        if len(raw)>6*1024*1024:
            return jsonify(error="Image is too large; maximum 6 MB."),400
        b64=base64.b64encode(raw).decode("ascii")
        content.append({"type":"input_image","image_url":f"data:{image.mimetype};base64,{b64}","detail":"high"})
    try:
        client=OpenAI(api_key=api_key)
        response=client.responses.create(model=os.getenv("OPENAI_MODEL","gpt-6.2-astra"),
            input=[{"role":"user","content":content}])
        output=response.output_text
        first=output.strip().upper()
        signal="BUY" if "DECISION: BUY" in first or "BUY" == first[:3] else ("SELL" if "DECISION: SELL" in first or "SELL" == first[:4] else "WAIT")
        return jsonify(analysis=output,signal=signal)
    except Exception as e:
        return jsonify(error=f"AI request failed: {str(e)}"),502

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=int(os.getenv("PORT","5000")),debug=False)

import csv, pathlib, math, statistics as st, json
from datetime import datetime, timezone
from helios.utils.io_utils import write_text_atomic, append_csv_atomic

LOGS = pathlib.Path("logs"); LOGS.mkdir(exist_ok=True)
DEC = LOGS / "decisions.csv"
TRADES = LOGS / "trades.csv"
EQUITY = LOGS / "equity_v3.csv"
METRICS = pathlib.Path("reports/backtest_metrics.json")

fee_bps = 5     # 0.05%/trade
slip_bps = 3    # 0.03%/trade
equity = 10000.0
position = 0      # -1,0,1 (short/flat/long)
entry_px = None
wins = 0; losses = 0
equity_series = []

rows = list(csv.DictReader(DEC.open("r",encoding="utf-8",errors="ignore"))) if DEC.exists() else []
if rows and "price" not in rows[0]:
    # fallback: no price column
    for r in rows: r["price"]="0"

# ensure headers
if not TRADES.exists():
    with TRADES.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(["ts_utc","side","qty","price","pnl","fees","note"])

def trade(side, px, note):
    global position, entry_px, equity, wins, losses
    qty = 1.0  # toy size
    fees = equity * (fee_bps/10000.0)
    pnl = 0.0
    if side in ("BUY","SELL") and entry_px is not None and position != 0:
        # close prior position
        # realized pnl: (px - entry_px) * position * k; toy k=qty*0.001 of equity
        k = equity*0.001
        pnl = (px - entry_px) * position * (k/ max(1.0, entry_px))
    equity += pnl - fees
    if pnl > 0: wins += 1
    elif pnl < 0: losses += 1
    with TRADES.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([rows_i_ts, side, f"{qty:.2f}", f"{px:.2f}", f"{pnl:.2f}", f"{fees:.2f}", note])

rets = []
prev_eq = equity
for r in rows:
    rows_i_ts = r.get("ts_utc","")
    a = (r.get("action") or "").upper()
    px = float(r.get("price","0") or 0)
    z  = float(r.get("z","0") or 0)
    # mark-to-market (toy): small drift by |z|
    equity *= (1.0 + min(0.001, abs(z)/1000))
    # signals: change position when action changes vs implied position
    target = 0 if a=="FLAT" else (1 if a=="LONG" else -1)
    if target != position:
        side = "BUY" if target==1 else ("SELL" if target==-1 else ("SELL" if position==1 else "BUY"))
        note = f"pos {position}->{target} action={a}"
        trade(side, px, note)
        position = target
        entry_px = px if position!=0 else None
    # record equity snapshot
    equity_series.append((rows_i_ts, equity))
    ret = (equity - prev_eq)/max(1.0, prev_eq)
    rets.append(ret)
    prev_eq = equity

# write equity series
with EQUITY.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["ts_utc","equity"]); w.writerows(equity_series)

# metrics
mdd = 0.0; peak = -1e18
for _,eq in equity_series:
    peak = max(peak, eq)
    mdd = max(mdd, (peak-eq)/peak if peak>0 else 0)
sharpe = 0.0
if rets:
    mu = st.mean(rets)
    sd = st.pstdev(rets) or 1e-9
    sharpe = (mu/sd) * (252**0.5)  # approximate
metrics = {"final_equity": round(equity,2), "max_drawdown": round(mdd,4), "win": wins, "loss": losses, "sharpe": round(sharpe,3)}
METRICS.parent.mkdir(exist_ok=True, parents=True)
METRICS.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
print("Backtester v3 done -> trades.csv, equity_v3.csv, backtest_metrics.json")

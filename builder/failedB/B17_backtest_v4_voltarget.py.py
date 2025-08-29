import csv, pathlib, statistics as st, json
from helios.layer1.ingest import load_prices
from helios.layer2.zsignal import zscore_signal

LOGS = pathlib.Path("logs"); LOGS.mkdir(exist_ok=True)
DEC  = LOGS/"decisions.csv"
ECSV = LOGS/"equity_v4.csv"
TCSV = LOGS/"trades_v4.csv"
RPT  = pathlib.Path("reports/backtest_v4_metrics.json")

# Hyperparams (toy defaults)
fee_bps   = 5     # 0.05% per entry/exit
slip_bps  = 3     # 0.03% per entry/exit
target_vol= 0.02  # daily 2% (toy)
size_cap  = 0.02  # max 2% notional per step

rows = list(csv.DictReader(DEC.open("r",encoding="utf-8",errors="ignore"))) if DEC.exists() else []
prices = [float(r.get("price","0") or 0) for r in rows] if rows else []
zs     = [float(r.get("z","0") or 0) for r in rows] if rows else []

equity=10000.0; peak=equity; dd_max=0.0
size = 0.0   # fraction
pos  = 0     # -1/0/1
wins=los=0
equity_series=[]

if not TCSV.exists():
    with TCSV.open("w",newline="",encoding="utf-8") as f:
        csv.writer(f).writerow(["ts_utc","action","size","price","fees","pnl","note"])

def vol_size(rets_win=20):
    # realized vol from price % changes
    if len(prices)<rets_win+1: return 0.0
    rets=[]
    for i in range(-rets_win,0):
        p0=prices[i-1] or 1.0; p1=prices[i] or 1.0
        rets.append((p1-p0)/max(1.0,p0))
    vol=st.pstdev(rets) if rets else 0.0
    if not vol or vol==0: return 0.0
    return min(size_cap, target_vol/vol)

prev_eq=equity
for i,r in enumerate(rows):
    ts=r.get("ts_utc","")
    a=(r.get("action","") or "").upper()
    px=float(r.get("price","0") or 0)
    z =float(r.get("z","0") or 0)

    # sizing & turnover costs on action changes
    tgt_pos = 0 if a=="FLAT" else (1 if a=="LONG" else -1)
    if tgt_pos != pos:
        new_size = vol_size()
        # fees+slippage proportional to turnover (|Δposition| * size)
        turn = abs(tgt_pos - pos) * max(size, new_size)
        fees = equity * turn * (fee_bps+slip_bps)/10000.0
        equity -= fees
        note=f"pos {pos}->{tgt_pos} size {size:.4f}->{new_size:.4f}"
        with TCSV.open("a",newline="",encoding="utf-8") as f:
            csv.writer(f).writerow([ts,a,f"{new_size:.4f}",f"{px:.2f}",f"{fees:.2f}", "0.00", note])
        pos = tgt_pos
        size = new_size

    # mark-to-market (toy): equity drifts slightly with |z| scaled by size
    drift = min(0.001, abs(z)/1000) * size
    equity *= (1.0 + drift)

    # track returns, dd
    equity_series.append((ts,equity))
    if equity>peak: peak=equity
    dd = (peak-equity)/peak if peak>0 else 0
    if dd>dd_max: dd_max=dd

# compute metrics
rets=[]
for j in range(1,len(equity_series)):
    eq0=equity_series[j-1][1]; eq1=equity_series[j][1]
    rets.append((eq1-eq0)/max(1.0,eq0))
mu=st.mean(rets) if rets else 0.0
sd=st.pstdev(rets) if rets else 0.0
sharpe=(mu/sd)*(252**0.5) if sd else 0.0

with ECSV.open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["ts_utc","equity"]); w.writerows(equity_series)
RPT.write_text(json.dumps({"final_equity":round(equity,2),"max_drawdown":round(dd_max,4),"sharpe":round(sharpe,3),
                           "fee_bps":fee_bps,"slip_bps":slip_bps,"target_vol":target_vol,"size_cap":size_cap}, indent=2), encoding="utf-8")
print("Backtest v4 -> equity_v4.csv, trades_v4.csv, backtest_v4_metrics.json")

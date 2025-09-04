import csv, pathlib, math
LOGS = pathlib.Path("logs")
dec = LOGS / "decisions.csv"
eq = LOGS / "equity_v2.csv"
fee_bps = 5      # 0.05% per trade
slip_bps = 3     # 0.03% per trade
equity = 10000.0
highwater = equity
dd_max = 0.0
rows = list(csv.DictReader(dec.open("r", encoding="utf-8", errors="ignore"))) if dec.exists() else []
with eq.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["ts_utc","equity","dd","comment"])
    for r in rows:
        a = (r.get("action") or "").upper()
        z = abs(float(r.get("z","0") or 0))
        # toy pnl: z drives micro move; apply fee+slippage if traded
        pnl = 0.0
        traded = a in ("LONG","SHORT")
        if traded:
            move = min(0.0015, z/100)  # clamp
            pnl  = equity * move
            # fees & slippage
            cost = equity * (fee_bps+slip_bps)/10000.0
            pnl -= cost
        equity += pnl
        highwater = max(highwater, equity)
        dd = (highwater - equity)/highwater if highwater>0 else 0
        dd_max = max(dd_max, dd)
        w.writerow([r.get("ts_utc",""), f"{equity:.2f}", f"{dd:.4f}", f"pnl={pnl:.2f}"])
(pathlib.Path("reports/backtest_v2_summary.txt")
 ).write_text(f"final_equity={equity:.2f}\nmax_drawdown={dd_max:.4f}\nfee_bps={fee_bps}\nslip_bps={slip_bps}\n", encoding="utf-8")
print("backtest_v2 done")

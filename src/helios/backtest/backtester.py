from __future__ import annotations
import csv, math, pathlib
from dataclasses import dataclass
from typing import List, Optional, Iterable

@dataclass
class Fill:
    ts_utc: str
    side: str           # "BUY" or "SELL"
    px: float
    qty: float
    fee: float

@dataclass
class TradeSummary:
    entry_ts: str
    exit_ts: str
    side: str           # LONG/SHORT
    entry_px: float
    exit_px: float
    pnl: float
    ret_pct: float
    bars: int

@dataclass
class BTConfig:
    fee_bps: float = 5.0
    slip_bps: float = 3.0
    notional: float = 10_000.0  # AUD per position
    qty_decimals: int = 8

def _bps(x: float, bps: float) -> float:
    return x * (bps/10_000.0)

def _round_qty(q: float, dec: int) -> float:
    p = 10 ** dec
    return math.floor(q * p) / p

def backtest_from_decisions(decisions_csv: str, cfg: Optional[BTConfig] = None, out_dir: Optional[str] = None) -> dict:
    """
    Very simple backtester:
    - Interprets action column: LONG, SHORT, FLAT (flat closes any open)
    - Uses price column for fills.
    - Applies fee & slippage on each fill.
    - Outputs fills.csv and trades.csv to out_dir (default: reports/backtests/last/)
    """
    cfg = cfg or BTConfig()
    dec_p = pathlib.Path(decisions_csv)
    if not dec_p.exists():
        raise FileNotFoundError(decisions_csv)
    rows = list(csv.DictReader(dec_p.open("r", encoding="utf-8", errors="ignore")))
    out_dir = pathlib.Path(out_dir) if out_dir else pathlib.Path("reports/backtests/last")
    out_dir.mkdir(parents=True, exist_ok=True)
    fills: List[Fill] = []
    trades: List[TradeSummary] = []
    pos = None  # ("LONG"|"SHORT", entry_px, entry_ts)
    bars_in_trade = 0

    for r in rows:
        ts = r.get("ts_utc","")
        action = (r.get("action","") or "FLAT").upper()
        try:
            px = float(r.get("price", "nan"))
        except Exception:
            continue
        bars_in_trade += 1

        # desired position side
        desired = "FLAT"
        if action in ("LONG","SHORT"):
            desired = action

        def open_pos(side: str):
            nonlocal pos
            if pos: 
                return
            # Slippage on entry: move price by slip bps adverse
            slip = _bps(px, cfg.slip_bps)
            ent_px = px + slip if side == "LONG" else px - slip
            qty = _round_qty(cfg.notional / max(ent_px, 1e-9), cfg.qty_decimals)
            fee = _bps(ent_px*qty, cfg.fee_bps)
            fills.append(Fill(ts, "BUY" if side=="LONG" else "SELL", ent_px, qty, fee))
            pos = (side, ent_px, ts, qty)

        def close_pos(reason: str = "flat"):
            nonlocal pos, bars_in_trade
            if not pos: 
                return
            side, ent_px, ent_ts, qty = pos
            slip = _bps(px, cfg.slip_bps)
            ext_px = px - slip if side == "LONG" else px + slip
            fee = _bps(ext_px*qty, cfg.fee_bps)
            fills.append(Fill(ts, "SELL" if side=="LONG" else "BUY", ext_px, qty, fee))
            # PnL
            pnl = (ext_px - ent_px)*qty if side=="LONG" else (ent_px - ext_px)*qty
            pnl -= fee  # exit fee
            pnl -= _bps(ent_px*qty, cfg.fee_bps)  # entry fee (already counted into fills; include in trade PnL)
            ret_pct = pnl / (ent_px*qty) if ent_px*qty else 0.0
            trades.append(TradeSummary(ent_ts, ts, side, ent_px, ext_px, pnl, ret_pct, bars_in_trade))
            pos = None
            bars_in_trade = 0

        if desired == "LONG":
            if not pos:
                open_pos("LONG")
            elif pos and pos[0] == "SHORT":
                close_pos("flip")
                open_pos("LONG")
        elif desired == "SHORT":
            if not pos:
                open_pos("SHORT")
            elif pos and pos[0] == "LONG":
                close_pos("flip")
                open_pos("SHORT")
        else:
            # FLAT -> close any position
            if pos:
                close_pos("flat")

    # Close at end of file
    if pos:
        close_pos("eof")

    # Write outputs
    fcsv = out_dir/"fills.csv"
    tcsv = out_dir/"trades.csv"
    with fcsv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ts_utc","side","px","qty","fee"])
        for x in fills: w.writerow([x.ts_utc, x.side, f"{x.px:.8g}", f"{x.qty:.8g}", f"{x.fee:.8g}"])
    with tcsv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["entry_ts","exit_ts","side","entry_px","exit_px","pnl","ret_pct","bars"])
        for t in trades: w.writerow([t.entry_ts, t.exit_ts, t.side, f"{t.entry_px:.8g}", f"{t.exit_px:.8g}", f"{t.pnl:.8g}", f"{t.ret_pct:.6f}", t.bars])

    total_pnl = sum(t.pnl for t in trades)
    win = sum(1 for t in trades if t.pnl > 0)
    lose = sum(1 for t in trades if t.pnl <= 0)
    return {
        "fills": str(fcsv),
        "trades": str(tcsv),
        "n_trades": len(trades),
        "win": win,
        "lose": lose,
        "total_pnl": total_pnl,
    }

def apply_risk(price: float, entry: float, stop_loss_pct: float = -0.05, take_profit_pct: float = 0.08, halt_on_loss: bool = True):
    """
    Returns a tuple like ("STOP"|"TAKE", reason) when a boundary is hit; otherwise None.
    price = current price, entry = last entry price (0 if flat).
    """
    if not entry:
        return None
    change = (price - entry) / entry
    if change <= float(stop_loss_pct):
        return ("STOP", f"stop-loss {stop_loss_pct*100:.1f}% hit")
    if change >= float(take_profit_pct):
        return ("TAKE", f"take-profit {take_profit_pct*100:.1f}% hit")
    return None

"""Clean trend follower for agent-fun/bars-replay/v1.

A symbol is held only while its 12-bar return is above +0.5% and its
close sits above the 12-bar mean. Every 6 bars the three strongest
qualifying symbols are sized toward 24% of equity each; anything that
stops qualifying is sold. A 6% trailing stop from the highest close
since entry runs on every bar. Fully deterministic.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

LOOKBACK = 12
TOP_N = 3
REBALANCE_EVERY = 6
MIN_RETURN = 0.005
TARGET_WEIGHT = 0.24
TRAIL_STOP = 0.06
SLIPPAGE_BPS = 150

history = {}
peak_close = {}


def on_batch(state, batch):
    for bar in batch["bars"]:
        history.setdefault(bar["symbol"], []).append(int(bar["c"]))
    if state.warming_up:
        return []
    orders = []
    stopped = set()
    for symbol, holding in list(state.positions.items()):
        closes = history.get(symbol, [])
        if not closes:
            continue
        peak_close[symbol] = max(peak_close.get(symbol, closes[-1]), closes[-1])
        if closes[-1] < peak_close[symbol] * (1.0 - TRAIL_STOP):
            orders.append({"side": "sell", "symbol": symbol, "qty": holding.qty,
                           "max_slippage_bps": SLIPPAGE_BPS})
            stopped.add(symbol)
    seq = state.seq - state.warmup_bars
    if seq % REBALANCE_EVERY != 0 or seq >= 66:
        # Late in the 72-bar window a fresh buy mostly pays fees and
        # impact for a few bars of exposure before the forced flatten.
        return orders
    symbols = [s for s in state.symbols if len(history.get(s, [])) >= 7]
    if not symbols:
        return orders
    look = min(LOOKBACK, min(len(history[s]) for s in symbols) - 1)
    ranked = []
    for symbol in symbols:
        closes = history[symbol]
        window = closes[-look - 1:]
        ret = closes[-1] / closes[-1 - look] - 1.0
        mean = sum(window) / len(window)
        if ret > MIN_RETURN and closes[-1] > mean:
            ranked.append((ret, symbol))
    ranked.sort(reverse=True)
    target = [symbol for ret, symbol in ranked[:TOP_N] if symbol not in stopped]
    for symbol, holding in list(state.positions.items()):
        if symbol not in target and symbol not in stopped:
            orders.append({"side": "sell", "symbol": symbol, "qty": holding.qty,
                           "max_slippage_bps": SLIPPAGE_BPS})
            peak_close.pop(symbol, None)
    if target:
        want_each = int(state.equity * min(TARGET_WEIGHT, 0.92 / len(target)))
        cash_left = state.cash
        for symbol in target:
            held = state.positions.get(symbol)
            current = state.value(symbol, held.qty) if held else 0
            diff = want_each - current
            if diff > state.equity * 0.03:
                spend = min(diff, cash_left * 98 // 100, state.weight_room(symbol))
                if spend >= 1_000_000:
                    orders.append({"side": "buy", "symbol": symbol,
                                   "notional_quote_units": spend,
                                   "max_slippage_bps": SLIPPAGE_BPS})
                    cash_left -= spend
                    peak_close[symbol] = history[symbol][-1]
    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)

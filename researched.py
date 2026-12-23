"""Researched test: Donchian trend ensemble with volatility sizing (Zarattini, Pagani, Barbon 2025),
long only, no borrowing. Rules and pass marks were fixed before the first run on real prices."""
from datetime import datetime, timezone
from statistics import pstdev
from backtest import TAX, COSTS, run, hold

LOOKBACKS = [5, 10, 20, 30, 60, 90, 150, 250, 360]
BANK = 0.065               # assumed yearly bank deposit interest, before tax
FIRST = 361

def signals(c):
    """For each day, which of the nine trend models are holding."""
    pos, stop, out = [False] * 9, [0.0] * 9, []
    for i in range(len(c)):
        for k, n in enumerate(LOOKBACKS):
            if i < n - 1:
                continue
            window = c[i - n + 1:i + 1]
            high, mid = max(window), (max(window) + min(window)) / 2
            if pos[k]:
                if c[i] <= stop[k]:
                    pos[k] = False
                else:
                    stop[k] = max(stop[k], mid)
            elif c[i] >= high:
                pos[k], stop[k] = True, mid
        out.append(tuple(pos))
    return out

def target(c, sig, i):
    """Share of money to hold in Bitcoin, aiming for 25% yearly swing, never above 100%."""
    moves = [c[j] / c[j - 1] - 1 for j in range(i - 89, i + 1)]
    vol = pstdev(moves) * 365 ** 0.5
    return min(0.25 / vol if vol else 1.0, 1.0) * sum(sig[i]) / 9

def trend(c, sig, first, cost):
    cash, coins, basis, trades, peak, worst = 100.0, 0.0, 0.0, 0, 100.0, 0.0
    for i in range(first, len(c)):
        price, want = c[i], target(c, sig, i - 1)          # one day late on purpose
        equity = cash + coins * price
        have = coins * price / equity
        if sig[i - 1] != sig[i - 2] or abs(want - have) > 0.2 * want:
            if want > have + 1e-9:
                spend = min(cash, (want - have) * equity)
                cash, coins, basis = cash - spend, coins + spend * (1 - cost) / price, basis + spend
                trades += 1
            elif want < have - 1e-9:
                part = (have - want) / have
                got = coins * part * price * (1 - cost)
                cash += got - max(got - basis * part, 0) * TAX
                coins, basis = coins * (1 - part), basis * (1 - part)
                trades += 1
        value = cash + coins * price
        peak = max(peak, value)
        worst = max(worst, 1 - value / peak)
    if coins > 0:
        got = coins * c[-1] * (1 - cost)
        cash += got - max(got - basis, 0) * TAX
    return cash, worst, trades

def researched(rows):
    c = [p for _, p in rows]
    sig = signals(c)
    y2022 = datetime(2022, 1, 1, tzinfo=timezone.utc).timestamp()
    since = next(i for i, (t, _) in enumerate(rows) if t >= y2022)
    out = ["", "# Researched test: trend ensemble with volatility sizing", "",
           "Pass marks, fixed in advance: in all four tables it must end with more than holding AND the bank,",
           "and its worst drop must be no more than half of holding's.", ""]
    passed = True
    for cost in COSTS:
        for name, first in [("All history", FIRST), ("Since 2022", since)]:
            h, hd, hn = run(c, hold, first, cost)
            v, vd, vn = trend(c, sig, first, cost)
            bank = 100 * (1 + BANK * (1 - TAX) / 365) ** (len(c) - first)
            passed = passed and v > h and v > bank and vd <= hd / 2
            out += [f"## {name}, cost {cost:.1%} per side", "",
                    "| Choice | Ends with | Worst drop | Trades |", "|---|---|---|---|",
                    f"| Just holding | {h:,.0f} | {hd:.0%} | {hn} |",
                    f"| Trend ensemble | {v:,.0f} | {vd:.0%} | {vn} |",
                    f"| Bank deposit | {bank:,.0f} | 0% | 0 |", ""]
    out += [f"## Verdict: **{'PASS' if passed else 'FAIL'}**", "",
            f"Bank interest of {BANK:.1%} is an assumption. Prices are in US dollars, so rupee movement is not counted."]
    return "\n".join(out) + "\n"

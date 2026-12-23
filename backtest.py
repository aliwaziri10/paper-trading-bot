"""History test: Bitcoin trend rules vs holding, after costs and Indian crypto tax.
Data: Coinbase public daily candles (BTC-USD). No key, no real money."""
import json, time, urllib.request
from datetime import datetime, timedelta, timezone

TAX = 0.30 * 1.04          # 30% plus 4% cess on every profitable sale, losses not set off
COSTS = [0.005, 0.01]      # assumed fee + bad price, per buy and per sell
DAY = 86400

def get(url):
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "paper-bot"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            if attempt == 4:
                raise
            time.sleep(2 ** attempt)

def fetch():
    rows, start = {}, datetime(2015, 7, 20, tzinfo=timezone.utc)
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    while start < today:
        end = min(start + timedelta(days=290), today)
        url = ("https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400"
               f"&start={start:%Y-%m-%dT%H:%M:%SZ}&end={end:%Y-%m-%dT%H:%M:%SZ}")
        for t, low, high, open_, close, vol in get(url):
            if t < today.timestamp():          # skip the unfinished day
                rows[t] = close
        start = end
        time.sleep(0.4)
    return sorted(rows.items())

def momentum30(c, i):
    return c[i] > c[i - 30]

def average200(c, i):
    return c[i] > sum(c[i - 199:i + 1]) / 200

def hold(c, i):
    return True

def run(closes, rule, first, cost):
    """Signal from yesterday's close, trade at today's close (one day late on purpose)."""
    cash, coins, paid, trades, peak, worst = 100.0, 0.0, 0.0, 0, 100.0, 0.0
    for i in range(first, len(closes)):
        price, want = closes[i], rule(closes, i - 1)
        if want and coins == 0:
            paid, coins, cash = cash, cash * (1 - cost) / price, 0.0
            trades += 1
        elif not want and coins > 0:
            got = coins * price * (1 - cost)
            cash, coins = got - max(got - paid, 0) * TAX, 0.0
        value = cash if coins == 0 else coins * price
        peak = max(peak, value)
        worst = max(worst, 1 - value / peak)
    if coins > 0:                               # sell at the end so both sides pay tax
        got = coins * closes[-1] * (1 - cost)
        cash = got - max(got - paid, 0) * TAX
    return cash, worst, trades

def report(rows):
    times, closes = [t for t, _ in rows], [c for _, c in rows]
    day = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d")
    y2022 = datetime(2022, 1, 1, tzinfo=timezone.utc).timestamp()
    periods = [("All history", 201),
               ("Since 2022", max(201, next(i for i, t in enumerate(times) if t >= y2022)))]
    out = ["# History test results", "",
           f"Data: {day(times[0])} to {day(times[-1])}, {len(rows)} days.",
           "Start with 100. Figures are after costs and tax.", ""]
    passed = {"30-day trend": True, "200-day average": True}
    for cost in COSTS:
        for name, first in periods:
            out += [f"## {name}, cost {cost:.1%} per side", "",
                    "| Rule | Ends with | Worst drop | Buys |", "|---|---|---|---|"]
            res = {}
            for label, rule in [("Just holding", hold), ("30-day trend", momentum30),
                                ("200-day average", average200)]:
                res[label] = run(closes, rule, first, cost)
                v, dd, n = res[label]
                out.append(f"| {label} | {v:,.0f} | {dd:.0%} | {n} |")
            for label in passed:
                if res[label][0] <= res["Just holding"][0]:
                    passed[label] = False
            out.append("")
    out += ["## Verdict", "",
            "PASS means the rule ended with more than holding in all four tables.", ""]
    out += [f"- {k}: **{'PASS' if v else 'FAIL'}**" for k, v in passed.items()]
    out += ["", "Limits: prices are in US dollars; tax is taken at each sale; 1% TDS timing is not modelled; "
            "past results do not promise future results."]
    return "\n".join(out) + "\n"

if __name__ == "__main__":
    from researched import researched
    rows = fetch()
    if len(rows) < 3000:
        raise SystemExit(f"Too little data: {len(rows)} days")
    text = report(rows) + researched(rows)
    open("RESULTS.md", "w").write(text)
    print(text)

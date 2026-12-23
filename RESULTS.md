# History test results

Data: 2015-07-20 to 2026-12-22, 4174 days.
Start with 100. Figures are after costs and tax.

## All history, cost 0.5% per side

| Rule | Ends with | Worst drop | Buys |
|---|---|---|---|
| Just holding | 8,735 | 84% | 1 |
| 30-day trend | 764 | 78% | 156 |
| 200-day average | 4,695 | 75% | 36 |

## Since 2022, cost 0.5% per side

| Rule | Ends with | Worst drop | Buys |
|---|---|---|---|
| Just holding | 100 | 67% | 1 |
| 30-day trend | 55 | 63% | 81 |
| 200-day average | 134 | 52% | 17 |

## All history, cost 1.0% per side

| Rule | Ends with | Worst drop | Buys |
|---|---|---|---|
| Just holding | 8,648 | 84% | 1 |
| 30-day trend | 182 | 83% | 156 |
| 200-day average | 3,378 | 75% | 36 |

## Since 2022, cost 1.0% per side

| Rule | Ends with | Worst drop | Buys |
|---|---|---|---|
| Just holding | 99 | 67% | 1 |
| 30-day trend | 26 | 76% | 81 |
| 200-day average | 115 | 58% | 17 |

## Verdict

PASS means the rule ended with more than holding in all four tables.

- 30-day trend: **FAIL**
- 200-day average: **FAIL**

Limits: prices are in US dollars; tax is taken at each sale; 1% TDS timing is not modelled; past results do not promise future results.

# Researched test: trend ensemble with volatility sizing

Pass marks, fixed in advance: in all four tables it must end with more than holding AND the bank,
and its worst drop must be no more than half of holding's.

## All history, cost 0.5% per side

| Choice | Ends with | Worst drop | Trades |
|---|---|---|---|
| Just holding | 4,927 | 84% | 1 |
| Trend ensemble | 249 | 34% | 1080 |
| Bank deposit | 160 | 0% | 0 |

## Since 2022, cost 0.5% per side

| Choice | Ends with | Worst drop | Trades |
|---|---|---|---|
| Just holding | 100 | 67% | 1 |
| Trend ensemble | 92 | 26% | 548 |
| Bank deposit | 125 | 0% | 0 |

## All history, cost 1.0% per side

| Choice | Ends with | Worst drop | Trades |
|---|---|---|---|
| Just holding | 4,878 | 84% | 1 |
| Trend ensemble | 184 | 39% | 1080 |
| Bank deposit | 160 | 0% | 0 |

## Since 2022, cost 1.0% per side

| Choice | Ends with | Worst drop | Trades |
|---|---|---|---|
| Just holding | 99 | 67% | 1 |
| Trend ensemble | 76 | 32% | 548 |
| Bank deposit | 125 | 0% | 0 |

## Verdict: **FAIL**

Bank interest of 6.5% is an assumption. Prices are in US dollars, so rupee movement is not counted.

# Rent vs. own in Vancouver: a data-backed head-to-head

> **Answer in one line:** Over 2005–2026, two identical earners — one who **bought** a Greater
> Vancouver condo with 20% down, one who **rented the same unit and invested every spare dollar
> in the S&P 500** — ended up close, but **owning won the majority of the time** (≈**89% of all
> 10-year holding periods**, median edge **+$91k**). The win shrinks to a **coin-flip at 5 years
> and at 15+ years**, rests on mortgage leverage + rent compounding + the tax-free
> principal-residence gain, and is assumption-sensitive (detached houses, posted mortgage rates,
> or a TFSA-sheltered renter all narrow or erase the gap).

**[→ Read the full report](report.md)** — question, method, rolling-cohort backtest, charts,
sensitivity analysis, and caveats.

## Layout

```
scripts/   # data pulls + the backtest engine + chart generation
data/      # raw + processed data (CREA/CMHC/Bank of Canada, S&P 500, FX)
charts/    # PNG charts embedded in the report
report.md  # the writeup
```

## Reproduce

```bash
cd scripts
python download_data.py     # pull source data
python run_experiment.py    # run the backtest
python make_charts.py       # regenerate charts
```

Data is real and sourced (CREA MLS HPI, CMHC rents, Bank of Canada rates, S&P 500 total return,
USD/CAD), pulled June 2026. Sources and pull dates are noted in the scripts. Not financial advice.

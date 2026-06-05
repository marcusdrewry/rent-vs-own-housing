# Rent vs. own in Vancouver: a data-backed head-to-head

> **Answer in one line:** Over 2005–2026, two identical earners — one who **bought** a Greater
> Vancouver condo with 20% down, one who **rented the same unit and invested every spare dollar
> in the S&P 500** — ended up close, but **owning won the majority of the time** (≈**89% of all
> 10-year holding periods**, median edge **+$91k**). The win is *not* the slam-dunk folklore
> claims, though: it shrinks to a **coin-flip at 5 years and at 15+ years**, and it rests on three
> things that can change — **mortgage leverage in the early years, rent compounding past a roughly
> fixed mortgage, and the tax-free principal-residence gain**. Buy a **detached house** instead of
> a condo and the case for owning weakens sharply (its huge down payment and carrying costs are
> better deployed in the market). The result is also **assumption-sensitive**: realistic
> market (asking) rents push owning to ~100% win rates, while paying posted mortgage rates or
> sheltering the renter's gains in a TFSA nearly erase the gap.

**The question.** Two people have identical incomes and spend identically on everything except
shelter. Each can either **pay a mortgage** (and sink a down payment into a home) or **pay rent**
(and invest the down payment plus any monthly savings in the S&P 500). After N years, who is
wealthier? Focus: **Greater Vancouver**, with **Greater Toronto** as a cross-check.

---

## Method

**Fair-comparison design (equal capital, equal monthly spend).** Both agents deploy the *same*
up-front capital `K = down payment + buyer's closing costs`. The owner sinks it into the home; the
renter invests it in the S&P 500 on day one. Each month both have an **identical budget equal to
`max(cost-to-own, rent)`**, and whoever spends less on housing invests the surplus. This forces
total monthly outlay (housing + saving) to be identical — a true apples-to-apples test. Terminal
net worth is measured **at full liquidation with consistent taxes**: the owner sells (paying
realtor + legal costs, but **no capital-gains tax** — a principal residence is CGT-exempt in
Canada), and the renter liquidates (paying **capital-gains tax** on the portfolio's gain).

**Data — all pulled live on 2026-06-04 and saved in `data/` (sources cited in `scripts/`):**

| Input | Source | Coverage |
|---|---|---|
| Home benchmark prices (condo/townhouse/detached), Greater Vancouver & Toronto | **CREA MLS® Home Price Index**, not seasonally adjusted | monthly, 2005-01 → 2026-04 |
| Stock returns | **S&P 500 Total Return** (`^SP500TR`, Yahoo), converted to CAD with **USD/CAD** (Yahoo `CAD=X`) | monthly |
| Mortgage rate | **Bank of Canada** 5-yr conventional posted rate (`V80691335`) | weekly, since 1975 |
| Rent | **CMHC** primary-market average rents via **Statistics Canada** 34-10-0133 (Vancouver, 2BR apartment / 3BR row) | annual, 1992 → 2025 |
| Rent path (intra-year) | **StatCan CPI**, rented accommodation, BC (18-10-0004) | monthly |

**Key assumptions (all varied in the sensitivity section):** 20% down; 25-yr amortization;
Canadian semi-annual compounding; the contract mortgage rate **resets every 5 years** to the
prevailing **discounted** rate (BoC posted − 1.75 ppt, since posted rates overstate what borrowers
actually pay); property tax 0.30%/yr of value (Vancouver's all-in residential rate); maintenance +
insurance + strata 1.0%/yr of value; **BC Property Transfer Tax** on purchase (1%/2%/3% tiers);
selling costs ≈ 7% on first $100k + 2.5% on the remainder, +GST, + legal; index-fund fee 0.10%/yr;
renter's capital gains taxed at a 50% inclusion × 40% marginal rate.

---

## 1. The illustrative single run: buy a condo in January 2005, hold to 2026

A Greater Vancouver benchmark condo cost **$214,900** in Jan 2005 and **$703,000** by Apr 2026
(**3.27×**). The buyer put 20% down ($43k) plus ~$3.8k closing = **$46,778** of capital. The renter
invested that same $46,778 in the S&P 500 (which returned ~11%/yr in USD, more in CAD as the loonie
slid from 1.20 to 1.38).

![Owning (green) pulled ahead early via leverage and stayed ahead; both are the net worth of identical earners, one owning a condo and one renting it and investing the difference.](charts/01_networth_2005_condo.png)

| At sale (Apr 2026) | OWN | RENT |
|---|--:|--:|
| Home equity, net of selling costs (tax-free) | $642,113 | — |
| Side investments | $96,557 | — |
| S&P 500 portfolio (gross) | — | $567,812 |
| Capital-gains tax owed | — | −$102,222 |
| **Net worth** | **$738,670** | **$465,590** |
| **Owner advantage** | | **+$273,080** |

Two forces drive the gap. First, **leverage**: the owner controlled a $215k asset with $43k down,
so early appreciation accrued to a small equity base. Second, **rent compounding past a fixed
mortgage** — the mortgage payment barely moved for years while rent climbed, so **owning flipped
from more expensive to cheaper around 2014**, after which the *owner* was the one investing the
monthly surplus.

![The cost to own was higher than rent until ~2014, then permanently lower as rent compounded against an almost-fixed mortgage.](charts/02_monthly_cost.png)

![The owner's edge is tax-free, leveraged home equity; the renter's S&P pile is real but is then docked ~$102k of capital-gains tax.](charts/06_decomposition.png)

A single start date proves nothing, however — January 2005 was an excellent time to buy. The real
test is **every** possible start month.

## 2. Every purchase month, every horizon (the actual answer)

Running the experiment for **all 196 possible 5-year windows, 136 ten-year windows**, etc.:

| Market | Horizon | Owner win-rate | Median owner advantage | p10 … p90 |
|---|---|--:|--:|--:|
| **Vancouver condo** | 5 yr | **53%** | +$8k | −$74k … +$155k |
| **Vancouver condo** | **10 yr** | **89%** | **+$91k** | −$3k … +$172k |
| **Vancouver condo** | 15 yr | **50%** | −$4k | −$276k … +$252k |
| **Vancouver condo** | 20 yr | 81% | +$168k | −$20k … +$342k |
| Vancouver townhouse | 10 yr | 84% | +$121k | −$20k … +$260k |
| **Toronto condo** | 10 yr | **100%** | +$153k | +$111k … +$216k |

![Owning won most clearly at the 10-year horizon and across both cities; at 5 and 15 years it is closer to a coin flip for Vancouver.](charts/03_winrate_by_horizon.png)

Two honest nuances jump out:

- **5 years is too short.** Transaction costs (≈4% to buy via PTT, ≈3% to sell) plus a possible
  down-cycle make short holds a coin flip. Owning needs time to amortize its friction.
- **The advantage does not grow monotonically with time.** It peaks around 10 years and then
  *fades* at 15 years to a near-tie. The reason is structural: the S&P 500 compounded faster
  (~11%/yr USD, plus a CAD tailwind) than Vancouver condos (~7%/yr), so the longer the horizon, the
  more the renter's invested capital catches up — especially as the owner's leverage falls away
  once the mortgage is paid down. Owning's edge is **front-loaded** (leverage early) and
  **tax-driven** (the CGT exemption), not a perpetually widening lead.

**It is mostly about *when* you buy.** Plotting the 10-year outcome by purchase month shows owning
won for nearly every entry from 2005–2016 — except buyers who entered at the **2010–2011 local
peak** (then watched the S&P roar through 2012–2021) and the **2016 cohort** (which ran into the
2022–2024 condo correction). Timing, not the rent-vs-own choice itself, is the dominant risk.

![Owning beat renting for almost every Vancouver-condo purchase month 2005–2016, the exceptions being entries near the 2010–11 peak and the 2016 top.](charts/04_gap_by_timing.png)

## 3. Detached houses are a different story

Repeating the experiment for **detached** homes flips the verdict toward renting. A detached
benchmark home ran from $534k (2005) to $1.85M (2026): the 20% down payment is **$100k+**, and
1%/yr carrying on a ~$2M asset is ~$20k/yr. That capital and cash flow, invested in the S&P 500,
generally beat the house — *renting won the large majority of 10- and 15-year detached cohorts*.
(One caveat: CMHC does not publish a clean market rent for detached houses, so a fully type-matched
detached comparison isn't possible from this data; the direction, however — that the down payment
and carrying cost of a multi-million-dollar house are an enormous opportunity cost — is robust.)
**The practical takeaway: the case for owning is strongest for the cheapest entry rung (condos),
and weakest for expensive detached property.**

## 4. What changes the answer — sensitivity

The full-period condo result (+$273k for owning) is genuinely sensitive to assumptions:

![Owning's advantage survives most assumption changes but is largest under realistic market rents and smallest if the owner pays posted mortgage rates or the renter shelters gains in a TFSA.](charts/05_sensitivity.png)

| Change from base case | Owner advantage | 10-yr win-rate |
|---|--:|--:|
| **Base case** | **+$273k** | **89%** |
| Renter pays market/asking rent (+15%) | +$549k | 99% |
| Renter pays market/asking rent (+25%) | +$743k | 100% |
| Maintenance only 0.5%/yr | +$497k | 99% |
| Down payment 5% (more leverage) | +$314k | 100% |
| Renter at high marginal tax (53%) | +$306k | 96% |
| Maintenance 1.5%/yr | +$63k | 72% |
| Mortgage contract rate spread cut to −1.0 | +$179k | 76% |
| **Renter shelters all gains in a TFSA (no CGT)** | **+$171k** | **69%** |
| **Owner pays posted mortgage rates (no discount)** | **+$51k** | **60%** |

The two levers that most *help renting* are **(a)** the owner paying full posted mortgage rates
rather than a discounted contract rate, and **(b)** the renter being able to shelter the entire
portfolio from capital-gains tax (TFSA/RRSP room). The lever that most *helps owning* is using a
**realistic market asking rent** — CMHC's average (which blends in long-tenured, below-market
leases) understates what a mover actually pays, and at true asking rents owning wins almost always.
The realistic world sits between these: most buyers get a discounted mortgage (favours owning), and
a $40k–$140k down payment exceeds most people's available TFSA room, so the renter's gains are
*partly* taxable (favours owning) — but a disciplined renter shelters a meaningful slice (favours
renting).

---

## 5. Conclusions

1. **For a condo — the realistic rent-vs-own decision for most people — owning Greater Vancouver
   real estate beat renting-and-investing in the clear majority of 2005–2026 holding periods**,
   most decisively over ~10-year horizons (89% of the time, +$91k median). The same was true, even
   more strongly, in Toronto (100% of 10-year windows). This is *not* because housing out-returned
   the S&P 500 — it didn't — but because of **leverage, rent inflation outrunning a fixed mortgage,
   and the tax-free principal-residence gain**.
2. **It is closer than folklore suggests.** Over 5 years it's a coin flip (frictions dominate); over
   15 years the faster-compounding S&P nearly catches up. A renter who is *genuinely disciplined*
   about investing the difference, gets favourable tax shelter, and pays a below-average rent can
   match owning.
3. **The biggest risk is entry timing, not the rent/own choice.** Buying near a local peak
   (2010–11, 2016) was the only way owning lost over 10 years.
4. **Buy the cheapest rung.** Owning's advantage is strongest for condos and evaporates for
   detached houses, whose down payments and carrying costs are an enormous opportunity cost.
5. **A note on the era.** 2005–2026 was an extraordinary bull market for *both* Canadian housing
   *and* the S&P 500, with a CAD tailwind for the latter. A future with flat housing, a strong CAD,
   or higher-for-longer rates would change these numbers — the framework here is what should be
   re-run with new data, not the specific dollar figures.

## 6. Caveats (real, and not fully in the numbers)

- **Rent measurement.** CMHC average rent includes sitting tenants and so understates the asking
  rent a new renter faces; the asking-rent sensitivity (which strongly favours owning) is arguably
  closer to a mover's reality. The CREA "benchmark apartment" is also not a perfect match to a 2BR.
- **Mortgage rate path.** The discounted-rate spread (1.75 ppt off posted) is the single most
  important owner-side assumption and is approximate; it is varied above.
- **Forced-savings behaviour.** The model assumes the renter *actually invests* every spare dollar
  every month for decades. In reality many do not — which is a behavioural point in owning's favour
  not captured in the math.
- **No CMHC mortgage insurance, no income taxes on rent-out, no moving/renovation/special-assessment
  shocks, no leverage on the renter side.** Returns are total-return indices gross of trading costs.
- **Detached comparison is directional** (no clean CMHC house rent), not type-matched like the condo
  and townhouse results.

---

### Files
- `scripts/download_data.py` — pulls every input (CREA HPI, S&P 500 TR, USD/CAD, BoC mortgage rate, CMHC/StatCan rents) to `data/`.
- `scripts/engine.py` — the rent-vs-own simulation (Canadian mortgage amortization with 5-yr resets, BC transaction taxes, equal-budget investing, terminal liquidation with consistent taxes).
- `scripts/run_experiment.py` — full-period paths, rolling-cohort win rates, sensitivity grid, and the 2005 decomposition; writes all result CSVs.
- `scripts/make_charts.py` — renders the six charts.
- `charts/` — 01 net-worth curves, 02 monthly cost, 03 win-rate by horizon, 04 gap by purchase month, 05 sensitivity, 06 decomposition.
- `data/` — raw inputs plus `fullpath_summary.csv`, `cohort_summary.csv`, `cohorts_van_apartment_{5,10,15,20}yr.csv`, `sensitivity_*.csv`, `decomposition_2005.csv`, `path_apartment_2005.csv`.

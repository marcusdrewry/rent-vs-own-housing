"""
Rent-vs-own simulation engine for Greater Vancouver.

Fair-comparison design (two agents, identical income & spending):
  * Both deploy the SAME up-front capital K = down payment + buyer closing costs.
      - OWNER sinks K into the home (down payment) + frictional closing costs.
      - RENTER invests K in the S&P 500 (total return, CAD) on day one.
  * Each month both have an identical budget = max(owner_cost, rent).  Whoever spends
    less on housing invests the surplus in the S&P 500.  This guarantees identical total
    monthly outlay (housing + saving) -> a clean apples-to-apples comparison.
  * Terminal net worth (full liquidation, consistent taxes):
      - OWNER : sale price - mortgage balance - selling costs (+ side portfolio).
                Principal-residence gain is TAX-FREE in Canada.
      - RENTER: portfolio value - capital-gains tax on the gain (taxable-account variant).

Canadian mortgage realism: semi-annual compounding; rate resets to the prevailing
discounted 5-year fixed (BoC posted minus a spread) every 5 years over a 25-yr amortization.
"""
import numpy as np
import pandas as pd
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")


# ----------------------------------------------------------------- data assembly
def load_panel(dwelling="Apartment", rent_type="rent_2br", region="greater_vancouver"):
    """Return a monthly panel (2005-01 .. 2026-04) with home value, rent, mortgage rate, S&P-CAD."""
    hpi = pd.read_csv(f"{DATA}/hpi_{region}.csv", parse_dates=["Date"])
    hpi = hpi[["Date", f"{dwelling}_Benchmark"]].rename(columns={f"{dwelling}_Benchmark": "home"})

    sp = pd.read_csv(f"{DATA}/sp500tr_usd.csv", parse_dates=["Date"])
    fx = pd.read_csv(f"{DATA}/usdcad.csv", parse_dates=["Date"])
    sp = sp.merge(fx, on="Date", how="inner")
    sp["sp_cad"] = sp["SP500TR_USD"] * sp["USDCAD"]          # S&P total return in CAD

    mort = pd.read_csv(f"{DATA}/mortgage_5yr.csv", parse_dates=["Date"])

    # Rent: linear-interpolate annual CMHC averages to monthly; extend past last survey by CPI rent.
    rent = pd.read_csv(f"{DATA}/cmhc_vancouver_rent.csv", parse_dates=["Date"])[["Date", rent_type]].dropna()
    cpi = pd.read_csv(f"{DATA}/cpi_rent_bc.csv", parse_dates=["Date"])

    idx = hpi["Date"]                                        # master monthly index
    panel = pd.DataFrame({"Date": idx})
    panel = panel.merge(hpi, on="Date", how="left")
    panel = panel.merge(sp[["Date", "sp_cad"]], on="Date", how="left")
    panel = panel.merge(mort, on="Date", how="left")
    panel["mortgage_5yr"] = panel["mortgage_5yr"].ffill()

    # monthly rent series
    r = rent.set_index("Date")[rent_type].reindex(
        pd.date_range(idx.min(), idx.max(), freq="MS")).interpolate(method="linear")
    # extend the tail (after last CMHC survey) using CPI rent growth
    cpis = cpi.set_index("Date")["cpi_rent_bc"]
    last_obs = rent["Date"].max()
    for d in r.index[r.index > last_obs]:
        if np.isnan(r.loc[d]) and d in cpis.index and last_obs in cpis.index:
            r.loc[d] = rent.set_index("Date")[rent_type].iloc[-1] * cpis.loc[d] / cpis.loc[last_obs]
    r = r.ffill().bfill()
    panel = panel.merge(r.rename("rent").reset_index().rename(columns={"index": "Date"}),
                        on="Date", how="left")
    panel["sp_cad"] = panel["sp_cad"].ffill()
    return panel.reset_index(drop=True)


# ----------------------------------------------------------------- cost helpers
def bc_property_transfer_tax(price):
    """BC Property Transfer Tax: 1% to $200k, 2% to $2M, 3% to $3M, +2% over $3M (residential)."""
    t = 0.0
    t += 0.01 * min(price, 200_000)
    if price > 200_000:
        t += 0.02 * (min(price, 2_000_000) - 200_000)
    if price > 2_000_000:
        t += 0.03 * (min(price, 3_000_000) - 2_000_000)
    if price > 3_000_000:
        t += 0.02 * (price - 3_000_000)
    return t


def selling_costs(price, legal=1_000.0):
    """Greater Vancouver realtor: 7% on first $100k + 2.5% on remainder, +5% GST, + legal."""
    comm = 0.07 * min(price, 100_000) + 0.025 * max(price - 100_000, 0)
    return comm * 1.05 + legal


def canadian_monthly_rate(annual_rate):
    """Canadian fixed mortgages compound semi-annually."""
    return (1 + annual_rate / 2) ** (1 / 6) - 1


def annuity_payment(balance, mrate, n_months):
    if n_months <= 0:
        return balance
    if mrate == 0:
        return balance / n_months
    return balance * mrate / (1 - (1 + mrate) ** (-n_months))


# ----------------------------------------------------------------- the simulation
DEFAULTS = dict(
    down_pct=0.20,
    amort_months=300,            # 25-year amortization
    rate_spread=1.75,            # discounted contract rate = BoC posted - spread (ppt)
    prop_tax=0.0030,             # 0.30% of value / yr (Vancouver residential, all-in)
    maint_rate=0.010,            # maint + insurance + strata, 1.0% of value / yr (condo)
    buyer_legal=1_500.0,
    mer=0.0010,                  # 0.10%/yr index-fund fee on investor portfolios
    cap_gains_inclusion=0.50,    # 50% of capital gain is taxable in Canada
    marginal_rate=0.40,          # renter's marginal tax rate (taxable account)
    rent_mult=1.00,              # scale CMHC average rent (e.g. 1.15 ~ vacant-unit asking rent)
)


def simulate(panel, start, horizon, p=None):
    """Run one cohort: buy/rent at month `start`, hold `horizon` months. Returns a dict."""
    q = {**DEFAULTS, **(p or {})}
    end = start + horizon
    assert end < len(panel), "horizon runs off the data"
    sub = panel.iloc[start:end + 1].reset_index(drop=True)

    P0 = sub["home"].iloc[0]
    down = q["down_pct"] * P0
    buy_costs = bc_property_transfer_tax(P0) + q["buyer_legal"]
    K = down + buy_costs                                    # equal up-front capital

    bal = P0 - down
    amort_left = q["amort_months"]
    rate = (sub["mortgage_5yr"].iloc[0] - q["rate_spread"]) / 100.0
    mrate = canadian_monthly_rate(rate)
    pay = annuity_payment(bal, mrate, amort_left)

    mer_m = (1 - q["mer"]) ** (1 / 12)
    port_owner = 0.0
    port_renter = K
    renter_basis = K

    rows = []
    for t in range(horizon):
        # mortgage renewal every 60 months (rate resets to then-current discounted 5yr)
        if t > 0 and t % 60 == 0 and bal > 1e-6:
            rate = (sub["mortgage_5yr"].iloc[t] - q["rate_spread"]) / 100.0
            mrate = canadian_monthly_rate(rate)
            pay = annuity_payment(bal, mrate, amort_left)

        if bal > 1e-6:
            interest = bal * mrate
            principal = min(pay - interest, bal)
            bal -= principal
            mort_pay = pay if bal > 1e-6 else interest + principal  # final partial payment
            amort_left -= 1
        else:
            mort_pay = 0.0

        V = sub["home"].iloc[t]
        carry = (q["prop_tax"] + q["maint_rate"]) * V / 12.0
        owner_cost = mort_pay + carry
        rent = sub["rent"].iloc[t] * q["rent_mult"]
        budget = max(owner_cost, rent)

        # S&P monthly return over month t -> t+1
        ret = sub["sp_cad"].iloc[t + 1] / sub["sp_cad"].iloc[t]
        port_owner = port_owner * ret * mer_m + max(budget - owner_cost, 0.0)
        owner_contrib = max(budget - owner_cost, 0.0)
        renter_contrib = max(budget - rent, 0.0)
        port_renter = port_renter * ret * mer_m + renter_contrib
        renter_basis += renter_contrib

        rows.append(dict(t=t, date=sub["Date"].iloc[t], home=V, rent=rent,
                         mort_pay=mort_pay, owner_cost=owner_cost, budget=budget,
                         mort_bal=bal, owner_port=port_owner, renter_port=port_renter,
                         renter_basis=renter_basis,
                         owner_equity_paper=V - bal))

    VT = sub["home"].iloc[horizon]
    sc = selling_costs(VT, q["buyer_legal"] * 0.67)

    # liquidation (consistent taxes): owner sells (no CGT on principal residence), renter pays CGT
    owner_side_gain = max(port_owner - 0.0, 0.0)            # side portfolio has ~0 basis tracking; small
    owner_net_liq = (VT - bal - sc) + port_owner
    renter_gain = max(port_renter - renter_basis, 0.0)
    cgt = q["cap_gains_inclusion"] * q["marginal_rate"] * renter_gain
    renter_net_liq = port_renter - cgt

    # paper / pre-tax (no sale, mark-to-market, no CGT either side)
    owner_net_paper = (VT - bal) + port_owner
    renter_net_paper = port_renter

    return dict(
        start_date=sub["Date"].iloc[0], horizon_m=horizon, P0=P0, VT=VT, K=K,
        down=down, buy_costs=buy_costs, mort_bal_T=bal, selling_cost=sc,
        owner_port=port_owner, renter_port=port_renter, renter_basis=renter_basis, cgt=cgt,
        owner_net_liq=owner_net_liq, renter_net_liq=renter_net_liq,
        owner_net_paper=owner_net_paper, renter_net_paper=renter_net_paper,
        gap_liq=owner_net_liq - renter_net_liq,
        gap_paper=owner_net_paper - renter_net_paper,
        owner_wins_liq=owner_net_liq > renter_net_liq,
        owner_wins_paper=owner_net_paper > renter_net_paper,
        path=pd.DataFrame(rows),
        params=q,
    )

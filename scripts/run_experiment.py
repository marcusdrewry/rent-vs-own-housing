"""
Run the full Vancouver rent-vs-own experiment and write result CSVs to data/.
Reproduces every number quoted in report.md.  Source data: see download_data.py (pulled 2026-06-04).
"""
import numpy as np, pandas as pd, os
import engine

DATA = engine.DATA
np.set_printoptions(suppress=True)


def pct(x): return f"{100*x:.0f}%"
def m(x):   return f"${x:,.0f}"


# ============================================================ A. full-period single paths
def full_paths():
    print("\n" + "=" * 70, "\nA. FULL-PERIOD PATHS (buy 2005-01, hold to 2026-04 = 21.2 yr)")
    rows = []
    for dwell, rent in [("Apartment", "rent_2br"), ("Townhouse", "rent_row_3br")]:
        panel = engine.load_panel(dwell, rent)
        r = engine.simulate(panel, 0, len(panel) - 1)
        rows.append(dict(dwelling=dwell, P0=r["P0"], VT=r["VT"], K=r["K"],
                         owner_liq=r["owner_net_liq"], renter_liq=r["renter_net_liq"],
                         gap_liq=r["gap_liq"], owner_paper=r["owner_net_paper"],
                         renter_paper=r["renter_net_paper"], gap_paper=r["gap_paper"]))
        if dwell == "Apartment":
            r["path"].to_csv(f"{DATA}/path_apartment_2005.csv", index=False)
        print(f"  {dwell:14s} P0 {m(r['P0'])}->{m(r['VT'])}  K {m(r['K'])}  "
              f"OWNER {m(r['owner_net_liq'])}  RENTER {m(r['renter_net_liq'])}  "
              f"gap(liq) {m(r['gap_liq'])}")
    pd.DataFrame(rows).to_csv(f"{DATA}/fullpath_summary.csv", index=False)
    return rows


# ============================================================ B. rolling cohorts
def rolling(panel, horizon_m, p=None):
    out = []
    for s in range(0, len(panel) - horizon_m):
        r = engine.simulate(panel, s, horizon_m, p)
        out.append(dict(start=r["start_date"], P0=r["P0"], VT=r["VT"],
                        owner_liq=r["owner_net_liq"], renter_liq=r["renter_net_liq"],
                        gap_liq=r["gap_liq"], gap_paper=r["gap_paper"],
                        owner_wins_liq=r["owner_wins_liq"],
                        owner_wins_paper=r["owner_wins_paper"]))
    return pd.DataFrame(out)


def summarize(df, label):
    g = df["gap_liq"]
    return dict(scenario=label, n=len(df),
                owner_win_rate=df["owner_wins_liq"].mean(),
                gap_p10=g.quantile(.1), gap_median=g.median(), gap_p90=g.quantile(.9),
                gap_min=g.min(), gap_max=g.max(),
                med_owner=df["owner_liq"].median(), med_renter=df["renter_liq"].median())


def cohort_study():
    print("\n" + "=" * 70, "\nB. ROLLING COHORTS  (every start month; liquidation, consistent taxes)")
    summ = []
    detail = {}
    for dwell, rent, region in [("Apartment", "rent_2br", "greater_vancouver"),
                                ("Townhouse", "rent_row_3br", "greater_vancouver"),
                                ("Apartment", "rent_2br", "greater_toronto")]:
        panel = engine.load_panel(dwell, rent, region)
        tag = f"{region.replace('greater_','').title()} {dwell}"
        for H, name in [(60, "5yr"), (120, "10yr"), (180, "15yr"), (240, "20yr")]:
            if len(panel) - H < 6:
                continue
            df = rolling(panel, H)
            s = summarize(df, f"{tag} / {name}")
            summ.append(s)
            if dwell == "Apartment" and region == "greater_vancouver":
                detail[name] = df
                df.to_csv(f"{DATA}/cohorts_van_apartment_{name}.csv", index=False)
            print(f"  {tag:24s} {name:4s} n={s['n']:3d}  owner wins {pct(s['owner_win_rate']):>4s}  "
                  f"gap[p10 {m(s['gap_p10'])}, med {m(s['gap_median'])}, p90 {m(s['gap_p90'])}]")
    pd.DataFrame(summ).to_csv(f"{DATA}/cohort_summary.csv", index=False)
    return summ, detail


# ============================================================ C. sensitivity
def sensitivity():
    print("\n" + "=" * 70, "\nC. SENSITIVITY (Vancouver apartment)")
    panel = engine.load_panel("Apartment", "rent_2br")
    N = len(panel) - 1
    base = engine.simulate(panel, 0, N)

    scen = {
        "BASE": {},
        "rate spread 0 (pay posted)": dict(rate_spread=0.0),
        "rate spread 1.0": dict(rate_spread=1.0),
        "maintenance 0.5%/yr": dict(maint_rate=0.005),
        "maintenance 1.5%/yr": dict(maint_rate=0.015),
        "asking rent (+15%)": dict(rent_mult=1.15),
        "asking rent (+25%)": dict(rent_mult=1.25),
        "down payment 5%": dict(down_pct=0.05),
        "down payment 35%": dict(down_pct=0.35),
        "renter in TFSA (no CGT)": dict(marginal_rate=0.0),
        "renter high tax (53%)": dict(marginal_rate=0.53),
    }
    rows = []
    for name, p in scen.items():
        r = engine.simulate(panel, 0, N, p)
        rows.append(dict(scenario=name, owner_liq=r["owner_net_liq"], renter_liq=r["renter_net_liq"],
                         gap_liq=r["gap_liq"], owner_wins=r["owner_wins_liq"]))
        print(f"  {name:28s} OWNER {m(r['owner_net_liq']):>12s}  RENTER {m(r['renter_net_liq']):>12s}  "
              f"gap {m(r['gap_liq']):>12s}")
    pd.DataFrame(rows).to_csv(f"{DATA}/sensitivity_fullpath.csv", index=False)

    # sensitivity on the 10-yr cohort win-rate (robustness of the timing conclusion)
    print("\n  10-yr cohort owner-win-rate under variations:")
    rows2 = []
    for name, p in scen.items():
        df = rolling(panel, 120, p)
        rows2.append(dict(scenario=name, owner_win_rate=df["owner_wins_liq"].mean(),
                          gap_median=df["gap_liq"].median()))
        print(f"    {name:28s} win {pct(df['owner_wins_liq'].mean()):>4s}  med gap {m(df['gap_liq'].median())}")
    pd.DataFrame(rows2).to_csv(f"{DATA}/sensitivity_cohort10.csv", index=False)
    return base


# ============================================================ D. decomposition (2005 cohort)
def decomposition():
    print("\n" + "=" * 70, "\nD. DECOMPOSITION — where the owner's edge comes from (2005 apartment, liq)")
    panel = engine.load_panel("Apartment", "rent_2br")
    N = len(panel) - 1
    r = engine.simulate(panel, 0, N)
    pth = r["path"]
    total_contrib_renter = r["renter_basis"]
    total_owner_side = r["owner_port"]
    home_equity = r["VT"] - r["mort_bal_T"] - r["selling_cost"]
    rows = [
        ("Owner: home equity after selling costs", home_equity),
        ("Owner: side portfolio (rent>cost surplus invested)", total_owner_side),
        ("Owner: TOTAL net worth", r["owner_net_liq"]),
        ("Renter: S&P portfolio (gross)", r["renter_port"]),
        ("Renter: less capital-gains tax", -r["cgt"]),
        ("Renter: TOTAL net worth", r["renter_net_liq"]),
        ("OWNER ADVANTAGE (liq)", r["gap_liq"]),
        ("memo: initial capital K each deployed", r["K"]),
        ("memo: renter total $ contributed (K+monthly)", total_contrib_renter),
        ("memo: home value 2005->2026", r["VT"]),
        ("memo: home price multiple", r["VT"] / r["P0"]),
    ]
    for k, v in rows:
        print(f"  {k:52s} {m(v) if abs(v)>10 else f'{v:.2f}x'}")
    pd.DataFrame(rows, columns=["item", "value"]).to_csv(f"{DATA}/decomposition_2005.csv", index=False)


if __name__ == "__main__":
    full_paths()
    cohort_study()
    sensitivity()
    decomposition()
    print("\nAll result CSVs written to data/.")

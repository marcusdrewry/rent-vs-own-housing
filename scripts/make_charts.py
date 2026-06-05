"""Render charts for the Vancouver rent-vs-own report into charts/."""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import engine

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = engine.DATA
CH = os.path.join(HERE, "..", "charts")
os.makedirs(CH, exist_ok=True)
plt.rcParams.update({"figure.dpi": 120, "font.size": 10, "axes.grid": True,
                     "grid.alpha": .25, "axes.axisbelow": True})
OWN, RENT = "#1f6f3c", "#b3402a"
kfmt = FuncFormatter(lambda x, _: f"${x/1e3:.0f}k" if abs(x) < 1e6 else f"${x/1e6:.1f}M")


# ---- 1. net-worth curves, 2005 condo cohort -----------------------------------
def chart_equity():
    panel = engine.load_panel("Apartment", "rent_2br")
    r = engine.simulate(panel, 0, len(panel) - 1)
    p = r["path"].copy()
    p["date"] = pd.to_datetime(p["date"])
    own = (p["home"] - p["mort_bal"]) + p["owner_port"]      # mark-to-market net worth
    ren = p["renter_port"]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(p["date"], own / 1e3, color=OWN, lw=2.4, label="OWN: home equity + side investments")
    ax.plot(p["date"], ren / 1e3, color=RENT, lw=2.4, label="RENT: S&P 500 (down payment + monthly surplus invested)")
    ax.fill_between(p["date"], own / 1e3, ren / 1e3, where=own >= ren, color=OWN, alpha=.10)
    ax.fill_between(p["date"], own / 1e3, ren / 1e3, where=own < ren, color=RENT, alpha=.10)
    ax.set_title("Net worth of two identical earners who diverged in Jan 2005\n"
                 "Buy a Greater Vancouver condo (20% down) vs rent the equivalent 2BR and invest the rest in the S&P 500",
                 fontsize=11)
    ax.set_ylabel("Net worth (mark-to-market)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"${x:.0f}k"))
    ax.legend(loc="upper left", fontsize=9)
    ax.annotate(f"OWN ${own.iloc[-1]/1e3:.0f}k", (p["date"].iloc[-1], own.iloc[-1]/1e3),
                color=OWN, fontsize=9, ha="right", va="bottom", fontweight="bold")
    ax.annotate(f"RENT ${ren.iloc[-1]/1e3:.0f}k", (p["date"].iloc[-1], ren.iloc[-1]/1e3),
                color=RENT, fontsize=9, ha="right", va="top", fontweight="bold")
    fig.tight_layout(); fig.savefig(f"{CH}/01_networth_2005_condo.png"); plt.close(fig)
    print("01 done")


# ---- 2. monthly cost: owning vs renting --------------------------------------
def chart_cost():
    panel = engine.load_panel("Apartment", "rent_2br")
    r = engine.simulate(panel, 0, len(panel) - 1)
    p = r["path"].copy(); p["date"] = pd.to_datetime(p["date"])
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(p["date"], p["owner_cost"], color=OWN, lw=2.2, label="Cost to OWN (mortgage + tax + maintenance/strata)")
    ax.plot(p["date"], p["rent"], color=RENT, lw=2.2, label="Cost to RENT (CMHC average 2BR)")
    ax.fill_between(p["date"], p["owner_cost"], p["rent"], where=p["owner_cost"] >= p["rent"],
                    color=RENT, alpha=.12, label="owning costs more")
    ax.fill_between(p["date"], p["owner_cost"], p["rent"], where=p["owner_cost"] < p["rent"],
                    color=OWN, alpha=.12, label="owning costs less")
    ax.set_title("Monthly cost of owning the 2005 condo vs renting it\n"
                 "The mortgage is ~fixed while rent compounds — owning flips to cheaper around 2014", fontsize=11)
    ax.set_ylabel("$ / month"); ax.legend(loc="upper left", fontsize=8.5)
    fig.tight_layout(); fig.savefig(f"{CH}/02_monthly_cost.png"); plt.close(fig)
    print("02 done")


# ---- 3. owner win-rate by horizon & market -----------------------------------
def chart_winrate():
    s = pd.read_csv(f"{DATA}/cohort_summary.csv")
    order = ["5yr", "10yr", "15yr", "20yr"]
    markets = ["Vancouver Apartment", "Vancouver Townhouse", "Toronto Apartment"]
    cols = {"Vancouver Apartment": "#1f6f3c", "Vancouver Townhouse": "#3a86a8", "Toronto Apartment": "#7a5195"}
    fig, ax = plt.subplots(figsize=(9, 4.8))
    x = np.arange(len(order)); w = .26
    for i, mk in enumerate(markets):
        vals = [float(s[(s.scenario == f"{mk} / {h}")].owner_win_rate.iloc[0]) * 100
                if ((s.scenario == f"{mk} / {h}").any()) else np.nan for h in order]
        ax.bar(x + (i - 1) * w, vals, w, label=mk, color=cols[mk])
        for xi, v in zip(x + (i - 1) * w, vals):
            if not np.isnan(v): ax.text(xi, v + 1.5, f"{v:.0f}", ha="center", fontsize=8)
    ax.axhline(50, color="k", lw=.8, ls="--")
    ax.text(3.4, 51, "coin flip", fontsize=8, color="k")
    ax.set_xticks(x); ax.set_xticklabels(["5 years", "10 years", "15 years", "20 years"])
    ax.set_ylabel("% of start months where OWNING wins")
    ax.set_title("How often buying beat renting+investing, across every possible purchase month\n"
                 "(net of selling costs & the renter's capital-gains tax; 2005-2026 data)", fontsize=11)
    ax.set_ylim(0, 108); ax.legend(loc="lower center", ncol=3, fontsize=8.5)
    fig.tight_layout(); fig.savefig(f"{CH}/03_winrate_by_horizon.png"); plt.close(fig)
    print("03 done")


# ---- 4. gap by purchase month, 10-yr condo cohorts ---------------------------
def chart_timing():
    df = pd.read_csv(f"{DATA}/cohorts_van_apartment_10yr.csv", parse_dates=["start"])
    fig, ax = plt.subplots(figsize=(9, 4.8))
    colors = np.where(df["gap_liq"] >= 0, OWN, RENT)
    ax.bar(df["start"], df["gap_liq"] / 1e3, width=25, color=colors)
    ax.axhline(0, color="k", lw=.8)
    ax.set_title("10-year outcome by purchase month (Vancouver condo)\n"
                 "Owner net worth minus renter net worth after holding 10 years — green = buying won", fontsize=11)
    ax.set_ylabel("Owner advantage after 10 yr")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"${x:.0f}k"))
    ax.set_xlabel("month the home was purchased (held for the next 10 years)")
    fig.tight_layout(); fig.savefig(f"{CH}/04_gap_by_timing.png"); plt.close(fig)
    print("04 done")


# ---- 5. sensitivity tornado --------------------------------------------------
def chart_sensitivity():
    s = pd.read_csv(f"{DATA}/sensitivity_fullpath.csv")
    base = float(s[s.scenario == "BASE"].gap_liq.iloc[0])
    s = s[s.scenario != "BASE"].copy().sort_values("gap_liq")
    fig, ax = plt.subplots(figsize=(9, 5.2))
    y = np.arange(len(s))
    colors = np.where(s["gap_liq"] >= 0, OWN, RENT)
    ax.barh(y, s["gap_liq"] / 1e3, color=colors)
    ax.axvline(base / 1e3, color="k", ls="--", lw=1.2, label=f"base case (+${base/1e3:.0f}k)")
    ax.axvline(0, color="gray", lw=.8)
    ax.set_yticks(y); ax.set_yticklabels(s["scenario"], fontsize=9)
    for yi, v in zip(y, s["gap_liq"] / 1e3):
        ax.text(v + (4 if v >= 0 else -4), yi, f"${v:.0f}k", va="center",
                ha="left" if v >= 0 else "right", fontsize=8)
    ax.set_title("What moves the answer (2005 condo, full 21-yr hold)\n"
                 "Owner advantage under each assumption change — left of the grey line, renting wins", fontsize=11)
    ax.set_xlabel("Owner net worth advantage at sale")
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout(); fig.savefig(f"{CH}/05_sensitivity.png"); plt.close(fig)
    print("05 done")


# ---- 6. decomposition --------------------------------------------------------
def chart_decomp():
    panel = engine.load_panel("Apartment", "rent_2br")
    r = engine.simulate(panel, 0, len(panel) - 1)
    home_eq = r["VT"] - r["mort_bal_T"] - r["selling_cost"]
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    ax.bar(["OWN"], [home_eq / 1e3], color=OWN, label="home equity (after selling costs, tax-free)")
    ax.bar(["OWN"], [r["owner_port"] / 1e3], bottom=[home_eq / 1e3], color="#7fc99a",
           label="side investments")
    ax.bar(["RENT"], [r["renter_net_liq"] / 1e3], color=RENT, label="S&P 500 portfolio, kept after tax")
    ax.bar(["RENT"], [r["cgt"] / 1e3], bottom=[r["renter_net_liq"] / 1e3], color="#e0a99a",
           label="capital-gains tax owed")
    ax.text(0, r["owner_net_liq"]/1e3 + 8, f"${r['owner_net_liq']/1e3:.0f}k", ha="center", fontweight="bold")
    ax.text(1, r["renter_net_liq"]/1e3 - 22, f"${r['renter_net_liq']/1e3:.0f}k", ha="center",
            fontweight="bold", color="white")
    ax.set_ylabel("Net worth after 21 years"); ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f"${x:.0f}k"))
    ax.set_title("Where each agent's wealth ends up (2005 condo cohort)\n"
                 "Owner's edge = tax-free leveraged home equity; renter is dragged by capital-gains tax", fontsize=11)
    ax.legend(loc="upper right", fontsize=8.5)
    fig.tight_layout(); fig.savefig(f"{CH}/06_decomposition.png"); plt.close(fig)
    print("06 done")


if __name__ == "__main__":
    chart_equity(); chart_cost(); chart_winrate(); chart_timing(); chart_sensitivity(); chart_decomp()
    print("charts ->", CH)

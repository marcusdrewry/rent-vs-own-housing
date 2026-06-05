"""
Download every raw input for the Vancouver rent-vs-own experiment and save to data/.
All sources are live and cited; pulled 2026-06-04.

Sources
-------
1. Home prices : CREA MLS(R) Home Price Index, benchmark prices, Greater Vancouver
                 (+ Greater Toronto, national AGGREGATE for context).
                 https://www.crea.ca/files/mls-hpi-data/MLS_HPI_May_2026.zip  (monthly, NSA)
2. S&P 500 TR : Yahoo Finance ^SP500TR (total return, USD), monthly.
3. USD/CAD    : Yahoo Finance CAD=X (USD priced in CAD, monthly back to 2004), to put S&P
                in CAD. (Bank of Canada FXUSDCAD only starts 2017, so Yahoo is used for the
                full 2005+ window; the two agree to <0.5% where they overlap.)
4. Mortgage   : Bank of Canada Valet V80691335, 5-year conventional mortgage rate (weekly).
5. Rent       : Statistics Canada table 34-10-0133 (CMHC primary-market average rents),
                Vancouver CMA, apartment structures 3+ units, 1BR and 2BR (annual, Oct survey).
                + CPI "rented accommodation", British Columbia (18-10-0004) for monthly path.
"""
import io, json, time, zipfile, urllib.request, os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
os.makedirs(DATA, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def post_json(url, payload, timeout=60):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={**UA, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


# ---------------------------------------------------------------- 1. CREA MLS HPI
def crea():
    zpath = os.path.join(DATA, "MLS_HPI_May_2026.zip")
    if not os.path.exists(zpath):
        open(zpath, "wb").write(get("https://www.crea.ca/files/mls-hpi-data/MLS_HPI_May_2026.zip"))
    z = zipfile.ZipFile(zpath)
    xls = pd.ExcelFile(io.BytesIO(z.read("Not Seasonally Adjusted (M).xlsx")))
    for sheet, out in [("GREATER_VANCOUVER", "hpi_greater_vancouver.csv"),
                       ("GREATER_TORONTO", "hpi_greater_toronto.csv"),
                       ("AGGREGATE", "hpi_canada_aggregate.csv")]:
        df = xls.parse(sheet)
        df.to_csv(os.path.join(DATA, out), index=False)
        print(f"CREA {sheet}: {df.shape[0]} months {df.Date.min().date()}..{df.Date.max().date()} "
              f"-> {out}")


# ---------------------------------------------------------------- 2. S&P 500 TR (Yahoo)
def sp500tr():
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/%5ESP500TR"
           "?period1=560000000&period2=1780000000&interval=1mo")
    j = json.loads(get(url))
    r = j["chart"]["result"][0]
    ts = r["timestamp"]
    close = r["indicators"]["quote"][0]["close"]
    df = pd.DataFrame({"Date": pd.to_datetime(ts, unit="s").normalize(), "SP500TR_USD": close})
    df = df.dropna()
    df["Date"] = df["Date"].dt.to_period("M").dt.to_timestamp()  # month start
    df = df.groupby("Date", as_index=False).last()
    df.to_csv(os.path.join(DATA, "sp500tr_usd.csv"), index=False)
    print(f"S&P500TR: {len(df)} months {df.Date.min().date()}..{df.Date.max().date()}")


def usdcad():
    url = ("https://query1.finance.yahoo.com/v8/finance/chart/CAD=X"
           "?period1=1080000000&period2=1780000000&interval=1mo")
    r = json.loads(get(url))["chart"]["result"][0]
    df = pd.DataFrame({"Date": pd.to_datetime(r["timestamp"], unit="s").normalize(),
                       "USDCAD": r["indicators"]["quote"][0]["close"]}).dropna()
    df["Date"] = df["Date"].dt.to_period("M").dt.to_timestamp()
    df = df.groupby("Date", as_index=False).last()
    df.to_csv(os.path.join(DATA, "usdcad.csv"), index=False)
    print(f"USDCAD (Yahoo): {len(df)} months {df.Date.min().date()}..{df.Date.max().date()}")


# ---------------------------------------------------------------- 3/4. Bank of Canada Valet
def boc(series, col, out, to_monthly=True):
    j = json.loads(get(f"https://www.bankofcanada.ca/valet/observations/{series}/json"))
    rows = [(o["d"], o[series]["v"]) for o in j["observations"] if o[series]["v"] not in (None, "")]
    df = pd.DataFrame(rows, columns=["Date", col])
    df["Date"] = pd.to_datetime(df["Date"]); df[col] = pd.to_numeric(df[col])
    if to_monthly:
        df = df.set_index("Date").resample("MS").last().dropna().reset_index()
    df.to_csv(os.path.join(DATA, out), index=False)
    print(f"BoC {series}: {len(df)} rows {df.Date.min().date()}..{df.Date.max().date()} -> {out}")


# ---------------------------------------------------------------- 5. StatCan CMHC rents + CPI
def statcan_vector(productId, coordinate, n=100):
    r = post_json("https://www150.statcan.gc.ca/t1/wds/rest/getDataFromCubePidCoordAndLatestNPeriods",
                  [{"productId": productId, "coordinate": coordinate, "latestN": n}])[0]
    pts = r["object"]["vectorDataPoint"]
    return pd.DataFrame([(p["refPer"], p["value"]) for p in pts], columns=["Date", "value"])


def rents():
    # CMHC Vancouver: apartment structures 3+ (struct=1) 1BR/2BR, and row structures 3+ (struct=2) 3BR
    one = statcan_vector(34100133, "184.1.2.0.0.0.0.0.0.0").rename(columns={"value": "rent_1br"})
    two = statcan_vector(34100133, "184.1.3.0.0.0.0.0.0.0").rename(columns={"value": "rent_2br"})
    row3 = statcan_vector(34100133, "184.2.4.0.0.0.0.0.0.0").rename(columns={"value": "rent_row_3br"})
    df = one.merge(two, on="Date").merge(row3, on="Date", how="left")
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.dropna(how="all", subset=["rent_1br", "rent_2br", "rent_row_3br"]).sort_values("Date")
    df.to_csv(os.path.join(DATA, "cmhc_vancouver_rent.csv"), index=False)
    print(f"CMHC rent Vancouver: {df.dropna().Date.min().date()}..{df.Date.max().date()}")

    # CPI rented accommodation, BC (productId 18100004). Find the BC + rented-accommodation coord.
    meta = post_json("https://www150.statcan.gc.ca/t1/wds/rest/getCubeMetadata",
                     [{"productId": 18100004}])[0]["object"]
    geo = {m["memberNameEn"]: m["memberId"] for m in meta["dimension"][0]["member"]}
    prod = {m["memberNameEn"]: m["memberId"] for m in meta["dimension"][1]["member"]}
    bc = geo["British Columbia"]
    rented = next(v for k, v in prod.items() if k.strip() == "Rented accommodation")
    cpi = statcan_vector(18100004, f"{bc}.{rented}.0.0.0.0.0.0.0.0", n=600)
    cpi["Date"] = pd.to_datetime(cpi["Date"]); cpi = cpi.rename(columns={"value": "cpi_rent_bc"})
    cpi = cpi.dropna().sort_values("Date")
    cpi.to_csv(os.path.join(DATA, "cpi_rent_bc.csv"), index=False)
    print(f"CPI rent BC: {len(cpi)} months {cpi.Date.min().date()}..{cpi.Date.max().date()}")


if __name__ == "__main__":
    crea(); sp500tr(); usdcad()
    boc("V80691335", "mortgage_5yr", "mortgage_5yr.csv")
    rents()
    print("done.")

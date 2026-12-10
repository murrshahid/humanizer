"""
Pilot study: gold, the U.S. dollar and the Pakistani rupee.

Step A rebuilds the main gold-dollar facts in Bakshi, Crosby, Gao, Hansen and Zhang,
"Economic Drivers of Gold" (Table 2): monthly correlation, slope and R-squared of gold on
the dollar index, and the Ang-Chen (2002) exceedance-correlation asymmetry.
Step B reruns the gold-dollar regressions in rupees and compares the 2022-23
devaluation with other months.

Free data (Yahoo Finance and FRED), so the sample starts in 2000, not 1990 as in the paper,
and uses month-end prices instead of 30-day futures cycles.

Run:  pip install pandas numpy statsmodels yfinance
      python gold_pilot.py
Outputs go to ./output/
"""
import os
import io
import urllib.request

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import multivariate_normal  # noqa: F401  (scipy ships with statsmodels)

OUT = "output"
os.makedirs(OUT, exist_ok=True)
START, END = "2000-08-01", "2025-12-31"
RNG = np.random.default_rng(42)

# Crisis window: the rupee's slide from about 176 to about 307 per dollar.
CRISIS_START, CRISIS_END = "2022-01-31", "2023-09-30"


# ---------------------------------------------------------------- data
def yahoo_monthly(ticker):
    import yfinance as yf
    px = yf.download(ticker, start=START, end=END, interval="1d",
                     auto_adjust=False, progress=False)["Close"]
    if isinstance(px, pd.DataFrame):
        px = px.iloc[:, 0]
    return px.dropna().resample("ME").last()


def fred_monthly(series):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
    raw = urllib.request.urlopen(url, timeout=60).read().decode()
    df = pd.read_csv(io.StringIO(raw))
    df.columns = ["date", series]
    df["date"] = pd.to_datetime(df["date"])
    s = pd.to_numeric(df.set_index("date")[series], errors="coerce").dropna()
    return s.loc[START:END].resample("ME").last()


def load():
    levels = pd.DataFrame({
        "gold_usd": yahoo_monthly("GC=F"),       # COMEX gold futures, front month
        "dxy": yahoo_monthly("DX-Y.NYB"),        # ICE U.S. dollar index
        "spx": yahoo_monthly("^GSPC"),           # S&P 500
        "usdpkr": yahoo_monthly("PKR=X"),        # rupees per dollar
    })
    try:
        levels["real10y"] = fred_monthly("DFII10")  # 10-year TIPS yield, %
        levels["nom10y"] = fred_monthly("DGS10")    # 10-year Treasury yield, %
    except Exception as e:  # FRED optional
        print("FRED download failed, skipping yields:", e)
    levels = levels.dropna(subset=["gold_usd", "dxy"])
    levels.to_csv(f"{OUT}/levels_monthly.csv")
    return levels


def returns(levels):
    r = pd.DataFrame(index=levels.index)
    r["gold"] = np.log(levels["gold_usd"]).diff()
    r["dxy"] = np.log(levels["dxy"]).diff()
    r["spx"] = np.log(levels["spx"]).diff()
    r["fx"] = np.log(levels["usdpkr"]).diff()          # + = rupee weakens
    r["gold_pkr"] = r["gold"] + r["fx"]                # gold priced in rupees
    for c in ("real10y", "nom10y"):
        if c in levels:
            r["d_" + c] = levels[c].diff()
    r = r.dropna(subset=["gold", "dxy"])
    r.to_csv(f"{OUT}/returns_monthly.csv")
    return r


# ---------------------------------------------------------------- tools
def ols(y, X, lags=3):
    X = sm.add_constant(X)
    d = pd.concat([y, X], axis=1).dropna()
    return sm.OLS(d.iloc[:, 0], d.iloc[:, 1:]).fit(cov_type="HAC", cov_kwds={"maxlags": lags})


def exceed_corr(x, y, theta, side):
    zx, zy = (x - x.mean()) / x.std(), (y - y.mean()) / y.std()
    m = (zx < -theta) & (zy < -theta) if side == "down" else (zx > theta) & (zy > theta)
    return np.corrcoef(zx[m], zy[m])[0, 1] if m.sum() >= 5 else np.nan


def normal_exceed_corr(rho, theta, side, n=400_000):
    z = RNG.multivariate_normal([0, 0], [[1, rho], [rho, 1]], size=n)
    m = (z[:, 0] < -theta) & (z[:, 1] < -theta) if side == "down" else (z[:, 0] > theta) & (z[:, 1] > theta)
    return np.corrcoef(z[m, 0], z[m, 1])[0, 1]


THETAS = [0.0, 0.25, 0.5, 0.75, 1.0]
_norm_cache = {}


def h_stat(x, y, side):
    """Ang and Chen (2002) H: root-mean-square gap between data and normal exceedance correlations."""
    rho = round(float(np.corrcoef(x, y)[0, 1]), 2)
    gaps = []
    for th in THETAS:
        key = (rho, th, side)
        if key not in _norm_cache:
            _norm_cache[key] = normal_exceed_corr(rho, th, side)
        c = exceed_corr(x, y, th, side)
        if not np.isnan(c):
            gaps.append((c - _norm_cache[key]) ** 2)
    return np.sqrt(np.mean(gaps)) if gaps else np.nan


def stationary_bootstrap_idx(n, mean_block=6):
    idx = np.empty(n, dtype=int)
    idx[0] = RNG.integers(n)
    for i in range(1, n):
        idx[i] = RNG.integers(n) if RNG.random() < 1 / mean_block else (idx[i - 1] + 1) % n
    return idx


def asymmetry_test(x, y, draws=1000):
    x, y = np.asarray(x), np.asarray(y)
    h_dn, h_up = h_stat(x, y, "down"), h_stat(x, y, "up")
    diffs = []
    for _ in range(draws):
        i = stationary_bootstrap_idx(len(x))
        diffs.append(h_stat(x[i], y[i], "down") - h_stat(x[i], y[i], "up"))
    diffs = np.array(diffs)
    p = np.mean(diffs[~np.isnan(diffs)] <= 0)  # share of draws where H- <= H+
    return h_dn, h_up, p


# ---------------------------------------------------------------- analysis
def main():
    lv = load()
    r = returns(lv)
    lines = [f"# Gold pilot results\n\nSample: {r.index[0]:%b %Y} to {r.index[-1]:%b %Y}, "
             f"{len(r)} monthly returns (paper: Jan 1990 to Jan 2025, 419 months).\n"]

    # A1. correlation, slope, R2 (paper Table 2 Panel B: slope -0.71, R2 14%)
    lines.append("## A. Rebuilding the paper's gold-dollar facts (in U.S. dollars)\n")
    lines.append("| Driver | Correlation | Slope | HAC p-value | R-squared | Paper slope / R-squared |")
    lines.append("| --- | --- | --- | --- | --- | --- |")
    paper = {"dxy": "-0.71 / 14%", "spx": "0.03 / 0%", "d_nom10y": "-3.59 / 4%", "d_real10y": "n/a"}
    for v in ["dxy", "spx", "d_nom10y", "d_real10y"]:
        if v not in r:
            continue
        m = ols(r["gold"], r[[v]])
        corr = r[["gold", v]].dropna().corr().iloc[0, 1]
        lines.append(f"| {v} | {corr:.2f} | {m.params[v]:.2f} | {m.pvalues[v]:.3f} | "
                     f"{100 * m.rsquared:.0f}% | {paper[v]} |")

    # A2. asymmetry, regression form: separate slopes on dollar-up and dollar-down months
    up = r["dxy"].clip(lower=0).rename("dxy_up")
    dn = r["dxy"].clip(upper=0).rename("dxy_down")
    m = ols(r["gold"], pd.concat([up, dn], axis=1))
    w = m.wald_test("dxy_up = dxy_down", scalar=True)
    lines.append("\n**Asymmetry, regression form.** Gold return on dollar return, with separate slopes "
                 "for months the dollar rose and months it fell.\n")
    lines.append(f"- Slope when the dollar rises: {m.params['dxy_up']:.2f} (p = {m.pvalues['dxy_up']:.3f})")
    lines.append(f"- Slope when the dollar falls: {m.params['dxy_down']:.2f} (p = {m.pvalues['dxy_down']:.3f})")
    lines.append(f"- Test that the two slopes are equal: p = {float(w.pvalue):.3f}")

    # A3. Ang-Chen exceedance asymmetry (paper Table 2 Panel C: H- 0.381, H+ 0.040, p 0.005)
    d = r[["gold", "dxy"]].dropna()
    h_dn, h_up, p = asymmetry_test(d["gold"].values, -d["dxy"].values)
    lines.append("\n**Asymmetry, Ang-Chen exceedance test** (gold vs a short dollar position).\n")
    lines.append(f"- H- (joint down moves): {h_dn:.3f}  |  paper: 0.381")
    lines.append(f"- H+ (joint up moves): {h_up:.3f}  |  paper: 0.040")
    lines.append(f"- Bootstrap p-value for H- > H+ being chance: {p:.3f}  |  paper: 0.005")

    # B. rupee
    if "fx" in r and r["fx"].notna().sum() > 24:
        rp = r.dropna(subset=["fx"]).copy()
        crisis = ((rp.index >= CRISIS_START) & (rp.index <= CRISIS_END)).astype(float)
        rp["crisis"] = crisis
        lines.append("\n## B. The same question in rupees\n")
        lines.append(f"Rupee sample: {rp.index[0]:%b %Y} to {rp.index[-1]:%b %Y}, {len(rp)} months. "
                     f"Crisis window: {pd.Timestamp(CRISIS_START):%b %Y} to {pd.Timestamp(CRISIS_END):%b %Y}.\n")
        lines.append("| Regression of gold return on dollar index return | Slope | p-value | R-squared |")
        lines.append("| --- | --- | --- | --- |")
        for lab, y in [("Gold in dollars", rp["gold"]), ("Gold in rupees", rp["gold_pkr"])]:
            mm = ols(y, rp[["dxy"]])
            lines.append(f"| {lab} | {mm.params['dxy']:.2f} | {mm.pvalues['dxy']:.3f} | {100 * mm.rsquared:.0f}% |")
        mm = ols(rp["fx"], rp[["dxy"]])
        lines.append(f"| Rupee depreciation (not gold) | {mm.params['dxy']:.2f} | {mm.pvalues['dxy']:.3f} | {100 * mm.rsquared:.0f}% |")

        # does the dollar effect on rupee gold change in the crisis?
        X = pd.DataFrame({"dxy": rp["dxy"], "crisis": rp["crisis"], "dxy_x_crisis": rp["dxy"] * rp["crisis"]})
        mc = ols(rp["gold_pkr"], X)
        lines.append("\n**Crisis interaction** (gold in rupees on dollar return, crisis dummy and their product):\n")
        for k in ["dxy", "crisis", "dxy_x_crisis"]:
            lines.append(f"- {k}: {mc.params[k]:.3f} (p = {mc.pvalues[k]:.3f})")

        # decomposition of cumulative returns
        def cum(s):
            return 100 * (np.exp(s.sum()) - 1)
        lines.append("\n**Where rupee gold returns came from** (cumulative, %):\n")
        lines.append("| Period | Gold in dollars | Rupee depreciation | Gold in rupees | Dollar index |")
        lines.append("| --- | --- | --- | --- | --- |")
        for lab, mask in [("Crisis window", rp["crisis"] == 1),
                          ("Whole rupee sample", rp["crisis"] >= 0)]:
            s = rp[mask]
            lines.append(f"| {lab} | {cum(s['gold']):.0f} | {cum(s['fx']):.0f} | {cum(s['gold_pkr']):.0f} | {cum(s['dxy']):.0f} |")

        # hedge test: in months the rupee fell most, did rupee gold hold value?
        q = rp["fx"].quantile(0.8)
        bad = rp[rp["fx"] >= q]
        lines.append(f"\n**Worst 20% of months for the rupee** ({len(bad)} months, rupee fell at least "
                     f"{100 * q:.1f}% in the month): average gold return in dollars "
                     f"{100 * bad['gold'].mean():.1f}%, in rupees {100 * bad['gold_pkr'].mean():.1f}%, "
                     f"Pakistani-saver view: rupee depreciation {100 * bad['fx'].mean():.1f}%.")

    text = "\n".join(lines) + "\n"
    open(f"{OUT}/results.md", "w").write(text)
    print(text)


if __name__ == "__main__":
    main()

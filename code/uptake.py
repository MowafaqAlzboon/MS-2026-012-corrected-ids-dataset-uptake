"""MS-2026-012: do corrected intrusion detection datasets reach their users? Bibliometric measurement from OpenAlex.

    python uptake.py <openalex_counts.csv> <out folder>

Fixed before the counts were read (decisions recorded in the project, 20/12/2026):
- data: yearly counts from the OpenAlex API retrieved 20/12/2026 (queries.json lists every filter); 2026 is an
  incomplete year and is reported separately; the main window is the complete years up to 2025;
- CIC-IDS2017 / CSE-CIC-IDS2018 family: users = works citing the release paper (W2789828921); uptake = share of them
  that also cite at least one published correction (Engelen et al. 2021; Liu et al. 2022; Lanvin et al. 2023; the
  2023 faulty-use study); also among works naming CIC-IDS2017 or CSE-CIC-IDS2018 in title or abstract, and the
  share whose title or abstract signals a corrected or cleaned version;
- KDD Cup 99 family: the corrected successor NSL-KDD (Tavallaee et al. 2009); persistence = share of works naming a
  KDD dataset in title or abstract that name KDD99 without NSL-KDD; and among those, the share citing Tavallaee;
- uncertainty: Wilson 95 percent intervals for shares; trend = binomial logistic regression of the share on
  calendar year (odds ratio per year); years since correction counted from 2021 (first CIC-IDS2017 correction) and
  2009 (NSL-KDD);
- these are counts of indexed works, not of manual full-text reading: citing a correction does not prove use of the
  corrected data, and not citing it does not prove use of the faulty release; both are stated as proxies.
Only aggregated counts are used.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
TAB = OUT / "tables"
TAB.mkdir(parents=True, exist_ok=True)
LAST_FULL = 2025


def wilson(k, n, z=1.959964):
    if n == 0:
        return np.nan, np.nan, np.nan
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


def share_table(d, num, den, label, start):
    rows = []
    for _, r in d[d["year"] >= start].iterrows():
        k, n = int(r[num]), int(r[den])
        p, lo, hi = wilson(k, n)
        rows.append({"series": label, "year": int(r["year"]), "complete_year": int(r["year"]) <= LAST_FULL,
                     "numerator": k, "denominator": n, "share": p, "low": lo, "high": hi})
    return rows


def trend(rows, label):
    t = pd.DataFrame(rows)
    t = t[t["complete_year"] & (t["denominator"] > 0)]
    if len(t) < 3 or t["numerator"].sum() == 0:
        return {"series": label, "note": "too few years or no events"}
    X = sm.add_constant(t["year"] - t["year"].min())
    fit = sm.GLM(np.column_stack([t["numerator"], t["denominator"] - t["numerator"]]), X,
                 family=sm.families.Binomial()).fit()
    b, s = fit.params.iloc[1], fit.bse.iloc[1]
    return {"series": label, "years": f"{int(t['year'].min())}-{int(t['year'].max())}", "OR_per_year": np.exp(b),
            "low": np.exp(b - 1.96 * s), "high": np.exp(b + 1.96 * s), "p": float(2 * norm.sf(abs(b / s))),
            "pooled_share": t["numerator"].sum() / t["denominator"].sum(), "pooled_n": int(t["denominator"].sum())}


def main():
    d = pd.read_csv(SRC)
    d.to_csv(TAB / "T0_yearly_counts.csv", index=False)
    rows = []
    rows += share_table(d, "both", "orig", "cites CIC release: also cites a correction", 2021)
    rows += share_table(d, "cic_and_corr", "cic", "names CIC-IDS2017: cites a correction", 2021)
    rows += share_table(d, "cse_and_corr", "cse", "names CSE-CIC-IDS2018: cites a correction", 2021)
    rows += share_table(d, "cic_mention_fix", "cic", "names CIC-IDS2017: signals a corrected/cleaned version", 2019)
    rows += share_table(d, "k99only", "kdd_any", "names a KDD dataset: KDD99 without NSL-KDD", 2009)
    rows += share_table(d, "k99_cite_tav", "k99only", "KDD99 without NSL-KDD: cites Tavallaee 2009", 2009)
    t = pd.DataFrame(rows)
    t.to_csv(TAB / "T1_shares_by_year.csv", index=False)
    tr = pd.DataFrame([trend([r for r in rows if r["series"] == s], s) for s in t["series"].unique()])
    tr.to_csv(TAB / "T2_trends.csv", index=False)
    # years since correction (complete years)
    ysc = []
    for s, c0 in (("cites CIC release: also cites a correction", 2021), ("names a KDD dataset: KDD99 without NSL-KDD", 2009)):
        x = t[(t["series"] == s) & t["complete_year"]].copy()
        x["years_since_correction"] = x["year"] - c0
        ysc.append(x[["series", "year", "years_since_correction", "numerator", "denominator", "share", "low", "high"]])
    pd.concat(ysc).to_csv(TAB / "T3_years_since_correction.csv", index=False)
    # cumulative totals, complete years
    full = d[d["year"].between(2021, LAST_FULL)]
    cum = []
    for num, den, lab in (("both", "orig", "cites CIC release, 2021-2025: also cites a correction"),
                          ("cic_and_corr", "cic", "names CIC-IDS2017, 2021-2025: cites a correction"),
                          ("cse_and_corr", "cse", "names CSE-CIC-IDS2018, 2021-2025: cites a correction")):
        k, n = int(full[num].sum()), int(full[den].sum())
        p, lo, hi = wilson(k, n)
        cum.append({"measure": lab, "numerator": k, "denominator": n, "share": p, "low": lo, "high": hi})
    k2 = d[d["year"].between(2010, LAST_FULL)]
    k, n = int(k2["k99only"].sum()), int(k2["kdd_any"].sum())
    p, lo, hi = wilson(k, n)
    cum.append({"measure": "names a KDD dataset, 2010-2025: KDD99 without NSL-KDD", "numerator": k, "denominator": n,
                "share": p, "low": lo, "high": hi})
    pd.DataFrame(cum).to_csv(TAB / "T4_cumulative.csv", index=False)
    (TAB / "T0_run.json").write_text(json.dumps({"source": str(SRC.name), "last_complete_year": LAST_FULL}, indent=1))
    print("DONE")


if __name__ == "__main__":
    main()

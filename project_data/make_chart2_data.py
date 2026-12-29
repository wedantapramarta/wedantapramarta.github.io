"""
Chart 2 data: change in foreign investors' and the central bank's share of government debt, 2019 to 2025,
for every country in the IMF's Sovereign Debt Investor Base (Arslanalp and Tsuda, December 2026 version):
the annual "ExtendedDataset" (emerging markets) and "ExtendedDataset_LIC" (low-income countries) sheets.

Share = holdings of that group / all government debt. 2025 figures are preliminary.
Emerging markets only (the ExtendedDataset sheet), the peer group for Indonesia; low-income countries
are left out. Countries are kept when both years are available for both groups (61 of the 85).
Output: project_chart2.csv
"""
import numpy as np
import pandas as pd
from regions import region, broad_region

FILE = "Database_For_Posting_EM_Frozen.xlsx"
NAMES = {"Turkey": "Türkiye", "Congo, Rep": "Congo", "Congo, Dem. Rep.": "DR Congo", "Bahamas, The": "Bahamas",
         "Gambia, The": "Gambia", "North Macedonia, Republic of": "North Macedonia", "Lao PDR": "Laos"}

def tables(sheet, rows):
    """Each sheet stacks one table per holder group; `rows` gives the row where each table's header sits."""
    raw = pd.read_excel(FILE, sheet_name=sheet, header=None)
    out = {}
    for name, start in rows.items():
        header = list(raw.iloc[start, 1:])
        keep, seen = [], set()
        for i, c in enumerate(header):
            if isinstance(c, str):        # a second table begins to the right: stop
                break
            if pd.notna(c) and 1980 < c < 2100 and int(c) not in seen:
                keep.append(i); seen.add(int(c))
        body = raw.iloc[start + 1:].copy()
        body = body[body[0].notna() & ~body[0].astype(str).str.contains(r"\(")]
        end = body.index[body.index.to_series().diff().fillna(1) > 1]       # stop at the first gap
        body = body.loc[: end[0] - 1] if len(end) else body
        t = body.set_index(0).iloc[:, keep]
        t.columns = [int(header[i]) for i in keep]
        out[name] = t.replace("…", np.nan).apply(pd.to_numeric, errors="coerce")
    return out

em = tables("ExtendedDataset", {"total": 0, "foreign": 87, "cb": 435, "nonbank": 609})
lic = tables("ExtendedDataset_LIC", {"total": 0, "foreign": 71, "cb": 355, "nonbank": 497})
group = {c: "Emerging market" for c in em["total"].index} | {c: "Low-income country" for c in lic["total"].index}
data = {k: pd.concat([em[k], lic[k]]) for k in em}
share = {k: data[k] / data["total"] * 100 for k in ("foreign", "cb", "nonbank")}

out = pd.DataFrame({
    "foreign_2019": share["foreign"][2019], "foreign_2025": share["foreign"][2025],
    "cb_2019": share["cb"][2019], "cb_2025": share["cb"][2025],
    "debt_usd_bn_2025": data["total"][2025],
}).dropna(subset=["foreign_2019", "foreign_2025", "cb_2019", "cb_2025"])
out["foreign_change"] = out.foreign_2025 - out.foreign_2019
out["cb_change"] = out.cb_2025 - out.cb_2019
out["group"] = out.index.map(group)
out = out[out["group"] == "Emerging market"]          # peer group: emerging markets only
# Report the emerging markets that drop out for missing 2019 or 2025 figures
em_all = [NAMES.get(c, c) for c in em["total"].index]
print("Left out for missing figures:", sorted(set(em_all) - set(NAMES.get(c, c) for c in out.index)))
out.index = out.index.map(lambda c: NAMES.get(c, c)); out.index.name = "country"
out["region"] = [broad_region(c) for c in out.index]
out.round(1).reset_index().to_csv("project_chart2.csv", index=False)

zone = out[(out.foreign_change < 0) & (out.cb_change > 0)]
print(len(out), "countries;", len(zone), "where foreign share fell and central bank share rose")
print("Indonesia: foreign", round(out.loc["Indonesia", "foreign_change"], 1), "| central bank", round(out.loc["Indonesia", "cb_change"], 1),
      "| rank on central bank rise:", int((out.cb_change > out.loc["Indonesia", "cb_change"]).sum()) + 1)

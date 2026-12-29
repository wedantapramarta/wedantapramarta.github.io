"""
Data for charts 4 and 5, from the IMF's Sovereign Debt Investor Base for Emerging Markets
(Arslanalp and Tsuda, December 2026), tab "ExtendedDataset" (annual, emerging markets).

Same 61 countries as chart 2 (see project_chart2.csv). Share = holder / total government debt x 100.
  Total:                  rows 2-86   (table header in row 1)
  Domestic Central Bank:  rows 437-521 (header row 436)
  Domestic Nonbanks:      rows 611-695 (header row 610)
  Years 1989-2025 are columns B to AL. 2025 figures are preliminary.

project_chart4.csv  central bank share 2015-2025 for Indonesia and 11 Asian neighbours and peers, one row per
                    country per year, with rank within the group and government debt in US dollars.
project_chart5.csv  domestic non-bank share in 2015 and 2025 for every country with both years,
                    sorted by 2025; countries recorded at zero in either year are left out (usually no data).
                    "Stable, high" = 40% or more in both years.
"""
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from regions import region, broad_region

FILE = "Database_For_Posting_EM_Frozen.xlsx"
YEARS = list(range(1989, 2026))
NAMES = {"Turkey": "Türkiye", "North Macedonia, Republic of": "North Macedonia", "Bahamas, The": "Bahamas"}
rows = list(load_workbook(FILE, read_only=True, data_only=True)["ExtendedDataset"].iter_rows(values_only=True))

def table(header_row):
    out, r = {}, header_row                       # header_row is 1-based; data starts on the next row
    while r < len(rows) and rows[r][0]:
        out[NAMES.get(rows[r][0], rows[r][0])] = rows[r][1:1 + len(YEARS)]
        r += 1
    return pd.DataFrame(out, index=YEARS).T.replace("…", np.nan).apply(pd.to_numeric, errors="coerce")

countries = pd.read_csv("project_chart2.csv")["country"].tolist()
total = table(1).loc[countries]
cb = (table(436).loc[countries] / total * 100)
nonbank = (table(610).loc[countries] / total * 100)
debt = total[2025]

# ---------- Chart 4 ----------
# Indonesia, its immediate neighbours (Southeast Asian countries with data, Timor-Leste, Papua New Guinea)
# and the other large emerging Asian economies (government debt above US$100 billion): China, India,
# Bangladesh and Pakistan. Cambodia, Timor-Leste, Papua New Guinea and Bangladesh are in the IMF's
# low-income table (tab "ExtendedDataset_LIC": total in rows 2-70, central bank from row 357).
# Not available: Singapore and Australia (not covered), Brunei (no total debt), Laos (stops 2010),
# Myanmar (stops 2020). One row per country per year, with rank among the group.
NEIGHBOURS = ["Indonesia", "Malaysia", "Philippines", "Thailand", "Vietnam", "Cambodia", "Timor-Leste",
              "Papua New Guinea", "China", "India", "Bangladesh", "Pakistan"]
lic_rows = list(load_workbook(FILE, read_only=True, data_only=True)["ExtendedDataset_LIC"].iter_rows(values_only=True))
def lic_table(header_row):
    out, r = {}, header_row
    while r < len(lic_rows) and lic_rows[r][0]:
        out[lic_rows[r][0]] = lic_rows[r][1:1 + len(YEARS)]
        r += 1
    return pd.DataFrame(out, index=YEARS).T.replace("…", np.nan).apply(pd.to_numeric, errors="coerce")
all_total = pd.concat([table(1), lic_table(1)])
all_cb = pd.concat([table(436), lic_table(356)]) / all_total * 100
rows4 = []
for y in range(2015, 2026):
    col = all_cb.loc[NEIGHBOURS, y].dropna()
    for c, v in col.items():
        rows4.append({"country": c, "year": y, "cb_share": round(v, 1), "rank": int((col > v).sum()) + 1, "n": len(col),
                      "debt_usd_bn": round(all_total.loc[c, y], 1)})
c4 = pd.DataFrame(rows4)
# End labels: each country's last point, nudged apart so names do not overlap (for drawing only)
ends = c4.sort_values("year").groupby("country").tail(1).sort_values("cb_share")
pos, label_y = -1e9, {}
for c, v, y in zip(ends.country, ends.cb_share, ends.year):
    if y < 2025:                       # a line that stops early (Vietnam) keeps its label where it ends
        label_y[c] = v; continue
    pos = max(v, pos + 0.9); label_y[c] = round(pos, 2)
c4["label_y"] = [label_y[c] if y == ends.set_index("country").loc[c, "year"] else None for c, y in zip(c4.country, c4.year)]
c4.to_csv("project_chart4.csv", index=False)
last = c4.sort_values("year").groupby("country").tail(1).set_index("country")
print("Chart 4:", c4.country.nunique(), "countries; latest year each:", last["year"].to_dict())
print("  2019 vs latest share:", {c: (round(all_cb.loc[c, 2019], 1), last.loc[c, "cb_share"]) for c in NEIGHBOURS})

# ---------- Chart 5 ----------
# Domestic non-bank share in 2015 and 2025 for every country with both years, sorted by 2025.
both = nonbank[[2015, 2025]].dropna()
both = both[(both[2015] > 0) & (both[2025] > 0)]     # zero in a year usually means no holdings recorded, not a real share
c5 = pd.DataFrame({"country": both.index, "y2015": both[2015].round(1).values, "y2025": both[2025].round(1).values})
c5["change"] = (c5.y2025 - c5.y2015).round(1)
c5["group"] = np.where(c5.country == "Indonesia", "Indonesia",
                       np.where((c5.y2015 >= 40) & (c5.y2025 >= 40), "Stable, high", "Other"))
c5["rank_2025"] = c5.y2025.rank(ascending=False, method="min").astype(int)
c5["region"] = [broad_region(c) for c in c5.country]
c5["region"] = c5["region"].replace({"Asia and Pacific": "Asia"})      # no Pacific country has a usable figure, so just "Asia"
c5 = c5.sort_values("y2025", ascending=False)
c5.to_csv("project_chart5.csv", index=False)
r = c5.set_index("country")
print("Chart 5:", len(c5), "countries; Indonesia", r.loc["Indonesia", "y2015"], "->", r.loc["Indonesia", "y2025"],
      "rank", r.loc["Indonesia", "rank_2025"], "| rise rank", int((c5.change > r.loc["Indonesia", "change"]).sum()) + 1,
      "| median 2025", round(c5.y2025.median(), 1), "| stable high:", c5[c5.group == "Stable, high"].country.tolist())

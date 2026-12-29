"""
Chart 6 data: taxes as % of GDP, latest year (2022-2024), for every country in the IMF's
World Revenue Longitudinal Data (WoRLD).

Taxes exclude social security contributions: WoRLD records none for Indonesia (BPJS contributions sit
outside these accounts), so including them would make the comparison unfair to Indonesia.
General government where published, otherwise central government (which is lower).
Groups: IMF advanced economies; oil and gas exporters whose budgets rely on resource revenue rather than
tax (approximate list below); all other emerging and developing economies.
Output: project_chart6.csv
"""
import numpy as np
import pandas as pd
from regions import region, ALIASES

WORLD = "dataset_2026-12-27T21_07_32_386217341Z_DEFAULT_INTEGRATION_IMF_FAD_WORLD_3_0_1.csv"
YEARS = ["2024", "2023", "2022"]
ADVANCED = ["Andorra, Principality of", "Australia", "Austria", "Belgium", "Bulgaria", "Liechtenstein, Principality of", "Canada", "Croatia, Republic of", "Cyprus",
            "Czech Republic", "Denmark", "Estonia, Republic of", "Finland", "France", "Germany", "Greece",
            "Hong Kong Special Administrative Region, People's Republic of China", "Iceland", "Ireland", "Israel", "Italy",
            "Japan", "Korea, Republic of", "Latvia, Republic of", "Lithuania, Republic of", "Luxembourg",
            "Macao Special Administrative Region, People's Republic of China", "Malta", "Netherlands, The", "New Zealand",
            "Norway", "Portugal", "Puerto Rico", "San Marino, Republic of", "Singapore", "Slovak Republic",
            "Slovenia, Republic of", "Spain", "Sweden", "Switzerland", "Taiwan Province of China", "United Kingdom",
            "United States"]
OIL = ["Algeria", "Angola", "Azerbaijan, Republic of", "Bahrain, Kingdom of", "Brunei Darussalam", "Chad",
       "Congo, Republic of", "Equatorial Guinea, Republic of", "Gabon", "Iran, Islamic Republic of", "Iraq", "Kuwait",
       "Libya", "Nigeria", "Oman", "Qatar", "Saudi Arabia", "South Sudan, Republic of",
       "Timor-Leste, Democratic Republic of", "Turkmenistan", "United Arab Emirates", "Venezuela, República Bolivariana de",
       "Yemen, Republic of"]
SHORT = {"Korea, Republic of": "Korea", "China, People's Republic of": "China", "Türkiye, Republic of": "Türkiye",
         "Russian Federation": "Russia", "Netherlands, The": "Netherlands", "Congo, Democratic Republic of the": "DR Congo"}

world = pd.read_csv(WORLD, low_memory=False)
t = world[world["INDICATOR"] == "Taxes, Percent of GDP"].copy()

def latest(row):
    for y in YEARS:
        if pd.notna(row.get(y)):
            return pd.Series({"year": int(y), "tax": float(row[y])})
    return pd.Series({"year": np.nan, "tax": np.nan})

t[["year", "tax"]] = t.apply(latest, axis=1)
t = t.dropna(subset=["tax"])
t["general"] = t["SECTOR"].eq("General government")
t = t.sort_values(["general", "year"], ascending=False).drop_duplicates("COUNTRY")   # general government first
t["group"] = np.select([t.COUNTRY.isin(ADVANCED), t.COUNTRY.isin(OIL)],
                       ["Advanced economies", "Oil and gas exporters"], "Emerging and developing economies")
t["country"] = t["COUNTRY"].map(lambda c: SHORT.get(c, c.split(",")[0].replace(" Special Administrative Region", "")))
t["country"] = t["country"].replace(ALIASES)
t["region"] = [region(c) for c in t["country"]]
t["coverage"] = np.where(t["general"], "General government", "Central government")

# Beeswarm offsets so dots with similar values sit side by side instead of on top of each other
t = t.sort_values("tax")
t["offset"] = 0.0
for g, grp in t.groupby("group"):
    placed = []                                   # (tax, offset) already placed in this row
    for i, r in grp.iterrows():
        k = 0
        while True:
            off = ((k + 1) // 2) * (1 if k % 2 else -1)       # 0, +1, -1, +2, -2 ...
            if all(abs(r.tax - pt) > 0.55 or po != off for pt, po in placed):
                break
            k += 1
        placed.append((r.tax, off)); t.loc[i, "offset"] = off

out = t[["country", "group", "region", "tax", "year", "coverage", "offset"]].copy()
out["tax"] = out["tax"].round(1); out["year"] = out["year"].astype(int)
out.to_csv("project_chart6.csv", index=False)
ind = out.loc[out.country == "Indonesia", "tax"].iloc[0]
print(len(out), "countries; Indonesia", ind, "; collect less:", (out.tax < ind).sum())
print(out.groupby("group").tax.agg(["count", "median"]).round(1))
emde = out[out.group == "Emerging and developing economies"]
print("Non-oil EMDEs collecting less than Indonesia:", (emde.tax < ind).sum(), "of", len(emde), "->", emde[emde.tax < ind].country.tolist())
print("max offset", out.offset.abs().max())

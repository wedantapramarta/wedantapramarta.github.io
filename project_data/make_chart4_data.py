"""
Chart 4 hover data: shares AND rupiah amounts held by each owner, end of each month, December 2002 to December 2026.

Input:  sbn_ownership_2002_2026.xlsx (DJPPR, Ministry of Finance), sheet "By date"
Output: project_chart4_amounts.csv, one row per month (wide): share and Rp trillion for each owner, plus the total.

Owners match chart 4 (whose shares come from the CC10 notebook): banks; Bank Indonesia (DJPPR's single figure until
2015, then the NET figure); mutual funds; insurers and pension funds; foreign investors; and others (everything else,
mostly individuals). Rebuilt this way, the shares match chart 4 to within 0.3 points.
"""
import pandas as pd

d = pd.read_excel("sbn_ownership_2002_2026.xlsx", sheet_name="By date")
d["Date"] = pd.to_datetime(d["Date"])
d["month"] = d["Date"].dt.to_period("M")
m = d.sort_values("Date").groupby("month").tail(1).set_index("Date")      # last published day of each month

rp = pd.DataFrame(index=m.index)
rp["Banks"] = m["Banks"]
rp["Bank Indonesia"] = m["Bank Indonesia (net)"].fillna(m["Bank Indonesia (as published before 2016)"])
rp["Mutual funds"] = m["Mutual funds"]
rp["Insurers and pension funds"] = m["Insurers and pension funds (combined)"].fillna(m["Insurers"].fillna(0) + m["Pension funds"].fillna(0))
rp["Foreign investors"] = m["Foreign"]
rp["Others"] = m["TOTAL"] - rp.sum(axis=1)
out = pd.DataFrame({"Date": rp.index.strftime("%Y-%m-%d"), "Total_rp": m["TOTAL"].round(1).values})
for owner in rp.columns:
    out[owner + "_rp"] = rp[owner].round(1).values
    out[owner + "_share"] = (rp[owner] / m["TOTAL"]).round(4).values
out.to_csv("project_chart4_amounts.csv", index=False)
print(len(out), "months; last row:", out.iloc[-1][["Date", "Total_rp", "Bank Indonesia_rp", "Foreign investors_rp"]].to_dict())

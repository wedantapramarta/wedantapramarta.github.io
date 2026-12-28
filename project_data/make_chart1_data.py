"""
Chart 1 data: share of rupiah government bonds held by foreign investors and by Bank Indonesia,
at the end of each month, December 2015 to December 2026.

Input:  sbn_ownership_2002_2026.xlsx (DJPPR, Ministry of Finance), sheet "By date"
Output: project_chart1.csv in long (tidy) form: date, owner, share

Bank Indonesia: the GROSS figure (every bond it holds), published from 31 December 2015, which is why the
chart starts there. It is steady because day-to-day monetary operations with banks do not move it.
(Chart 3 uses the net figure, which leaves out bonds lent to banks, because its owners must add up to 100%.)
"""
import pandas as pd

df = pd.read_excel("sbn_ownership_2002_2026.xlsx", sheet_name="By date")
df["Date"] = pd.to_datetime(df["Date"])
df = df[df["Date"] >= "2015-12-01"].dropna(subset=["Foreign", "Bank Indonesia (gross)", "TOTAL"])
df["month"] = df["Date"].dt.to_period("M")
monthly = df.sort_values("Date").groupby("month").tail(1)          # last published day of each month

tidy = pd.concat([
    pd.DataFrame({"date": monthly["Date"], "owner": "Foreign investors", "share": monthly["Foreign"] / monthly["TOTAL"] * 100}),
    pd.DataFrame({"date": monthly["Date"], "owner": "Bank Indonesia", "share": monthly["Bank Indonesia (gross)"] / monthly["TOTAL"] * 100}),
])
tidy["date"] = tidy["date"].dt.strftime("%Y-%m-%d")
tidy["share"] = tidy["share"].round(1)
tidy.to_csv("project_chart1.csv", index=False)
print(tidy.groupby("owner")["date"].agg(["first", "last", "count"]))

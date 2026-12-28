"""
Chart 1 data: share of rupiah government bonds held by foreign investors and by Bank Indonesia,
at the end of each month.

Input:  sbn_ownership_2002_2026.xlsx (DJPPR, Ministry of Finance), sheet "By date"
Output: project_chart1.csv in long (tidy) form: date, owner, share

Foreign investors: December 2002 to December 2026 (the same span as chart 3).
Bank Indonesia (gross): December 2015 to December 2026. DJPPR publishes the gross figure only from
31 December 2015; earlier figures were published on a narrower basis and are not comparable, so the
line starts there. Gross = every bond Bank Indonesia holds. Net subtracts bonds lent to banks day to day,
which can swing by Rp 100 trillion overnight, so gross gives the steadier picture.
"""
import pandas as pd

df = pd.read_excel("sbn_ownership_2002_2026.xlsx", sheet_name="By date")
df["Date"] = pd.to_datetime(df["Date"])
df = df.dropna(subset=["Foreign", "TOTAL"])
df["month"] = df["Date"].dt.to_period("M")
monthly = df.sort_values("Date").groupby("month").tail(1)          # last published day of each month

foreign = pd.DataFrame({"date": monthly["Date"], "owner": "Foreign investors",
                        "share": monthly["Foreign"] / monthly["TOTAL"] * 100})
bi = monthly[monthly["Date"] >= "2015-12-01"].dropna(subset=["Bank Indonesia (gross)"])
bank = pd.DataFrame({"date": bi["Date"], "owner": "Bank Indonesia",
                     "share": bi["Bank Indonesia (gross)"] / bi["TOTAL"] * 100})
tidy = pd.concat([foreign, bank])
tidy["date"] = tidy["date"].dt.strftime("%Y-%m-%d")
tidy["share"] = tidy["share"].round(1)
tidy.to_csv("project_chart1.csv", index=False)
print(tidy.groupby("owner")["date"].agg(["first", "last", "count"]))
print(tidy[tidy.date.str.startswith(("2019-12", "2026-12"))])

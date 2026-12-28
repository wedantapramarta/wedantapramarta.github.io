"""
Chart 1 data: share of rupiah government bonds held by foreign investors and by Bank Indonesia,
December 2002 to December 2026 (the same source and span as chart 3).

Input:  sbn_ownership_2002_2026.xlsx (DJPPR, Ministry of Finance), sheet "By date", compiled from DJPPR's
        published ownership files (2003-2006, 2007-2015 and the daily files from 2014 onwards).
Output: project_chart1.csv in long (tidy) form: date, owner, share

Foreign investors: last published day of each month.
Bank Indonesia from 2016: the GROSS figure (every bond it holds), last published day of each month.
  It is steady because it is not moved by day-to-day monetary operations with banks.
Bank Indonesia before 2016: DJPPR's earlier single figure, which (like today's net figure) swings with those
  operations. Where daily figures exist (2014-2015) the monthly average is used to calm the swings;
  before 2014 only month-end figures exist. Drawn as a separate, dotted line.
Chart 3 uses the NET figure from 2016 because its owners must add up to 100%; gross would count bonds lent
  to banks twice.
"""
import pandas as pd

df = pd.read_excel("sbn_ownership_2002_2026.xlsx", sheet_name="By date")
df["Date"] = pd.to_datetime(df["Date"])
df["month"] = df["Date"].dt.to_period("M")
month_end = df.sort_values("Date").groupby("month").tail(1).dropna(subset=["TOTAL"]).set_index("month")

foreign = pd.DataFrame({"date": month_end["Date"], "owner": "Foreign investors", "share": month_end["Foreign"] / month_end["TOTAL"] * 100})

gross = month_end[month_end["Bank Indonesia (gross)"].notna()]
bank = pd.DataFrame({"date": gross["Date"], "owner": "Bank Indonesia", "share": gross["Bank Indonesia (gross)"] / gross["TOTAL"] * 100})

old = df.dropna(subset=["Bank Indonesia (as published before 2016)"]).copy()
old["s"] = old["Bank Indonesia (as published before 2016)"] / old["TOTAL"] * 100
old_monthly = old.groupby("month")["s"].mean()                     # one value a month: the average of what was published
before = pd.DataFrame({"date": month_end.loc[old_monthly.index, "Date"], "owner": "Bank Indonesia, before 2016", "share": old_monthly.values})
before = before[before["date"] < "2015-12-31"]
# join the dotted line to the solid one at December 2015
before = pd.concat([before, bank[bank["date"] == bank["date"].min()].assign(owner="Bank Indonesia, before 2016")])

tidy = pd.concat([foreign, bank, before]).dropna()
tidy["date"] = pd.to_datetime(tidy["date"]).dt.strftime("%Y-%m-%d")
tidy["share"] = tidy["share"].round(1)
tidy.to_csv("project_chart1.csv", index=False)
w = tidy.pivot_table(index="date", columns="owner", values="share")
print(tidy.groupby("owner")["date"].agg(["first", "last", "count"]))
print(w.loc[["2015-11-30", "2015-12-31", "2019-12-31", w.index[-1]]])
x = w[(w.index >= "2020-01-01") & (w["Bank Indonesia"] > w["Foreign investors"])].index[0]; print("Bank Indonesia above foreign from", x)

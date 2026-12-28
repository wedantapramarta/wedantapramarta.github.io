"""
Chart 1 data: share of rupiah government bonds held by foreign investors and by Bank Indonesia,
at the end of each month, December 2002 to December 2026: the same source, series and span as chart 3.

Input:  sbn_ownership_2002_2026.xlsx (DJPPR, Ministry of Finance), sheet "By date", compiled from DJPPR's
        published ownership files (2003-2006, 2007-2015 and the daily files from 2016).
Output: project_chart1.csv in long (tidy) form: date, owner, share

Bank Indonesia: the single figure DJPPR published until 2015 ("Bank Indonesia (as published before 2016)",
which from February 2008 includes government bonds held under repo), then the net figure from 2016
("Bank Indonesia (net)", excluding bonds used in monetary operations with banks). Chart 3 uses the same series.
DJPPR also publishes a gross figure from 2016; it is noted in the page notes but not drawn.
"""
import pandas as pd

df = pd.read_excel("sbn_ownership_2002_2026.xlsx", sheet_name="By date")
df["Date"] = pd.to_datetime(df["Date"])
df["month"] = df["Date"].dt.to_period("M")
monthly = df.sort_values("Date").groupby("month").tail(1).dropna(subset=["Foreign", "TOTAL"])   # last published day

bank = monthly["Bank Indonesia (net)"].fillna(monthly["Bank Indonesia (as published before 2016)"])
tidy = pd.concat([
    pd.DataFrame({"date": monthly["Date"], "owner": "Foreign investors", "share": monthly["Foreign"] / monthly["TOTAL"] * 100}),
    pd.DataFrame({"date": monthly["Date"], "owner": "Bank Indonesia", "share": bank / monthly["TOTAL"] * 100}),
]).dropna()
tidy["date"] = tidy["date"].dt.strftime("%Y-%m-%d")
tidy["share"] = tidy["share"].round(1)
tidy.to_csv("project_chart1.csv", index=False)

wide = tidy.pivot(index="date", columns="owner", values="share")
cross = wide[(wide.index >= "2020-01-01") & (wide["Bank Indonesia"] > wide["Foreign investors"])].index[0]
print(tidy.groupby("owner")["date"].agg(["first", "last", "count"]))
print(wide.loc[["2019-12-31", wide.index[-1]]], "\nBank Indonesia first above foreign investors:", cross)

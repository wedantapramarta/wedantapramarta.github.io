"""
Chart 1 data: share of rupiah government bonds held by foreign investors
and by Bank Indonesia, at the end of each month, December 2015 to December 2026.

Input:  sbn_ownership_2002_2026.xlsx (DJPPR, Ministry of Finance), sheet "By date"
Output: data/project_chart1.csv in long (tidy) form: date, owner, share
"""
import pandas as pd

df = pd.read_excel("sbn_ownership_2002_2026.xlsx", sheet_name="By date")
df["Date"] = pd.to_datetime(df["Date"])

# Bank Indonesia (gross) is published from 31 December 2015, so the chart starts there.
# Gross = every bond Bank Indonesia bought. Net subtracts bonds lent to banks day to day,
# which can swing by Rp 100 trillion overnight, so gross gives the steadier picture.
df = df[df["Date"] >= "2015-12-01"].dropna(subset=["Foreign", "Bank Indonesia (gross)", "TOTAL"])

# Keep the last published day of each month
df["month"] = df["Date"].dt.to_period("M")
monthly = df.sort_values("Date").groupby("month").tail(1)

monthly = monthly.assign(
    **{
        "Foreign investors": monthly["Foreign"] / monthly["TOTAL"] * 100,
        "Bank Indonesia": monthly["Bank Indonesia (gross)"] / monthly["TOTAL"] * 100,
    }
)

tidy = monthly.melt(
    id_vars="Date",
    value_vars=["Foreign investors", "Bank Indonesia"],
    var_name="owner",
    value_name="share",
)
tidy["date"] = tidy["Date"].dt.strftime("%Y-%m-%d")
tidy["share"] = tidy["share"].round(1)
tidy[["date", "owner", "share"]].to_csv("data/project_chart1.csv", index=False)
print(tidy.groupby("owner")["share"].agg(["first", "max", "last"]))

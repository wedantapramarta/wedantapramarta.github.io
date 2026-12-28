import json, copy
FONT = "'Source Sans 3', 'Segoe UI', Arial, sans-serif"
OLIVE, CLAY, INK, GREY, LGREY, GRID = "#56622f", "#96402b", "#2e2f24", "#a9a693", "#c9c4ad", "#ece5d6"
CONFIG = {"font": FONT, "view": {"stroke": None},
          "axis": {"labelColor": "#4b4b3c", "labelFontSize": 11, "domainColor": "#c9c4ad", "tickColor": "#c9c4ad",
                   "titleColor": "#4b4b3c", "titleFontWeight": "normal", "titleFontSize": 12}}
SRC = "Source: IMF, Sovereign Debt Investor Base for Emerging Markets (Arslanalp and Tsuda), December 2026"
def title(t, sub): return {"text": t, "subtitle": sub, "anchor": "start", "fontSize": 17, "offset": 14, "color": INK, "subtitleColor": "#666", "subtitleFontSize": 13}

# ================= Chart 4: Indonesia and its Asian neighbours, CC5 style =================
P4 = {"type": "csv", "parse": {"year": "number", "cb_share": "number", "rank": "number", "n": "number", "debt_usd_bn": "number", "label_y": "number"}}
X4 = {"field": "year", "type": "quantitative", "title": None, "scale": {"domain": [2015, 2025], "zero": False, "nice": False},
      "axis": {"values": list(range(2015, 2026)), "format": "d", "grid": False}}
Y4 = {"field": "cb_share", "type": "quantitative", "title": None, "scale": {"domain": [0, 25], "nice": False},
      "axis": {"values": [0, 5, 10, 15, 20], "labelExpr": "datum.value + '%'", "gridColor": GRID, "domain": False, "ticks": False}}
PICK = "#3f6a8a"
ORD = "(datum.rank == 1 ? 'highest' : datum.rank + (datum.rank == 2 ? 'nd' : datum.rank == 3 ? 'rd' : 'th') + ' of ' + datum.n)"
last = [{"joinaggregate": [{"op": "max", "field": "year", "as": "last"}], "groupby": ["country"]}, {"filter": "datum.year == datum.last"}]
c4 = {
  "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
  "description": "Interactive line chart, 2015 to 2025, of the central bank's share of government debt in Indonesia and 11 Asian neighbours and peers. Pakistan's central bank held 23% in 2019 and 5% in 2025, after a 2022 law banned lending to the government. Indonesia's rose from 9% in 2019 to 20% in 2022 and 18% in 2025, three times the next highest. The Philippines rose to 16% in 2020 and fell back to 6%. The others stayed below 8%: India 5%, Thailand 4%, Papua New Guinea 3%, China 2%, Malaysia 1%, Cambodia and Timor-Leste 0%; Vietnam 3% in 2022, its latest year.",
  "title": title("Among its Asian neighbours and peers, only Indonesia’s central bank stepped in and stayed",
                 ["Central bank’s share of government debt, %. Indonesia, its neighbours and the other large emerging Asian economies.",
                  "Hover over a line to compare it with Indonesia. No usable IMF data for Singapore, Brunei, Laos or Myanmar", SRC]),
  "width": "container", "height": 360, "padding": {"left": 0, "top": 5, "right": 130, "bottom": 5},
  "data": {"url": "project_chart4.csv", "format": P4},
  "encoding": {"x": X4, "y": Y4, "detail": {"field": "country", "type": "nominal"}},
  "layer": [
    {"transform": [{"filter": "datum.country == 'Indonesia' && datum.year == 2015"}], "mark": {"type": "rect", "color": "#f3ecdd"},
     "encoding": {"x": {"datum": 2020, "type": "quantitative"}, "x2": {"datum": 2022}, "y": {"value": 0}, "y2": {"value": "height"}, "detail": None}},
    {"transform": [{"filter": "datum.country == 'Indonesia' && datum.year == 2015"}],
     "mark": {"type": "text", "align": "left", "baseline": "top", "dx": 4, "fontSize": 11.5, "color": "#8a7a55", "text": "Covid-19"},
     "encoding": {"x": {"datum": 2020, "type": "quantitative"}, "y": {"value": 4}, "detail": None}},
    {"transform": [{"filter": "datum.country != 'Indonesia'"}], "mark": {"type": "line", "color": "#c9c4b2", "strokeWidth": 1.6}},
    {"transform": [{"filter": "datum.country != 'Indonesia' && datum.label_y != null"}],
     "mark": {"type": "text", "align": "left", "dx": 7, "fontSize": 11.5, "color": "#8d8a75"},
     "encoding": {"y": {"field": "label_y", "type": "quantitative"}, "text": {"field": "country"},
                  "opacity": {"condition": {"param": "pick", "value": 0, "empty": False}, "value": 1}}},
    {"transform": [{"filter": "datum.country == 'Pakistan' && datum.year == 2019"}],
     "mark": {"type": "text", "align": "left", "dx": 7, "dy": -2, "fontSize": 11.5, "color": "#8d8a75", "text": "Pakistan"}},
    {"transform": [{"filter": {"param": "pick"}}, {"filter": "datum.country != 'Indonesia'"}], "mark": {"type": "line", "color": PICK, "strokeWidth": 3}},
    {"transform": [{"filter": {"param": "pick"}}, {"filter": "datum.country != 'Indonesia' && datum.label_y != null"}],
     "mark": {"type": "text", "align": "left", "dx": 7, "fontSize": 12, "fontWeight": "bold", "color": PICK},
     "encoding": {"y": {"field": "label_y", "type": "quantitative"}, "text": {"field": "country"}}},
    {"transform": [{"filter": "datum.country == 'Indonesia'"}], "mark": {"type": "line", "color": OLIVE, "strokeWidth": 3.5}},
    {"transform": [{"filter": "datum.country == 'Indonesia'"}] + last + [{"calculate": "'Indonesia, ' + format(datum.cb_share, '.0f') + '%'", "as": "t"}],
     "mark": {"type": "text", "align": "left", "dx": 7, "fontSize": 13, "fontWeight": "bold", "color": OLIVE},
     "encoding": {"text": {"field": "t"}}},
    {"transform": [{"filter": {"param": "pick"}}, {"filter": "datum.country != 'Indonesia'"}] + last +
                  [{"calculate": "datum.country + ': ' + format(datum.cb_share, '.1f') + '% in ' + datum.year + ', ' + " + ORD, "as": "readout"}],
     "mark": {"type": "text", "align": "right", "baseline": "top", "fontSize": 14.5, "fontWeight": "bold", "color": PICK},
     "encoding": {"x": {"value": {"expr": "width - 4"}}, "y": {"value": 6}, "text": {"field": "readout"}, "detail": None}},
    {"transform": [{"filter": "datum.country == 'Indonesia'"}] + last +
                  [{"calculate": "'Indonesia: ' + format(datum.cb_share, '.1f') + '% in ' + datum.year + ', ' + " + ORD, "as": "readout"}],
     "mark": {"type": "text", "align": "right", "baseline": "top", "fontSize": 14.5, "fontWeight": "bold", "color": OLIVE},
     "encoding": {"x": {"value": {"expr": "width - 4"}}, "y": {"value": 27}, "text": {"field": "readout"}, "detail": None}},
    {"params": [{"name": "pick", "select": {"type": "point", "fields": ["country"], "on": "pointerover", "nearest": True, "clear": False},
                 "value": [{"country": "Philippines"}]}],
     "mark": {"type": "point", "size": 70, "opacity": 0},
     "encoding": {"tooltip": [{"field": "country", "title": "Country"}, {"field": "year", "title": "Year", "format": "d"},
                              {"field": "cb_share", "title": "Central bank share of debt (%)", "format": ".1f"},
                              {"field": "debt_usd_bn", "title": "Government debt (US$ bn)", "format": ",.0f"}]}}
  ],
  "config": CONFIG}
json.dump(c4, open("project_chart4.json", "w"), indent=2, ensure_ascii=False)

# ================= Chart 5: 2015 vs 2025 for 56 countries =================
P5 = {"type": "csv", "parse": {"y2015": "number", "y2025": "number", "change": "number", "rank_2025": "number"}}
colour = {"condition": [{"test": "datum.group == 'Indonesia'", "value": OLIVE}, {"test": "datum.group == 'Stable, high'", "value": "#6f6c5c"}], "value": "#c9c5b2"}
c5 = {
  "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
  "description": "Dumbbell chart of 49 emerging markets, sorted by their 2015 level: share of government debt held by domestic non-bank lenders in 2015 and 2025. Indonesia rose from 12% to 28%, the eighth-largest rise, and ranks 25th of 49, exactly at the median. Five countries held 40% or more in both years: India 73%, Kazakhstan 70%, Costa Rica 64%, Malaysia 46% and South Africa 43%.",
  "title": title("Indonesia’s local lenders grew faster than most, but it still sits mid-table",
                 ["Share of government debt held by domestic insurers, pension and investment funds and other non-banks, %",
                  "Open circle: 2015. Filled circle: 2025. 49 emerging markets, sorted by their 2015 share. Dark grey: 40% or more in both years", SRC]),
  "width": "container", "height": {"step": 13}, "padding": {"left": 0, "top": 5, "right": 10, "bottom": 22},
  "data": {"url": "project_chart5.csv", "format": P5},
  "encoding": {"y": {"field": "country", "type": "nominal", "title": None, "sort": {"field": "y2015", "order": "descending"},
                     "axis": {"labelFontSize": 10.5, "ticks": False, "domain": False, "labelPadding": 6,
                              "labelFontWeight": {"expr": "datum.value == 'Indonesia' ? 'bold' : 'normal'"},
                              "labelColor": {"expr": f"datum.value == 'Indonesia' ? '{OLIVE}' : '#4b4b3c'"}}}},
  "layer": [
    {"transform": [{"aggregate": [{"op": "median", "field": "y2025", "as": "med"}]}],
     "layer": [
       {"mark": {"type": "rule", "color": "#8d8a75", "strokeDash": [4, 4]},
        "encoding": {"x": {"field": "med", "type": "quantitative"}, "y": {"value": 0}, "y2": {"value": "height"}}},
       {"transform": [{"calculate": "'Median 2025: ' + format(datum.med, '.0f') + '%'", "as": "t"}],
        "mark": {"type": "text", "align": "left", "dx": 4, "dy": 12, "fontSize": 11, "color": "#8d8a75"},
        "encoding": {"x": {"field": "med", "type": "quantitative"}, "y": {"value": "height"}, "text": {"field": "t"}}}]},
    {"mark": {"type": "rule", "strokeWidth": 1.6},
     "encoding": {"x": {"field": "y2015", "type": "quantitative", "title": None, "scale": {"domain": [0, 100]},
                        "axis": {"orient": "top", "labelExpr": "datum.value + '%'", "gridColor": GRID, "values": [0, 20, 40, 60, 80, 100]}},
                  "x2": {"field": "y2025"}, "color": colour,
                  "strokeWidth": {"condition": {"test": "datum.group == 'Indonesia'", "value": 3}, "value": 1.6}}},
    {"mark": {"type": "circle", "opacity": 1, "fill": "#fdfaf4", "strokeWidth": 1.5},
     "encoding": {"x": {"field": "y2015", "type": "quantitative"}, "stroke": colour,
                  "size": {"condition": {"test": "datum.group == 'Indonesia'", "value": 70}, "value": 30}}},
    {"params": [{"name": "hover", "select": {"type": "point", "fields": ["country"], "on": "pointerover", "clear": "pointerout"}}],
     "mark": {"type": "circle", "opacity": 1},
     "encoding": {"x": {"field": "y2025", "type": "quantitative"}, "color": colour,
                  "size": {"condition": [{"test": "datum.group == 'Indonesia'", "value": 80}, {"param": "hover", "value": 90, "empty": False}], "value": 34},
                  "tooltip": [{"field": "country", "title": "Country"}, {"field": "y2015", "title": "2015 (%)", "format": ".1f"},
                              {"field": "y2025", "title": "2025 (%)", "format": ".1f"}, {"field": "change", "title": "Change (points)", "format": "+.1f"},
                              {"field": "rank_2025", "title": "Rank in 2025 (of 49)", "format": "d"}]}},
    {"transform": [{"filter": "datum.group == 'Indonesia'"}],
     "mark": {"type": "text", "align": "left", "dx": 9, "fontSize": 12, "fontWeight": "bold", "color": OLIVE},
     "encoding": {"x": {"field": "y2025", "type": "quantitative"}, "text": {"value": "12% → 28%: 8th-largest rise, now exactly mid-table"}}}
  ],
  "config": CONFIG}
json.dump(c5, open("project_chart5.json", "w"), indent=2, ensure_ascii=False)

# ================= Chart 3: CC10 cluster chart with named eras =================
c3 = json.load(open("../CC10 Chart 18 (Clusters).json"))   # the CC10 chart sits in the main folder
main = [k for k, v in c3["datasets"].items() if len(v) > 100][0]
labels = [k for k, v in c3["datasets"].items() if v and "label" in v[0]][0]
names = {"Group 1": "Post-Asian\ncrisis", "Group 2": "Stabilising", "Group 3": "Foreign inflows", "Group 4": "Post-pandemic"}
for d in c3["datasets"][labels]: d["label"] = names.get(d["label"], d["label"])
import pandas as pd
df = pd.DataFrame(c3["datasets"][main]); df["share"] = df["share"].round(4); df["Date"] = df["Date"].str[:10]
df.to_csv("project_chart3.csv", index=False)
del c3["datasets"][main]
def swap(o):
    if isinstance(o, dict):
        if o.get("data") == {"name": main}: o["data"] = {"url": "project_chart3.csv", "format": {"type": "csv", "parse": {"Date": "date", "share": "number", "place": "number"}}}
        for v in o.values(): swap(v)
    elif isinstance(o, list):
        for v in o: swap(v)
swap(c3)
if c3.get("data") == {"name": main}: c3["data"] = {"url": "project_chart3.csv", "format": {"type": "csv", "parse": {"Date": "date", "share": "number", "place": "number"}}}
def set_linebreak(o):
    if isinstance(o, dict):
        m = o.get("mark")
        if isinstance(m, dict) and m.get("type") == "text": m["lineBreak"] = "\n"
        for v in o.values(): set_linebreak(v)
    elif isinstance(o, list):
        for v in o: set_linebreak(v)
set_linebreak(c3)
c3["title"]["text"] = "Four eras of who funds Indonesia: the newest began in 2021"
c3["title"]["subtitle"] = ["Share of rupiah government bonds by owner. Dashed lines: eras found by k-means clustering", "Source: DJPPR, Ministry of Finance of Indonesia"]
c3["title"]["color"] = INK
c3.setdefault("config", {})["font"] = FONT
c3["config"].setdefault("legend", {})["labelLimit"] = 220
c3["background"] = None; c3.pop("background")
json.dump(c3, open("project_chart3.json", "w"), indent=2, ensure_ascii=False)
print("specs written; chart 3 rows:", len(df))

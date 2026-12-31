"""Final chart specs for the project page. Run after the data scripts. Writes project_chart1-6.json."""
import json, subprocess
import pandas as pd

FONT = "'Source Sans 3', 'Segoe UI', Arial, sans-serif"
OLIVE, CLAY, INK, GREY, GRID, PICK = "#56622f", "#96402b", "#2e2f24", "#a9a693", "#ece5d6", "#3f6a8a"
CONFIG = {"font": FONT, "view": {"stroke": None},
          "axis": {"labelColor": "#4b4b3c", "labelFontSize": 12, "domainColor": "#b5b09a", "tickColor": "#b5b09a",
                   "titleColor": "#4b4b3c", "titleFontWeight": "normal", "titleFontSize": 12.5}}
SRC_IMF = "Source: IMF, Sovereign Debt Investor Base for Emerging Markets (Arslanalp and Tsuda), December 2026"
def title(t, sub): return {"text": t, "subtitle": sub, "anchor": "start", "fontSize": 17, "offset": 14, "color": INK,
                           "subtitleColor": "#666", "subtitleFontSize": 13}
REGIONS = ["All regions", "Southeast Asia", "Rest of Asia", "Pacific", "Europe", "Latin America and Caribbean",
           "Middle East and North Africa", "Sub-Saharan Africa"]
BROAD = ["All regions", "Asia and Pacific", "Europe", "Latin America and Caribbean", "Middle East and Africa"]
def region_param(extra=(), options=None):
    return {"name": "region", "value": "All regions",
            "bind": {"input": "select", "options": (options or REGIONS) + list(extra), "name": "Highlight a region: "}}
IN_REGION = "region != 'All regions' && datum.region == region"
NO_REGION = "region == 'All regions'"
def save(n, spec): json.dump(spec, open(f"project_chart{n}.json", "w"), indent=2, ensure_ascii=False)

# ---------- Shared time axis for charts 1 and 3 (same span, same ticks every two years) ----------
EVEN_YEARS = [{"year": y, "month": 1, "date": 1} for y in range(2004, 2027, 2)]
TIME_SCALE = {"domain": [{"year": 2002, "month": 12, "date": 1}, {"year": 2026, "month": 12, "date": 31}]}
TIME_AXIS = {"values": EVEN_YEARS, "format": "%Y", "grid": False, "domain": True, "ticks": True, "labelFontSize": 12}

# =============================== Charts 1, 3, 4: same right-hand label gutter and y-axis width ===============================
GUTTER = 136
Y_EXTENT = 36          # y-axis labels take the same room on all three, so the plots also start at the same place
# An invisible mark GUTTER pixels right of the plot: every chart then reserves exactly the same room for its
# end labels, whatever their length, so the plots of charts 1, 3 and 4 end at the same place.
GUTTER_MARK = {"data": {"values": [{}]}, "mark": {"type": "rule", "opacity": 0, "strokeWidth": 0},
               "encoding": {"x": {"value": {"expr": f"width + {GUTTER}"}}, "y": {"value": 0}, "y2": {"value": 1}}}

# =============================== Chart 1 ===============================
c1 = {
  "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
  "description": "Line chart, December 2015 to December 2026, of the share of Indonesia's rupiah government bonds held by foreign investors and by Bank Indonesia. Foreign investors held 38.6% at the end of 2019 and 13.2% in December 2026. Bank Indonesia held 9.9% and then 25.1%, passing the foreign share in March 2021. A dashed line marks March 2020, when Covid-19 was declared a pandemic.",
  "title": title("Foreign investors and Bank Indonesia have almost swapped places",
                 ["Share of rupiah government bonds held, % (end of each month). Hover over the chart to see any month",
                  "Source: DJPPR, Ministry of Finance of Indonesia"]),
  "width": "container", "height": 360, "padding": {"left": 0, "top": 5, "right": 2, "bottom": 5},
  "data": {"url": "project_chart1.csv", "format": {"type": "csv", "parse": {"date": "date", "share": "number"}}},
  "encoding": {"x": {"field": "date", "type": "temporal", "title": None,
                     "scale": {"domain": [{"year": 2015, "month": 12, "date": 1}, {"year": 2026, "month": 12, "date": 31}]},
                     "axis": {**TIME_AXIS, "values": [{"year": y, "month": 1, "date": 1} for y in range(2016, 2027)]}}},
  "layer": [
    {"data": {"values": [{"date": "2020-03-11"}]}, "mark": {"type": "rule", "color": "#777", "strokeDash": [4, 4]},
     "encoding": {"x": {"field": "date", "type": "temporal"}}},
    {"data": {"values": [{"date": "2020-03-11", "label": "Covid-19 declared a pandemic, March 2020"}]},
     "mark": {"type": "text", "align": "left", "dx": 6, "y": 4, "baseline": "top", "color": "#666", "fontSize": 12},
     "encoding": {"x": {"field": "date", "type": "temporal"}, "text": {"field": "label"}}},
    {"mark": {"type": "line", "strokeWidth": 2.4, "interpolate": "monotone"},
     "encoding": {"y": {"field": "share", "type": "quantitative", "title": "Share of bonds held (%)", "scale": {"domain": [0, 45]},
                        "axis": {"values": [0, 10, 20, 30, 40], "labelExpr": "datum.value + '%'", "gridColor": GRID, "domain": True, "ticks": True, "minExtent": Y_EXTENT, "maxExtent": Y_EXTENT}},
                  "color": {"field": "owner", "type": "nominal", "legend": None,
                            "scale": {"domain": ["Foreign investors", "Bank Indonesia"], "range": [CLAY, OLIVE]}}}},
    {"transform": [{"filter": "year(datum.date) == 2019 && month(datum.date) == 11"},
                   {"calculate": "format(datum.share, '.0f') + '%'", "as": "lab"}],
     "layer": [
       {"mark": {"type": "circle", "size": 55, "opacity": 1}, "encoding": {"y": {"field": "share", "type": "quantitative"}, "color": {"field": "owner", "type": "nominal", "legend": None}}},
       {"transform": [{"filter": "datum.owner == 'Foreign investors'"}], "mark": {"type": "text", "align": "right", "dx": -4, "dy": -14, "fontSize": 13, "fontWeight": "bold"},
        "encoding": {"y": {"field": "share", "type": "quantitative"}, "text": {"field": "lab"}, "color": {"field": "owner", "type": "nominal", "legend": None}}},
       {"transform": [{"filter": "datum.owner == 'Bank Indonesia'"}], "mark": {"type": "text", "align": "right", "dx": -8, "dy": 24, "fontSize": 13, "fontWeight": "bold",
                                                                                "stroke": "#fdfaf4", "strokeWidth": 5, "strokeJoin": "round"},
        "encoding": {"y": {"field": "share", "type": "quantitative"}, "text": {"field": "lab"}}},
       {"transform": [{"filter": "datum.owner == 'Bank Indonesia'"}], "mark": {"type": "text", "align": "right", "dx": -8, "dy": 24, "fontSize": 13, "fontWeight": "bold"},
        "encoding": {"y": {"field": "share", "type": "quantitative"}, "text": {"field": "lab"}, "color": {"field": "owner", "type": "nominal", "legend": None}}}]},
    {"transform": [{"joinaggregate": [{"op": "max", "field": "date", "as": "last"}]},
                   {"filter": "datum.date >= datum.last"}, {"calculate": "datum.owner + '\\n' + format(datum.share, '.0f') + '%'", "as": "lab"}],
     "mark": {"type": "text", "align": "left", "baseline": "middle", "dx": 8, "fontSize": 13, "fontWeight": "bold", "lineBreak": "\n", "lineHeight": 16},
     "encoding": {"y": {"field": "share", "type": "quantitative"}, "text": {"field": "lab"}, "color": {"field": "owner", "type": "nominal", "legend": None}}},
    {"transform": [{"pivot": "owner", "value": "share", "groupby": ["date"]}],
     "params": [{"name": "hover", "select": {"type": "point", "fields": ["date"], "nearest": True, "on": "pointerover", "clear": "pointerout"}}],
     "mark": {"type": "rule", "color": "#4b4b3c", "strokeWidth": 1},
     "encoding": {"opacity": {"condition": {"param": "hover", "value": 0.45, "empty": False}, "value": 0},
                  "tooltip": [{"field": "date", "type": "temporal", "title": "Month", "format": "%B %Y"},
                              {"field": "Foreign investors", "type": "quantitative", "title": "Foreign investors (%)", "format": ".1f"},
                              {"field": "Bank Indonesia", "type": "quantitative", "title": "Bank Indonesia, gross (%)", "format": ".1f"}]}}
  ],
  "config": CONFIG}
c1["layer"].append(json.loads(json.dumps(GUTTER_MARK)))
save(1, c1)

# =============================== Chart 2 ===============================
signed = "(datum.value > 0 ? '+' : '') + datum.value"
xy = {"x": {"field": "foreign_change", "type": "quantitative"}, "y": {"field": "cb_change", "type": "quantitative"}}
FOUR = "datum.country == 'Bolivia' || datum.country == 'Iraq' || datum.country == 'Tunisia'"
STATIC = ["Mexico", "Poland", "Türkiye", "Fiji", "Brazil"]          # quiet labels when no region is picked
inlist = lambda names: " || ".join(f"datum.country == '{n}'" for n in names)
ACTIVE = "region == 'All regions' || datum.region == region || datum.country == 'Indonesia'"   # dots you can hover and click
SIZES = ["Under US$100bn", "US$100–500bn", "Over US$500bn"]
size_class = {"calculate": "datum.debt_usd_bn_2025 < 100 ? 'Under US$100bn' : datum.debt_usd_bn_2025 < 500 ? 'US$100–500bn' : 'Over US$500bn'", "as": "debt_size"}
SIZE = {"field": "debt_size", "type": "ordinal", "title": "Government debt, 2025", "scale": {"type": "ordinal", "domain": SIZES, "range": [30, 170, 640]},
        "legend": {"orient": "bottom-right", "symbolFillColor": "#bdb9a5", "symbolStrokeColor": "#bdb9a5", "titleFontWeight": "normal",
                   "titleFontSize": 11.5, "labelFontSize": 11, "fillColor": "#fdfaf4", "padding": 6}}
X2 = {"field": "foreign_change", "type": "quantitative", "title": "Change in foreign investors’ share (points)",
      "scale": {"domain": [-38, 60], "nice": False}, "axis": {"gridColor": GRID, "labelExpr": signed, "values": [-30, -20, -10, 0, 10, 20, 30, 40, 50, 60]}}
Y2 = {"field": "cb_change", "type": "quantitative", "title": "Change in central bank’s share (points)",
      "scale": {"domain": [-27, 34], "nice": False}, "axis": {"gridColor": GRID, "labelExpr": signed, "values": [-20, -10, 0, 10, 20, 30]}}
c2 = {
  "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
  "description": "Interactive scatter of 61 emerging markets, 2019 to 2025: change in foreign investors' share of government debt (across) against change in the central bank's share (up), with circle size showing government debt in three bands. The top-left area is shaded: foreigners left and the central bank filled the gap. Four countries are far inside it: Bolivia, Iraq, Tunisia and Indonesia. Clicking a circle shows its details; a menu highlights one region.",
  "title": title("Four of 61 emerging markets swapped foreign lenders for their central bank far more than the rest",
                 ["Change in share of government debt held, percentage points, 2019 to 2025. Shaded: foreign share fell and central bank share rose",
                  "Click a circle for details, or use the menu below to highlight a region", SRC_IMF]),
  "width": "container", "height": 440, "padding": {"left": 0, "top": 48, "right": 5, "bottom": 5},
  "params": [region_param(options=BROAD)],
  "data": {"url": "project_chart2.csv", "format": {"type": "csv", "parse": {k: "number" for k in
           ["foreign_2019", "foreign_2025", "cb_2019", "cb_2025", "debt_usd_bn_2025", "foreign_change", "cb_change"]}}},
  "transform": [size_class, {"calculate": "datum.country == 'Indonesia' ? 1e9 : -datum.debt_usd_bn_2025", "as": "draw_order"}],
  "layer": [
    {"data": {"values": [{"x": -38, "x2": 0, "y": 0, "y2": 34}]}, "transform": [], "mark": {"type": "rect", "color": "#f4e2da"},
     "encoding": {"x": {"field": "x", "type": "quantitative"}, "x2": {"field": "x2"}, "y": {"field": "y", "type": "quantitative"}, "y2": {"field": "y2"}}},
    {"data": {"values": [{"v": 0}]}, "transform": [], "mark": {"type": "rule", "color": "#999"}, "encoding": {"y": {"field": "v", "type": "quantitative"}}},
    {"data": {"values": [{"v": 0}]}, "transform": [], "mark": {"type": "rule", "color": "#999"}, "encoding": {"x": {"field": "v", "type": "quantitative"}}},
    {"data": {"values": [{"x": -37.4, "y": 33.6, "t": "Foreigners left, and the central bank filled the gap"}]}, "transform": [],
     "mark": {"type": "text", "align": "left", "baseline": "top", "dy": 2, "color": CLAY, "fontWeight": "bold", "fontSize": 12.5},
     "encoding": {"x": {"field": "x", "type": "quantitative"}, "y": {"field": "y", "type": "quantitative"}, "text": {"field": "t"}}},
    # faded circles outside the chosen region: drawn underneath and not interactive
    {"transform": [{"filter": f"!({ACTIVE})"}],
     "mark": {"type": "circle", "color": "#cfcab8", "opacity": 0.3, "stroke": "#fdfaf4", "strokeWidth": 0.6},
     "encoding": {"x": X2, "y": Y2, "size": SIZE, "order": {"field": "draw_order", "type": "quantitative"}}},
    # circles you can hover and click: everyone when no region is chosen, otherwise the region plus Indonesia
    {"transform": [{"filter": ACTIVE}],
     "params": [{"name": "hover", "select": {"type": "point", "fields": ["country"], "on": "pointerover", "clear": "pointerout", "nearest": True}},
                {"name": "picked", "select": {"type": "point", "fields": ["country"], "on": "click", "clear": "dblclick"}, "value": [{"country": "Indonesia"}]}],
     "mark": {"type": "circle", "opacity": 0.9, "cursor": "pointer"},
     "encoding": {"x": X2, "y": Y2, "size": SIZE,
       "color": {"condition": [{"test": "datum.country == 'Indonesia'", "value": OLIVE}, {"test": IN_REGION, "value": PICK},
                               {"test": f"{NO_REGION} && ({FOUR})", "value": "#6f6c5c"}], "value": "#c9c5b2"},
       "stroke": {"condition": {"param": "picked", "value": CLAY, "empty": False}, "value": "#fdfaf4"},
       "strokeWidth": {"condition": {"param": "picked", "value": 2.5, "empty": False}, "value": 0.8},
       "order": {"field": "draw_order", "type": "quantitative"},
       "tooltip": [{"field": "country", "title": "Country"}, {"field": "region", "title": "Region"},
                   {"field": "foreign_2019", "title": "Foreign share, 2019 (%)", "format": ".1f"}, {"field": "foreign_2025", "title": "Foreign share, 2025 (%)", "format": ".1f"},
                   {"field": "cb_2019", "title": "Central bank share, 2019 (%)", "format": ".1f"}, {"field": "cb_2025", "title": "Central bank share, 2025 (%)", "format": ".1f"},
                   {"field": "debt_usd_bn_2025", "title": "Government debt, 2025 (US$ bn)", "format": ",.0f"}]}},
    {"transform": [{"filter": f"{NO_REGION} && (datum.country == 'Bolivia' || datum.country == 'Iraq')"}],
     "mark": {"type": "text", "align": "left", "dx": 10, "fontSize": 12.5, "fontWeight": "bold", "color": "#4b4b3c"}, "encoding": {**xy, "text": {"field": "country"}}},
    {"transform": [{"filter": f"{NO_REGION} && datum.country == 'Tunisia'"}],
     "mark": {"type": "text", "align": "center", "dy": 17, "fontSize": 12.5, "fontWeight": "bold", "color": "#4b4b3c"}, "encoding": {**xy, "text": {"field": "country"}}},
    {"transform": [{"filter": "datum.country == 'Indonesia'"}], "mark": {"type": "text", "align": "left", "dx": 24, "dy": -2, "fontSize": 14, "fontWeight": "bold", "color": OLIVE},
     "encoding": {**xy, "text": {"value": "Indonesia"}}},
    {"transform": [{"filter": {"param": "hover", "empty": False}}, {"filter": "datum.country != 'Indonesia'"}],
     "mark": {"type": "text", "align": "center", "dy": -14, "fontSize": 11.5, "fontWeight": "bold", "color": INK}, "encoding": {**xy, "text": {"field": "country"}}},
    {"transform": [{"filter": {"param": "picked", "empty": False}},
                   {"calculate": "datum.country + ': foreign share ' + format(datum.foreign_2019, '.0f') + '% → ' + format(datum.foreign_2025, '.0f') + '%, central bank ' + format(datum.cb_2019, '.0f') + '% → ' + format(datum.cb_2025, '.0f') + '%\\n2019 → 2025; government debt US$' + format(datum.debt_usd_bn_2025, ',.0f') + 'bn'", "as": "t"}],
     "mark": {"type": "text", "align": "left", "baseline": "top", "fontSize": 13.5, "fontWeight": "bold", "color": CLAY, "lineBreak": "\n", "lineHeight": 17},
     "encoding": {"x": {"value": 0}, "y": {"value": -44}, "text": {"field": "t"}}}
  ],
  "config": CONFIG}
save(2, c2)


# =============================== Charts 3, 4, 5: start from make_charts_345_specs.py, then refine ===============================
subprocess.run(["python3", "make_charts_345_specs.py"], check=True, capture_output=True)

# ---- Chart 3: same time axis as chart 1, direct labels instead of a legend, hover readout ----
c3 = json.load(open("project_chart4.json"))
area = c3["layer"][0]
area["encoding"]["x"] = {"field": "Date", "type": "temporal", "title": None, "scale": TIME_SCALE, "axis": TIME_AXIS}
area["encoding"]["y"]["title"] = "Share of bonds held (%)"
for l in c3["layer"]:
    m = l.get("mark", {})
    if isinstance(m, dict) and m.get("type") == "text" and m.get("fontWeight") == "bold":
        m.update({"fontWeight": "normal", "color": "#8d8a75", "fontSize": 12.5})
area["encoding"]["y"]["axis"] = {"values": [0, 0.2, 0.4, 0.6, 0.8, 1], "format": ".0%", "grid": True, "gridColor": GRID, "domain": True, "ticks": True,
                                 "minExtent": Y_EXTENT, "maxExtent": Y_EXTENT}
area["encoding"]["color"]["legend"] = None
area["encoding"].pop("tooltip", None)
c3.pop("width", None); c3["width"] = "container"; c3["height"] = 360
c3["padding"] = {"left": 0, "top": 5, "right": 2, "bottom": 5}
c3["layer"].append(json.loads(json.dumps(GUTTER_MARK)))
c3["title"]["subtitle"] = ["Share of rupiah government bonds by owner. Dashed lines: eras found by k-means clustering. Hover to see any month",
                           "Source: DJPPR, Ministry of Finance of Indonesia"]
d3 = pd.read_csv("project_chart4.csv")
last = d3[d3.Date == d3.Date.max()].sort_values("place")
last["top"] = last.share.cumsum() / last.share.sum(); last["mid"] = last.top - last.share / last.share.sum() / 2
colours = dict(zip(area["encoding"]["color"]["scale"]["domain"], area["encoding"]["color"]["scale"]["range"]))
text_colour = {"Banks": "#6f6c5c", "Foreign investors": CLAY, "Bank Indonesia": OLIVE}
labels = [{"Date": r.Date, "mid": round(r.mid, 4), "t": f"{r.owner}, {r.share*100:.0f}%" if r.owner in text_colour else r.owner,
           "c": text_colour.get(r.owner, "#8d8a75"), "b": "bold" if r.owner in text_colour else "normal"} for r in last.itertuples()]
# labels sit in the gutter at the middle of each band, nudged apart where bands are thin
names3 = {"Insurers and pension funds": "Insurers and\npension funds"}
for l in labels:
    owner = l["t"].split(",")[0]
    l["t"] = names3.get(owner, owner) + ("\n" + l["t"].split(", ")[1] if ", " in l["t"] else "")
order3 = sorted(labels, key=lambda l: l["mid"])
lift = 0
for l in order3:                                   # bottom to top: keep at least 0.075 (about 27px) between labels
    l["y"] = max(l["mid"], lift); lift = l["y"] + 0.075
for weight in ("bold", "normal"):
    c3["layer"].append({"data": {"values": [l for l in labels if l["b"] == weight]},
                        "mark": {"type": "text", "align": "left", "baseline": "middle", "dx": 8, "lineBreak": "\n", "lineHeight": 14,
                                 "fontSize": 12.5 if weight == "bold" else 11.5, "fontWeight": weight},
                        "encoding": {"x": {"field": "Date", "type": "temporal"}, "y": {"field": "y", "type": "quantitative"}, "text": {"field": "t"},
                                     "color": {"field": "c", "type": "nominal", "scale": None}}})
owners = area["encoding"]["color"]["scale"]["domain"]
c3["layer"].append({
  "data": {"url": "project_chart4.csv", "format": {"type": "csv", "parse": {"Date": "date", "share": "number"}}},
  "transform": [{"pivot": "owner", "value": "share", "groupby": ["Date"]}],
  "params": [{"name": "hover3", "select": {"type": "point", "fields": ["Date"], "nearest": True, "on": "pointerover", "clear": "pointerout"}}],
  "mark": {"type": "rule", "color": INK, "strokeWidth": 1},
  "encoding": {"x": {"field": "Date", "type": "temporal"},
               "opacity": {"condition": {"param": "hover3", "value": 0.5, "empty": False}, "value": 0},
               "tooltip": [{"field": "Date", "type": "temporal", "title": "Month", "format": "%B %Y"}] +
                          [{"field": o, "type": "quantitative", "title": o, "format": ".0%"} for o in owners]}})
c3["config"]["axis"] = CONFIG["axis"]
save(4, c3)   # the cluster chart is now chart 4

# ---- Chart 4: make Indonesia's rise since 2019 stand out ----
c4 = json.load(open("project_chart3.json"))
ind19 = float(pd.read_csv("project_chart3.csv").query("country == 'Indonesia' and year == 2019").cb_share.iloc[0])
ind25 = float(pd.read_csv("project_chart3.csv").query("country == 'Indonesia' and year == 2025").cb_share.iloc[0])
rise = [
  {"transform": [{"filter": "datum.country == 'Indonesia' && datum.year >= 2019"}],
   "mark": {"type": "area", "color": OLIVE, "opacity": 0.18},
   "encoding": {"y": {"field": "cb_share", "type": "quantitative"}, "y2": {"datum": ind19}, "detail": None}},
  {"transform": [{"filter": "datum.country == 'Indonesia' && datum.year == 2019"}],
   "mark": {"type": "rule", "color": OLIVE, "strokeDash": [3, 3], "strokeWidth": 1.2},
   "encoding": {"x2": {"datum": 2025}, "y": {"datum": ind19}, "detail": None}},
  {"transform": [{"filter": "datum.country == 'Indonesia' && datum.year == 2024"}],
   "mark": {"type": "text", "align": "center", "fontSize": 13, "fontWeight": "bold", "color": OLIVE,
            "text": f"+{ind25 - ind19:.0f} points since 2019"},
   "encoding": {"y": {"datum": (ind19 + ind25) / 2 - 0.6}, "detail": None}}]
pos = next(i for i, l in enumerate(c4["layer"]) if l.get("mark", {}).get("type") == "line" and l.get("mark", {}).get("color") == OLIVE)
c4["layer"][pos:pos] = rise
for l in c4["layer"]:
    if l.get("mark", {}).get("type") == "line" and l.get("mark", {}).get("color") == OLIVE: l["mark"]["strokeWidth"] = 4
for l in c4["layer"]:
    pass
c4["encoding"]["x"]["title"] = None
c4["encoding"]["x"]["axis"].update({"domain": True, "ticks": True})
c4["encoding"]["y"]["title"] = "Central bank’s share of government debt (%)"
c4["encoding"]["y"]["axis"].update({"domain": True, "ticks": True, "minExtent": Y_EXTENT, "maxExtent": Y_EXTENT})
c4["padding"] = {"left": 0, "top": 5, "right": 2, "bottom": 5}
g4 = json.loads(json.dumps(GUTTER_MARK)); g4["encoding"]["detail"] = None; c4["layer"].append(g4)
c4["height"] = 380
for l in c4["layer"]:
    m = l.get("mark", {})
    if isinstance(m, dict) and m.get("type") == "text" and m.get("fontSize") == 11.5 and m.get("align") == "left": m["fontSize"] = 11
save(3, c4)   # the Asian peers chart is now chart 3

# ---- Chart 5: Indonesia highlighted; every other country coloured by whether its share rose or fell ----
UP, DOWN = "#6f9cc4", "#de8d6e"
colour5 = {"condition": [{"test": "datum.country == 'Indonesia'", "value": OLIVE}, {"test": "datum.y2025 >= datum.y2015", "value": UP}], "value": DOWN}
FADE5 = {"condition": {"test": f"datum.country == 'Indonesia' || {NO_REGION} || {IN_REGION}", "value": 1}, "value": 0.18}
Y5 = {"field": "country", "type": "nominal", "title": None, "sort": {"field": "y2015", "order": "descending"}, "axis": None}
X5 = {"field": "y2015", "type": "quantitative", "title": "Share of government debt held by domestic non-banks (%)", "scale": {"domain": [0, 80]},
      "axis": {"orient": "top", "labelExpr": "datum.value + '%'", "gridColor": GRID, "values": [0, 20, 40, 60, 80], "titleFontSize": 12.5}}
legend5 = [{"k": "2015", "x": 0}, {"k": "2025", "x": 62}, {"k": "Share rose", "x": 124}, {"k": "Share fell", "x": 222}]
c5 = {
  "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
  "description": "Dumbbell chart of 49 emerging markets, sorted by their 2015 level: share of government debt held by domestic non-bank lenders in 2015 and 2025. Blue means the share rose, orange that it fell. Indonesia rose from 12% to 28%, the eighth-largest rise, and ranks 25th of 49, exactly at the median.",
  "title": {**title("Indonesia’s local lenders grew faster than most, but it still sits mid-table",
                    ["Share of government debt held by domestic insurers, pension and investment funds and other non-banks, 2015 and 2025, %",
                     "49 emerging markets, sorted by their 2015 share. Use the menu below to highlight a region", SRC_IMF]), "frame": "bounds"},
  "params": [region_param(options=["All regions", "Asia", "Europe", "Latin America and Caribbean", "Middle East and Africa"])],
  "width": "container", "height": {"step": 13}, "padding": {"left": 4, "top": 5, "right": 4, "bottom": 40},
  "data": {"url": "project_chart5.csv", "format": {"type": "csv", "parse": {"y2015": "number", "y2025": "number", "change": "number", "rank_2025": "number"}}},
  "transform": [{"calculate": "replace(datum.country, ' and ', ' & ')", "as": "label"}],
  "encoding": {"y": Y5},
  "layer": [
    {"transform": [{"aggregate": [{"op": "median", "field": "y2025", "as": "med"}]}],
     "layer": [
       {"mark": {"type": "rule", "color": "#8d8a75", "strokeDash": [4, 4]}, "encoding": {"x": {"field": "med", "type": "quantitative"}, "y": {"value": 0}, "y2": {"value": "height"}}},
       {"transform": [{"calculate": "'Median 2025: ' + format(datum.med, '.0f') + '%'", "as": "t"}],
        "mark": {"type": "text", "align": "left", "dx": 4, "dy": 12, "fontSize": 11, "color": "#8d8a75"},
        "encoding": {"x": {"field": "med", "type": "quantitative"}, "y": {"value": "height"}, "text": {"field": "t"}}}]},
    {"mark": {"type": "rule"}, "encoding": {"x": X5, "x2": {"field": "y2025"}, "color": colour5, "opacity": FADE5,
                                            "strokeWidth": {"condition": {"test": "datum.country == 'Indonesia'", "value": 3}, "value": 1.3}}},
    {"mark": {"type": "circle", "fill": "#fdfaf4", "strokeWidth": 1.2},
     "encoding": {"x": {"field": "y2015", "type": "quantitative"}, "stroke": colour5, "opacity": FADE5,
                  "size": {"condition": {"test": "datum.country == 'Indonesia'", "value": 75}, "value": 24}}},
    {"params": [{"name": "hover5", "select": {"type": "point", "fields": ["country"], "on": "pointerover", "clear": "pointerout"}}],
     "mark": {"type": "circle"},
     "encoding": {"x": {"field": "y2025", "type": "quantitative"}, "color": colour5, "opacity": FADE5,
                  "size": {"condition": [{"test": "datum.country == 'Indonesia'", "value": 85}, {"param": "hover5", "value": 80, "empty": False}], "value": 26},
                  "tooltip": [{"field": "country", "title": "Country"}, {"field": "region", "title": "Region"},
                              {"field": "y2015", "title": "2015 (%)", "format": ".1f"}, {"field": "y2025", "title": "2025 (%)", "format": ".1f"},
                              {"field": "change", "title": "Change (points)", "format": "+.1f"}, {"field": "rank_2025", "title": "Rank in 2025 (of 49)", "format": "d"}]}},
    {"transform": [{"filter": "datum.country == 'Indonesia'"}],
     "mark": {"type": "text", "align": "left", "dx": 9, "fontSize": 12, "fontWeight": "bold", "color": OLIVE},
     "encoding": {"x": {"field": "y2025", "type": "quantitative"}, "text": {"value": "12% → 28%, now mid-table"}}},
    {"transform": [{"filter": "datum.country == 'Indonesia'"}], "mark": {"type": "text", "align": "right", "baseline": "middle", "fontSize": 12, "fontWeight": "bold", "color": OLIVE},
     "encoding": {"x": {"value": -8}, "text": {"field": "label"}}},
    {"transform": [{"filter": "datum.country != 'Indonesia'"}], "mark": {"type": "text", "align": "right", "baseline": "middle", "fontSize": 10.5},
     "encoding": {"x": {"value": -8}, "text": {"field": "label"},
                  "color": {"condition": {"test": NO_REGION, "value": "#6f6c5c"}, "value": "#cdc8b5"},
                  "opacity": {"condition": {"test": IN_REGION, "value": 0}, "value": 1}}},
    {"transform": [{"filter": f"datum.country != 'Indonesia' && {IN_REGION}"}], "mark": {"type": "text", "align": "right", "baseline": "middle", "fontSize": 10.5, "fontWeight": "bold", "color": INK},
     "encoding": {"x": {"value": -8}, "text": {"field": "label"}}},
    # legend under the chart: 2015 / 2025 and what the colours mean
    {"data": {"values": legend5}, "layer": [
       {"transform": [{"filter": "datum.k == '2015'"}], "mark": {"type": "circle", "fill": "#fdfaf4", "stroke": "#6f6c5c", "strokeWidth": 1.6, "size": 40, "opacity": 1},
        "encoding": {"x": {"value": {"expr": "width - 300 + datum.x"}}, "y": {"value": {"expr": "height + 30"}}}},
       {"transform": [{"filter": "datum.k == '2025'"}], "mark": {"type": "circle", "color": "#6f6c5c", "size": 40, "opacity": 1},
        "encoding": {"x": {"value": {"expr": "width - 300 + datum.x"}}, "y": {"value": {"expr": "height + 30"}}}},
       {"transform": [{"filter": "datum.k == 'Share rose' || datum.k == 'Share fell'"}], "mark": {"type": "rule", "strokeWidth": 2.5},
        "encoding": {"x": {"value": {"expr": "width - 306 + datum.x"}}, "x2": {"value": {"expr": "width - 288 + datum.x"}}, "y": {"value": {"expr": "height + 30"}},
                     "color": {"condition": {"test": "datum.k == 'Share rose'", "value": UP}, "value": DOWN}}},
       {"mark": {"type": "text", "align": "left", "dx": 0, "fontSize": 11.5, "color": "#4b4b3c"},
        "encoding": {"x": {"value": {"expr": "width - 300 + datum.x + (datum.k == '2015' || datum.k == '2025' ? 8 : 14)"}}, "y": {"value": {"expr": "height + 30"}}, "text": {"field": "k"}}}]}
  ],
  "config": CONFIG}
save(5, c5)

# =============================== Chart 6: click a dot; region menu ===============================
rows = ["Advanced economies", "Emerging and developing economies", "Oil and gas exporters"]
X6 = {"field": "tax", "type": "quantitative", "title": "Taxes, % of GDP", "scale": {"domain": [0, 48]},
      "axis": {"gridColor": GRID, "labelExpr": "datum.value + '%'", "tickCount": 8}}
YOFF = {"field": "offset", "type": "quantitative", "scale": {"domain": [-3.6, 3.6]}}
Y6 = {"field": "group", "type": "nominal", "sort": rows, "title": None,
      "axis": {"labelFontSize": 12.5, "labelLimit": 170, "ticks": False, "domain": False, "labelPadding": 10,
               "labelExpr": "datum.value == 'Emerging and developing economies' ? ['Emerging and', 'developing economies'] : datum.value == 'Oil and gas exporters' ? ['Oil and gas', 'exporters'] : ['Advanced', 'economies']"}}
c6 = {
  "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
  "description": "Interactive dot chart of 192 countries' taxes as % of GDP in the latest year, in three rows: advanced economies (median 25%), emerging and developing economies (median 16%), and oil and gas exporters (median 6%). Indonesia collects 10%; only 32 countries collect less. Clicking a dot shows its details; a menu highlights one region.",
  "title": title("Indonesia collects less tax than four in five countries",
                 ["Taxes as % of GDP, latest year (2022–24). Each dot is a country; lines mark each group’s median. Excludes social security contributions",
                  "Click a dot for details, or use the menu below to highlight a region. Source: IMF World Revenue Longitudinal Data"]),
  "width": "container", "height": 300, "padding": {"left": 0, "top": 52, "right": 10, "bottom": 5},
  "params": [region_param(["North America"])],
  "data": {"url": "project_chart6.csv", "format": {"type": "csv", "parse": {"tax": "number", "offset": "number", "year": "number"}}},
  "encoding": {"y": Y6},
  "layer": [
    {"transform": [{"aggregate": [{"op": "median", "field": "tax", "as": "med"}], "groupby": ["group"]}],
     "layer": [
       {"mark": {"type": "tick", "color": "#6f6c5c", "thickness": 1.5, "bandSize": 84, "opacity": 0.9}, "encoding": {"x": {"field": "med", "type": "quantitative"}}},
       {"transform": [{"calculate": "'Median ' + format(datum.med, '.0f') + '%'", "as": "t"}],
        "mark": {"type": "text", "align": "left", "dx": 4, "dy": -37, "fontSize": 11.5, "color": "#6f6c5c"},
        "encoding": {"x": {"field": "med", "type": "quantitative"}, "text": {"field": "t"}}}]},
    {"params": [{"name": "picked", "select": {"type": "point", "fields": ["country"], "on": "click", "clear": "dblclick"}, "value": [{"country": "Indonesia"}]},
                {"name": "hover6", "select": {"type": "point", "fields": ["country"], "on": "pointerover", "clear": "pointerout"}}],
     "mark": {"type": "circle", "opacity": 1, "stroke": "#fdfaf4", "strokeWidth": 0.8, "cursor": "pointer"},
     "encoding": {"x": X6, "yOffset": YOFF,
                  "color": {"condition": [{"test": "datum.country == 'Indonesia'", "value": INK}, {"test": IN_REGION, "value": PICK}], "value": "#bdb9a5"},
                  "opacity": {"condition": {"test": f"datum.country == 'Indonesia' || {NO_REGION} || {IN_REGION}", "value": 1}, "value": 0.25},
                  "size": {"condition": [{"test": "datum.country == 'Indonesia'", "value": 170}, {"param": "picked", "value": 150, "empty": False},
                                         {"param": "hover6", "value": 120, "empty": False}, {"test": IN_REGION, "value": 80}], "value": 45},
                  "strokeWidth": {"condition": {"param": "picked", "value": 2.5, "empty": False}, "value": 0.8},
                  "stroke": {"condition": {"param": "picked", "value": CLAY, "empty": False}, "value": "#fdfaf4"},
                  "order": {"condition": [{"test": "datum.country == 'Indonesia'", "value": 2}, {"test": IN_REGION, "value": 1}], "value": 0},
                  "tooltip": [{"field": "country", "title": "Country"}, {"field": "region", "title": "Region"}, {"field": "tax", "title": "Taxes, % of GDP", "format": ".1f"},
                              {"field": "year", "title": "Year"}, {"field": "coverage", "title": "Covers"}]}},
    {"transform": [{"filter": "datum.country == 'United States' || datum.country == 'United Kingdom' || datum.country == 'Saudi Arabia' || datum.country == 'Brazil' || datum.country == 'China' || datum.country == 'India'"},
                   {"filter": NO_REGION}],
     "mark": {"type": "text", "dy": -9, "fontSize": 11.5, "color": "#6f6c5c"}, "encoding": {"x": X6, "yOffset": YOFF, "text": {"field": "country"}}},
    {"transform": [{"filter": "(datum.country == 'Philippines' || datum.country == 'Korea' || datum.country == 'Japan')"}, {"filter": NO_REGION}],
     "mark": {"type": "text", "dy": 11, "fontSize": 11.5, "color": "#6f6c5c"}, "encoding": {"x": X6, "yOffset": YOFF, "text": {"field": "country"}}},
    {"transform": [{"filter": {"param": "hover6", "empty": False}}, {"filter": "datum.country != 'Indonesia'"}],
     "mark": {"type": "text", "dy": -12, "fontSize": 12, "fontWeight": "bold", "color": INK, "stroke": "#fdfaf4", "strokeWidth": 4, "strokeJoin": "round"},
     "encoding": {"x": X6, "yOffset": YOFF, "text": {"field": "country"}}},
    {"transform": [{"filter": {"param": "hover6", "empty": False}}, {"filter": "datum.country != 'Indonesia'"}],
     "mark": {"type": "text", "dy": -12, "fontSize": 12, "fontWeight": "bold", "color": INK},
     "encoding": {"x": X6, "yOffset": YOFF, "text": {"field": "country"}}},
    {"transform": [{"filter": "datum.country == 'Indonesia'"}],
     "mark": {"type": "text", "align": "right", "dx": -10, "dy": -18, "fontSize": 13.5, "fontWeight": "bold", "color": INK}, "encoding": {"x": X6, "yOffset": YOFF, "text": {"value": "Indonesia, 10%"}}},
    {"transform": [{"filter": {"param": "picked", "empty": False}},
                   {"calculate": "datum.country + ': taxes ' + format(datum.tax, '.1f') + '% of GDP in ' + datum.year + '\\n' + datum.region + '; ' + (datum.coverage == 'General government' ? 'general' : 'central') + ' government'", "as": "t"}],
     "mark": {"type": "text", "align": "left", "baseline": "top", "fontSize": 14, "fontWeight": "bold", "color": CLAY, "lineBreak": "\n", "lineHeight": 17},
     "encoding": {"x": {"value": 0}, "y": {"value": -46}, "yOffset": None, "text": {"field": "t"}}}
  ],
  "config": CONFIG}
save(6, c6)
print("all six specs written")

# =============================== Final touches (titles, interactions) ===============================
def load(n): return json.load(open(f"project_chart{n}.json"))
def sub(*lines): return list(lines)

# ---- Chart 1 ----
c = load(1)
c["title"]["text"] = "Bank Indonesia’s and foreign investors’ share of Indonesia’s government bonds"
c["title"]["subtitle"] = sub("Share of tradable rupiah government bonds held, % (end of each month). Hover over the chart to see any month",
                             "Source: DJPPR, Ministry of Finance of Indonesia. Bank Indonesia’s holdings are gross")
save(1, c)

# ---- Chart 2: click the size legend to highlight one debt band ----
c = load(2)
c["title"]["text"] = "Change in foreign and central bank ownership of government debt, 61 emerging markets"
c["title"]["subtitle"] = sub("Percentage points, 2019 to 2025: foreign investors’ share (across) and the central bank’s share (up)",
                             "Click a circle for details. Click a size in the legend to highlight it; click it again, or double-click, to show all",
                             SRC_IMF)
for l in c["layer"]:
    names = [p["name"] for p in l.get("params", [])]
    if "picked" in names:                                     # the interactive circles
        # toggle: clicking a band again removes it, so the chart goes back to showing everything;
        # double-clicking anywhere on the chart also clears it
        l["params"].append({"name": "band", "select": {"type": "point", "fields": ["debt_size"], "toggle": "true"},
                            "bind": "legend"})
        l["encoding"]["opacity"] = {"condition": {"param": "band", "value": 0.92}, "value": 0.12}
legend2 = None
for l in c["layer"]:
    if "band" in [p["name"] for p in l.get("params", [])]:
        # The legend sits BELOW the plot: inside the plot, the "nearest circle" hover area covered it, so a click
        # on the legend picked a nearby country (e.g. Suriname) instead of a debt band.
        lg = l["encoding"]["size"]["legend"]
        for k in ("fillColor", "padding"): lg.pop(k, None)
        lg.update({"orient": "bottom", "direction": "horizontal", "symbolStrokeWidth": 0, "labelFontSize": 12, "titleFontSize": 12,
                   "title": "Government debt, 2025 (click a size; click again to reset)", "titleLimit": 420, "titleOrient": "top",
                   "columnPadding": 18, "offset": 14, "symbolFillColor": "#a9a693", "symbolStrokeColor": "#a9a693"})
        legend2 = l["encoding"]["size"]["legend"]
for l in c["layer"]:                                          # only the clickable layer draws the legend
    if l.get("mark", {}).get("type") == "circle" and "size" in l.get("encoding", {}) and "band" not in [p["name"] for p in l.get("params", [])]:
        l["encoding"]["size"]["legend"] = None
c["resolve"] = {"legend": {"size": "independent"}}            # keeps the faded layer from switching the legend off
save(2, c)

# ---- Chart 3: hover a line, or click a name on the right to pin it ----
c = load(3)
c["title"]["text"] = "Central bank’s share of government debt: Indonesia and its Asian peers"
c["title"]["subtitle"] = sub("%, 2015–2025. Indonesia, its neighbours and the other large emerging Asian economies",
                             "Hover over a line, or click a name on the right, to compare it with Indonesia",
                             "No usable IMF data for Singapore, Brunei, Laos or Myanmar", SRC_IMF)
SHOWN = {"or": [{"param": "hov", "empty": False},
                {"and": [{"param": "clk", "empty": False}, "length(data('hov_store')) == 0"]}]}
for l in c["layer"]:
    for p in l.get("params", []):
        if p["name"] == "pick":                               # invisible points: hovering only shows while the pointer is there
            p.update({"name": "hov", "select": {"type": "point", "fields": ["country"], "on": "pointerover", "nearest": True, "clear": "pointerout"}})
            p.pop("value", None)
    tr = l.get("transform", [])
    for i, t in enumerate(tr):
        if t.get("filter") == {"param": "pick"}: tr[i] = {"filter": SHOWN}
    op = l.get("encoding", {}).get("opacity", {})
    if isinstance(op, dict) and op.get("condition", {}).get("param") == "pick":
        l["encoding"]["opacity"] = {"condition": {"test": SHOWN, "value": 0}, "value": 1}
        l["params"] = [{"name": "clk", "select": {"type": "point", "fields": ["country"], "on": "click", "clear": "dblclick"},
                        "value": [{"country": "Philippines"}]}]
        l["mark"]["cursor"] = "pointer"
save(3, c)

# ---- Chart 4: hover shows shares and rupiah amounts ----
c = load(4)
c["title"]["text"] = "Who holds Indonesia’s government bonds, 2002–2026"
c["title"]["subtitle"] = sub("Share of tradable rupiah government bonds by owner. Dashed lines mark four eras found by k-means clustering",
                             "Hover to see each owner’s share and holdings in rupiah",
                             "Source: DJPPR, Ministry of Finance of Indonesia. Bank Indonesia’s holdings are net")
owners4 = ["Banks", "Bank Indonesia", "Insurers and pension funds", "Mutual funds", "Foreign investors", "Others"]
for l in c["layer"]:
    if any(p.get("name") == "hover3" for p in l.get("params", [])):
        l["data"] = {"url": "project_chart4_amounts.csv", "format": {"type": "csv", "parse": {"Date": "date"}}}
        l.pop("transform", None)
        # one line per owner: share and rupiah amount side by side, e.g. "26%   ·   Rp 1,850 trillion"
        l["transform"] = [{"calculate": "'Rp ' + format(datum.Total_rp, ',.0f') + ' trillion'", "as": "All bonds"}] + [
            {"calculate": f"format(datum['{o}_share'], '.0%') + '   ·   Rp ' + format(datum['{o}_rp'], ',.0f') + ' trillion'", "as": o}
            for o in owners4]
        l["encoding"]["tooltip"] = [{"field": "Date", "type": "temporal", "title": "Month", "format": "%B %Y"},
                                    {"field": "All bonds", "type": "nominal"}] + [{"field": o, "type": "nominal"} for o in owners4]
save(4, c)

# ---- Chart 5 ----
c = load(5)
c["title"]["text"] = "Domestic non-bank ownership of government debt, 49 emerging markets"
c["title"]["subtitle"] = sub("Share held by local insurers, pension and investment funds and other non-banks, 2015 and 2025, %. Sorted by 2015 share",
                             "Use the menu below to highlight a region", SRC_IMF)
save(5, c)

# ---- Chart 6: medians a little stronger (still quieter than Indonesia) ----
c = load(6)
c["title"]["text"] = "Tax collection around the world, by type of economy"
c["title"]["subtitle"] = sub("Taxes as % of GDP, latest year (2022–24). Each dot is a country; dark lines mark each group’s median",
                             "Excludes social security contributions. Click a dot for details, or use the menu below to highlight a region",
                             "Source: IMF World Revenue Longitudinal Data")
for l in c["layer"]:
    for inner in l.get("layer", []):
        m = inner.get("mark", {})
        if m.get("type") == "tick": m.update({"color": "#4b4b3c", "thickness": 3, "opacity": 1})
        if m.get("type") == "text" and m.get("dy") == -37: m.update({"color": "#4b4b3c", "fontWeight": "bold", "fontSize": 12})
save(6, c)
print("final touches applied")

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
def region_param(extra=()):
    return {"name": "region", "value": "All regions",
            "bind": {"input": "select", "options": REGIONS + list(extra), "name": "Highlight a region: "}}
IN_REGION = "region != 'All regions' && datum.region == region"
NO_REGION = "region == 'All regions'"
def save(n, spec): json.dump(spec, open(f"project_chart{n}.json", "w"), indent=2, ensure_ascii=False)

# ---------- Shared time axis for charts 1 and 3 (same span, same ticks every two years) ----------
EVEN_YEARS = [{"year": y, "month": 1, "date": 1} for y in range(2004, 2027, 2)]
TIME_SCALE = {"domain": [{"year": 2002, "month": 12, "date": 1}, {"year": 2026, "month": 12, "date": 31}]}
TIME_AXIS = {"values": EVEN_YEARS, "format": "%Y", "grid": False, "domain": True, "ticks": True, "labelFontSize": 12}

# =============================== Chart 1 ===============================
c1 = {
  "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
  "description": "Line chart, December 2002 to December 2026, of the share of Indonesia's rupiah government bonds held by foreign investors and by Bank Indonesia. Foreign investors' share rose from under 3% in 2003 to over 40% in 2018, was 38.6% at the end of 2019 and fell to 13.2% by December 2026. Bank Indonesia's share was 9.5% at the end of 2019 and 25.8% in December 2026; it passed the foreign share in April 2022. A dashed line marks March 2020, when Covid-19 was declared a pandemic.",
  "title": title("Foreign investors and Bank Indonesia have almost swapped places",
                 ["Share of rupiah government bonds held, % (end of each month). Hover over the chart to see any month",
                  "Source: DJPPR, Ministry of Finance of Indonesia"]),
  "width": "container", "height": 340, "padding": {"left": 0, "top": 5, "right": 140, "bottom": 5},
  "data": {"url": "project_chart1.csv", "format": {"type": "csv", "parse": {"date": "date", "share": "number"}}},
  "encoding": {"x": {"field": "date", "type": "temporal", "title": "Year", "scale": TIME_SCALE, "axis": TIME_AXIS}},
  "layer": [
    {"data": {"values": [{"date": "2020-03-11"}]}, "mark": {"type": "rule", "color": "#777", "strokeDash": [4, 4]},
     "encoding": {"x": {"field": "date", "type": "temporal"}}},
    {"data": {"values": [{"date": "2020-03-11", "label": "Covid-19 declared a pandemic, March 2020"}]},
     "mark": {"type": "text", "align": "left", "dx": 6, "y": 4, "baseline": "top", "color": "#666", "fontSize": 12},
     "encoding": {"x": {"field": "date", "type": "temporal"}, "text": {"field": "label"}}},
    {"mark": {"type": "line", "strokeWidth": 2.2, "interpolate": "linear"},
     "encoding": {"y": {"field": "share", "type": "quantitative", "title": "Share of bonds held (%)", "scale": {"domain": [0, 45]},
                        "axis": {"values": [0, 10, 20, 30, 40], "labelExpr": "datum.value + '%'", "gridColor": GRID, "domain": True, "ticks": True}},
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
    {"transform": [{"joinaggregate": [{"op": "max", "field": "date", "as": "last"}]}, {"filter": "datum.date >= datum.last"},
                   {"calculate": "datum.owner + ', ' + format(datum.share, '.0f') + '%'", "as": "lab"}],
     "mark": {"type": "text", "align": "left", "dx": 8, "fontSize": 13, "fontWeight": "bold"},
     "encoding": {"y": {"field": "share", "type": "quantitative"}, "text": {"field": "lab"}, "color": {"field": "owner", "type": "nominal", "legend": None}}},
    {"transform": [{"pivot": "owner", "value": "share", "groupby": ["date"]}],
     "params": [{"name": "hover", "select": {"type": "point", "fields": ["date"], "nearest": True, "on": "pointerover", "clear": "pointerout"}}],
     "mark": {"type": "rule", "color": "#4b4b3c", "strokeWidth": 1},
     "encoding": {"opacity": {"condition": {"param": "hover", "value": 0.45, "empty": False}, "value": 0},
                  "tooltip": [{"field": "date", "type": "temporal", "title": "Month", "format": "%B %Y"},
                              {"field": "Foreign investors", "type": "quantitative", "title": "Foreign investors (%)", "format": ".1f"},
                              {"field": "Bank Indonesia", "type": "quantitative", "title": "Bank Indonesia (%)", "format": ".1f"}]}}
  ],
  "config": CONFIG}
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
SIZE = {"field": "debt_size", "type": "ordinal", "title": "Government debt, 2025", "scale": {"domain": SIZES, "range": [40, 260, 900]},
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
  "width": "container", "height": 440, "padding": {"left": 0, "top": 30, "right": 5, "bottom": 5},
  "params": [region_param()],
  "data": {"url": "project_chart2.csv", "format": {"type": "csv", "parse": {k: "number" for k in
           ["foreign_2019", "foreign_2025", "cb_2019", "cb_2025", "debt_usd_bn_2025", "foreign_change", "cb_change"]}}},
  "transform": [size_class],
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
     "encoding": {"x": X2, "y": Y2, "size": SIZE}},
    # circles you can hover and click: everyone when no region is chosen, otherwise the region plus Indonesia
    {"transform": [{"filter": ACTIVE}],
     "params": [{"name": "hover", "select": {"type": "point", "fields": ["country"], "on": "pointerover", "clear": "pointerout", "nearest": True}},
                {"name": "picked", "select": {"type": "point", "fields": ["country"], "on": "click", "clear": "dblclick"}, "value": [{"country": "Indonesia"}]}],
     "mark": {"type": "circle", "opacity": 0.92, "cursor": "pointer"},
     "encoding": {"x": X2, "y": Y2, "size": SIZE,
       "color": {"condition": [{"test": "datum.country == 'Indonesia'", "value": OLIVE}, {"test": IN_REGION, "value": PICK},
                               {"test": f"{NO_REGION} && ({FOUR})", "value": "#6f6c5c"}], "value": "#c9c5b2"},
       "stroke": {"condition": {"param": "picked", "value": CLAY, "empty": False}, "value": "#fdfaf4"},
       "strokeWidth": {"condition": {"param": "picked", "value": 2.5, "empty": False}, "value": 0.8},
       "order": {"condition": [{"test": "datum.country == 'Indonesia'", "value": 2}, {"test": IN_REGION, "value": 1}], "value": 0},
       "tooltip": [{"field": "country", "title": "Country"}, {"field": "region", "title": "Region"},
                   {"field": "foreign_2019", "title": "Foreign share, 2019 (%)", "format": ".1f"}, {"field": "foreign_2025", "title": "Foreign share, 2025 (%)", "format": ".1f"},
                   {"field": "cb_2019", "title": "Central bank share, 2019 (%)", "format": ".1f"}, {"field": "cb_2025", "title": "Central bank share, 2025 (%)", "format": ".1f"},
                   {"field": "debt_usd_bn_2025", "title": "Government debt, 2025 (US$ bn)", "format": ",.0f"}]}},
    {"transform": [{"filter": f"{NO_REGION} && ({inlist(STATIC)})"}], "mark": {"type": "text", "align": "left", "dx": 8, "fontSize": 11.5, "color": "#6f6c5c"},
     "encoding": {**xy, "text": {"field": "country"}}},
    {"transform": [{"filter": f"{NO_REGION} && (datum.country == 'Bolivia' || datum.country == 'Iraq')"}],
     "mark": {"type": "text", "align": "left", "dx": 10, "fontSize": 12.5, "fontWeight": "bold", "color": "#4b4b3c"}, "encoding": {**xy, "text": {"field": "country"}}},
    {"transform": [{"filter": f"{NO_REGION} && datum.country == 'Tunisia'"}],
     "mark": {"type": "text", "align": "center", "dy": 17, "fontSize": 12.5, "fontWeight": "bold", "color": "#4b4b3c"}, "encoding": {**xy, "text": {"field": "country"}}},
    {"transform": [{"filter": "datum.country == 'Indonesia'"}], "mark": {"type": "text", "align": "left", "dx": 18, "dy": -2, "fontSize": 14, "fontWeight": "bold", "color": OLIVE},
     "encoding": {**xy, "text": {"value": "Indonesia"}}},
    {"transform": [{"filter": {"param": "hover", "empty": False}}, {"filter": "datum.country != 'Indonesia'"}],
     "mark": {"type": "text", "align": "center", "dy": -14, "fontSize": 11.5, "fontWeight": "bold", "color": INK}, "encoding": {**xy, "text": {"field": "country"}}},
    {"transform": [{"filter": {"param": "picked", "empty": False}},
                   {"calculate": "datum.country + ': foreign share ' + format(datum.foreign_2019, '.0f') + '% → ' + format(datum.foreign_2025, '.0f') + '%, central bank ' + format(datum.cb_2019, '.0f') + '% → ' + format(datum.cb_2025, '.0f') + '% (2019 → 2025); debt US$' + format(datum.debt_usd_bn_2025, ',.0f') + 'bn'", "as": "t"}],
     "mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 13.5, "fontWeight": "bold", "color": CLAY},
     "encoding": {"x": {"value": 0}, "y": {"value": -8}, "text": {"field": "t"}}}
  ],
  "config": CONFIG}
save(2, c2)


# =============================== Charts 3, 4, 5: start from make_charts_345_specs.py, then refine ===============================
subprocess.run(["python3", "make_charts_345_specs.py"], check=True, capture_output=True)

# ---- Chart 3: same time axis as chart 1, direct labels instead of a legend, hover readout ----
c3 = json.load(open("project_chart3.json"))
area = c3["layer"][0]
area["encoding"]["x"] = {"field": "Date", "type": "temporal", "title": "Year", "scale": TIME_SCALE, "axis": TIME_AXIS}
area["encoding"]["y"]["title"] = "Share of bonds held (%)"
for l in c3["layer"]:
    m = l.get("mark", {})
    if isinstance(m, dict) and m.get("type") == "text" and m.get("fontWeight") == "bold":
        m.update({"fontWeight": "normal", "color": "#8d8a75", "fontSize": 12.5})
area["encoding"]["y"]["axis"] = {"values": [0, 0.2, 0.4, 0.6, 0.8, 1], "format": ".0%", "grid": True, "gridColor": GRID, "domain": True, "ticks": True}
area["encoding"]["color"]["legend"] = None
area["encoding"].pop("tooltip", None)
c3.pop("width", None); c3["width"] = "container"; c3["height"] = 340
c3["padding"] = {"left": 0, "top": 5, "right": 140, "bottom": 5}
c3["title"]["subtitle"] = ["Share of rupiah government bonds by owner. Dashed lines: eras found by k-means clustering. Hover to see any month",
                           "Source: DJPPR, Ministry of Finance of Indonesia"]
d3 = pd.read_csv("project_chart3.csv")
last = d3[d3.Date == d3.Date.max()].sort_values("place")
last["top"] = last.share.cumsum() / last.share.sum(); last["mid"] = last.top - last.share / last.share.sum() / 2
colours = dict(zip(area["encoding"]["color"]["scale"]["domain"], area["encoding"]["color"]["scale"]["range"]))
text_colour = {"Banks": "#6f6c5c", "Foreign investors": CLAY, "Bank Indonesia": OLIVE}
labels = [{"Date": r.Date, "mid": round(r.mid, 4), "t": f"{r.owner}, {r.share*100:.0f}%" if r.owner in text_colour else r.owner,
           "c": text_colour.get(r.owner, "#8d8a75"), "b": "bold" if r.owner in text_colour else "normal"} for r in last.itertuples()]
for weight in ("bold", "normal"):
    c3["layer"].append({"data": {"values": [l for l in labels if l["b"] == weight]},
                        "mark": {"type": "text", "align": "left", "dx": 8, "fontSize": 12.5 if weight == "bold" else 11.5, "fontWeight": weight},
                        "encoding": {"x": {"field": "Date", "type": "temporal"}, "y": {"field": "mid", "type": "quantitative"}, "text": {"field": "t"},
                                     "color": {"field": "c", "type": "nominal", "scale": None}}})
owners = area["encoding"]["color"]["scale"]["domain"]
c3["layer"].append({
  "data": {"url": "project_chart3.csv", "format": {"type": "csv", "parse": {"Date": "date", "share": "number"}}},
  "transform": [{"pivot": "owner", "value": "share", "groupby": ["Date"]}],
  "params": [{"name": "hover3", "select": {"type": "point", "fields": ["Date"], "nearest": True, "on": "pointerover", "clear": "pointerout"}}],
  "mark": {"type": "rule", "color": INK, "strokeWidth": 1},
  "encoding": {"x": {"field": "Date", "type": "temporal"},
               "opacity": {"condition": {"param": "hover3", "value": 0.5, "empty": False}, "value": 0},
               "tooltip": [{"field": "Date", "type": "temporal", "title": "Month", "format": "%B %Y"}] +
                          [{"field": o, "type": "quantitative", "title": o, "format": ".0%"} for o in owners]}})
c3["config"]["axis"] = CONFIG["axis"]
save(3, c3)

# ---- Chart 4: make Indonesia's rise since 2019 stand out ----
c4 = json.load(open("project_chart4.json"))
ind19 = float(pd.read_csv("project_chart4.csv").query("country == 'Indonesia' and year == 2019").cb_share.iloc[0])
ind25 = float(pd.read_csv("project_chart4.csv").query("country == 'Indonesia' and year == 2025").cb_share.iloc[0])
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
c4["encoding"]["x"]["title"] = "Year"
c4["encoding"]["x"]["axis"].update({"domain": True, "ticks": True})
c4["encoding"]["y"]["title"] = "Central bank’s share of government debt (%)"
c4["encoding"]["y"]["axis"].update({"domain": True, "ticks": True})
save(4, c4)

# ---- Chart 5: bold only the key countries; region menu ----
c5 = json.load(open("project_chart5.json"))
KEY = ["Indonesia", "Malaysia", "Thailand", "Philippines", "India", "South Africa"]
key_test = " || ".join(f"datum.country == '{k}'" for k in KEY)
c5["params"] = [region_param()]
for l in c5["layer"]:
    x = l.get("encoding", {}).get("x", {})
    if isinstance(x, dict) and x.get("axis"):
        x["title"] = "Share of government debt held by domestic non-banks (%)"; x["axis"]["titleFontSize"] = 12.5
c5["encoding"]["y"]["axis"] = None
c5["padding"] = {"left": 5, "top": 5, "right": 10, "bottom": 22}
c5["title"]["frame"] = "bounds"
c5["title"]["subtitle"] = ["Share of government debt held by domestic insurers, pension and investment funds and other non-banks, %",
                           "Open circle: 2015. Filled circle: 2025. 49 emerging markets, sorted by their 2015 share. Dark grey: 40% or more in both years",
                           "Use the menu below to highlight a region. " + SRC_IMF]
for l in c5["layer"]:
    enc = l.get("encoding", {})
    if "color" in enc or "stroke" in enc:
        key = "color" if "color" in enc else "stroke"
        cond = enc[key]["condition"]
        enc[key]["condition"] = [cond[0], {"test": IN_REGION, "value": PICK}] + cond[1:]
        enc["opacity"] = {"condition": {"test": f"datum.group == 'Indonesia' || {NO_REGION} || {IN_REGION}", "value": 1}, "value": 0.22}
c5["layer"] += [
  {"transform": [{"filter": key_test}], "mark": {"type": "text", "align": "right", "baseline": "middle", "fontSize": 12, "fontWeight": "bold"},
   "encoding": {"x": {"value": -8}, "text": {"field": "country"},
                "color": {"condition": [{"test": "datum.country == 'Indonesia'", "value": OLIVE}, {"test": IN_REGION, "value": PICK}], "value": INK}}},
  {"transform": [{"filter": f"!({key_test})"}], "mark": {"type": "text", "align": "right", "baseline": "middle", "fontSize": 10.5, "color": "#a19d89"},
   "encoding": {"x": {"value": -8}, "text": {"field": "country"}, "opacity": {"condition": {"test": IN_REGION, "value": 0}, "value": 1}}},
  {"transform": [{"filter": f"!({key_test})"}], "mark": {"type": "text", "align": "right", "baseline": "middle", "fontSize": 11, "fontWeight": "bold", "color": PICK},
   "encoding": {"x": {"value": -8}, "text": {"field": "country"}, "opacity": {"condition": {"test": IN_REGION, "value": 1}, "value": 0}}}]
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
  "width": "container", "height": 300, "padding": {"left": 0, "top": 34, "right": 10, "bottom": 5},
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
    {"transform": [{"filter": "datum.country == 'Indonesia'"}],
     "mark": {"type": "text", "align": "right", "dx": -10, "dy": -18, "fontSize": 13.5, "fontWeight": "bold", "color": INK}, "encoding": {"x": X6, "yOffset": YOFF, "text": {"value": "Indonesia, 10%"}}},
    {"transform": [{"filter": {"param": "picked", "empty": False}},
                   {"calculate": "datum.country + ': taxes ' + format(datum.tax, '.1f') + '% of GDP in ' + datum.year + ' (' + datum.region + '; ' + (datum.coverage == 'General government' ? 'general' : 'central') + ' government)'", "as": "t"}],
     "mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 14, "fontWeight": "bold", "color": CLAY},
     "encoding": {"x": {"value": 0}, "y": {"value": -10}, "yOffset": None, "text": {"field": "t"}}}
  ],
  "config": CONFIG}
save(6, c6)
print("all six specs written")

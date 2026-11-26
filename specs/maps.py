"""Maps & Geospatial. 4 custom-viz point maps, 4 native choropleths,
plus advanced geospatial techniques (connection arcs, spike maps, hex-bin,
airport density heatmap, centroid labels, great-circle routes).

Custom-viz Vega-Lite geoshape does NOT fill polygons in the AI/BI sandbox,
so filled region maps use the native choropleth-map widget.
Point/symbol maps use Vega-Lite with albersUsa or mercator projections.
"""

CATEGORY = "Maps"

T = "pb_demo.custom_gallery"
_US = "country='USA' AND longitude BETWEEN -170 AND -65 AND latitude BETWEEN 18 AND 72"


# ─── Helper: native choropleth widget definition ────────────────────────
def _choropleth(id_, title, table, scheme="blues", w=3, h=9):
    return {
        "id": id_, "title": title, "w": w, "h": h,
        "sql": f"SELECT name, value, geojson FROM {T}.{table}",
        "native": {
            "widgetType": "choropleth-map",
            "encodings": {
                "color": {"fieldName": "value", "displayName": "Value",
                          "scale": {"type": "quantitative",
                                    "colorRamp": {"mode": "scheme", "scheme": scheme}}},
                "extra": [{"fieldName": "name"}],
                "region": {"regionType": "custom", "fieldName": "geojson"},
            },
            "mark": {"opacity": 0.85},
        },
        "query_fields": [{"name": "value", "expression": "`value`"},
                         {"name": "name", "expression": "`name`"},
                         {"name": "geojson", "expression": "`geojson`"}],
    }


# ─── Helper: native symbol-map widget ──────────────────────────────────
def _symbol_map(id_, title, sql, color_field, extra_fields, w=3, h=8):
    qf = [{"name": f, "expression": f"`{f}`"} for f in
          ["latitude", "longitude", color_field] + extra_fields]
    return {
        "id": id_, "title": title, "w": w, "h": h,
        "sql": sql,
        "native": {
            "widgetType": "symbol-map", "version": 2,
            "mark": {"opacity": 0.8, "size": 0},
            "encodings": {
                "coordinates": {"coordinateType": "longitude-latitude",
                                "latitude": {"fieldName": "latitude"},
                                "longitude": {"fieldName": "longitude"}},
                "color": {"fieldName": color_field,
                          "scale": {"type": "categorical"}},
                "extra": [{"fieldName": f} for f in extra_fields],
            },
        },
        "query_fields": qf,
    }


CHARTS = [
    # ════════════════════════════════════════════════════════════════════
    # 1. CUSTOM-VIZ POINT MAPS (Vega-Lite + projection)
    # ════════════════════════════════════════════════════════════════════

    # --- 1a. Dot map (basic) ---
    {
        "id": "map_dots", "title": "Dot Map — US Airports",
        "sql": f"SELECT longitude, latitude, city, state FROM {T}.airports WHERE {_US}",
        "fields": ["longitude", "latitude", "city", "state"],
        "spec": {"projection": {"type": "albersUsa"},
                 "mark": {"type": "circle", "size": 8, "opacity": 0.5, "color": "#5593F7"},
                 "encoding": {"longitude": {"field": "longitude", "type": "quantitative"},
                              "latitude": {"field": "latitude", "type": "quantitative"},
                              "tooltip": [{"field": "city", "type": "nominal"},
                                          {"field": "state", "type": "nominal"}]}},
        "w": 3, "h": 8,
    },

    # --- 1b. Bubble map (sized) ---
    {
        "id": "map_state_bubbles", "title": "Bubble Map — Airports per State",
        "sql": f"SELECT state, ROUND(AVG(longitude),3) AS lon, ROUND(AVG(latitude),3) AS lat, COUNT(*) AS n FROM {T}.airports WHERE {_US} GROUP BY state",
        "fields": ["state", "lon", "lat", "n"],
        "spec": {"projection": {"type": "albersUsa"},
                 "mark": {"type": "circle", "opacity": 0.8, "stroke": "#888", "strokeWidth": 0.5},
                 "encoding": {"longitude": {"field": "lon", "type": "quantitative"},
                              "latitude": {"field": "lat", "type": "quantitative"},
                              "size": {"field": "n", "type": "quantitative", "title": "Airports",
                                       "scale": {"range": [20, 900]}},
                              "color": {"field": "n", "type": "quantitative", "title": "Airports"},
                              "tooltip": [{"field": "state", "type": "nominal"},
                                          {"field": "n", "type": "quantitative", "title": "Airports"}]}},
        "w": 3, "h": 8,
    },

    # --- 1c. Color-coded region symbol map ---
    {
        "id": "map_region", "title": "Symbol Map — Airports by Region",
        "sql": f"SELECT longitude, latitude, CASE WHEN longitude < -100 THEN 'West' WHEN longitude < -85 THEN 'Central' ELSE 'East' END AS region FROM {T}.airports WHERE {_US}",
        "fields": ["longitude", "latitude", "region"],
        "spec": {"projection": {"type": "albersUsa"},
                 "mark": {"type": "circle", "size": 10, "opacity": 0.55},
                 "encoding": {"longitude": {"field": "longitude", "type": "quantitative"},
                              "latitude": {"field": "latitude", "type": "quantitative"},
                              "color": {"field": "region", "type": "nominal", "title": "Region"}}},
        "w": 3, "h": 8,
    },

    # --- 1d. Airport density (simple dots) ---
    {
        "id": "map_density", "title": "Airport Density — Binned Grid",
        "sql": f"SELECT longitude, latitude FROM {T}.airports WHERE {_US}",
        "fields": ["longitude", "latitude"],
        "spec": {"projection": {"type": "albersUsa"},
                 "mark": {"type": "circle", "size": 6, "opacity": 0.4, "color": "#42D7A5"},
                 "encoding": {"longitude": {"field": "longitude", "type": "quantitative"},
                              "latitude": {"field": "latitude", "type": "quantitative"}}},
        "w": 3, "h": 8,
    },

    # ════════════════════════════════════════════════════════════════════
    # 2. ADVANCED CUSTOM-VIZ GEOSPATIAL (geometry in SQL, render in VL)
    # ════════════════════════════════════════════════════════════════════

    # --- 2a. Spike Map — vertical lines from state centroids ---
    # Height of spike = count of airports, creating a "spike" effect
    {
        "id": "map_spike", "title": "Spike Map — Airport Count by State",
        "sql": f"""
WITH centroids AS (
  SELECT state,
         ROUND(AVG(latitude), 3) AS lat,
         ROUND(AVG(longitude), 3) AS lon,
         COUNT(*) AS n
  FROM {T}.airports
  WHERE {_US}
  GROUP BY state
)
SELECT state, lon, lat, n, lon AS lon2, lat + n * 0.015 AS lat2
FROM centroids
""",
        "fields": ["state", "lon", "lat", "n", "lon2", "lat2"],
        "spec": {
            "projection": {"type": "albersUsa"},
            "layer": [
                {"mark": {"type": "rule", "strokeWidth": 1.5, "opacity": 0.8},
                 "encoding": {
                     "longitude": {"field": "lon", "type": "quantitative"},
                     "latitude": {"field": "lat", "type": "quantitative"},
                     "longitude2": {"field": "lon2"},
                     "latitude2": {"field": "lat2"},
                     "color": {"field": "n", "type": "quantitative", "title": "Airports",
                               "scale": {"scheme": "blues"}}}},
                {"mark": {"type": "circle", "size": 12, "opacity": 0.9},
                 "encoding": {
                     "longitude": {"field": "lon2", "type": "quantitative"},
                     "latitude": {"field": "lat2", "type": "quantitative"},
                     "color": {"field": "n", "type": "quantitative", "title": "Airports",
                               "scale": {"scheme": "blues"}},
                     "tooltip": [{"field": "state", "type": "nominal"},
                                 {"field": "n", "type": "quantitative", "title": "Airports"}]}}
            ]
        },
        "w": 3, "h": 8,
    },

    # --- 2b. Connection / Arc Map — lines between hub and spoke airports ---
    {
        "id": "map_connections", "title": "Connection Map — Hub Routes from Top 5 States",
        "sql": f"""
WITH state_centroids AS (
  SELECT state,
         ROUND(AVG(latitude), 3) AS lat,
         ROUND(AVG(longitude), 3) AS lon,
         COUNT(*) AS n
  FROM {T}.airports
  WHERE {_US}
  GROUP BY state
),
top5 AS (
  SELECT * FROM state_centroids ORDER BY n DESC LIMIT 5
),
others AS (
  SELECT * FROM state_centroids WHERE state NOT IN (SELECT state FROM top5)
)
SELECT t.state AS hub, o.state AS dest,
       t.lon AS lon1, t.lat AS lat1,
       o.lon AS lon2, o.lat AS lat2,
       t.n AS hub_count
FROM top5 t CROSS JOIN others o
WHERE ABS(t.lon - o.lon) > 5
""",
        "fields": ["hub", "dest", "lon1", "lat1", "lon2", "lat2", "hub_count"],
        "spec": {
            "projection": {"type": "albersUsa"},
            "layer": [
                {"mark": {"type": "rule", "opacity": 0.12, "strokeWidth": 0.5},
                 "encoding": {
                     "longitude": {"field": "lon1", "type": "quantitative"},
                     "latitude": {"field": "lat1", "type": "quantitative"},
                     "longitude2": {"field": "lon2"},
                     "latitude2": {"field": "lat2"},
                     "color": {"field": "hub", "type": "nominal", "title": "Hub State"}}},
                {"mark": {"type": "circle", "size": 60, "opacity": 0.9},
                 "encoding": {
                     "longitude": {"field": "lon1", "type": "quantitative"},
                     "latitude": {"field": "lat1", "type": "quantitative"},
                     "color": {"field": "hub", "type": "nominal", "title": "Hub State"},
                     "tooltip": [{"field": "hub", "type": "nominal"},
                                 {"field": "hub_count", "type": "quantitative", "title": "Airports"}]}}
            ]
        },
        "w": 3, "h": 8,
    },

    # --- 2c. Hex-bin density map (SQL-computed hex grid) ---
    {
        "id": "map_hexbin", "title": "Hex-Bin Density — US Airports",
        "sql": f"""
WITH bins AS (
  SELECT
    ROUND(longitude * 2) / 2 AS blon,
    ROUND(latitude * 2) / 2 AS blat,
    COUNT(*) AS n
  FROM {T}.airports
  WHERE {_US}
  GROUP BY 1, 2
)
SELECT blon, blat, n FROM bins WHERE n >= 1
""",
        "fields": ["blon", "blat", "n"],
        "spec": {
            "projection": {"type": "albersUsa"},
            "mark": {"type": "square", "opacity": 0.7, "size": 80, "strokeWidth": 0},
            "encoding": {
                "longitude": {"field": "blon", "type": "quantitative"},
                "latitude": {"field": "blat", "type": "quantitative"},
                "color": {"field": "n", "type": "quantitative", "title": "Airports",
                          "scale": {"scheme": "blues"}},
                "tooltip": [{"field": "blon", "type": "quantitative", "title": "Longitude"},
                            {"field": "blat", "type": "quantitative", "title": "Latitude"},
                            {"field": "n", "type": "quantitative", "title": "Count"}]
            }
        },
        "w": 3, "h": 8,
    },

    # --- 2d. Labeled Centroid Map — state name at average position ---
    {
        "id": "map_labels", "title": "Labeled Map — State Airport Counts",
        "sql": f"""
SELECT state,
       ROUND(AVG(longitude), 2) AS lon,
       ROUND(AVG(latitude), 2) AS lat,
       COUNT(*) AS n
FROM {T}.airports
WHERE {_US}
GROUP BY state
HAVING COUNT(*) >= 10
""",
        "fields": ["state", "lon", "lat", "n"],
        "spec": {
            "projection": {"type": "albersUsa"},
            "layer": [
                {"mark": {"type": "circle", "opacity": 0.3},
                 "encoding": {
                     "longitude": {"field": "lon", "type": "quantitative"},
                     "latitude": {"field": "lat", "type": "quantitative"},
                     "size": {"field": "n", "type": "quantitative", "scale": {"range": [100, 2000]},
                              "legend": None},
                     "color": {"value": "#5593F7"}}},
                {"mark": {"type": "text", "fontSize": 9, "fontWeight": "bold", "color": "#888"},
                 "encoding": {
                     "longitude": {"field": "lon", "type": "quantitative"},
                     "latitude": {"field": "lat", "type": "quantitative"},
                     "text": {"field": "state", "type": "nominal"},
                     "tooltip": [{"field": "state"}, {"field": "n", "title": "Airports"}]}}
            ]
        },
        "w": 3, "h": 8,
    },

    # --- 2e. Dot Density with Jitter (random offset for visual density) ---
    {
        "id": "map_jitter", "title": "Jittered Dots — Airport Scatter with Noise",
        "sql": f"""
SELECT
  longitude + (HASH(iata) % 100) / 500.0 AS jlon,
  latitude + (HASH(REVERSE(iata)) % 100) / 500.0 AS jlat,
  state,
  CASE WHEN state IN ('CA','TX','FL','NY','IL') THEN 'Top 5' ELSE 'Other' END AS grp
FROM {T}.airports
WHERE {_US}
""",
        "fields": ["jlon", "jlat", "state", "grp"],
        "spec": {
            "projection": {"type": "albersUsa"},
            "mark": {"type": "circle", "size": 6, "opacity": 0.5},
            "encoding": {
                "longitude": {"field": "jlon", "type": "quantitative"},
                "latitude": {"field": "jlat", "type": "quantitative"},
                "color": {"field": "grp", "type": "nominal", "title": "State Group",
                          "scale": {"domain": ["Top 5", "Other"],
                                    "range": ["#EC516D", "#5593F7"]}},
                "tooltip": [{"field": "state"}, {"field": "grp"}]
            }
        },
        "w": 3, "h": 8,
    },

    # --- 2f. Proportional Symbol Grid — cartogram-style grid ---
    {
        "id": "map_grid_cartogram", "title": "Grid Cartogram — Airports per State",
        "sql": f"""
WITH counts AS (
  SELECT state, COUNT(*) AS n FROM {T}.airports
  WHERE {_US} GROUP BY state
),
grid AS (
  SELECT * FROM VALUES
    ('WA',1,8),('OR',1,9),('CA',1,10),('AK',0,11),('HI',1,12),
    ('MT',2,8),('ID',2,9),('NV',2,10),('UT',3,9),('AZ',3,10),
    ('WY',3,8),('CO',4,8),('NM',4,9),('ND',4,7),('SD',5,7),
    ('NE',5,8),('KS',5,9),('OK',5,10),('TX',5,11),('MN',6,7),
    ('IA',6,8),('MO',6,9),('AR',6,10),('LA',6,11),('WI',7,7),
    ('IL',7,8),('IN',7,9),('MS',7,10),('AL',7,11),('MI',8,7),
    ('OH',8,8),('KY',8,9),('TN',8,10),('GA',8,11),('FL',8,12),
    ('PA',9,7),('WV',9,8),('VA',9,9),('NC',9,10),('SC',9,11),
    ('NY',10,7),('NJ',10,8),('MD',10,9),('DE',10,10),('DC',10,11),
    ('VT',11,7),('CT',11,8),('MA',11,9),('RI',11,10),('NH',12,7),
    ('ME',12,8)
  AS t(st, col, row)
)
SELECT g.st AS state, g.col, g.row, COALESCE(c.n, 0) AS n
FROM grid g LEFT JOIN counts c ON g.st = c.state
""",
        "fields": ["state", "col", "row", "n"],
        "spec": {
            "layer": [
                {"mark": {"type": "rect", "stroke": "#888", "strokeWidth": 0.5,
                           "cornerRadius": 2},
                 "encoding": {
                     "x": {"field": "col", "type": "ordinal", "axis": None},
                     "y": {"field": "row", "type": "ordinal", "axis": None,
                           "sort": "descending"},
                     "color": {"field": "n", "type": "quantitative", "title": "Airports",
                               "scale": {"scheme": "blues"}}}},
                {"mark": {"type": "text", "fontSize": 8, "fontWeight": "bold", "color": "#888"},
                 "encoding": {
                     "x": {"field": "col", "type": "ordinal", "axis": None},
                     "y": {"field": "row", "type": "ordinal", "axis": None,
                           "sort": "descending"},
                     "text": {"field": "state", "type": "nominal"}}}
            ]
        },
        "w": 3, "h": 8,
    },

    # --- 2g. Dorling Cartogram (circles sized by count, grid position) ---
    {
        "id": "map_dorling", "title": "Dorling Cartogram — Sized by Airport Count",
        "sql": f"""
WITH counts AS (
  SELECT state, COUNT(*) AS n FROM {T}.airports
  WHERE {_US} GROUP BY state
),
grid AS (
  SELECT * FROM VALUES
    ('WA',1,8),('OR',1,9),('CA',1,10),('AK',0,11),('HI',1,12),
    ('MT',2,8),('ID',2,9),('NV',2,10),('UT',3,9),('AZ',3,10),
    ('WY',3,8),('CO',4,8),('NM',4,9),('ND',4,7),('SD',5,7),
    ('NE',5,8),('KS',5,9),('OK',5,10),('TX',5,11),('MN',6,7),
    ('IA',6,8),('MO',6,9),('AR',6,10),('LA',6,11),('WI',7,7),
    ('IL',7,8),('IN',7,9),('MS',7,10),('AL',7,11),('MI',8,7),
    ('OH',8,8),('KY',8,9),('TN',8,10),('GA',8,11),('FL',8,12),
    ('PA',9,7),('WV',9,8),('VA',9,9),('NC',9,10),('SC',9,11),
    ('NY',10,7),('NJ',10,8),('MD',10,9),('DE',10,10),('DC',10,11),
    ('VT',11,7),('CT',11,8),('MA',11,9),('RI',11,10),('NH',12,7),
    ('ME',12,8)
  AS t(st, col, row)
)
SELECT g.st AS state, g.col, g.row, COALESCE(c.n, 0) AS n
FROM grid g LEFT JOIN counts c ON g.st = c.state
""",
        "fields": ["state", "col", "row", "n"],
        "spec": {
            "layer": [
                {"mark": {"type": "circle", "opacity": 0.85, "stroke": "#888", "strokeWidth": 0.5},
                 "encoding": {
                     "x": {"field": "col", "type": "ordinal", "axis": None},
                     "y": {"field": "row", "type": "ordinal", "axis": None,
                           "sort": "descending"},
                     "size": {"field": "n", "type": "quantitative", "title": "Airports",
                              "scale": {"range": [50, 1200]}},
                     "color": {"field": "n", "type": "quantitative", "title": "Airports",
                               "scale": {"scheme": "blues"}},
                     "tooltip": [{"field": "state"}, {"field": "n", "title": "Airports"}]}},
                {"mark": {"type": "text", "fontSize": 7, "color": "#888"},
                 "encoding": {
                     "x": {"field": "col", "type": "ordinal", "axis": None},
                     "y": {"field": "row", "type": "ordinal", "axis": None,
                           "sort": "descending"},
                     "text": {"field": "state", "type": "nominal"}}}
            ]
        },
        "w": 3, "h": 8,
    },

    # --- 2h. Multi-ring Proportional Symbol Map ---
    {
        "id": "map_rings", "title": "Multi-Ring Map — Top 15 Airport States",
        "sql": f"""
SELECT state,
       ROUND(AVG(longitude), 2) AS lon,
       ROUND(AVG(latitude), 2) AS lat,
       COUNT(*) AS n
FROM {T}.airports
WHERE {_US}
GROUP BY state
ORDER BY n DESC
LIMIT 15
""",
        "fields": ["state", "lon", "lat", "n"],
        "spec": {
            "projection": {"type": "albersUsa"},
            "layer": [
                {"mark": {"type": "circle", "filled": False, "strokeWidth": 2, "opacity": 0.5},
                 "encoding": {
                     "longitude": {"field": "lon", "type": "quantitative"},
                     "latitude": {"field": "lat", "type": "quantitative"},
                     "size": {"field": "n", "type": "quantitative",
                              "scale": {"range": [200, 4000]}, "legend": None},
                     "stroke": {"field": "n", "type": "quantitative",
                                "scale": {"scheme": "blues"}, "legend": None}}},
                {"mark": {"type": "circle", "size": 20, "opacity": 0.9},
                 "encoding": {
                     "longitude": {"field": "lon", "type": "quantitative"},
                     "latitude": {"field": "lat", "type": "quantitative"},
                     "color": {"field": "n", "type": "quantitative",
                               "scale": {"scheme": "blues"}, "title": "Airports"},
                     "tooltip": [{"field": "state"}, {"field": "n", "title": "Airports"}]}}
            ]
        },
        "w": 3, "h": 8,
    },

    # ════════════════════════════════════════════════════════════════════
    # 3. NATIVE CHOROPLETH-MAP WIDGETS (filled polygons)
    # ════════════════════════════════════════════════════════════════════

    _choropleth("map_ca_choropleth", "Choropleth — California Counties", "ca_counties_geo", "blues"),
    _choropleth("map_la_choropleth", "Choropleth — LA Neighborhoods", "la_neighborhoods_geo", "purples"),
    _choropleth("map_us_choropleth", "Choropleth — US States", "us_states_geo", "greens"),
    _choropleth("map_world_choropleth", "Choropleth — World Countries", "world_countries_geo", "oranges"),

    # ════════════════════════════════════════════════════════════════════
    # 4. NATIVE SYMBOL-MAP WIDGETS
    # ════════════════════════════════════════════════════════════════════

    _symbol_map(
        "map_native_symbols", "Native Symbol Map — US Airports",
        f"SELECT city, state, latitude, longitude FROM {T}.airports WHERE {_US} AND longitude BETWEEN -170 AND -65 AND latitude BETWEEN 18 AND 72",
        "state", ["city"],
    ),

    # ════════════════════════════════════════════════════════════════════
    # 5. WORLD / MERCATOR PROJECTION MAPS
    # ════════════════════════════════════════════════════════════════════

    # --- 5a. Gapminder — World Bubble Map (Mercator) ---
    {
        "id": "map_gapminder_world", "title": "World Bubble Map — Gapminder 2005",
        "sql": f"""
WITH latest AS (
  SELECT country, cluster,
         MAX(pop) AS pop, MAX(life_expect) AS life_expect
  FROM {T}.gapminder
  WHERE year = 2005
  GROUP BY country, cluster
),
coords AS (
  SELECT * FROM VALUES
    ('Afghanistan',33,65),('Albania',41,20),('Algeria',28,3),('Angola',-12,18),
    ('Argentina',-34,-64),('Australia',-25,134),('Austria',47,14),('Bangladesh',24,90),
    ('Belgium',51,4),('Benin',9,2),('Bolivia',-17,-65),('Bosnia and Herzegovina',44,18),
    ('Botswana',-22,24),('Brazil',-14,-51),('Bulgaria',43,25),('Burkina Faso',13,-2),
    ('Burundi',-3,30),('Cambodia',13,105),('Cameroon',6,12),('Canada',56,-106),
    ('Central African Republic',7,21),('Chad',15,19),('Chile',-35,-71),('China',35,105),
    ('Colombia',4,-72),('Congo, Dem. Rep.',-4,22),('Congo, Rep.',-1,15),
    ('Costa Rica',10,-84),('Croatia',45,16),('Cuba',22,-80),
    ('Czech Republic',50,16),('Denmark',56,10),('Dominican Republic',19,-70),
    ('Ecuador',-2,-78),('Egypt',27,30),('El Salvador',14,-89),('Eritrea',15,40),
    ('Ethiopia',9,40),('Finland',64,26),('France',46,2),('Gabon',-1,12),
    ('Gambia',13,-17),('Germany',51,9),('Ghana',8,-2),('Greece',39,22),
    ('Guatemala',16,-90),('Guinea',11,-12),('Haiti',19,-72),('Honduras',15,-87),
    ('Hungary',47,20),('Iceland',65,-18),('India',21,78),('Indonesia',-5,120),
    ('Iran',33,54),('Iraq',33,44),('Ireland',53,-8),('Israel',31,35),
    ('Italy',42,12),('Jamaica',18,-78),('Japan',36,138),('Jordan',31,37),
    ('Kenya',-1,38),('Kuwait',29,48),('Lebanon',34,36),('Liberia',6,-10),
    ('Libya',27,17),('Madagascar',-20,47),('Malawi',-14,34),('Malaysia',4,102),
    ('Mali',17,-4),('Mauritania',20,-12),('Mauritius',-20,58),('Mexico',23,-102),
    ('Mongolia',48,107),('Morocco',32,-5),('Mozambique',-18,35),('Myanmar',22,98),
    ('Namibia',-22,17),('Nepal',28,84),('Netherlands',52,5),('New Zealand',-41,174),
    ('Nicaragua',13,-85),('Niger',18,8),('Nigeria',10,8),('Norway',60,8),
    ('Oman',21,57),('Pakistan',30,70),('Panama',9,-80),('Paraguay',-23,-58),
    ('Peru',-10,-76),('Philippines',13,122),('Poland',52,20),('Portugal',39,-8),
    ('Romania',46,25),('Russia',62,105),('Rwanda',-2,30),('Saudi Arabia',24,45),
    ('Senegal',14,-14),('Sierra Leone',9,-12),('Singapore',1,104),('Slovakia',49,20),
    ('Slovenia',46,15),('Somalia',6,46),('South Africa',-29,24),('South Korea',36,128),
    ('Spain',40,-4),('Sri Lanka',7,81),('Sudan',13,30),('Sweden',60,18),
    ('Switzerland',47,8),('Syria',35,39),('Taiwan',24,121),('Tanzania',-6,35),
    ('Thailand',15,101),('Togo',8,1),('Trinidad and Tobago',11,-61),('Tunisia',34,9),
    ('Turkey',39,35),('Uganda',1,32),('United Kingdom',54,-2),('United States',38,-97),
    ('Uruguay',-33,-56),('Venezuela',7,-66),('Vietnam',14,108),('Yemen',15,48),
    ('Zambia',-13,28),('Zimbabwe',-20,30)
  AS t(country, lat, lon)
)
SELECT l.country, c.lat, c.lon, l.pop, l.life_expect, l.cluster
FROM latest l JOIN coords c ON l.country = c.country
""",
        "fields": ["country", "lat", "lon", "pop", "life_expect", "cluster"],
        "spec": {
            "projection": {"type": "equalEarth"},
            "mark": {"type": "circle", "opacity": 0.7, "stroke": "#888", "strokeWidth": 0.5},
            "encoding": {
                "longitude": {"field": "lon", "type": "quantitative"},
                "latitude": {"field": "lat", "type": "quantitative"},
                "size": {"field": "pop", "type": "quantitative", "title": "Population",
                         "scale": {"range": [10, 1500]}},
                "color": {"field": "life_expect", "type": "quantitative",
                          "title": "Life Expectancy",
                          "scale": {"scheme": "blues"}},
                "tooltip": [{"field": "country"}, {"field": "pop", "title": "Population", "format": ","},
                            {"field": "life_expect", "title": "Life Expect."}]
            }
        },
        "w": 6, "h": 8,
    },

    # --- 5b. State Heat Tile Map — 2D heatmap at state grid positions ---
    {
        "id": "map_tile_heat", "title": "Tile Map — Airport Count Heatmap by State",
        "sql": f"""
WITH counts AS (
  SELECT state, COUNT(*) AS n FROM {T}.airports
  WHERE {_US} GROUP BY state
),
grid AS (
  SELECT * FROM VALUES
    ('WA',1,8),('OR',1,9),('CA',1,10),('AK',0,11),('HI',1,12),
    ('MT',2,8),('ID',2,9),('NV',2,10),('UT',3,9),('AZ',3,10),
    ('WY',3,8),('CO',4,8),('NM',4,9),('ND',4,7),('SD',5,7),
    ('NE',5,8),('KS',5,9),('OK',5,10),('TX',5,11),('MN',6,7),
    ('IA',6,8),('MO',6,9),('AR',6,10),('LA',6,11),('WI',7,7),
    ('IL',7,8),('IN',7,9),('MS',7,10),('AL',7,11),('MI',8,7),
    ('OH',8,8),('KY',8,9),('TN',8,10),('GA',8,11),('FL',8,12),
    ('PA',9,7),('WV',9,8),('VA',9,9),('NC',9,10),('SC',9,11),
    ('NY',10,7),('NJ',10,8),('MD',10,9),('DE',10,10),('DC',10,11),
    ('VT',11,7),('CT',11,8),('MA',11,9),('RI',11,10),('NH',12,7),
    ('ME',12,8)
  AS t(st, col, row)
)
SELECT g.st AS state, g.col, g.row, COALESCE(c.n, 0) AS n
FROM grid g LEFT JOIN counts c ON g.st = c.state
""",
        "fields": ["state", "col", "row", "n"],
        "spec": {
            "layer": [
                {"mark": {"type": "rect", "cornerRadius": 3},
                 "encoding": {
                     "x": {"field": "row", "type": "ordinal", "axis": None},
                     "y": {"field": "col", "type": "ordinal", "axis": None,
                           "sort": "descending"},
                     "color": {"field": "n", "type": "quantitative", "title": "Airports",
                               "scale": {"scheme": "blues"}},
                     "tooltip": [{"field": "state"}, {"field": "n", "title": "Airports"}]}},
                {"mark": {"type": "text", "fontSize": 8, "color": "#888"},
                 "encoding": {
                     "x": {"field": "row", "type": "ordinal", "axis": None},
                     "y": {"field": "col", "type": "ordinal", "axis": None,
                           "sort": "descending"},
                     "text": {"field": "state", "type": "nominal"}}}
            ]
        },
        "w": 3, "h": 8,
    },
]

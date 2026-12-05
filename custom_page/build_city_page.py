#!/usr/bin/env python3
"""Gallery V-i — Lakehouse City: a LIVE Unity Catalog catalog rendered as a three.js city.

One governed dataset (system.information_schema.tables/columns + system.access.table_lineage)
is bound to the custom page through datasetMap and read with viz.CustomWidget. A snapshot of the
same query is embedded as a fallback (shown, clearly labelled, only if live rows don't arrive)
and is what the local visual harness renders.

Usage:
  python3 build_city_page.py --profile P --warehouse W [--catalog pb_demo]   # deploy + publish
  python3 build_city_page.py --profile P --warehouse W --emit-js out/         # snapshot + harness JS
"""
import argparse, datetime, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_ev_page import DBX_LOGO_PATH  # noqa: E402

CITY_SQL = """WITH t AS (
  SELECT table_schema AS s, table_name AS n, table_type AS ty, coalesce(data_source_format, '') AS fmt,
         datediff(now(), last_altered) AS age, datediff(now(), created) AS born
  FROM system.information_schema.tables
  WHERE table_catalog = '{cat}' AND table_schema <> 'information_schema'),
c AS (SELECT table_schema AS s, table_name AS n, count(*) AS ncol
      FROM system.information_schema.columns WHERE table_catalog = '{cat}' GROUP BY 1, 2),
l AS (SELECT source_table_full_name AS src, target_table_full_name AS tgt, event_time
      FROM system.access.table_lineage
      WHERE event_time > now() - INTERVAL 30 DAYS
        AND (source_table_catalog = '{cat}' OR target_table_catalog = '{cat}')),
rd AS (SELECT src AS f, count(*) AS reads FROM l WHERE src IS NOT NULL GROUP BY 1),
wr AS (SELECT tgt AS f, count(*) AS writes FROM l WHERE tgt IS NOT NULL GROUP BY 1),
fl AS (SELECT src, tgt, count(*) AS c, datediff(now(), max(event_time)) AS age FROM l
       WHERE src LIKE '{cat}.%' AND tgt LIKE '{cat}.%' AND src <> tgt GROUP BY 1, 2
       ORDER BY c DESC LIMIT 400)
SELECT 'T' AS kind, t.s AS a, t.n AS b, t.ty AS c, t.fmt AS d, CAST(t.age AS STRING) AS e, CAST(t.born AS STRING) AS f,
       CAST(coalesce(c.ncol, 0) AS STRING) AS g, CAST(coalesce(rd.reads, 0) AS STRING) AS h, CAST(coalesce(wr.writes, 0) AS STRING) AS i
FROM t LEFT JOIN c ON c.s = t.s AND c.n = t.n
LEFT JOIN rd ON rd.f = concat('{cat}.', t.s, '.', t.n)
LEFT JOIN wr ON wr.f = concat('{cat}.', t.s, '.', t.n)
UNION ALL
SELECT 'F', src, tgt, '', '', CAST(age AS STRING), '0', '0', CAST(c AS STRING), '0' FROM fl"""


def rd(*p):
    return open(os.path.join(HERE, *p), encoding="utf-8").read()


def run_sql(profile, warehouse, q):
    body = {"warehouse_id": warehouse, "statement": q, "wait_timeout": "50s", "format": "JSON_ARRAY", "disposition": "INLINE"}
    import tempfile
    fd, tmp = tempfile.mkstemp(suffix=".json"); os.write(fd, json.dumps(body).encode()); os.close(fd)
    out = subprocess.run(["databricks", "api", "post", "/api/2.0/sql/statements", "-p", profile, "--json", "@" + tmp],
                         capture_output=True, text=True)
    d = json.loads(out.stdout)
    if d.get("status", {}).get("state") != "SUCCEEDED":
        raise SystemExit("snapshot query failed: " + json.dumps(d.get("status"))[:400])
    return d["result"].get("data_array", [])


def page_code(catalog, snapshot_rows, taken):
    js = rd("city", "city.js").replace("'pb_demo.'", json.dumps(catalog + ".")).replace("<code>pb_demo</code>", catalog)
    js = js.replace("R.createElement('code',null,'pb_demo')", "R.createElement('code',null," + json.dumps(catalog) + ")")
    snap = "var CITY_SNAPSHOT=" + json.dumps({"taken": taken, "rows": snapshot_rows}, separators=(",", ":")) + ";\n"
    body = rd("warship", "kit.js") + "\n" + rd("warship", "pages.js") + "\n" + rd("wonders", "common.js") + "\n" + snap + js
    return ("/** @custom-page-source jsx */\n"
            "var THREE=(function(){var module={exports:{}},exports=module.exports,define=undefined;\n"
            + rd("vendor", "three-r187.iife.min.js") +
            "\n;return THREE;})();\nvar DBX_LOGO_PATH='" + DBX_LOGO_PATH + "';\n" + body +
            "\nmodule.exports.default=function App(){return R.createElement(Shell,{page:LakehouseCityPage});};\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True); ap.add_argument("--warehouse", required=True)
    ap.add_argument("--catalog", default="pb_demo"); ap.add_argument("--parent-path")
    ap.add_argument("--name", default="Du Bois Custom-Viz Gallery V-i — Lakehouse City (live Unity Catalog)")
    ap.add_argument("--emit-js")
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_\-]+", a.catalog):
        raise SystemExit("catalog name must be a plain identifier")
    q = CITY_SQL.format(cat=a.catalog)
    rows = run_sql(a.profile, a.warehouse, q)
    taken = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    print(f"snapshot: {len(rows)} rows")
    code = page_code(a.catalog, rows, taken)
    if a.emit_js:
        os.makedirs(a.emit_js, exist_ok=True)
        open(os.path.join(a.emit_js, "vi_city.js"), "w").write(code)
        print("wrote vi_city.js", len(code) // 1024, "KB")
        return
    from deploy_custom_page import custom_page_widget, deploy
    datasets = [{"name": "ds_city", "displayName": "Lakehouse City — catalog metadata + lineage", "queryLines": [q]}]
    pages = [{"name": "city", "displayName": "Lakehouse City",
              "widgets": [custom_page_widget("w_city", code, [{"alias": "city", "datasetId": "ds_city"}], required_modules=[], w=12, h=30)]}]
    did, url = deploy(a.name, pages, a.profile, a.warehouse, a.parent_path, publish=True, datasets=datasets)
    print("DASHBOARD_ID", did); print("PUBLISHED_URL", url)


if __name__ == "__main__":
    main()

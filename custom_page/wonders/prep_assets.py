#!/usr/bin/env python3
"""Prepare the inlined assets for Gallery V-h (three.js Wonders).

Writes custom_page/wonders/assets/*.js, each defining one global:
  WONDER_SPLATS  — base64(gzip) packed Gaussian splats of Met Open Access objects (CC0)
  WONDER_GEO     — land rings + country borders (Natural Earth via world-atlas, public domain)
                   + top airports/routes from OpenFlights (ODbL, attribution in-page)

Inputs (fetch once; see wonders/SOURCES.md):
  --splats DIR   containing <object_id>.ply from huggingface.co/datasets/cfahlgren1/met-splats-ply
  --meta FILE    meta_360.json from the same dataset
  --airports / --routes   OpenFlights airports.dat / routes.dat
"""
import argparse, base64, csv, gzip, json, math, os, struct
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PLUG = os.path.join(HERE, "..", "plugins")
OBJECTS = [253592, 22860, 12019, 60676]   # Caracalla, Lion sallet, Victory, Amber double vase


def read_ply(path):
    raw = open(path, "rb").read()
    end = raw.index(b"end_header\n") + len(b"end_header\n")
    head = raw[:end].decode()
    n = int([l for l in head.splitlines() if l.startswith("element vertex")][0].split()[-1])
    props = [l.split()[-1] for l in head.splitlines() if l.startswith("property")]
    rec = struct.Struct("<" + "f" * len(props))
    out = []
    for i in range(n):
        out.append(dict(zip(props, rec.unpack_from(raw, end + i * rec.size))))
    return out


def pack_splats(rows):
    """17 bytes/splat: pos 3×u16 (bbox-normalised), rgba 4×u8, log-scale 3×u8, quat 4×i8."""
    sig = lambda x: 1 / (1 + math.exp(-x))
    rows = [r for r in rows if sig(r["opacity"]) > 0.03]
    xs = [r["x"] for r in rows]; ys = [r["y"] for r in rows]; zs = [r["z"] for r in rows]
    lo = [min(xs), min(ys), min(zs)]; hi = [max(xs), max(ys), max(zs)]
    ls = [r[k] for r in rows for k in ("scale_0", "scale_1", "scale_2")]
    smin, smax = max(min(ls), -12.0), min(max(ls), 2.0)
    # sort by opacity desc so a truncated prefix still looks right
    rows.sort(key=lambda r: -r["opacity"])
    buf = bytearray()
    q16 = lambda v, a, b: int(round((v - a) / (b - a + 1e-9) * 65535))
    q8 = lambda v: max(0, min(255, int(round(v * 255))))
    for r in rows:
        buf += struct.pack("<HHH", q16(r["x"], lo[0], hi[0]), q16(r["y"], lo[1], hi[1]), q16(r["z"], lo[2], hi[2]))
        c = [0.5 + 0.28209479 * r["f_dc_%d" % k] for k in range(3)]
        buf += bytes([q8(c[0]), q8(c[1]), q8(c[2]), q8(sig(r["opacity"]))])
        for k in range(3):
            s = min(max(r["scale_%d" % k], smin), smax)
            buf += bytes([int(round((s - smin) / (smax - smin) * 255))])
        q = [r["rot_%d" % k] for k in range(4)]
        m = math.sqrt(sum(v * v for v in q)) or 1
        buf += struct.pack("<bbbb", *[max(-127, min(127, int(round(v / m * 127)))) for v in q])
    return {"n": len(rows), "lo": lo, "hi": hi, "smin": smin, "smax": smax,
            "b64": base64.b64encode(gzip.compress(bytes(buf), 9)).decode()}


def topo_rings(topo, obj_name, mesh=False):
    tr = topo.get("transform")
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0; pts = []
        for p in arc:
            if tr:
                x += p[0]; y += p[1]
                pts.append((x * tr["scale"][0] + tr["translate"][0], y * tr["scale"][1] + tr["translate"][1]))
            else:
                pts.append(tuple(p))
        arcs.append(pts)

    def arc_pts(i):
        return arcs[i] if i >= 0 else arcs[~i][::-1]

    def ring(idx):
        out = []
        for i in idx:
            a = arc_pts(i)
            out.extend(a if not out else a[1:])
        return out

    obj = topo["objects"][obj_name]
    geoms = obj["geometries"] if obj["type"] == "GeometryCollection" else [obj]
    if mesh:   # every arc once (borders + coasts)
        return [a for a in arcs]
    rings = []
    for g in geoms:
        if g["type"] == "Polygon":
            rings += [ring(r) for r in g["arcs"]]
        elif g["type"] == "MultiPolygon":
            for poly in g["arcs"]:
                rings += [ring(r) for r in poly]
    return rings


def enc_rings(rings, step=0.1):
    """Flat int arrays of lon/lat*10, delta-free (small enough at 110m)."""
    return [[int(round(c / step)) for p in r for c in p] for r in rings if len(r) > 2]


def geo(airports_path, routes_path):
    land = topo_rings(json.load(open(os.path.join(PLUG, "land-110m.json"))), "land")
    ctop = json.load(open(os.path.join(PLUG, "countries-110m.json")))
    borders = topo_rings(ctop, "countries", mesh=True)
    ap = {}
    for row in csv.reader(open(airports_path, encoding="utf-8")):
        try:
            if row[4] and row[4] != "\\N":
                ap[row[4]] = (row[1], row[2], row[3], float(row[6]), float(row[7]))
        except (ValueError, IndexError):
            pass
    pairs = Counter(); deg = Counter()
    for row in csv.reader(open(routes_path, encoding="utf-8")):
        if len(row) < 5 or row[2] not in ap or row[4] not in ap or row[2] == row[4]:
            continue
        a, b = sorted((row[2], row[4]))
        pairs[(a, b)] += 1; deg[row[2]] += 1; deg[row[4]] += 1
    hubs = [k for k, _ in deg.most_common(900)]
    hubset = set(hubs[:160])
    top = [(p, c) for p, c in pairs.most_common() if p[0] in hubset and p[1] in hubset]
    # spread: keep long-haul variety — at most 9 routes per airport, 520 total
    per = Counter(); routes = []
    for (a, b), c in top:
        if per[a] >= 9 or per[b] >= 9:
            continue
        routes.append([a, b, c]); per[a] += 1; per[b] += 1
        if len(routes) >= 520:
            break
    used = sorted(set([r[0] for r in routes] + [r[1] for r in routes]) | set(hubs))
    idx = {k: i for i, k in enumerate(used)}
    airports = [[k, ap[k][1], round(ap[k][3], 2), round(ap[k][4], 2), deg[k]] for k in used]
    return {"land": enc_rings(land), "borders": enc_rings(borders),
            "airports": airports, "routes": [[idx[a], idx[b], c] for a, b, c in routes]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--splats", required=True); ap.add_argument("--meta", required=True)
    ap.add_argument("--airports", required=True); ap.add_argument("--routes", required=True)
    a = ap.parse_args()
    out = os.path.join(HERE, "assets"); os.makedirs(out, exist_ok=True)
    meta = {m["object_id"]: m for m in json.load(open(a.meta))}
    objs = []
    for oid in OBJECTS:
        m = meta[oid]; p = pack_splats(read_ply(os.path.join(a.splats, f"{oid}.ply")))
        p.update({"id": oid, "title": m["title"].replace("<i>", "").replace("</i>", ""), "date": m["object_date"] or "",
                  "medium": m["medium"] or "", "dept": m["department"], "culture": m["culture"] or "",
                  "url": m["met_url"]})
        objs.append(p); print("splat", oid, p["n"], len(p["b64"]) // 1024, "KB b64")
    open(os.path.join(out, "splats.js"), "w").write("var WONDER_SPLATS=" + json.dumps(objs, separators=(",", ":")) + ";\n")
    g = geo(a.airports, a.routes)
    s = json.dumps(g, separators=(",", ":"))
    open(os.path.join(out, "geo.js"), "w").write("var WONDER_GEO=" + s + ";\n")
    print("geo", len(s) // 1024, "KB;", len(g["airports"]), "airports", len(g["routes"]), "routes")


if __name__ == "__main__":
    main()

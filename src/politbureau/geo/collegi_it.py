"""Italia: mapa dels 49 col.legis plurinominals de la Camera i el vot del 2022
en cadascun (11/12/2026).

La llei electoral del 2026 manté els col.legis plurinominals del D.Lgs.
177/2020, els mateixos on es va votar el 2022, i en treu els uninominals. Aixi
que el resultat del 2022 de cada col.legi serveix de base per projectar-hi la
mitjana d'avui, com el mapa de regions (subnational.py), i la pagina hi pot
dibuixar els escons de cada col.legi (systems.stab_districts).

Es fa UNA vegada en local i el resultat va al repositori (web/it/):
  collegi.json       contorns, en el mateix marc que regioni.json
  collegi-2022.json  % de cada partit per col.legi, vots valids i total

Fonts (baixades el 11/12/2026, a data/raw/it/):
  contorns: ISTAT, «Basi geografiche dei collegi elettorali» (shapefile, UTM 32N),
            CC BY 4.0. https://www.istat.it/notizia/le-basi-geografiche-dei-nuovi-collegi-elettorali-2/
  vots:     Ministero dell'Interno (Eligendo), via ondata, camera-italia-plurinominale.csv
            https://github.com/ondata/elezioni-politiche-2022

Us: python -m politbureau.geo.collegi_it
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import yaml

from .. import parties
from .seccions import _dbf, _shp, utm_to_lonlat
from .subnational import ROOT, SPECS, _path, _projector

RAW = ROOT / "data" / "raw" / "it"
SHP = (RAW / "istat" / "Collegi_Elettorali_BasiGeografiche" / "CAMERA_CollegiPLURINOMINALI_2020"
       / "CAMERA_CollegiPLURINOMINALI_2020")
VOTES = RAW / "ondata" / "camera-italia-plurinominale.csv"
CFG = ROOT / "config" / "collegi_it.yaml"
OUT = ROOT / "web" / "it"
SOURCE = "Ministero dell'Interno (Eligendo), via ondata; contorns: ISTAT (CC BY 4.0)"


def config() -> dict:
    return yaml.safe_load(CFG.read_text(encoding="utf-8"))


def _ring_area(pts):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])) / 2


def _inside(pt, pts):
    x, y = pt
    hit = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def _anchor(rings):
    """Punt on van els escons: el centre de l'anell mes gran o, si cau fora
    (col.legis en forma de mitja lluna), el punt de dins mes allunyat de la
    vora d'una graella."""
    big = max(rings, key=lambda r: abs(_ring_area(r)))
    a = _ring_area(big) or 1
    cx = sum((x0 + x1) * (x0 * y1 - x1 * y0) for (x0, y0), (x1, y1) in zip(big, big[1:] + big[:1])) / (6 * a)
    cy = sum((y0 + y1) * (x0 * y1 - x1 * y0) for (x0, y0), (x1, y1) in zip(big, big[1:] + big[:1])) / (6 * a)

    def margin(p):
        return min(math.dist(p, q) for q in big[::max(1, len(big) // 400)])
    if _inside((cx, cy), big) and margin((cx, cy)) > 12:
        return round(cx, 1), round(cy, 1)
    xs, ys = [p[0] for p in big], [p[1] for p in big]
    best, step = None, max(2.0, (max(xs) - min(xs)) / 30)
    y = min(ys)
    while y <= max(ys):
        x = min(xs)
        while x <= max(xs):
            if _inside((x, y), big):
                m = margin((x, y)) - 0.15 * math.dist((x, y), (cx, cy))
                if best is None or m > best[0]:
                    best = (m, x, y)
            x += step
        y += step
    return (round(best[1], 1), round(best[2], 1)) if best else (round(cx, 1), round(cy, 1))


def geometry(cfg: dict) -> dict:
    rows = _dbf(Path(str(SHP) + ".dbf").read_bytes())
    shapes = _shp(Path(str(SHP) + ".shp").read_bytes())
    xy, height = _projector(SPECS["IT"]["bbox"])
    names = {}
    for c in cfg["circoscrizioni"]:
        for k, col in enumerate(c["collegi"], start=1):
            names[col["istat"]] = (c["name"] if len(c["collegi"]) == 1 else f"{c['name']} – P{k:02d}",
                                   c["mid"])
    names[cfg["taa"]["istat"]] = ("Trentino-Alto Adige/Südtirol", cfg["taa"]["mid"])
    names[cfg["aosta"]["istat"]] = ("Valle d'Aosta/Vallée d'Aoste", 27)
    out = {}
    for row, shape in zip(rows, shapes):
        code = row["CP20_COD"]
        if code not in names:
            raise ValueError(f"col.legi de l'ISTAT que no es a config/collegi_it.yaml: {code}")
        lonlat = [[utm_to_lonlat(e, n, zone=32) for e, n in ring] for ring in shape]
        proj = [[xy(lon, lat) for lon, lat in ring] for ring in lonlat]
        x, y = _anchor(proj)
        name, mid = names[code]
        out[code] = {"n": name, "c": mid, "d": _path(lonlat, xy, 1.6), "x": x, "y": y}
    missing = set(names) - set(out)
    if missing:
        raise ValueError(f"col.legis sense contorn: {sorted(missing)}")
    return {"w": 1000, "h": height, "dep": out}


def baseline(cfg: dict) -> dict:
    """{col.legi: {partit: %}} del 2022 (Camera, part plurinominal)."""
    to_istat = {}
    for c in cfg["circoscrizioni"]:
        for k, col in enumerate(c["collegi"], start=1):
            to_istat[f"{c['mid']:02d}-{c['mid']:02d}{k}"] = col["istat"]
    t = cfg["taa"]
    to_istat[f"{t['mid']:02d}-{t['mid']:02d}1"] = t["istat"]
    votes, national, unknown = {}, {}, set()
    with VOTES.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            code = to_istat.get(row["CR_CP"])
            if not code:
                raise ValueError(f"col.legi d'ondata sense correspondencia: {row['CR_CP']}")
            party, known = parties.resolve(row["desc_lis"], "IT")
            if not party:
                continue
            if not known:
                unknown.add(row["desc_lis"])
            n = int(row["voti"])
            bucket = votes.setdefault(code, {})
            bucket[party] = bucket.get(party, 0) + n
            national[party] = national.get(party, 0) + n
    if set(votes) != set(to_istat.values()):
        raise ValueError(f"falten col.legis: {sorted(set(to_istat.values()) - set(votes))}")
    valid = {c: sum(v.values()) for c, v in votes.items()}
    total = sum(national.values())
    return {"election": "politiche-2022", "source": SOURCE,
            "national": {p: round(100 * n / total, 3) for p, n in national.items()},
            "dep": {c: {p: round(100 * n / valid[c], 3) for p, n in v.items()} for c, v in votes.items()},
            "valid": valid, "unknown": sorted(unknown)}


def build():
    cfg = config()
    for c in cfg["circoscrizioni"]:
        for key in ("s314", "s384"):
            got = sum(col[key] for col in c["collegi"])
            want = c["seats"] - c["premium"] if key == "s314" else c["seats"]
            if got != want:
                raise ValueError(f"{c['name']}: els col.legis sumen {got} ({key}) i n'hi toquen {want}")
    sums = {k: sum(c[k] for c in cfg["circoscrizioni"]) for k in ("seats", "premium")}
    if sums["seats"] != cfg["total"] or sums["premium"] != cfg["premium"]:
        raise ValueError(f"totals de la taula 4 incorrectes: {sums}")
    OUT.mkdir(parents=True, exist_ok=True)
    geo = geometry(cfg)
    (OUT / "collegi.json").write_text(json.dumps(geo, separators=(",", ":"), ensure_ascii=False),
                                      encoding="utf-8")
    base = baseline(cfg)
    (OUT / "collegi-2022.json").write_text(json.dumps(base, separators=(",", ":"), ensure_ascii=False),
                                           encoding="utf-8")
    return len(geo["dep"]), len(base["dep"]), base["unknown"]


if __name__ == "__main__":
    print(build())

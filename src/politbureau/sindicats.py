"""Eleccions sindicals a Catalunya (09/12/2026): representants elegits per central.

Font: Idescat, Anuari estadistic de Catalunya, taula 15320 ("Eleccions
sindicals. Estatut dels treballadors. Representants elegits. Per centrals
sindicals. Comarques i Aran, i provincies"), que fa el Departament d'Empresa i
Treball (Observatori del Treball i Model Productiu). Dades a 31 de desembre de
cada any: els representants vigents aquell dia, elegits en els quatre anys
anteriors (cada empresa vota quan li toca). Nomes personal amb l'Estatut dels
treballadors: el funcionariat (EBEP) no hi es.

L'Idescat no la dona per l'API de taules, aixi que es llegeix la taula HTML de
cada any (una peticio per any, amb pausa). Condicions d'us de l'Idescat:
citar-ne l'origen amb enllac i no modificar les dades; la pagina en mostra les
xifres tal qual i els percentatges calculats a partir d'elles.

Per a tot Espanya no hi ha cap serie oficial oberta per sindicat: el Ministeri
de Treball no la publica (09/12/2026).

Ampliat (09/12/2026) amb totes les dades obertes que hi ha per sectors i regions:

- Catalunya, funcionaris (Idescat, taula 15321): mateixa forma que la 15320.
- Illes Balears (Govern de les Illes Balears, catàleg de dades obertes, CC BY):
  una fila per acta i sindicat, amb la CNAE del centre i el conveni. Aqui
  se'n sumen els representants per sindicat, per seccio de la CNAE-2009 i per
  conveni (agregacio propia).
- Navarra (Govern de Navarra, datosabiertos.navarra.es, CC BY 4.0): eleccions a
  l'Administracio de la Comunitat Foral (2015, 2019, 2023), per ambit
  (salut, docents, policia...). Les columnes TECN/ESPE (col·legis del personal
  laboral) se sumen al seu ambit.

La resta de comunitats no publiquen aquestes dades amb llicencia oberta
(la Generalitat Valenciana les dona en Excel pero el seu avis legal en prohibeix
la reproduccio sense permis) o nomes en PDF.

    PYTHONPATH=src py -m politbureau.sindicats             # totes les fonts
    PYTHONPATH=src py -m politbureau.sindicats balears     # nomes una
"""
from __future__ import annotations

import datetime as dt
import json
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "data" / "sindicats"
OUT = DIR / "catalunya.json"
URL = "https://www.idescat.cat/indicadors/?id=aec&n=15320"
URL_FUNC = "https://www.idescat.cat/indicadors/?id=aec&n=15321"
OUT_FUNC = DIR / "catalunya_funcionaris.json"
FIRST_YEAR = 1999
HEADERS = {"User-Agent": "politbureau/0.1 (projecte educatiu)"}
PROVINCES = ("Barcelona", "Girona", "Lleida", "Tarragona")


def _num(text):
    """'4.459' -> 4459; '..' (dada confidencial) o buit -> None."""
    t = text.strip()
    if not t or t.startswith(".."):
        return None
    t = t.replace(".", "").replace(",", ".")
    try:
        return int(float(t))
    except ValueError:
        return None


def parse(html):
    """{"year", "cols", "rows": [{name, kind, elected, values: {col: n}}], "updated"}."""
    soup = BeautifulSoup(html, "lxml")
    cap = " ".join(c.get_text(" ", strip=True) for c in soup.find_all("caption"))
    years = re.findall(r"\b((?:19|20)\d{2})\b", cap)
    table = soup.find("table")
    trs = table.find_all("tr")
    head = [c.get_text(" ", strip=True) for c in trs[0].find_all(["th", "td"])]
    # [buit, "Elegits", CCOO, UGT, ...]. Fins a l'any 2000 i escaig la USOC
    # s'hi diu USO: es la mateixa central.
    # A la taula de funcionaris el CSIF s'hi diu "CSI-CSIF" fins al 2014 o aixi.
    cols = [{"USO": "USOC", "CSI-CSIF": "CSIF"}.get(c, c) for c in head[2:]]
    rows = []
    for tr in trs[1:]:
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
        if len(cells) != len(head) or cells[0].startswith(("Font", "Nota", "(")):
            continue
        name = cells[0]
        kind = ("total" if name == "Catalunya" else
                "province" if name in PROVINCES else "comarca")
        rows.append({"name": name, "kind": kind, "elected": _num(cells[1]),
                     "values": {c: _num(v) for c, v in zip(cols, cells[2:])}})
    text = soup.get_text(" ", strip=True)
    m = re.search(r"Darrera actualització: ([^.]+)\.", text)
    return {"year": int(years[-1]) if years else None, "cols": cols, "rows": rows,
            "updated": m.group(1).strip() if m else None}


def fetch_all(session=None, last=None, url=URL):
    session = session or requests.Session()
    last = last or dt.date.today().year
    out = {}
    for year in range(FIRST_YEAR, last + 1):
        resp = session.get(f"{url}&t={year}00", headers=HEADERS, timeout=60)
        resp.raise_for_status()
        got = parse(resp.text)
        time.sleep(1.0)
        # Un any que encara no hi es torna la taula de l'ultim any publicat.
        if got["year"] != year or not got["rows"]:
            continue
        out[str(year)] = got
    return out


def _write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")


def _catalunya(url, out, table, what):
    years = fetch_all(url=url)
    if not years:
        raise SystemExit(f"{what}: cap any llegit, no es desa res")
    _write(out, {"source": f"Idescat, Anuari estadístic de Catalunya (taula {table}). "
                           "Departament d'Empresa i Treball, Observatori del Treball i Model Productiu.",
                 "url": url, "retrieved": dt.date.today().isoformat(), "years": years})
    print(f"{what}: {len(years)} anys ({min(years)}-{max(years)}) -> {out}")


# --- Illes Balears ---------------------------------------------------------
IB_URL = "https://intranet.caib.es/opendatacataleg/dataset/a55afbf9-08fa-411a-bece-e564c7ef80fb"
IB_API = "https://intranet.caib.es/opendatacataleg/api/3/action/"
IB_PACKAGE = "a55afbf9-08fa-411a-bece-e564c7ef80fb"
IB_RESOURCE = "5427868c-41af-4fb4-87cf-94f183fa95ed"
OUT_IB = DIR / "balears.json"

# CNAE-2009: divisio (dos digits) -> seccio.
_CNAE = [(1, 3, "A"), (5, 9, "B"), (10, 33, "C"), (35, 35, "D"), (36, 39, "E"), (41, 43, "F"),
         (45, 47, "G"), (49, 53, "H"), (55, 56, "I"), (58, 63, "J"), (64, 66, "K"), (68, 68, "L"),
         (69, 75, "M"), (77, 82, "N"), (84, 84, "O"), (85, 85, "P"), (86, 88, "Q"), (90, 93, "R"),
         (94, 96, "S"), (97, 98, "T"), (99, 99, "U")]


def cnae_section(code):
    """'5510' -> 'I'; '110' (zeros de davant perduts) -> 'A'; buit -> None."""
    c = re.sub(r"\D", "", str(code or ""))
    if not c:
        return None
    div = int(c.zfill(4)[:2])
    return next((s for lo, hi, s in _CNAE if lo <= div <= hi), None)


def _ib_records(session):
    out, offset = [], 0
    while True:
        r = session.get(IB_API + "datastore_search", headers=HEADERS, timeout=120,
                        params={"resource_id": IB_RESOURCE, "limit": 5000, "offset": offset})
        r.raise_for_status()
        res = r.json()["result"]
        out += res["records"]
        offset += len(res["records"])
        if not res["records"] or offset >= res["total"]:
            return out


def fetch_balears(session=None):
    session = session or requests.Session()
    meta = session.get(IB_API + "package_show", params={"id": IB_PACKAGE},
                       headers=HEADERS, timeout=60).json()["result"]
    recs = _ib_records(session)
    unions, by_union, by_section, by_conv, by_proc, no_cnae, actes = {}, {}, {}, {}, {}, 0, set()
    for r in recs:
        # Alguna fila no porta sigles: s'hi posa el nom sencer del sindicat.
        sig = (r.get("Sigles") or r.get("Nom del sindicat") or "").strip()
        proc = (r.get("Proces electoral") or "").strip()
        if not sig or not proc:      # la darrera fila del fitxer es el total general
            continue
        n = int(str(r.get("Total") or "0").replace(".", "").replace(",", ""))
        unions.setdefault(sig, (r.get("Nom del sindicat") or "").strip())
        by_union[sig] = by_union.get(sig, 0) + n
        by_proc.setdefault(proc, {})
        by_proc[proc][sig] = by_proc[proc].get(sig, 0) + n
        sec = cnae_section(r.get("Codi CNAE"))
        if sec is None:
            no_cnae += n
        else:
            d = by_section.setdefault(sec, {})
            d[sig] = d.get(sig, 0) + n
        conv = (r.get("Conveni") or "").strip()
        if conv:
            d = by_conv.setdefault(conv, {})
            d[sig] = d.get(sig, 0) + n
        actes.add((proc, r.get("Numero d'acta")))
    convs = sorted(by_conv.items(), key=lambda kv: -sum(kv[1].values()))
    return {"source": "Govern de les Illes Balears, catàleg de dades obertes: "
                      "«Eleccions Sindicals Centres de Treball Illes Balears»",
            "url": IB_URL, "license": meta.get("license_title") or meta.get("license_id"),
            "file_updated": (meta.get("metadata_modified") or "")[:10],
            "retrieved": dt.date.today().isoformat(), "acts": len(actes),
            "unions": unions, "by_union": by_union, "by_process": by_proc,
            "by_section": by_section, "no_cnae": no_cnae,
            "by_agreement": [{"name": k, "by_union": v} for k, v in convs[:25]],
            "agreements": len(convs)}


# --- Navarra ---------------------------------------------------------------
NA_URL = "https://datosabiertos.navarra.es/dataset/elecciones-sindicales"
NA_API = "https://datosabiertos.navarra.es/api/3/action/"
NA_PACKAGE = "93053ab5-0802-4193-9aef-d74d85dd0d70"
OUT_NA = DIR / "navarra.json"
# Mateix ambit amb sigles diferents segons l'any.
NA_ALIAS = {"INDJ": "IND", "INSPL": "ISPLN", "HTN": "HFN", "P.FORAL": "PF", "ANAP": "ANADAP"}


def _na_area(col):
    base = re.sub(r"\s*\(.*\)$", "", col).strip()
    return NA_ALIAS.get(base, base)


def _na_int(v):
    if v in (None, ""):
        return 0
    try:
        return int(str(v).replace(".", ""))
    except ValueError:
        return None


def fetch_navarra(session=None):
    session = session or requests.Session()
    meta = session.get(NA_API + "package_show", params={"id": NA_PACKAGE},
                       headers=HEADERS, timeout=60).json()["result"]
    years = {}
    for res in meta["resources"]:
        m = re.search(r"(20\d\d)", res["name"])
        if not m or not res.get("datastore_active"):
            continue
        r = session.get(NA_API + "datastore_search", headers=HEADERS, timeout=60,
                        params={"resource_id": res["id"], "limit": 1000})
        r.raise_for_status()
        recs = r.json()["result"]["records"]
        fields = [k for k in recs[0] if k not in ("_id", "TIPO RESULTADOS", "DESCRIPCION", "GRUPO", "TOTAL")]
        areas = list(dict.fromkeys(_na_area(f) for f in fields))
        out = {"areas": areas, "reps": {}, "votes": {}, "census": {}}
        for rec in recs:
            kind = (rec.get("TIPO RESULTADOS") or "")[:1]
            grp = (rec.get("GRUPO") or "").strip().lower()      # funcionarios / laborales
            desc = (rec.get("DESCRIPCION") or "").strip()
            per_area = {}
            for f in fields:
                v = _na_int(rec.get(f))
                if v:
                    per_area[_na_area(f)] = per_area.get(_na_area(f), 0) + v
            if kind in ("2", "3"):
                key = "votes" if kind == "2" else "reps"
                out[key].setdefault(grp, {})[desc] = {"total": _na_int(rec.get("TOTAL")),
                                                     "areas": per_area}
            elif kind == "1" and desc in ("Electores", "Nº votantes"):
                out["census"].setdefault(grp, {})["electors" if desc == "Electores" else "voters"] = \
                    _na_int(rec.get("TOTAL"))
        years[m.group(1)] = out
        time.sleep(0.5)
    return {"source": "Gobierno de Navarra, datos abiertos: «Elecciones Sindicales» "
                      "(Administración de la Comunidad Foral de Navarra)",
            "url": NA_URL, "license": meta.get("license_title"),
            "retrieved": dt.date.today().isoformat(), "years": years}


def main(argv=None):
    import sys
    which = set((argv if argv is not None else sys.argv[1:]) or
                ["catalunya", "funcionaris", "balears", "navarra"])
    if "catalunya" in which:
        _catalunya(URL, OUT, 15320, "catalunya")
    if "funcionaris" in which:
        _catalunya(URL_FUNC, OUT_FUNC, 15321, "funcionaris")
    if "balears" in which:
        ib = fetch_balears()
        _write(OUT_IB, ib)
        print(f"balears: {sum(ib['by_union'].values())} representants, {ib['acts']} actes -> {OUT_IB}")
    if "navarra" in which:
        na = fetch_navarra()
        _write(OUT_NA, na)
        print(f"navarra: {sorted(na['years'])} -> {OUT_NA}")


def load(name="catalunya"):
    try:
        return json.loads((DIR / f"{name}.json").read_text(encoding="utf-8"))
    except OSError:
        return {}


if __name__ == "__main__":
    main()

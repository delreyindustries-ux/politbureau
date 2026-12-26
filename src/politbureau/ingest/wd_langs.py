"""Etiquetes de Wikidata (CC0) en frances, angles i italia per a les dades que fins
ara nomes es baixaven en castella i catala (fase 2 de les traduccions, 26/12/2026).

Completa, sense tocar el castella ni el catala:
- config/country_names.json: el nom de cada pais (per codi ISO 3166-1 numeric, P299);
- config/mps_world.json: el nom de cada grup i la fitxa de cada diputat (descripcio,
  lloc de naixement, estudis, professions i article de la Viquipedia);
- config/historic_world.json: el nom dels partits de la taula historica.

Es fa amb l'API de Wikidata (`wbgetentities`, 50 elements per peticio) i, per als
paisos, amb una consulta SPARQL. Per refrescar-ho: `py -m politbureau.ingest.wd_langs`.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
LANGS = ("fr", "en", "it")
WD = "https://www.wikidata.org/w/api.php"
SPARQL = "https://query.wikidata.org/sparql"
UA = {"User-Agent": "politbureau (politbureau.es)"}


def _get(session, params):
    for i in range(6):
        r = session.get(WD, params={**params, "format": "json", "formatversion": 2},
                        headers=UA, timeout=60)
        if r.status_code == 200 and r.text.startswith("{"):
            time.sleep(0.3)
            return r.json()
        time.sleep(5 * (i + 1))
    r.raise_for_status()
    return {}


def entities(session, ids, props):
    out = {}
    ids = sorted({i for i in ids if i})
    for i in range(0, len(ids), 50):
        j = _get(session, {"action": "wbgetentities", "ids": "|".join(ids[i:i + 50]), "props": props,
                           "languages": "|".join(LANGS),
                           "sitefilter": "|".join(f"{l}wiki" for l in LANGS)})
        out.update(j.get("entities") or {})
    return out


def _label(e, lang):
    return ((e or {}).get("labels") or {}).get(lang, {}).get("value")


def _claims(e, prop):
    out = []
    for c in ((e or {}).get("claims") or {}).get(prop, []):
        if c.get("rank") == "deprecated":
            continue
        v = ((c.get("mainsnak") or {}).get("datavalue") or {}).get("value")
        if isinstance(v, dict) and v.get("id"):
            out.append(v["id"])
    return out


def countries(session):
    path = ROOT / "config" / "country_names.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    q = """SELECT ?num ?fr ?en ?it WHERE {
  ?c wdt:P299 ?num . ?c wdt:P31/wdt:P279* wd:Q6256 .
  OPTIONAL { ?c rdfs:label ?fr . FILTER(LANG(?fr) = "fr") }
  OPTIONAL { ?c rdfs:label ?en . FILTER(LANG(?en) = "en") }
  OPTIONAL { ?c rdfs:label ?it . FILTER(LANG(?it) = "it") }
}"""
    r = session.post(SPARQL, data={"query": q, "format": "json"},
                     headers={**UA, "Accept": "application/sparql-results+json"}, timeout=180)
    r.raise_for_status()
    got = {}
    for b in r.json()["results"]["bindings"]:
        got.setdefault(b["num"]["value"].zfill(3), {l: (b.get(l) or {}).get("value") for l in LANGS})
    # Els codis que no son estats sobirans a Wikidata (territoris): sense el filtre.
    missing = [c for c in data if c not in got]
    if missing:
        vals = " ".join(f'"{c}"' for c in missing)
        q2 = q.replace("?c wdt:P31/wdt:P279* wd:Q6256 .", f"VALUES ?num {{ {vals} }}")
        r = session.post(SPARQL, data={"query": q2, "format": "json"},
                         headers={**UA, "Accept": "application/sparql-results+json"}, timeout=180)
        r.raise_for_status()
        for b in r.json()["results"]["bindings"]:
            got.setdefault(b["num"]["value"].zfill(3), {l: (b.get(l) or {}).get("value") for l in LANGS})
    # Els paisos europeus del globus van per codi alfa-2 (P297), i dos territoris
    # sense codi ISO, amb el nom de la Viquipedia de cada llengua.
    two = [c for c in data if c not in got and len(c) == 2]
    if two:
        vals = " ".join(f'"{c}"' for c in two)
        q3 = q.replace("?c wdt:P299 ?num . ?c wdt:P31/wdt:P279* wd:Q6256 .",
                       f"VALUES ?num {{ {vals} }} ?c wdt:P297 ?num .")
        r = session.post(SPARQL, data={"query": q3, "format": "json"},
                         headers={**UA, "Accept": "application/sparql-results+json"}, timeout=180)
        r.raise_for_status()
        for b in r.json()["results"]["bindings"]:
            got.setdefault(b["num"]["value"], {l: (b.get(l) or {}).get("value") for l in LANGS})
    got.setdefault("N. Cyprus", {"fr": "Chypre du Nord", "en": "Northern Cyprus", "it": "Cipro del Nord"})
    got.setdefault("Somaliland", {"fr": "Somaliland", "en": "Somaliland", "it": "Somaliland"})
    n = 0
    for code, names in data.items():
        for l in LANGS:
            v = (got.get(code) or {}).get(l)
            if v:
                names[l] = v
                n += 1
    path.write_text(json.dumps(data, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8", newline="\n")
    return n, [c for c in data if not all(data[c].get(l) for l in LANGS)]


def mps(session):
    path = ROOT / "config" / "mps_world.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    groups = [g for c in data["countries"].values() for g in c["groups"]]
    members = [m for g in groups for m in g["members"]]
    gl = entities(session, [g.get("qid") for g in groups], "labels")
    people = entities(session, [m["qid"] for m in members], "descriptions|claims|sitelinks")
    refs = set()
    for e in people.values():
        for p in ("P19", "P69", "P106"):
            refs.update(_claims(e, p))
    rl = entities(session, refs, "labels")
    for g in groups:
        for l in LANGS:
            g[l] = _label(gl.get(g.get("qid")), l) or g.get("ca")
    for m in members:
        e = people.get(m["qid"]) or {}
        for l in LANGS:
            d = {}
            desc = ((e.get("descriptions") or {}).get(l) or {}).get("value")
            if desc:
                d["desc"] = desc
            place = next((_label(rl.get(q), l) for q in _claims(e, "P19") if _label(rl.get(q), l)), None)
            if place:
                d["place"] = place
            wiki = ((e.get("sitelinks") or {}).get(f"{l}wiki") or {}).get("title")
            if wiki:
                d["wiki"] = wiki
            for k, p in (("studies", "P69"), ("jobs", "P106")):
                vals = sorted({_label(rl.get(q), l) for q in _claims(e, p)} - {None})[:4]
                if vals:
                    d[k] = vals
            born = ((m.get("bio") or {}).get("ca") or (m.get("bio") or {}).get("es") or {}).get("born")
            if born:
                d["born"] = born
            m.setdefault("bio", {})[l] = d
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return len(groups), len(members)


def historic(session):
    path = ROOT / "config" / "historic_world.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    names = [x for c in data["names"].values() for x in c.values()]
    got = entities(session, [x.get("qid") for x in names], "labels")
    for x in names:
        for l in LANGS:
            v = _label(got.get(x.get("qid")), l)
            if v:
                x[l] = v
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return len(names)


def run():
    s = requests.Session()
    print("paisos:", countries(s), flush=True)
    print("diputats:", mps(s), flush=True)
    print("historic:", historic(s), flush=True)


if __name__ == "__main__":
    run()

"""Resultats historics de les eleccions legislatives de cada pais (26/11/2026,
demanat per l'Alfonso: "adapta totes les dades que puguis d'Espanya a altres
paisos").

Com la pagina d'historia d'Espanya, pero amb el que hi ha a l'abast amb
llicencia clara:
  * quines eleccions: Wikidata (CC0), eleccions legislatives (Q1076105) des
    del 2000 amb article a la Viquipedia anglesa (results.elections);
  * el resultat: el quadre resum (infobox) de cada article (Viquipedia, CC BY-SA
    4.0): partit, % de vot, escons, participacio (results.infobox).
Nomes els partits que surten al quadre resum (els principals). Si els escons no
sumen la cambra, es desen igualment el vot i la participacio, sense escons.

Es desa a config/historic_world.json (va al repositori: no canvia gaire i la
publicacio no depen de la Viquipedia). `politbureau historic-mon`.
"""
from __future__ import annotations

import datetime as dt
import re
import time
import json
from pathlib import Path

from . import results

ROOT = Path(__file__).resolve().parents[1].parent
OUT = ROOT / "config" / "historic_world.json"
SINCE = "2000-01-01"


def run(only: set[str] | None = None, resume: bool = False) -> dict:
    ours = results.our_countries() - results.EXCLUDED
    if only:
        ours &= only
    chambers = results._chamber_totals()
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"countries": {}}
    data.setdefault("countries", {})
    if not only:
        done = set(data["countries"]) if resume else set()
        ours -= done
    els = [e for e in results.elections(SINCE) if e["kind"] == "leg" and e["iso"] in ours]
    by = {}
    for e in sorted(els, key=lambda e: e["date"]):
        by.setdefault(e["iso"], []).append(e)
    # Wikidata no les te totes (Dinamarca, Paisos Baixos...): es completen seguint
    # "eleccio anterior" del quadre resum, des de l'article de la propera eleccio
    # (el de les enquestes) i des de la darrera que dona Wikidata.
    for iso in sorted(ours):
        starts = [e["page"].replace(" ", "_") for e in _national(iso)]
        starts += [e["title"] for e in by.get(iso, [])[-1:]]
        have = {e["title"] for e in by.get(iso, [])}
        extra = _chain(starts, have)
        if extra:
            print(f"  {iso}: +{len(extra)} eleccions per la cadena d'anteriors", flush=True)
            by[iso] = sorted(by.get(iso, []) + extra, key=lambda e: e["date"])
    print(f"  {len(els)} eleccions de {len(by)} paisos", flush=True)
    for iso, lst in sorted(by.items()):
        rows = []
        seen = set()
        for e in lst:
            if e["title"] in seen:
                continue
            seen.add(e["title"])
            print(f"    {iso} {e['date']} {e['title'][:60]}", flush=True)
            box = None
            for attempt in range(3):
                try:
                    box = results.infobox(e["title"], "leg")
                    break
                except Exception:                      # noqa: BLE001  (xarxa caiguda: espera i torna-hi)
                    time.sleep(30 * (attempt + 1))
            if not box or not box["rows"]:
                continue
            total = box["seats_total"] or chambers.get(iso)
            got = sum(r["seats"] or 0 for r in box["rows"])
            seats_ok = bool(total) and 0.85 * total <= got <= 1.02 * total
            turnout = box.get("turnout")
            if turnout is not None and not 10 <= turnout <= 100:
                turnout = None                     # a vegades el quadre porta els vots, no el %
            rows.append({"date": e["date"], "title": e["title"], "turnout": turnout,
                         "seats_total": total if seats_ok else None,
                         "parties": [{"name": r["name"], "pct": r["pct"], "seats": r["seats"] if seats_ok else None}
                                     for r in box["rows"] if r["pct"] is not None or r["seats"]]})
        if rows:
            data["countries"][iso] = rows
            print(f"  {iso}: {len(rows)} eleccions ({rows[0]['date'][:4]}-{rows[-1]['date'][:4]})", flush=True)
            OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")   # desa a cada pais
    data["built"] = dt.date.today().isoformat()
    data["source"] = "Wikidata (CC0) i quadres resum de la Viquipèdia anglesa (CC BY-SA 4.0)"
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return data


def _national(iso: str) -> list[dict]:
    from .ingest.runner import load_config
    return [e for e in load_config()["elections"]
            if e.get("country") == iso and e.get("pub") and results.world_entry(e)
            and e.get("scope", "national") == "national" and e.get("page")]


def _chain(starts: list[str], have: set[str], limit: int = 12) -> list[dict]:
    """Eleccions anteriors (des del 2000) que no son a `have`, seguint previous_election."""
    out, seen = [], set(have)
    for t in starts:
        for _ in range(limit):
            try:
                prev = results.previous_election(t)
            except Exception:                          # noqa: BLE001
                break
            if not prev:
                break
            try:
                box = results.infobox(prev, "leg")
            except Exception:                          # noqa: BLE001
                box = None
            date = (box or {}).get("date")
            m = re.match(r"(\d{4})", prev)
            year = date[:4] if date else (m.group(1) if m else None)
            if not year or year < SINCE[:4]:
                break
            if (prev not in seen and date and "presidential" not in prev.lower()
                    and not results._NOT_MAIN.search(prev.replace("_", " "))):
                out.append({"title": prev, "date": date, "kind": "leg"})
            seen.add(prev)
            t = prev
    return out


def clean(rows: list[dict]) -> list[dict]:
    """Treu el que no es pot ensenyar amb seguretat:
      * la participacio fora del 10-100 % (alguns quadres hi porten els vots);
      * les eleccions on els partits sumen mes del 102 % (quadres amb coalicions
        i partits alhora, o dues cambres: Argentina);
      * les eleccions on algun dels tres primers no te %;
      * dues entrades amb la mateixa data (dos articles de la mateixa eleccio)."""
    out, seen = [], set()
    for r in sorted(rows, key=lambda r: (r["date"], len(r["title"]))):   # el titol curt es l'article de l'eleccio
        if r["date"] in seen:
            continue
        ps = list(r["parties"])
        # Dinamarca: al final del quadre hi ha els partits de les Feroe i Groenlandia
        # (1 esco cadascun) amb el % del seu territori. Fora, si nomes aixi quadra.
        while ps and sum(p["pct"] or 0 for p in ps) > 102 and ps[-1]["seats"] in (1, 2):
            ps.pop()
        r = {**r, "parties": ps}
        if any("=" in p["name"] or " | " in p["name"] for p in ps):
            continue                                   # quadre mal llegit (parametres en una sola linia)
        if not ps or sum(p["pct"] or 0 for p in ps) > 102 or any(p["pct"] is None for p in ps[:3]):
            continue
        t = r.get("turnout")
        seen.add(r["date"])
        out.append({**r, "turnout": t if t is not None and 10 <= t <= 100 else None})
    return out


# Paisos on el quadre resum de la Viquipedia no es pot llegir com a "partit i %"
# (1/12/2026). Se'n guarden les dates (serveixen a lasterror.py), pero la taula
# no es publica.
UNRELIABLE = results.UNRELIABLE_BOX


def load() -> dict:
    try:
        d = json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    d["countries"] = {iso: c for iso, rows in (d.get("countries") or {}).items()
                      if iso not in UNRELIABLE and (c := clean(rows))}
    return d


def dates(iso: str) -> list[str]:
    """Dates de les eleccions legislatives conegudes d'un pais, tambe dels de
    UNRELIABLE i de les que clean() descarta: la data si que es bona."""
    try:
        d = json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return sorted({r["date"][:10] for r in (d.get("countries") or {}).get(iso) or [] if r.get("date")})


# ------------------------------------------------------------------ noms
# Els quadres de la Viquipedia anglesa porten el nom en angles ("Social
# Democratic Party of Germany") i de vegades un partit canvia de nom entre
# eleccions ("The Left" / "Die Linke"). Cada nom es busca com a titol d'article
# (amb redireccions) per saber-ne l'element de Wikidata; d'alla surten el nom en
# catala i castella, la sigla i el color. Nomes s'accepta si l'element es del
# mateix pais (P17) o, si no en te, si es un partit, una coalicio o una llista.
# Si el titol es una desambiguacio o no hi ha article, el nom es queda en angles.

_KINDS = ("political party", "alliance", "coalition", "electoral list", "front", "bloc", "parliamentary group")


_CNAMES: dict = {}


def _country_en(iso: str) -> str | None:
    """Nom angles del pais com el fa servir la Viquipedia ("Germany", "Ireland")."""
    if not _CNAMES:
        for b in results._sparql("""SELECT ?iso ?t WHERE { ?c wdt:P297 ?iso ; wdt:P31 wd:Q6256 .
  ?a schema:about ?c ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?t }"""):
            _CNAMES[b["iso"]["value"]] = b["t"]["value"]
    return _CNAMES.get(iso)


def _lookup(session, titles: list[str]) -> dict:
    """{titol demanat: element de Wikidata}, seguint redireccions i saltant desambiguacions."""
    from .ingest.wikipedia import _throttled_get
    found = {}
    for i in range(0, len(titles), 50):
        batch = titles[i:i + 50]
        r = _throttled_get(session, {"action": "query", "titles": "|".join(batch), "redirects": 1,
                                     "prop": "pageprops", "ppprop": "wikibase_item|disambiguation",
                                     "format": "json", "formatversion": 2}, tries=6)
        q = r.json().get("query") or {}
        back = {}
        for m in (q.get("normalized") or []) + (q.get("redirects") or []):
            back[m["to"]] = back.get(m["from"], m["from"])
        for page in q.get("pages") or []:
            pp = page.get("pageprops") or {}
            if page.get("missing") or "disambiguation" in pp or not pp.get("wikibase_item"):
                continue
            src = page["title"]
            seen = set()
            while src in back and src not in seen:
                seen.add(src)
                src = back[src]
            found[src] = pp["wikibase_item"]
    return found


def _by_alias(iso: str, todo: list[str]) -> dict:
    if not todo:
        return {}
    cq = [b["c"]["value"].rsplit("/", 1)[1] for b in results._sparql(f'SELECT ?c WHERE {{ ?c wdt:P297 "{iso}" }}')]
    cq += {"NL": ["Q55"]}.get(iso, [])     # els Paisos Baixos "constituents", dins el Regne
    lit = " ".join(json.dumps(n) + "@en" for n in todo)
    cands: dict = {}
    for b in results._sparql(f"""SELECT DISTINCT ?n ?x ?kl ?ca ?es ?short ?color WHERE {{
  VALUES ?n {{ {lit} }}
  VALUES ?c {{ {" ".join("wd:" + c for c in cq)} }}
  ?x rdfs:label|skos:altLabel ?n .
  ?x wdt:P17 ?c ; wdt:P31 ?k .
  ?k rdfs:label ?kl . FILTER(LANG(?kl) = "en")
  OPTIONAL {{ ?x rdfs:label ?ca . FILTER(LANG(?ca) = "ca") }}
  OPTIONAL {{ ?x rdfs:label ?es . FILTER(LANG(?es) = "es") }}
  OPTIONAL {{ ?x wdt:P1813 ?short . FILTER(LANG(?short) IN ("en", "mul", "")) }}
  OPTIONAL {{ ?x wdt:P465 ?color }}
}}"""):
        kl = b["kl"]["value"].lower()
        if not any(k in kl for k in _KINDS) or "wikimedia" in kl:
            continue
        n = b["n"]["value"]
        q = b["x"]["value"].rsplit("/", 1)[1]
        cands.setdefault(n, {}).setdefault(q, {
            "qid": q, "ca": (b.get("ca") or {}).get("value"), "es": (b.get("es") or {}).get("value"),
            "short": (b.get("short") or {}).get("value"),
            "color": ("#" + b["color"]["value"]) if b.get("color") else None})
    return {n: next(iter(c.values())) for n, c in cands.items() if len(c) == 1}


def names(only: set[str] | None = None) -> dict:
    import requests
    raw = json.loads(OUT.read_text(encoding="utf-8"))
    session = requests.Session()
    table = raw.setdefault("names", {})
    for iso, rows in sorted((raw.get("countries") or {}).items()):
        if only and iso not in only:
            continue
        todo = sorted({p["name"] for r in clean(rows) for p in r["parties"]})
        direct = _lookup(session, todo)
        # Segon intent, amb el pais al titol: "Labour Party (Ireland)". Serveix per
        # als ambigus i per als que el primer intent porta on no toca.
        cname = _country_en(iso) or ""
        variants = [v for v in dict.fromkeys([cname, cname.removeprefix("Republic of "),
                                              cname.removeprefix("The "), {"GB": "UK"}.get(iso, "")]) if v]
        suffixed = {}
        for v in variants:
            alt = {f"{n} ({v})": n for n in todo if n not in suffixed and "(" not in n}
            if alt:
                for t, q in _lookup(session, list(alt)).items():
                    if t in alt:                       # la Viquipedia pot haver retocat el titol
                        suffixed[alt[t]] = q
        found = {**direct}
        for n, q in suffixed.items():
            found.setdefault(n, q)
        qids = sorted(set(direct.values()) | set(suffixed.values()))
        info = {}
        for i in range(0, len(qids), 80):
            vals = " ".join(f"wd:{x}" for x in qids[i:i + 80])
            for b in results._sparql(f"""SELECT ?x ?ca ?es ?short ?color ?iso ?kindL WHERE {{
  VALUES ?x {{ {vals} }}
  OPTIONAL {{ ?x rdfs:label ?ca . FILTER(LANG(?ca) = "ca") }}
  OPTIONAL {{ ?x rdfs:label ?es . FILTER(LANG(?es) = "es") }}
  OPTIONAL {{ ?x wdt:P1813 ?short . FILTER(LANG(?short) IN ("en", "mul", "")) }}
  OPTIONAL {{ ?x wdt:P465 ?color }}
  OPTIONAL {{ ?x wdt:P17 ?c . ?c wdt:P297|(wdt:P17/wdt:P297) ?iso }}   # Paisos Baixos: Q55 no te codi, el Regne si
  OPTIONAL {{ ?x wdt:P31 ?k . ?k rdfs:label ?kindL . FILTER(LANG(?kindL) = "en") }}
}}"""):
                x = b["x"]["value"].rsplit("/", 1)[1]
                d = info.setdefault(x, {"isos": set(), "kinds": set()})
                for k in ("ca", "es", "short", "color"):
                    if b.get(k) and not d.get(k):
                        d[k] = b[k]["value"]
                if b.get("iso"):
                    d["isos"].add(b["iso"]["value"])
                if b.get("kindL"):
                    d["kinds"].add(b["kindL"]["value"].lower())
            time.sleep(1)
        def good(qid, strict):
            d = info.get(qid)
            if not d or not any(w in k for k in d["kinds"] for w in _KINDS)                     or any("wikimedia" in k for k in d["kinds"]):
                return None
            if d["isos"]:
                return d if iso in d["isos"] else None
            return None if strict else d                # sense pais: nomes si s'ha trobat amb el pais al titol
        out = {}
        for name in todo:
            hit = None
            for qid, strict in ((direct.get(name), True), (suffixed.get(name), False)):
                if qid and (d := good(qid, strict)):
                    hit = (qid, d)
                    break
            if not hit:
                continue
            qid, d = hit
            out[name] = {"qid": qid, "ca": d.get("ca"), "es": d.get("es"), "short": d.get("short"),
                         "color": ("#" + d["color"]) if d.get("color") else None}
        # Tercer intent: el nom angles com a etiqueta o alies d'un partit del pais
        # ("Green Left" es l'alies del Partit Popular Socialista danes). Nomes si
        # n'hi ha un de sol.
        for name, hit in _by_alias(iso, [n for n in todo if n not in out]).items():
            out[name] = hit
        table[iso] = out
        print(f"  {iso}: {len(out)} de {len(todo)} noms amb element de Wikidata", flush=True)
        OUT.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
    return raw

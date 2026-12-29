"""Genera el lloc public estatic a dist/.

Per que estatic: son 8.202 territoris x 2 idiomes = mes de setze mil pagines que
canvien un cop al dia. Servir-les amb Python voldria dir pagar un servidor
engegat les vint-i-quatre hores per repetir sempre la mateixa resposta. Generades
un cop i servides per un CDN gratuit, el cost d'allotjament es zero i tot el que
entri per publicitat es benefici.

Les dades de cada territori van DINS del seu HTML, no en un JSON a part. Aixi la
pagina es llegeix sencera sense cap peticio addicional, que es el que necessita
un cercador per indexar-la: si el contingut arriba per JavaScript, Google el pot
veure tard i malament.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import unicodedata
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

from .. import census as censuslib
from .. import db, parties
from .. import renda as rendalib
from ..geo import fetch as geo
from ..geo import regions as georegions
from ..model import seats as seatlib
from . import i18n

ROOT = Path(__file__).resolve().parents[3]
WEB = ROOT / "web"
DIST = ROOT / "dist"
CONFIG = ROOT / "config" / "site.yaml"

ELECTION = "es-general"
RESULT_CONGRES = ROOT / "config" / "resultat-29n-congres.yaml"


def official_congress():
    """Escons oficials del 29N per circumscripcio (config/resultat-29n-congres.yaml)
    mentre la web mostra el resultat (pages.result_anchor: eleccio feta i cap
    enquesta posterior); si no, None (2/12/2026). Amb les llistes tancades del
    BOE, els escons de cada partit donen els noms dels electes."""
    from .pages import result_anchor
    if not result_anchor():
        return None
    return seats_29n()


def seats_29n():
    """Escons oficials del 29N per circumscripcio (config/resultat-29n-congres.yaml),
    tant si la web mostra el resultat com si ja torna a fer l'estimacio; None
    si no hi ha el fitxer."""
    if not RESULT_CONGRES.exists():
        return None
    d = yaml.safe_load(RESULT_CONGRES.read_text(encoding="utf-8")) or {}
    circ = d.get("circumscripcions") or {}
    return {"seats": {code: {p: int(n) for p, n in (v.get("partits") or {}).items()}
                      for code, v in circ.items()},
            "meta": {"provisional": bool(d.get("provisional")), "source": d.get("source"),
                     "retrieved": str(d.get("retrieved") or "")}}


BASELINE = "congreso-2023"
# El darrer resultat real (29/12/2026): les generals del 29N, municipi a municipi
# (vm29n.py, recompte provisional), en lloc de les del 23J. Si el fitxer no hi
# es, la web torna al 2023.
from .. import vm29n as _vm29n                     # noqa: E402
LATEST_29N = _vm29n.available()
BASELINE_YEAR = "2026" if LATEST_29N else "2023"
OLD_LABEL = {"es": "las elecciones generales del 23 de julio de 2023",
             "ca": "les eleccions generals del 23 de juliol del 2023"}
BASELINE_LABEL = ({"es": "las elecciones generales del 29 de noviembre de 2026",
                   "ca": "les eleccions generals del 29 de novembre del 2026"} if LATEST_29N else
                  OLD_LABEL)

LEVEL_NAME = {
    "municipality": {"es": "municipio", "ca": "municipi"},
    "province": {"es": "provincia", "ca": "província"},
    "region": {"es": "comunidad autónoma", "ca": "comunitat autònoma"},
}

# El nivell amb el seu article, perque "en el provincia de Murcia" no s'aguanta.
# El genere no es dedueix del codi: cal declarar-lo.
LEVEL_IN = {
    "municipality": {"es": "en el municipio de", "ca": "al municipi de"},
    "province": {"es": "en la provincia de", "ca": "a la província de"},
    "region": {"es": "en la comunidad de", "ca": "a la comunitat de"},
}


# ------------------------------------------------------------------ utilitats

def url_slug(text: str) -> str:
    """'L'Hospitalet de Llobregat' -> 'l-hospitalet-de-llobregat'."""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.replace("'", "-").replace("’", "-").replace("/", "-")
    text = re.sub(r"[^A-Za-z0-9]+", "-", text)
    return re.sub(r"-{2,}", "-", text).strip("-").lower() or "x"


def pct(x, decimals: int = 1) -> str:
    """Percentatge amb coma decimal, que es la correcta en castella i catala."""
    if x is None:
        return "—"
    from . import i18n                    # el punt decimal, en angles (25/12/2026)
    return i18n.num(x, decimals) + "%"


def thousands(n) -> str:
    """Separador de milers a l'espanyola: 1.234.567."""
    if n is None:
        return "—"
    from . import i18n                    # 1,234,567 en angles; 1 234 567 en frances
    return f"{int(n):,}".replace(",", i18n.thousands_sep())


def load_config() -> dict:
    with CONFIG.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


# --------------------------------------------------------------- dades crues

def gather(conn) -> dict:
    """Llegeix la base de dades una sola vegada i ho deixa tot a la memoria.

    Fer una consulta per pagina serien centenars de milers de consultes; llegir
    les quatre taules senceres son uns segons i dos-cents megues de RAM.
    """
    names = {lv: geo.names("ES", lv) for lv in ("municipality", "province", "region")}
    table = georegions.table()

    real: dict = {}
    meta: dict = {}
    for r in conn.execute(
            """SELECT level, code, name, party, votes, valid_votes, census
               FROM election_result WHERE election = ?""", (BASELINE,)):
        key = (r["level"], r["code"])
        real.setdefault(key, {})[r["party"]] = r["votes"]
        if key not in meta:
            meta[key] = {"name": r["name"], "valid_votes": r["valid_votes"],
                         "census": r["census"]}

    proj: dict = {}
    for r in conn.execute(
            "SELECT level, code, party, share FROM projection WHERE election_id = ?",
            (ELECTION,)):
        proj.setdefault((r["level"], r["code"]), {})[r["party"]] = r["share"]

    # Dues magnituds: la del 2023 (per a la capa real) i la del decret del 2026
    # (per a l'estimacio). Nomes canvien Madrid (38) i Cadis (8).
    magnitude_real = {r["code"]: r["seats"] for r in conn.execute(
        "SELECT code, seats FROM constituency WHERE election = ? AND level = 'province'",
        (BASELINE,))}
    from ..build import magnitudes_for
    magnitude = magnitudes_for(conn, ELECTION, BASELINE)
    seats_real: dict = {}
    for r in conn.execute(
            """SELECT code, party, seats FROM constituency_result
               WHERE election = ? AND seats > 0""", (BASELINE,)):
        seats_real.setdefault(r["code"], {})[r["party"]] = r["seats"]
    seats_proj: dict = {}
    for r in conn.execute(
            """SELECT code, party, seats FROM seat_projection
               WHERE election_id = ? AND level = 'province'""", (ELECTION,)):
        seats_proj.setdefault(r["code"], {})[r["party"]] = r["seats"]
    # Despres del 29N: els escons de cada provincia son els oficials.
    official = official_congress()
    if official:
        seats_proj = official["seats"]

    deputies: dict = {}
    for r in conn.execute(
            """SELECT province, party, position, name, elected FROM deputy
               WHERE election = ? ORDER BY province, party, position""", (BASELINE,)):
        deputies.setdefault(r["province"], []).append(dict(r))

    # Llistes proclamades per al 29N (BOE 03/11/2026): qui ocupa cada escó.
    from ..ingest import candidatures
    lists = candidatures.lists()

    # El 29N com a resultat real (29/12/2026): vots de cada territori, escons
    # oficials de cada provincia i els diputats que en surten (llistes tancades:
    # els n primers de cada llista). L'estimacio de les properes generals es
    # compara amb aixo. Sense escons oficials, els diputats es queden els del 23J.
    # El simulador i la guia del sistema electoral es fan amb el 23J: la
    # participacio, el cens i els sostres que hi expliquen son del 2023.
    y2023 = {"real": real, "meta": meta, "magnitude_real": magnitude_real,
             "seats_real": seats_real, "deputies": deputies}
    if LATEST_29N:
        real, meta = _real_29n(real, meta)
        magnitude_real = dict(magnitude)
        official29 = seats_29n()
        if official29:
            seats_real = official29["seats"]
            if lists:
                deputies = _deputies_29n(lists, seats_real)

    # Senat (09/11/2026): la projeccio de cada circumscripcio, amb noms.
    from .. import senate as senatelib
    try:
        senate = senatelib.view(conn)
    except Exception as exc:                       # noqa: BLE001
        print(f"     AVIS Senat: {type(exc).__name__}: {exc}")
        senate = None

    # Meses electorals (cens, participacio del 23J i estimacio per al 29N).
    # Sense el ZIP per meses d'Interior el lloc es genera igual, sense taula.
    from .. import mesas as mesalib
    try:
        mesas = mesalib.by_municipality(conn)
    except FileNotFoundError:
        mesas = {}

    return {"names": names, "region_of": table, "real": real, "meta": meta,
            "proj": proj, "magnitude": magnitude, "magnitude_real": magnitude_real,
            "seats_real": seats_real,
            "seats_proj": seats_proj, "deputies": deputies, "lists": lists, "mesas": mesas,
            "senate": senate, "official": official["meta"] if official else None,
            "y2023": y2023}


def as_2023(data: dict) -> dict:
    """Les dades amb el resultat real del 23J (simulador i guia), encara que la
    resta de la web ja parteixi del 29N."""
    return {**data, **(data.get("y2023") or {})}


def region_code(data, level, code):
    """Comunitat d'un territori, per als noms de partit propis d'una comunitat."""
    prov_region = data["region_of"]["province"]
    if level == "region":
        return code
    if level == "province":
        return prov_region.get(code)
    if level == "municipality":
        return prov_region.get(code[:2])
    return None


MINOR_CUT = 0.3     # per sota d'aixo la formacio va al bloc desplegable


def _real_29n(old_real: dict, old_meta: dict):
    """(real, meta) del 29N amb les mateixes claus que les del 23J; els noms
    dels territoris es queden els que ja hi havia. Un territori que no surt al
    fitxer del 29N (La Vansa i Fornols, 25909) es queda amb el 23J i ho diu
    (`year` a meta): sense dades no hi hauria pagina i els veins hi enllacen."""
    real: dict = {}
    meta: dict = {}
    for level in ("municipality", "province", "region", "national"):
        for code, unit in _vm29n.votes(level).items():
            key = (level, "ES" if level == "national" else code)
            real[key] = dict(unit["votes"])
            meta[key] = {"name": (old_meta.get(key) or {}).get("name"),
                         "valid_votes": unit["valid"], "census": unit["census"]}
    for key, votes in old_real.items():
        if key not in real:
            real[key] = votes
            meta[key] = {**(old_meta.get(key) or {}), "year": "2023"}
    return real, meta


def _deputies_29n(lists: dict, seats: dict) -> dict:
    """{provincia: [diputat...]} amb el format de la taula `deputy`: les
    llistes del 29N senceres, amb `elected` als n primers de cada partit."""
    out: dict = {}
    for prov, by_party in lists.items():
        won = seats.get(prov) or {}
        for party, members in by_party.items():
            for i, m in enumerate(members):
                out.setdefault(prov, []).append(
                    {"province": prov, "party": party, "position": m.get("position", i + 1),
                     "name": m["name"], "affiliation": m.get("affiliation") or "",
                     "elected": 1 if i < won.get(party, 0) else 0})
    return out


def area_rows(data, level, code):
    """Files de la taula: partit, vots reals, % real, % estimat i diferencia.

    Hi son TOTES les formacions que van rebre vots, tambe les que no van treure
    cap escó. Les que no arriben al `MINOR_CUT` es marquen amb `minor` perque la
    pagina les pugui posar en un bloc a part: la taula principal ha de ser
    llegible, pero amagar-les seria deixar fora la meitat de les candidatures.
    """
    real = data["real"].get((level, code), {})
    proj = data["proj"].get((level, code), {})
    valid = (data["meta"].get((level, code)) or {}).get("valid_votes") or 0
    seats_real = aggregate_seats(data, "seats_real", level, code)
    seats_now = aggregate_seats(data, "seats_proj", level, code)
    region = region_code(data, level, code)
    rows = []
    for party in set(real) | set(proj):
        votes = real.get(party)
        share = (votes * 100.0 / valid) if (votes and valid) else None
        now = proj.get(party)
        rows.append({**parties.meta(party, "ES", ELECTION, region), "votes": votes, "share": share,
                     "now": now,
                     "seats": seats_real.get(party, 0),
                     "seats_now": seats_now.get(party, 0),
                     "minor": (share or 0) < MINOR_CUT and (now or 0) < MINOR_CUT,
                     "delta": (now - share) if (now is not None and share is not None) else None})
    rows.sort(key=lambda r: -(r["now"] if r["now"] is not None else r["share"] or 0))
    return rows


MESA_PARTIES = 5    # columnes de partit a la taula de meses


_DISTRICT_NAMES = None


def district_names(muni: str) -> dict:
    """{numero: nom} dels districtes d'un municipi, nomes els comprovats
    (config/districtes.yaml). Buit a la resta: alla es queda el numero."""
    global _DISTRICT_NAMES
    if _DISTRICT_NAMES is None:
        path = ROOT / "config" / "districtes.yaml"
        _DISTRICT_NAMES = (yaml.safe_load(path.read_text(encoding="utf-8")) or {})             if path.exists() else {}
    return {str(k): v for k, v in (_DISTRICT_NAMES.get(muni) or {}).items()}


def district_table(data, code, rows):
    """Una fila per districte: electors del 29N, seccions, meses, renda per
    persona (INE 2023), participacio final del 23J i 1a forca estimada.
    Nomes als municipis amb mes d'un districte."""
    mesas = data.get("mesas", {}).get(code)
    if not mesas:
        return None
    names = district_names(code)
    region = region_code(data, "municipality", code)
    acc = {}
    for m in mesas:
        d = acc.setdefault(m["district"], {"c": 0, "c23": 0, "v": 0.0, "w": 0,
                                           "secs": set(), "n": 0, "p": {}})
        d["c"] += m["census_29"] or 0
        d["c23"] += m["census_23"]
        d["v"] += (m["final"] or 0) * m["census_23"] / 100.0
        d["w"] += m["cand"]
        d["secs"].add(m["section"][:3])
        d["n"] += 1
        for party, share in m["now"].items():
            d["p"][party] = d["p"].get(party, 0) + share * m["cand"]
    if len(acc) < 2:
        return None
    out = []
    for num, d in sorted(acc.items()):
        top = max(d["p"].items(), key=lambda kv: kv[1]) if d["p"] else None
        out.append({
            "num": num, "name": names.get(num),
            "census_29": d["c"], "sections": len(d["secs"]), "mesas": d["n"],
            "renda": rendalib.district(code, num),
            "final": d["v"] * 100.0 / d["c23"] if d["c23"] else None,
            "first": parties.meta(top[0], "ES", ELECTION, region) if top else None,
            "first_share": top[1] / d["w"] if top and d["w"] else None,
        })
    return out


def mesa_table(data, code, rows):
    """Taula de meses d'un municipi: els partits son els cinc primers de
    l'estimacio del municipi, en el mateix ordre que la taula principal."""
    mesas = data.get("mesas", {}).get(code)
    if not mesas:
        return None
    region = region_code(data, "municipality", code)
    cols = [r for r in rows if r["now"] is not None][:MESA_PARTIES]
    districts = {m["district"] for m in mesas}
    names = district_names(code)
    out = []
    for m in mesas:
        top = max(m["now"].items(), key=lambda kv: kv[1])[0] if m["now"] else None
        out.append({
            "district": m["district"] if len(districts) > 1 else None,
            "district_name": names.get(m["district"]),
            "section": m["section"], "mesa": m["mesa"],
            "census_29": m["census_29"], "census_23": m["census_23"],
            "t14": m["t14"], "t18": m["t18"], "final": m["final"],
            "shares": [m["now"].get(c["code"]) for c in cols],
            "first": parties.meta(top, "ES", ELECTION, region) if top else None,
        })
    return {"parties": cols, "rows": out, "districts": len(districts) > 1}


SECCIONS = ROOT / "data" / "seccions"
MAP_PARTIES = 8     # partits que es poden triar al mapa de seccions


def section_map(data, code, rows):
    """Dades del mapa de seccions d'un municipi, o None si no en te.

    Cada seccio suma les seves meses: electors del 29N, participacio del 23J
    ponderada pel cens de cada mesa, i estimacio de vot ponderada pels vots a
    candidatures de cada mesa. Els contorns son a data/seccions (geo/seccions.py)."""
    mesas = data.get("mesas", {}).get(code)
    if not mesas or not (SECCIONS / f"{code}.json").exists():
        return None
    region = region_code(data, "municipality", code)
    acc = {}
    for m in mesas:
        key = f"{m['district']}-{m['section'][:3]}"
        s = acc.setdefault(key, {"m": [], "c": 0, "c23": 0, "v": [0.0, 0.0, 0.0],
                                 "w": 0, "p": {},
                                 "r": rendalib.section(code, m["district"], m["section"])})
        s["m"].append(m["mesa"])
        s["c"] += m["census_29"] or 0
        s["c23"] += m["census_23"]
        for i, k in enumerate(("t14", "t18", "final")):
            s["v"][i] += (m[k] or 0) * m["census_23"] / 100.0
        s["w"] += m["cand"]
        for party, share in m["now"].items():
            s["p"][party] = s["p"].get(party, 0) + share * m["cand"]
    for s in acc.values():
        s["p"] = {p: v / s["w"] for p, v in s["p"].items()} if s["w"] else {}
    order = [r["code"] for r in rows if r["now"] is not None][:MAP_PARTIES]
    for s in acc.values():
        if s["p"]:
            first = max(s["p"].items(), key=lambda kv: kv[1])[0]
            if first not in order:
                order.append(first)
    sections = {}
    for key, s in acc.items():
        first = max(s["p"].items(), key=lambda kv: kv[1])[0] if s["p"] else None
        sections[key] = {
            "m": s["m"], "c": s["c"],
            "t": [round(v * 100.0 / s["c23"], 1) if s["c23"] else None for v in s["v"]],
            "s": [round(s["p"].get(p, 0), 1) for p in order],
            "f": order.index(first) if first else None,
            "r": s["r"],
        }
    return {"parties": [{k: v for k, v in parties.meta(p, "ES", ELECTION, region).items()}
                        for p in order],
            "sections": sections,
            "districts": district_names(code)}


def aggregate_seats(data, key, level, code):
    """Escons d'un territori: els de la provincia, o la suma de les seves.

    Un municipi no escull diputats, aixi que alla no hi ha res a sumar.
    """
    if level == "municipality":
        return {}
    out = {}
    for c in constituencies_of(data, level, code):
        for party, n in (data[key].get(c) or {}).items():
            out[party] = out.get(party, 0) + n
    return out


def unrepresented(rows, level, valid_votes):
    """Les formacions que van rebre vots i cap escó, amb el seu pes conjunt.

    Nomes te sentit alla on s'escullen diputats: la provincia, la comunitat
    (suma de les seves) i l'Estat. Un municipi no n'escull.
    """
    if level == "municipality":
        return None
    losers = [r for r in rows if not r["seats"] and r["votes"]]
    if not losers:
        return None
    votes = sum(r["votes"] for r in losers)
    return {
        "rows": sorted(losers, key=lambda r: -r["votes"]),
        "count": len(losers),
        "votes": votes,
        "share": (votes * 100.0 / valid_votes) if valid_votes else None,
    }


def lede_for(data, level, code, rows, lang):
    """La frase d'entrada, feta amb els numeros reals d'aquest territori.

    Es el que fa que cada pagina digui alguna cosa diferent: sense aixo, vuit mil
    pagines amb la mateixa redaccio i nomes la taula canviada son exactament el
    que Google penalitza com a contingut generat en massa.
    """
    name = (data["meta"].get((level, code)) or {}).get("name") \
        or data["names"][level].get(code) or code
    kind = LEVEL_IN[level][lang]
    # Uns quants noms oficials ja porten el tipus a dins ("Region de Murcia",
    # "Principado de Asturias", "Illes Balears"): repetir-lo davant donaria
    # "en la comunidad de Region de Murcia".
    if any(name.startswith(w) for w in ("Región", "Regió", "Comunidad", "Comunitat",
                                        "Ciudad", "Principado", "Illes", "País", "Pais")):
        kind = i18n.tr2(lang == "es", "en", "a")
    # El mes votat DE DEBO, no el primer de la taula: les files van ordenades per
    # l'estimacio d'avui, i confondre-ho fa que la frase digui que va guanyar un
    # partit que en realitat va quedar segon.
    with_real = [r for r in rows if r["share"] is not None]
    top = max(with_real, key=lambda r: r["share"]) if with_real else None
    now = rows[0] if rows and rows[0]["now"] is not None else None
    label = (OLD_LABEL if (data["meta"].get((level, code)) or {}).get("year") == "2023"
             else BASELINE_LABEL)
    # Cens de l'eleccio que ve (INE, CER + CERA) si ja s'ha publicat; si no, el del 2023.
    census = (censuslib.total(ELECTION, level, code)
              or (data["meta"].get((level, code)) or {}).get("census"))
    cens_now = censuslib.total(ELECTION, level, code) is not None
    # Despres del 29N (2/12/2026): l'estimacio d'avui ja no es la noticia. A les
    # provincies, els escons oficials del recompte; a la resta, cap estimacio.
    official = bool(data.get("official"))
    seats = None
    if official:
        now = None
        if level == "province":
            names = {r["code"]: r["name"] for r in rows}
            got = sorted(((p, n) for p, n in (data["seats_proj"].get(code) or {}).items() if n),
                         key=lambda x: (-x[1], x[0]))
            seats = (sum(n for _, n in got), [f"{names.get(p, p)} {n}" for p, n in got])

    def _list(items, conj):
        return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" {conj} " + items[-1]

    if lang == "es":
        parts = []
        if top:
            parts.append(f"En {label['es']}, {top['name']} fue la fuerza más "
                         f"votada {kind} {name}, con el "
                         f"{pct(top['share'])} de los votos válidos")
            if top["votes"]:
                parts[-1] += f" ({thousands(top['votes'])} votos)"
            parts[-1] += "."
        if now:
            if top and now["code"] == top["code"]:
                parts.append(f"La estimación de hoy le da un {pct(now['now'])}.")
            else:
                parts.append(f"Con las encuestas de hoy, la estimación sitúa por delante "
                             f"a {now['name']}, con un {pct(now['now'])}.")
        if seats and seats[1]:
            parts.append(f"El 29N eligió {seats[0]} diputados: {_list(seats[1], 'y')} "
                         f"(recuento provisional).")
        if census:
            parts.append((f"El 29N, {name} tenía {thousands(census)} electores." if (official or LATEST_29N)
                          else f"Para el 29N, {name} tiene {thousands(census)} electores.")
                         if cens_now else f"{name} tiene {thousands(census)} electores.")
        return " ".join(parts)

    parts = []
    if top:
        parts.append(f"A {label['ca']}, {top['name']} va ser la força més "
                     f"votada {kind} {name}, amb el "
                     f"{pct(top['share'])} dels vots vàlids")
        if top["votes"]:
            parts[-1] += f" ({thousands(top['votes'])} vots)"
        parts[-1] += "."
    if now:
        if top and now["code"] == top["code"]:
            parts.append(f"L'estimació d'avui li dona un {pct(now['now'])}.")
        else:
            parts.append(f"Amb les enquestes d'avui, l'estimació situa al davant "
                         f"{now['name']}, amb un {pct(now['now'])}.")
    if seats and seats[1]:
        parts.append(f"El 29N va escollir {seats[0]} diputats: {_list(seats[1], 'i')} "
                     f"(recompte provisional).")
    if census:
        parts.append((f"El 29N, {name} tenia {thousands(census)} electors." if (official or LATEST_29N)
                      else f"Per al 29N, {name} té {thousands(census)} electors.")
                     if cens_now else f"{name} té {thousands(census)} electors.")
    return " ".join(parts)


# ------------------------------------------------------------------- adreces

def build_urls(data):
    """{(nivell, codi): {idioma: url}} + els noms i les relacions de pertinenca.

    Les adreces son jerarquiques -- /es/municipio/almeria/abla/ -- perque siguin
    llegibles i perque el nom d'un municipi nomes es unic dins de la seva
    provincia: n'hi ha vint-i-un que es diuen "Villanueva de alguna cosa".
    """
    prov_region = data["region_of"]["province"]
    slugs = {"province": {}, "region": {}, "municipality": {}}
    for code, name in data["names"]["province"].items():
        slugs["province"][code] = url_slug(name)
    for code, name in data["names"]["region"].items():
        slugs["region"][code] = url_slug(name)

    used = {}
    for code, name in sorted(data["names"]["municipality"].items()):
        prov = slugs["province"].get(code[:2], code[:2])
        base = url_slug(name)
        key = (prov, base)
        if key in used:                    # no hauria de passar, pero mes val
            base = f"{base}-{code}"        # comprovar-ho que servir dues pagines iguals
        used[key] = code
        slugs["municipality"][code] = base

    urls = {}
    for lang in i18n.LANGS:
        for code in data["names"]["region"]:
            urls.setdefault(("region", code), _EsFallback())[lang] = \
                f"/{lang}/{i18n.path_for('region', lang)}/{slugs['region'][code]}/"
        for code in data["names"]["province"]:
            urls.setdefault(("province", code), _EsFallback())[lang] = \
                f"/{lang}/{i18n.path_for('province', lang)}/{slugs['province'][code]}/"
        for code in data["names"]["municipality"]:
            prov = slugs["province"].get(code[:2], code[:2])
            urls.setdefault(("municipality", code), _EsFallback())[lang] = \
                f"/{lang}/{i18n.path_for('municipality', lang)}/{prov}/{slugs['municipality'][code]}/"
    return urls, slugs, prov_region


class _EsFallback(dict):
    """Adreces d'una fitxa de territori per idioma. Les fitxes encara no es fan en
    frances, angles ni italia (fase 4b): des d'aquestes pagines, l'enllac porta a la
    versio en castella. Recorrer el diccionari (hreflang) nomes dona les que hi son."""
    def __missing__(self, lang):
        return self["es"]

    def get(self, lang, default=None):
        return self[lang] if lang in self or "es" in self else default


def dhondt_for(data, code):
    # Amb el resultat oficial no hi ha quocients: els vots del 29N per provincia
    # no hi son, i els de l'estimacio no donen els escons reals.
    if data.get("official"):
        return None
    shares = data["proj"].get(("province", code), {})
    mag = data["magnitude"].get(code)
    valid = (data["meta"].get(("province", code)) or {}).get("valid_votes")
    if not shares or not mag:
        return None
    table = seatlib.quotient_table(shares, mag)
    if not table["won"]:
        return None
    to_votes = lambda pts: int(round(pts * valid / 100)) if valid else 0   # noqa: E731
    region = region_code(data, "province", code)
    # Llistes tancades: l'escó k-esim d'un partit es per al numero k de la llista.
    lists = data.get("lists", {}).get(code, {})

    def who(party, k):
        names = lists.get(party) or []
        return names[k - 1] if 0 < k <= len(names) else None

    return {
        "cutoff": table["cutoff"],
        "won": [{**parties.meta(w["party"], "ES", ELECTION, region), "divisor": w["divisor"],
                 "quotient": w["quotient"], "who": who(w["party"], w["divisor"])}
                for w in table["won"]],
        "next": [{**parties.meta(n["party"], "ES", ELECTION, region), "divisor": n["divisor"],
                  "quotient": n["quotient"], "needed_votes": to_votes(n["needed"]),
                  "who": who(n["party"], n["divisor"])}
                 for n in table["next"][:3]],
        "named": bool(lists),
    }


def constituencies_of(data, level, code):
    """Quines circumscripcions cobreix aquest territori.

    El Congres s'escull per provincia. Una comunitat o l'Estat sencer no son
    circumscripcions: reparteixen els seus escons a cada provincia i despres se
    sumen. Fer-ho d'una altra manera (repartir els 350 escons de cop a escala
    estatal) donaria una cambra que no s'assembla a la real.
    """
    if level == "province":
        return [code] if code in data["magnitude"] else []
    prov_region = data["region_of"]["province"]
    if level == "region":
        return sorted(c for c in data["magnitude"] if prov_region.get(c) == code)
    if level == "national":
        return sorted(data["magnitude"])
    return []


def simulator_for(data, level, code):
    """Dades per al simulador de coalicions, a qualsevol nivell territorial.

    Va una entrada per circumscripcio amb la seva magnitud i els percentatges
    de cada capa: el navegador aplica la llei d'Hondt a cadascuna i suma. Aixi
    el simulador dona el mateix a la fitxa de Barcelona que a la de Catalunya o
    a la d'Espanya, i respon la pregunta que de debo importa a escala estatal:
    quants escons trauria una candidatura conjunta.

    Les dues capes hi son perque son dues preguntes diferents i totes dues
    legitimes: que hauria passat el 2023 (comprovable) i que passaria avui
    (estimacio).
    """
    codes = constituencies_of(data, level, code)
    if not codes:
        return None

    seen, cons = {}, []
    for c in codes:
        mag = data["magnitude"].get(c)
        real_votes = data["real"].get(("province", c), {})
        valid = (data["meta"].get(("province", c)) or {}).get("valid_votes") or 0
        now = data["proj"].get(("province", c), {})
        if not mag or not (real_votes or now):
            continue
        entry = {"code": c, "name": data["names"]["province"].get(c, c),
                 "magnitude": mag,
                 "magnitude_real": (data.get("magnitude_real") or {}).get(c, mag),
                 "valid": valid, "real": {}, "now": {}}
        for party, votes in real_votes.items():
            if valid and votes:
                entry["real"][party] = round(votes * 100.0 / valid, 3)
                seen[party] = True
        for party, share in now.items():
            if share:
                entry["now"][party] = round(share, 3)
                seen[party] = True
        cons.append(entry)

    if not cons or len(seen) < 2:
        return None

    # Quins partits es poden clicar. A escala estatal hi ha seixanta-dues
    # candidatures i una graella de seixanta-dos botons no la mira ningu. Es
    # deixen les que arriben al mig punt en alguna circumscripcio, que son les
    # que algu es plantejaria ajuntar. Les altres NO desapareixen del calcul:
    # segueixen als percentatges de cada circumscripcio i per tant al
    # denominador i al llindar del 3%. Nomes deixen de ser clicables.
    # Hi son totes les formacions classificades, per petites que siguin: si el
    # boto diu "tot a l'esquerra del PSOE" ha de voler dir TOT, i deixar-ne
    # fora Frente Obrero per petit canviava el resultat de dos escons sense
    # dir-ho enlloc. De les no classificades (codi provisional ?XXXX) nomes
    # s'hi posen les que arriben al mig punt en alguna circumscripcio, que si
    # no la graella estatal en te seixanta-dues i no la mira ningu.
    pickable = set()
    for con in cons:
        for layer in ("real", "now"):
            for party, share in con[layer].items():
                if parties.position(party, "ES") < 999 or share >= 0.5:
                    pickable.add(party)
    if len(pickable) < 2:
        pickable = set(seen)

    region = region_code(data, level, code)
    plist = [{"code": c, "name": parties.meta(c, "ES", ELECTION, region)["name"],
              "color": parties.meta(c, "ES", ELECTION)["color"],
              "pos": parties.position(c, "ES")} for c in pickable]
    plist.sort(key=lambda x: x["pos"])
    return {"level": level, "seats": sum(c["magnitude"] for c in cons),
            "constituencies": cons, "parties": plist,
            "psoe": parties.position("PSOE", "ES")}


def _fold_name(name):
    import unicodedata
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return " ".join(w for w in s.replace("-", " ").split() if w not in ("i", "y", "de", "del", "la"))


def senate_for(data, code):
    """Les circumscripcions del Senat d'una provincia (les illes, per separat)."""
    v = data.get("senate")
    if not v:
        return None
    consts = [c for c in v["constituencies"] if c["province"] == code]
    return consts or None


def deputies_for(data, code):
    """Qui va sortir el 2023 i qui entraria avui.

    Des del 09/11/2026 els noms de l'estimacio surten de les llistes
    proclamades per al 29N (BOE 03/11/2026), no de les del 2023: el numero k de
    cada llista ocupa l'escó k que el partit guanya a la provincia."""
    members = data["deputies"].get(code) or []
    lists = data.get("lists", {}).get(code, {})
    if not members and not lists:
        return None
    by_party = {}
    for m in members:
        by_party.setdefault(m["party"], []).append(m)

    region = region_code(data, "province", code)

    def row(m, party):
        info = parties.meta(party, "ES", ELECTION, region)
        return {"color": info["color"], "party_name": info["name"], "name": m["name"],
                "code": party, "position": m["position"],
                "affiliation": m.get("affiliation") or ""}

    real = [row(m, p) for p, ms in by_party.items() for m in ms if m["elected"]]
    real.sort(key=lambda d: (parties.position(d["code"], "ES"), d["position"]))
    proj_seats = data["seats_proj"].get(code, {})
    # Despres del 29N (29/12/2026) les llistes del BOE ja son les de l'eleccio
    # feta: per a les properes generals encara no n'hi ha cap de nova, i
    # l'estimacio fa servir les del 29N com abans feia servir les del 2023.
    new_lists = bool(lists) and not (LATEST_29N and data.get("y2023"))
    if new_lists:
        source = lists
    else:                                   # sense llistes noves: les de l'ultima eleccio
        source = by_party
    projected = [row(m, p) for p, ms in source.items() for m in ms[:proj_seats.get(p, 0)]]
    projected.sort(key=lambda d: (parties.position(d["code"], "ES"), d["position"]))

    real_names = {_fold_name(d["name"]) for d in real}
    for d in projected:
        d["repeats"] = _fold_name(d["name"]) in real_names
    proj_names = {_fold_name(d["name"]) for d in projected}
    changes = [(d, "in") for d in projected if _fold_name(d["name"]) not in real_names]
    changes += [(d, "out") for d in real if _fold_name(d["name"]) not in proj_names]
    changes.sort(key=lambda kv: (kv[1], parties.position(kv[0]["code"], "ES")))
    return {"real": real, "changes": changes, "projected": projected,
            "new_lists": new_lists, "official": bool(data.get("official"))}

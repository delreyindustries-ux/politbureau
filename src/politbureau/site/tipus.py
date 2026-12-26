"""Mapa, feus i participacio per a cada tipus d'eleccio (05/12/2026).

Fins ara les tres pestanyes d'Espanya (mapa, feus progressistes i participacio)
nomes parlaven de les generals. Ara cada una te tres versions, amb el mateix
selector a dalt de tot: Generals · Municipals · Autonomiques. Canviar
d'eleccio canvia les tres pestanyes alhora, i canviar de pestanya conserva
l'eleccio (la idea, no el contingut, ve de globalelectionsimulator.com).

  * Municipals: resultat del 28/05/2023 municipi a municipi (Ministeri de
    l'Interior, 04202305_MUNI.zip, ja al repositori) i l'estimacio del 2027 de
    municipals.prepare(). Feus: els municipis amb mes vot a l'esquerra el 2023.
    Participacio: la del 2023 a les 14 h, a les 18 h i final (fitxer 05).
  * Autonomiques: la darrera eleccio de cada comunitat (config/autonomiques.json,
    de Wikipedia, CC BY-SA 4.0): resultat per circumscripcio i participacio.
    L'estimacio d'avui surt de la mitjana d'enquestes de cada comunitat.
"""
from __future__ import annotations

import csv
import gzip
import json
from functools import lru_cache
from pathlib import Path

from .. import municipals, parties, participation
from . import i18n
from .build import DIST
from .render import render_page, write

ROOT = Path(__file__).resolve().parents[3]
AUTO = ROOT / "config" / "autonomiques.json"
LOCAL = ROOT / "config" / "participacio" / "es-local.csv"
LOCAL_REF = ROOT / "config" / "participacio" / "es-local-2023.json"
SIZE = 500

KINDS = ("general", "municipal", "autonomic")
SLUG = {"municipal": {"es": "municipales", "ca": "municipals"},
        "autonomic": {"es": "autonomicas", "ca": "autonomiques"}}
LABEL = {"general": {"es": "Generales", "ca": "Generals"},
         "municipal": {"es": "Municipales", "ca": "Municipals"},
         "autonomic": {"es": "Autonómicas", "ca": "Autonòmiques"}}
# Frances, angles i italia (fase 4).
for _k, _v in {"municipal": ("municipales", "local", "comunali"), "autonomic": ("regionales", "regional", "regionali")}.items():
    SLUG[_k].update(zip(("fr", "en", "it"), _v))
for _k, _v in {"general": ("Législatives", "General", "Politiche"), "municipal": ("Municipales", "Local", "Comunali"),
               "autonomic": ("Régionales", "Regional", "Regionali")}.items():
    LABEL[_k].update(zip(("fr", "en", "it"), _v))
TABS = ("map", "strongholds", "participation")
TAB_LABEL = {"map": {"es": "Mapa", "ca": "Mapa"},
             "strongholds": {"es": "Feudos progresistas", "ca": "Feus progressistes"},
             "participation": {"es": "Participación", "ca": "Participació"}}
for _k, _v in {"map": ("Carte", "Map", "Mappa"), "strongholds": ("Bastions progressistes", "Progressive strongholds", "Roccaforti progressiste"),
               "participation": ("Participation", "Turnout", "Affluenza")}.items():
    TAB_LABEL[_k].update(zip(("fr", "en", "it"), _v))

# Esquerra a les municipals: les families de municipals.family() que son el PSOE
# o a la seva esquerra (Sumar hi inclou Podemos, IU, Compromis, Mes Madrid...).
LEFT_FAM = {"PSOE", "SUMAR", "ERC", "EHB", "BNG", "CUP"}
# Esquerra a les autonomiques: el cataleg (posicio <= PSOE) mes les llistes que
# no hi tenen posicio.
LEFT_EXTRA = {"COMUNS", "MASMADRID", "MESPM", "?PORA", "?CXAST", "?UXE", "?IUMS", "?EQUO",
              "?PCPE", "?PCTE", "?WECANUNITEDL", "?IU", "?PODEM", "?MXME", "?MES"}
# Noms de les llistes que el cataleg no coneix.
AUTO_NAMES = {"?PORA": "Por Andalucía", "?CXAST": "Convocatoria por Asturias", "?UXE": "Unidas por Extremadura",
              "?PRC": "PRC", "?PR": "Partido Riojano", "?MCC": "MC Cartagena", "?CPM": "CpM",
              "?SOMOSMELILLA": "Somos Melilla", "?MOVEMENTFORD": "MDyC", "?CEUTAYA": "Ceuta Ya!",
              "?DO": "Democracia Ourensana", "?FORO": "Foro Asturias", "?SAUNIO": "Sa Unió",
              "?AHI": "AHI", "?ASG": "ASG", "MESPM": "Més per Mallorca", "?MXME": "Més per Menorca",
              "?MES": "Més per Mallorca", "COMUNS": "Comuns", "MASMADRID": "Más Madrid", "UPL": "UPL",
              "?WECANUNITEDL": "Contigo Navarra", "?IUMS": "IU-Movimiento Sumar", "?IU": "IU"}
REGION_NAMES = {"01": ("Andalucía", "Andalusia"), "02": ("Aragón", "Aragó"), "03": ("Asturias", "Astúries"),
                "04": ("Illes Balears", "Illes Balears"), "05": ("Canarias", "Canàries"),
                "06": ("Cantabria", "Cantàbria"), "07": ("Castilla y León", "Castella i Lleó"),
                "08": ("Castilla-La Mancha", "Castella-la Manxa"), "09": ("Cataluña", "Catalunya"),
                "10": ("Comunidad Valenciana", "Comunitat Valenciana"), "11": ("Extremadura", "Extremadura"),
                "12": ("Galicia", "Galícia"), "13": ("Comunidad de Madrid", "Comunitat de Madrid"),
                "14": ("Región de Murcia", "Regió de Múrcia"), "15": ("Navarra", "Navarra"),
                "16": ("País Vasco", "País Basc"), "17": ("La Rioja", "La Rioja"), "18": ("Ceuta", "Ceuta"),
                "19": ("Melilla", "Melilla")}


def url(tab: str, kind: str, lang: str) -> str:
    base = i18n.page_url(tab, lang)
    return base if kind == "general" else f"{base}{SLUG[kind][lang]}/"


def switcher(tab: str, kind: str, lang: str) -> dict:
    """Les dues files de botons de dalt: quina eleccio i quina pestanya."""
    return {"kinds": [{"label": LABEL[k][lang], "url": url(tab, k, lang), "on": k == kind} for k in KINDS],
            "tabs": [{"label": TAB_LABEL[t][lang], "url": url(t, kind, lang), "on": t == tab} for t in TABS],
            "aria": i18n.tr2(lang == "es", "Tipo de elección", "Tipus d'elecció")}


def _pct(v):
    return "—" if v is None else f"{v:.1f}".replace(".", ",") + " %"


def _diff(v):
    return "—" if v is None else ("+" if v >= 0 else "−") + f"{abs(v):.1f}".replace(".", ",")


def _fdate(iso):
    return f"{int(iso[8:10])}/{int(iso[5:7])}/{iso[:4]}" if iso else "—"


def _prov_region() -> dict:
    from ..geo import regions as georegions
    return {str(p).zfill(2): str(r).zfill(2) for p, r in georegions.table()["province"].items() if r}


# ------------------------------------------------------------------ municipals

def select_local(size: int = SIZE) -> list[dict]:
    """Tria els feus de les municipals i en desa la llista (una vegada, com
    participation.select). Nomes municipis de llistes tancades (mes de 250
    habitants) on es van presentar dues llistes o mes: on nomes n'hi havia una,
    el percentatge no diu res de cap preferencia."""
    from ..geo import fetch as geo
    from ..ingest import infoelectoral as ie
    munis = municipals.load().get("munis") or {}
    t, y, m = ie.PROCESSES["municipales-2023"]
    turn = participation.turnout_records(ie.download("municipales-2023"), t, y, m)
    tg, yg, mg = ie.PROCESSES["congreso-2023"]
    zg = ie.download("congreso-2023")
    turng = participation.turnout_records(zg, tg, yg, mg)
    left_codes = {c for c, label in ie.candidacies(zg, tg, yg, mg).items() if participation.is_left(label)}
    votes = ie.votes(zg, tg, yg, mg)
    names = geo.names("ES", "municipality")
    rows = []
    for code, mm in munis.items():
        tr = turn.get(code)
        if mm.get("open") or not mm.get("r") or len(mm["r"]) < 2 or not tr or not tr["census"] or not tr["valid"]:
            continue
        left = sum(r[2] or 0 for r in mm["r"] if municipals.family(r[0], r[1], code) in LEFT_FAM)
        pct = lambda n: round(n * 100.0 / tr["census"], 2) if n else None  # noqa: E731
        g = turng.get(code) or {}
        gl = (round(sum(n for c, n in votes.get(code, {}).items() if c in left_codes) * 100.0 / g["valid"], 2)
              if g.get("valid") else None)
        gt = (round((g["valid"] + g["invalid"] + g["blank"]) * 100.0 / g["census"], 2)
              if g.get("census") else None)
        rows.append({
            "code": code, "name": names.get(code) or mm.get("n") or tr["name"], "province": code[:2],
            "lists": len(mm["r"]), "left_23": round(left * 100.0 / tr["valid"], 2), "left_g23": gl,
            "c23": tr["census"], "t23_14": pct(tr["avance1"]), "t23_18": pct(tr["avance2"]),
            "t23_final": pct(tr["valid"] + tr["invalid"] + tr["blank"]), "g23_final": gt})
    every = list(turn.values())
    nat = {k: sum(i[k] for i in every) for k in ("census", "avance1", "avance2", "valid", "invalid", "blank")}
    LOCAL_REF.write_text(json.dumps({
        "census": nat["census"],
        "t14": round(nat["avance1"] * 100.0 / nat["census"], 2),
        "t18": round(nat["avance2"] * 100.0 / nat["census"], 2),
        "final": round((nat["valid"] + nat["invalid"] + nat["blank"]) * 100.0 / nat["census"], 2),
        "municipalities": len(every),
        "note": "Municipals 28/05/2023, municipis amb registre al fitxer 05 (sense CERA). "
                "Font: Infoelectoral, 04202305_MUNI.zip.",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    rows.sort(key=lambda r: -r["left_23"])
    chosen = rows[:size]
    chosen.sort(key=lambda r: -r["c23"])
    with LOCAL.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(chosen[0]))
        w.writeheader()
        w.writerows(chosen)
    return chosen


@lru_cache(maxsize=1)
def local_rows() -> list[dict]:
    if not LOCAL.exists():
        return []
    out = []
    with LOCAL.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            for k, v in list(r.items()):
                if k not in ("code", "name", "province"):
                    r[k] = float(v) if v not in ("", None) else None
            out.append(r)
    return out


def _mun_meta(f, lang):
    from .municipal27 import _fam_meta
    return _fam_meta(f, lang)


def _mun_map(layer: str) -> dict[str, dict]:
    """{nivell: resposta} del mapa de les municipals, en el format de /api/map."""
    from .municipal27 import ORDER
    data = municipals.load().get("munis") or {}
    proj = municipals.projected() or {}
    pm, polls = proj.get("munis") or {}, proj.get("polls") or {}
    fams = list(ORDER)
    idx = {f: i for i, f in enumerate(fams)}
    from ..ingest import infoelectoral as ie
    t, y, m = ie.PROCESSES["municipales-2023"]
    census = {c: v["census"] for c, v in participation.turnout_records(ie.download("municipales-2023"), t, y, m).items()}
    prov_region = _prov_region()
    areas, open_ = {}, {}
    agg = {"province": {}, "region": {}}

    def put(code, rowshares, weight):
        """rowshares: [(familia, %)] per candidatura. Guanya la candidatura (no la
        familia) mes votada: deu llistes locals no fan una llista guanyadora."""
        vec = [0.0] * len(fams)
        for f, s in rowshares:
            vec[idx[f]] += s
        ranked = sorted(rowshares, key=lambda x: -x[1])
        margin = round(ranked[0][1] - (ranked[1][1] if len(ranked) > 1 else 0), 2)
        areas[code] = [idx[ranked[0][0]], margin] + [round(v, 1) for v in vec]
        if weight:
            for lvl, key in (("province", code[:2]), ("region", prov_region.get(code[:2]))):
                a = agg[lvl].setdefault(key, [0.0] * len(fams))
                for f, s in rowshares:
                    a[idx[f]] += s * weight / 100.0

    for code, mm in data.items():
        rows = mm.get("r") or []
        if not rows:
            continue
        fam = [municipals.family(r[0], r[1], code) for r in rows]
        if mm.get("open"):
            tot = sum(r[3] or 0 for r in rows)
            if tot:
                open_[code] = 1
                put(code, [(fam[i], (rows[i][3] or 0) * 100.0 / tot) for i in range(len(rows))], 0)
            continue
        tot = sum(r[2] or 0 for r in rows)
        if not tot:
            continue
        if layer == "real":
            put(code, [(fam[i], (rows[i][2] or 0) * 100.0 / tot) for i in range(len(rows))], tot)
        elif code in polls:
            got = [(r["fam"] if r["fam"] in idx else None, r["share"]) for r in polls[code]["rows"]]
            s = sum(x[1] for x in got) or 1.0
            put(code, [(f, v * 100.0 / s) for f, v in got], tot)
        elif code in pm:
            put(code, [(fam[i], pm[code]["p"][i][0]) for i in range(len(rows))], tot)
    out = {}
    for lvl in ("municipality", "province", "region"):
        if lvl == "municipality":
            a = areas
            cen = {c: n for c, n in census.items() if c in areas}
        else:
            a = {}
            for code, vec in agg[lvl].items():
                if not code:
                    continue
                tot = sum(vec) or 1.0
                sh = [v * 100.0 / tot for v in vec]
                # Al conjunt d'una provincia, les llistes locals sumades no son cap llista:
                # guanya la familia de partit mes votada.
                order = sorted((i for i, f in enumerate(fams) if f is not None), key=lambda i: -sh[i])
                a[code] = [order[0], round(sh[order[0]] - sh[order[1]], 2)] + [round(v, 1) for v in sh]
            cen = {}
            for c, n in census.items():
                k = c[:2] if lvl == "province" else prov_region.get(c[:2])
                if k:
                    cen[k] = cen.get(k, 0) + n
        out[lvl] = {
            "level": lvl, "layer": layer, "n": len(a), "ties": {}, "areas": a,
            "parties": [{"code": f or "LOCAL", "name": _mun_meta(f, "es")[0], "name_ca": _mun_meta(f, "ca")[0],
                         "color": _mun_meta(f, "es")[1]} for f in fams],
            "palette": {}, "regional": {}, "prov_region": {}, "census": cen, "census_of": "municipales-2023",
            "open": open_ if lvl == "municipality" else {},
            "note": _mun_note(layer, lvl, len(open_)),
        }
    return out


def _mun_note(layer, lvl, n_open):
    if layer == "real":
        ca = ("<b>Dada real.</b> Municipals del 28 de maig del 2023, Ministeri de l'Interior. "
              f"Guanya la candidatura més votada; als {n_open:,} municipis de llistes obertes (250 habitants "
              "o menys) no hi ha vot per partit i es pinten pels regidors.").replace(",", ".")
        es = ("<b>Dato real.</b> Municipales del 28 de mayo de 2023, Ministerio del Interior. "
              f"Gana la candidatura más votada; en los {n_open:,} municipios de listas abiertas (250 habitantes "
              "o menos) no hay voto por partido y se pintan por los concejales.").replace(",", ".")
    else:
        ca = ("<b>Estimació, no un resultat.</b> El vot de cada candidatura del 2023 es mou com el del seu "
              "partit entre les generals del 23J i el 29N; a Madrid, Barcelona, València, Saragossa i Sevilla "
              "mana la mitjana d'enquestes. Els municipis de llistes obertes es queden com el 2023.")
        es = ("<b>Estimación, no un resultado.</b> El voto de cada candidatura de 2023 se mueve como el de su "
              "partido entre las generales del 23J y el 29N; en Madrid, Barcelona, Valencia, Zaragoza y Sevilla "
              "manda la media de encuestas. Los municipios de listas abiertas se quedan como en 2023.")
    if lvl != "municipality":
        ca += (" Per províncies i comunitats es pinta la família de partit més votada: les llistes locals "
               "sumades no són cap llista.")
        es += (" Por provincias y comunidades se pinta la familia de partido más votada: las listas locales "
               "sumadas no son ninguna lista.")
    return {"ca": ca, "es": es}


# ---------------------------------------------------------------- autonomiques

@lru_cache(maxsize=1)
def auto() -> dict:
    return json.loads(AUTO.read_text(encoding="utf-8")) if AUTO.exists() else {}


def is_left(code: str) -> bool:
    if code in LEFT_EXTRA:
        return True
    try:
        return parties.position(code, "ES") <= parties.position("PSOE", "ES")
    except Exception:                                     # noqa: BLE001
        return False


def _auto_name(code, avg_names):
    n = avg_names.get(code)
    if n and (n != code.lstrip("?") or code not in AUTO_NAMES):
        return n
    if code in AUTO_NAMES:
        return AUTO_NAMES[code]
    return parties.meta(code, "ES").get("name") or code.lstrip("?")


@lru_cache(maxsize=1)
def _averages() -> dict:
    """{codi de comunitat: ({partit: %}, {partit: nom}, {partit: color}, chamber)} amb enquestes."""
    from .. import db
    from . import pages
    conn = db.connect()
    out = {}
    elections = pages.abroad_elections()
    for reg, e in (auto().get("regions") or {}).items():
        eid = e["eid"]
        if eid not in elections:
            continue
        try:
            d = pages.abroad_data(conn, eid)
        except Exception:                                 # noqa: BLE001
            d = None
        if not d or not d.get("avg"):
            continue
        avg = {a["code"]: a["share"] for a in d["avg"] if a["code"] != "OTHER" and a.get("share")}
        if avg:
            out[reg] = (avg, {a["code"]: a.get("name") for a in d["avg"] if a.get("name")},
                        {a["code"]: a.get("color") for a in d["avg"] if a.get("color")},
                        elections[eid].get("chamber") or {})
    return out


def _auto_map(layer: str) -> dict[str, dict]:
    from ..model import seats as seatlib
    regions = auto().get("regions") or {}
    avgs = _averages() if layer == "projection" else {}
    prov_region = _prov_region()
    by_region: dict = {}
    for p, r in prov_region.items():
        by_region.setdefault(r, []).append(p)
    shares = {"region": {}, "province": {}}
    foot = {"region": {}, "province": {}}
    names, colors = {}, {}
    for reg, e in regions.items():
        total = dict(e["total"])
        dists = [d for d in (e.get("districts") or []) if d.get("province")]
        if layer == "projection":
            if reg in avgs:
                now, nm, col, ch = avgs[reg]
                names.update({k: v for k, v in nm.items() if v})
                colors.update({k: v for k, v in col.items() if v})
                ren = ch.get("rename") or {}
                fam = ch.get("family") or {}

                def _r(d):
                    o = {}
                    for p, v in d.items():
                        o[ren.get(p, p)] = o.get(ren.get(p, p), 0) + v
                    return o
                before = _r(total)
                region_sh = {p: v for p, v in now.items()}
                prov_sh = {d["province"]: seatlib.proportional_swing(_r(d["shares"]), now, before, family=fam)
                           for d in dists}
            else:
                region_sh = total
                prov_sh = {d["province"]: d["shares"] for d in dists}
                msg = {"ca": "Sense enquestes recents: resultat de les darreres autonòmiques.",
                       "es": "Sin encuestas recientes: resultado de las últimas autonómicas."}
                foot["region"][reg] = msg
                for p in by_region.get(reg, []):
                    foot["province"][p] = msg
        else:
            region_sh = total
            prov_sh = {d["province"]: d["shares"] for d in dists}
        shares["region"][reg] = region_sh
        for p in by_region.get(reg, []):
            if p in prov_sh:
                shares["province"][p] = prov_sh[p]
            else:
                shares["province"][p] = region_sh
                if dists or reg in ("03", "04", "05"):
                    foot["province"].setdefault(p, {
                        "ca": "Resultat de tota la comunitat: les seves circumscripcions no són províncies.",
                        "es": "Resultado de toda la comunidad: sus circunscripciones no son provincias."})
    out = {}
    for lvl in ("province", "region"):
        sh = shares[lvl]
        peak, weight = {}, {}
        for values in sh.values():
            tot = sum(values.values()) or 1.0
            for p, v in values.items():
                v = v * 100.0 / tot
                peak[p] = max(peak.get(p, 0), v)
                weight[p] = weight.get(p, 0) + v
        keep = sorted((p for p in peak if peak[p] >= 3.0), key=lambda p: -weight[p])[:24]
        index = {p: i for i, p in enumerate(keep)}
        areas = {}
        for code, values in sh.items():
            tot = sum(values.values()) or 1.0
            norm = {p: v * 100.0 / tot for p, v in values.items()}
            ranked = sorted(norm, key=lambda p: -norm[p])
            if not ranked or ranked[0] not in index:
                continue
            vec = [0.0] * len(keep)
            for p, v in norm.items():
                if p in index:
                    vec[index[p]] = round(v, 1)
            areas[code] = [index[ranked[0]], round(norm[ranked[0]] - (norm[ranked[1]] if len(ranked) > 1 else 0), 2)] + vec
        out[lvl] = {
            "level": lvl, "layer": layer, "n": len(areas), "ties": {}, "areas": areas,
            "parties": [{"code": p, "name": _auto_name(p, names),
                         "color": colors.get(p) or parties.meta(p, "ES").get("color") or "#9e9e9e"} for p in keep],
            "palette": {}, "regional": {}, "prov_region": {}, "census": {}, "census_of": "",
            "foot": foot[lvl], "note": _auto_note(layer),
        }
    return out


def _auto_note(layer):
    if layer == "real":
        return {"ca": "<b>Dada real.</b> Les darreres eleccions autonòmiques de cada comunitat, del 2023 al 2026 "
                      "(Wikipedia, CC BY-SA 4.0). Cada comunitat vota en una data diferent: el mapa no és una "
                      "sola nit electoral.",
                "es": "<b>Dato real.</b> Las últimas elecciones autonómicas de cada comunidad, de 2023 a 2026 "
                      "(Wikipedia, CC BY-SA 4.0). Cada comunidad vota en una fecha distinta: el mapa no es una "
                      "sola noche electoral."}
    return {"ca": "<b>Estimació, no un resultat.</b> La mitjana d'enquestes de cada comunitat; per províncies, el "
                  "resultat de cada circumscripció mogut com ho ha fet el partit a tota la comunitat.",
            "es": "<b>Estimación, no un resultado.</b> La media de encuestas de cada comunidad; por provincias, el "
                  "resultado de cada circunscripción movido como lo ha hecho el partido en toda la comunidad."}


@lru_cache(maxsize=1)
def general_turnout_by_region() -> dict:
    """Participacio de les generals del 2023 a cada comunitat: els residents, sense
    el vot de l'estranger (CERA), que als fitxers per municipi no hi es. La de les
    autonomiques de Wikipedia es sobre el cens total: la pagina ho avisa."""
    from ..ingest import infoelectoral as ie
    t, y, m = ie.PROCESSES["congreso-2023"]
    rec = participation.turnout_records(ie.download("congreso-2023"), t, y, m)
    pr = _prov_region()
    agg: dict = {}
    for code, i in rec.items():
        r = pr.get(code[:2])
        if not r:
            continue
        a = agg.setdefault(r, [0, 0])
        a[0] += i["census"]
        a[1] += i["valid"] + i["invalid"] + i["blank"]
    return {r: round(v * 100.0 / c, 2) for r, (c, v) in agg.items() if c}


# Noms de circumscripcio de Wikipedia en angles -> com es diuen aqui.
DISTRICT_NAMES = {"Seville": ("Sevilla", "Sevilla"), "Biscay": ("Bizkaia", "Biscaia"),
                  "Central": ("Central", "Central"), "Eastern": ("Oriental", "Oriental"),
                  "Western": ("Occidental", "Occidental"), "Ibiza": ("Ibiza", "Eivissa"),
                  "Regional": ("Circunscripción autonómica", "Circumscripció autonòmica")}


def auto_strongholds(lang: str) -> list[dict]:
    """Les circumscripcions autonomiques, de mes a menys vot a l'esquerra. Les que
    a la taula de Wikipedia no sumen ni el 60 % (Formentera: nomes hi surten les
    llistes amb esco a algun lloc) es deixen fora: el percentatge no voldria dir res."""
    from . import pages
    elections = pages.abroad_elections()
    out = []
    for reg, e in (auto().get("regions") or {}).items():
        rname = i18n.pair(REGION_NAMES[reg], lang == "es")
        display = (elections.get(e["eid"]) or {}).get("display")
        display = display if isinstance(display, dict) else {}
        units = [d for d in e.get("districts") or [] if d.get("seats")] or [
            {"name": rname, "seats": None, "shares": e["total"]}]
        for d in units:
            sh = d["shares"]
            if sum(sh.values()) < 60:
                continue
            first = max(sh, key=sh.get)
            name = (rname if d["name"] == rname else
                    i18n.pair(DISTRICT_NAMES.get(d["name"], (d["name"], d["name"])), lang == "es"))
            out.append({"name": name, "region": rname, "seats": d.get("seats"), "date": e.get("date"),
                        "left": round(sum(v for p, v in sh.items() if is_left(p)), 1),
                        "first": display.get(first) or _auto_name(first, {}), "first_share": sh[first],
                        "first_color": parties.meta(first, "ES").get("color") or "#9e9e9e",
                        "source": e.get("source")})
    out.sort(key=lambda r: -r["left"])
    return out


def auto_turnout(lang: str) -> list[dict]:
    gen = general_turnout_by_region()
    rows = []
    for reg, e in (auto().get("regions") or {}).items():
        g = gen.get(reg)
        rows.append({"region": i18n.pair(REGION_NAMES[reg], lang == "es"), "date": e.get("date"),
                     "turnout": e.get("turnout"), "change": e.get("turnout_change"),
                     "prev": round(e["turnout"] - e["turnout_change"], 1)
                     if e.get("turnout") is not None and e.get("turnout_change") is not None else None,
                     "g23": g, "vs_g23": round(e["turnout"] - g, 1) if g and e.get("turnout") else None,
                     "source": e.get("source")})
    rows.sort(key=lambda r: -(r["turnout"] or 0))
    return rows


# --------------------------------------------------------------------- pagines

def _write_json(name, body):
    out = DIST / "data"
    out.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    (out / f"{name}.json").write_bytes(raw)
    (out / f"{name}.json.gz").write_bytes(gzip.compress(raw, 6))


def _register(cfg, tab, kind):
    extra = cfg.setdefault("_extra_urls", {})
    for lg in i18n.LANGS:
        extra.setdefault(lg, []).append(url(tab, kind, lg))


def map_pages(env, cfg) -> list[str]:
    done = []
    for kind, build in (("municipal", _mun_map), ("autonomic", _auto_map)):
        try:
            layers = {layer: build(layer) for layer in ("real", "projection")}
        except Exception as exc:                          # noqa: BLE001
            print(f"     avis: mapa {kind} no generat ({type(exc).__name__}: {exc})")
            continue
        if not any(v["areas"] for lv in layers.values() for v in lv.values()):
            continue
        for layer, lvls in layers.items():
            for lvl, body in lvls.items():
                _write_json(f"map-{kind}-{lvl}-{layer}", body)
        for lang in i18n.langs_for("map"):
            i18n.CURRENT.set(lang)
            canonical = url("map", kind, lang)
            es = lang == "es"
            if kind == "municipal":
                title = (i18n.tr2(es, "Mapa de las elecciones municipales: 2023 y estimación 2027", "Mapa de les eleccions municipals: 2023 i estimació 2027"))
                desc = (i18n.tr2(es, "Mapa interactivo de las municipales en los 8.131 municipios: la candidatura más votada "
                        "en 2023 y la estimación para el 23 de mayo de 2027.", "Mapa interactiu de les municipals als 8.131 municipis: la candidatura més votada el "
                        "2023 i l'estimació per al 23 de maig del 2027."))
                labels = (i18n.tr3(es, ("Resultado 2023", "Estimación 2027"), ("Resultat 2023", "Estimació 2027"),
 fr=("Résultat 2023", "Estimation 2027"),
 en=("2023 result", "2027 estimate"),
 it=("Risultato 2023", "Stima 2027")))
                fresh = (i18n.tr2(es, "municipales del 28/5/2023<br>próximas: 23/5/2027", "municipals del 28/5/2023<br>properes: 23/5/2027"))
                side = _mun_side(lang)
            else:
                title = (i18n.tr2(es, "Mapa de las elecciones autonómicas en España", "Mapa de les eleccions autonòmiques a Espanya"))
                desc = (i18n.tr2(es, "Mapa interactivo con el resultado de las últimas autonómicas de cada comunidad, por "
                        "provincia, y la estimación de hoy con las encuestas.", "Mapa interactiu amb el resultat de les darreres autonòmiques de cada comunitat, per "
                        "província, i l'estimació d'avui amb les enquestes."))
                labels = (i18n.tr3(es, ("Últimas autonómicas", "Estimación de hoy"), ("Darreres autonòmiques", "Estimació d'avui"),
 fr=("Dernières régionales", "Estimation du jour"),
 en=("Latest regional elections", "Today's estimate"),
 it=("Ultime regionali", "Stima di oggi")))
                fresh = (i18n.tr2(es, "cada comunidad, su última elección<br>2023–2026", "cada comunitat, la seva darrera elecció<br>2023–2026"))
                side = _auto_side(lang)
            html = render_page(
                env, cfg, "map.html.j2", lang, canonical,
                {lg: url("map", kind, lg) for lg in i18n.langs_for("map")}, title, desc,
                map_heading=title, kind=kind, layer_labels=labels, fresh=fresh, side=side,
                sw=switcher("map", kind, lang))
            write(DIST / canonical.strip("/") / "index.html", html)
        _register(cfg, "map", kind)
        done.append(kind)
    return done


def _mun_side(lang):
    from . import municipal27
    ctx = municipal27.context(lang, {}) if municipals.projected() else None
    rows = [{"name": r["name"], "color": r["color"], "a": r["s23"], "b": r["s27"]}
            for r in (ctx or {}).get("rows", [])]
    rows.sort(key=lambda r: -r["b"])
    es = lang == "es"
    from .. import blocs
    acc: dict = {}
    for r in (ctx or {}).get("rows", []):
        b = blocs.bloc(None if r["key"] == "LOCAL" else r["key"])
        a = acc.setdefault(b, {"a": 0, "b": 0, "maj": 0})
        a["a"] += r["s23"]
        a["b"] += r["s27"]
        a["maj"] += r["maj27"]
    bloc_rows = [{"name": blocs.LABEL[b][lang], "color": blocs.COLOR[b], **acc[b]}
                 for b in blocs.ORDER if b in acc]
    side_blocs = {"rows": bloc_rows, "total": sum(r["b"] for r in bloc_rows),
                  "cols": ("2023", "Est. 2027", i18n.tr2(es, "Mayoría abs.", "Majoria abs.")),
                  "note": blocs.NOTE[lang] + (i18n.tr2(es, " «Mayoría abs.»: ayuntamientos donde una sola lista del bloque "
                                              "tendría mayoría absoluta en 2027.", " «Majoria abs.»: ajuntaments on una sola llista del bloc tindria "
                                              "majoria absoluta el 2027."))} if bloc_rows else None
    return {"title": i18n.tr2(es, "Concejales", "Regidors"), "blocs": side_blocs,
            "cols": ("2023", "Est. 2027"), "rows": rows, "fmt": "int",
            "link": {"url": i18n.page_url("municipals", lang),
                     "label": i18n.tr2(es, "Estimación completa de las municipales", "Estimació completa de les municipals")}
            if ctx else None,
            "fine": (i18n.tr2(es, "Concejales de cada familia de partido. Las listas locales e independientes van juntas.", "Regidors de cada família de partit. Les llistes locals i independents van juntes."))}


# Mida del parlament a la darrera eleccio quan ha canviat despres (Madrid: 135
# el 2023, 143 a la propera pel padro). Les altres no han canviat.
REAL_SIZE = {"13": 135}


def _parliaments(lang):
    """Escons de cada parlament autonomic (06/12/2026): els de la darrera eleccio i,
    on hi ha enquestes, els de la mitjana d'avui. Amb el total per blocs."""
    import yaml
    from .. import blocs
    from ..model.seats import dhondt
    from . import pages
    es = lang == "es"
    chambers = yaml.safe_load((Path(__file__).resolve().parents[3] / "config" / "chambers.yaml")
                              .read_text(encoding="utf-8")) or {}
    elections = pages.abroad_elections()
    avgs = _averages()
    out = []
    tot_real: dict = {}
    tot_est: dict = {}
    maj_real = {"left": 0, "right": 0, "nat": 0, "none": 0}
    maj_est = dict(maj_real)
    for reg, e in (auto().get("regions") or {}).items():
        ch = chambers.get(e["eid"]) or {}
        el = elections.get(e["eid"]) or {}
        display = el.get("display") if isinstance(el.get("display"), dict) else {}
        dists = e.get("districts") or []
        real: dict = {}
        if dists and all(d.get("won") is not None for d in dists):
            for d in dists:
                for party, n in (d.get("won") or {}).items():
                    real[party] = real.get(party, 0) + n
        elif ch.get("seats"):
            size = REAL_SIZE.get(reg, ch["seats"])
            real = {k: v for k, v in dhondt(dict(e["total"]), size, ch.get("threshold", 0.03)).items() if v}
        if not real:
            continue
        size_real = sum(real.values())
        est = None
        names, colors = {}, {}
        if reg in avgs:
            _now, names, colors, _ch = avgs[reg]
            try:
                from .. import db
                d = pages.abroad_data(db.connect(), e["eid"])
                est = {a["code"]: a["seats"] for a in d["avg"] if a.get("seats")}
                size_est = d.get("seat_total") or ch.get("seats")
            except Exception:                              # noqa: BLE001
                est = None

        def segs(seats):
            return [{"name": display.get(k) or _auto_name(k, names), "seats": n,
                     "color": colors.get(k) or parties.meta(k, "ES").get("color") or "#9e9e9e"}
                    for k, n in sorted(seats.items(), key=lambda kv: (blocs.ORDER.index(blocs.bloc(kv[0])), -kv[1]))]

        def majority_bloc(seats, size):
            acc: dict = {}
            for k, n in seats.items():
                acc[blocs.bloc(k)] = acc.get(blocs.bloc(k), 0) + n
            return next((b for b, n in acc.items() if n > size / 2), "none")

        for k, n in real.items():
            tot_real[blocs.bloc(k)] = tot_real.get(blocs.bloc(k), 0) + n
        maj_real[majority_bloc(real, size_real)] += 1
        row = {"name": i18n.pair(REGION_NAMES[reg], es), "date": _fdate(e.get("date")),
               "size": size_real, "majority": size_real // 2 + 1, "real": segs(real),
               "url": pages.abroad_url(el, _al(el, lang)) if el.get("pub") and est else None}
        if est:
            for k, n in est.items():
                tot_est[blocs.bloc(k)] = tot_est.get(blocs.bloc(k), 0) + n
            maj_est[majority_bloc(est, size_est)] += 1
            row.update({"est": segs(est), "size_est": size_est, "majority_est": size_est // 2 + 1})
        else:
            maj_est[majority_bloc(real, size_real)] += 1
            for k, n in real.items():
                tot_est[blocs.bloc(k)] = tot_est.get(blocs.bloc(k), 0) + n
        out.append(row)
    out.sort(key=lambda r: -r["size"])
    rows = [{"name": blocs.LABEL[b][lang], "color": blocs.COLOR[b], "a": tot_real.get(b, 0),
             "b": tot_est.get(b, 0), "maj": maj_est.get(b, 0)}
            for b in ("left", "nat", "right") if tot_real.get(b) or tot_est.get(b)]
    side_blocs = {"rows": rows, "total": sum(r["b"] for r in rows),
                  "cols": (i18n.tr2(es, "Última", "Darrera"), i18n.tr2(es, "Hoy", "Avui"),
                           i18n.tr2(es, "Mayoría abs.", "Majoria abs.")),
                  "note": blocs.NOTE[lang] + (
                      i18n.tr3(es, f" Escaños de los {len(out)} parlamentos sumados. «Hoy»: con la media de encuestas donde la hay "
                      "y, si no, el resultado de la última elección. «Mayoría abs.»: parlamentos donde el bloque "
                      "solo suma la mayoría absoluta.", f" Escons dels {len(out)} parlaments sumats. «Avui»: amb la mitjana d'enquestes on n'hi ha i, si "
                      "no, el resultat de la darrera elecció. «Majoria abs.»: parlaments on el bloc tot sol suma la "
                      "majoria absoluta.",
 fr=f" Sièges des {len(out)} parlements additionnés. « Aujourd'hui » : avec la moyenne des sondages là où il y en a et, sinon, le résultat de la dernière élection. « Majorité abs. » : parlements où le bloc atteint seul la majorité absolue.",
 en=f" Seats in the {len(out)} parliaments added together. \"Today\": with the polling average where there is one and, if not, the result of the last election. \"Abs. majority\": parliaments where the bloc reaches an absolute majority on its own.",
 it=f" Seggi dei {len(out)} parlamenti sommati. «Oggi»: con la media dei sondaggi dove c'è e, se no, il risultato dell'ultima elezione. «Magg. ass.»: parlamenti dove il blocco da solo raggiunge la maggioranza assoluta."))}
    return out, side_blocs


def _auto_side(lang):
    from . import pages
    es = lang == "es"
    elections = pages.abroad_elections()
    rows = []
    for reg, e in (auto().get("regions") or {}).items():
        first = max(e["total"], key=e["total"].get)
        el = elections.get(e["eid"])
        link = pages.abroad_url(el, _al(el, lang)) if el and el.get("pub") and reg in _averages() else None
        display = (el or {}).get("display")
        display = display if isinstance(display, dict) else {}
        rows.append({"name": i18n.pair(REGION_NAMES[reg], es), "date": _fdate(e.get("date")),
                     "first": display.get(first) or _auto_name(first, {}), "color": parties.meta(first, "ES").get("color") or "#9e9e9e",
                     "url": link})
    rows.sort(key=lambda r: r["name"])
    parl, bl = _parliaments(lang)
    return {"title": i18n.tr2(es, "Últimas autonómicas", "Darreres autonòmiques"), "regions": rows,
            "parliaments": parl, "blocs": bl,
            "fine": (i18n.tr2(es, "Partido más votado en las últimas elecciones de cada comunidad. El enlace lleva a sus "
                     "encuestas.", "Partit més votat a les darreres eleccions de cada comunitat. L'enllaç porta a les seves "
                     "enquestes."))}


def strongholds_pages(env, cfg, urls) -> int:
    from ..geo import fetch as geo
    provs = geo.names("ES", "province")
    n = 0
    loc = local_rows()
    for lang in i18n.langs_for("strongholds"):
        i18n.CURRENT.set(lang)
        es = lang == "es"
        if loc:
            canonical = url("strongholds", "municipal", lang)
            view = [{**r, "url": (urls.get(("municipality", r["code"])) or {}).get(lang),
                     "province_name": provs.get(r["province"], r["province"])} for r in loc]
            html = render_page(
                env, cfg, "strongholds_kind.html.j2", lang, canonical,
                {lg: url("strongholds", "municipal", lg) for lg in i18n.langs_for("strongholds")},
                (i18n.tr3(es, f"Los {len(loc)} feudos progresistas en las municipales", f"Els {len(loc)} feus progressistes a les municipals",
 fr=f"Les {len(loc)} bastions progressistes aux municipales",
 en=f"The {len(loc)} progressive strongholds in local elections",
 it=f"Le {len(loc)} roccaforti progressiste alle comunali")),
                (i18n.tr3(es, f"Los {len(loc)} municipios con más voto a la izquierda en las municipales de 2023, comparado "
                 "con las generales del mismo año.", f"Els {len(loc)} municipis amb més vot a l'esquerra a les municipals del 2023, comparat amb les "
                 "generals del mateix any.",
 fr=f"Les {len(loc)} communes qui votent le plus à gauche aux municipales de 2023, comparées aux législatives de la même année.",
 en=f"The {len(loc)} municipalities with the highest left-wing vote in the 2023 local elections, compared with that year's general election.",
 it=f"I {len(loc)} comuni con più voto a sinistra alle comunali del 2023, confrontati con le politiche dello stesso anno.")),
                kind="municipal", rows=view, pct=_pct, diff=_diff, cut=min(r["left_23"] for r in loc),
                total_census=sum(int(r["c23"] or 0) for r in loc), sw=switcher("strongholds", "municipal", lang))
            write(DIST / canonical.strip("/") / "index.html", html)
            n += 1
        rows = auto_strongholds(lang)
        if rows:
            canonical = url("strongholds", "autonomic", lang)
            html = render_page(
                env, cfg, "strongholds_kind.html.j2", lang, canonical,
                {lg: url("strongholds", "autonomic", lg) for lg in i18n.langs_for("strongholds")},
                (i18n.tr2(es, "Feudos progresistas en las autonómicas: las circunscripciones", "Feus progressistes a les autonòmiques: les circumscripcions")),
                (i18n.tr2(es, "Las circunscripciones de los parlamentos autonómicos ordenadas por su voto a la izquierda en "
                 "la última elección de cada comunidad.", "Les circumscripcions dels parlaments autonòmics ordenades pel seu vot a l'esquerra a la "
                 "darrera elecció de cada comunitat.")),
                kind="autonomic", rows=rows, pct=_pct, fdate=_fdate,
                n_left=sum(1 for r in rows if r["left"] >= 50), sw=switcher("strongholds", "autonomic", lang))
            write(DIST / canonical.strip("/") / "index.html", html)
            n += 1
    if loc:
        _register(cfg, "strongholds", "municipal")
    if auto_strongholds("ca"):
        _register(cfg, "strongholds", "autonomic")
    return n


def participation_pages(env, cfg, urls) -> int:
    from ..geo import fetch as geo
    provs = geo.names("ES", "province")
    loc = local_rows()
    ref = json.loads(LOCAL_REF.read_text(encoding="utf-8")) if LOCAL_REF.exists() else {}
    n = 0
    for lang in i18n.langs_for("participation"):
        i18n.CURRENT.set(lang)
        es = lang == "es"
        if loc:
            c23 = sum(r["c23"] or 0 for r in loc)

            def grp(k):
                pairs = [(r[k], r["c23"]) for r in loc if r[k] is not None and r["c23"]]
                return round(sum(v * w for v, w in pairs) / sum(w for _, w in pairs), 2) if pairs else None
            summary = [
                {"label": i18n.tr3(es, f"Los {len(loc)} municipios", f"Els {len(loc)} municipis",
 fr=f"Les {len(loc)} communes",
 en=f"The {len(loc)} municipalities",
 it=f"I {len(loc)} comuni"),
                 "t14": grp("t23_14"), "t18": grp("t23_18"), "final": grp("t23_final"), "g23": grp("g23_final")},
                {"label": i18n.tr2(es, "Toda España", "Tot Espanya"),
                 "t14": ref.get("t14"), "t18": ref.get("t18"), "final": ref.get("final"), "g23": None},
            ]
            canonical = url("participation", "municipal", lang)
            view = [{**r, "url": (urls.get(("municipality", r["code"])) or {}).get(lang),
                     "province_name": provs.get(r["province"], r["province"])} for r in loc]
            html = render_page(
                env, cfg, "participation_kind.html.j2", lang, canonical,
                {lg: url("participation", "municipal", lg) for lg in i18n.langs_for("participation")},
                (i18n.tr2(es, "Participación en las municipales: los feudos progresistas", "Participació a les municipals: els feus progressistes")),
                (i18n.tr3(es, f"Participación de 2023 en los {len(loc)} municipios con más voto a la izquierda en las "
                 "municipales, hora a hora, y la de las generales del mismo año.", f"Participació del 2023 als {len(loc)} municipis amb més vot a l'esquerra a les municipals, "
                 "hora a hora, i la de les generals del mateix any.",
 fr=f"Participation de 2023 dans les {len(loc)} communes qui votent le plus à gauche aux municipales, heure par heure, et celle des législatives de la même année.",
 en=f"2023 turnout in the {len(loc)} municipalities with the highest left-wing vote in local elections, hour by hour, and that of the general election of the same year.",
 it=f"Affluenza del 2023 nei {len(loc)} comuni con più voto a sinistra alle comunali, ora per ora, e quella delle politiche dello stesso anno.")),
                kind="municipal", rows=view, summary=summary, pct=_pct, diff=_diff, census=c23,
                sw=switcher("participation", "municipal", lang))
            write(DIST / canonical.strip("/") / "index.html", html)
            n += 1
        rows = auto_turnout(lang)
        if rows:
            canonical = url("participation", "autonomic", lang)
            html = render_page(
                env, cfg, "participation_kind.html.j2", lang, canonical,
                {lg: url("participation", "autonomic", lg) for lg in i18n.langs_for("participation")},
                (i18n.tr2(es, "Participación en las elecciones autonómicas, comunidad a comunidad", "Participació a les eleccions autonòmiques, comunitat a comunitat")),
                (i18n.tr2(es, "La participación en la última elección autonómica de cada comunidad, el cambio respecto a la "
                 "anterior y la comparación con las generales de 2023.", "La participació a la darrera elecció autonòmica de cada comunitat, el canvi respecte de "
                 "l'anterior i la comparació amb les generals del 2023.")),
                kind="autonomic", rows=rows, pct=_pct, diff=_diff, fdate=_fdate,
                sw=switcher("participation", "autonomic", lang))
            write(DIST / canonical.strip("/") / "index.html", html)
            n += 1
    if loc:
        _register(cfg, "participation", "municipal")
    if auto_turnout("ca"):
        _register(cfg, "participation", "autonomic")
    return n


# Fase 4 (26/12/2026): taules de text en frances, angles i italia.
i18n.fill_constants(globals())


def _al(el, lang):
    """Fase 4: les enquestes autonomiques encara son en castella i catala; des de les
    pagines en frances, angles i italia s'enllaca la versio castellana."""
    return lang if lang in i18n.abroad_langs(el) else "es"

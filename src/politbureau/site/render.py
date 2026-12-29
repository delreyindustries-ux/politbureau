"""Renderitzat de les pagines: plantilles, blocs d'anunci i fitxes de territori."""
from __future__ import annotations

import datetime as dt
import json
import math
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from functools import lru_cache

import yaml
from markupsafe import Markup, escape

from .. import census as censuslib
from .. import parties
from .. import renda as rendalib
from ..geo import seccions
from . import i18n
from .build import (ROOT, BASELINE_YEAR, DIST, LEVEL_NAME, SECCIONS, WEB, area_rows, deputies_for, senate_for,
                    district_table, mesa_table, section_map, simulator_for, unrepresented,
                    dhondt_for, lede_for, pct, thousands)


def _brand(name, pcode, code, fam):
    """Partit que hi ha darrere d'unes sigles municipals (06/12/2026): «CM» es
    Junts i «ECPM-C», els Comuns. None si les sigles ja el diuen."""
    from .. import municipals
    if not fam or fam == "CS":
        return None
    if fam == "SUMAR":
        n = municipals._norm(name)
        prov = code[:2]
        if prov in municipals.CAT and ("COMU" in n or n.strip() in municipals._confluencia()):
            brand = "Comuns"
        elif prov in municipals.VAL and ("COMPROMIS" in n or "ACORD PER GUANYAR" in n):
            brand = "Compromís"
        elif prov == "28" and re.search(r"MM|MM-VQ|MAS MADRID", n):
            brand = "Más Madrid"
        elif "PODEM" in n:
            brand = "Podemos"
        else:
            return None
    else:
        brand = municipals.label(name, pcode, code)
    key = municipals._norm(brand).replace(" ", "")
    return None if key in municipals._norm(name).replace(" ", "") else brand


def _municipal(code):
    """Municipals 2027 (19/11/2026): resultat i regidors del 2023 i regidors que
    tocaran el 2027 segons el padro (municipals.py)."""
    from .. import municipals
    d = municipals.load()
    m = (d.get("munis") or {}).get(code)
    if not m or not m.get("s27"):
        return None
    # Estimacio del 2027 (03/12/2026): municipals.prepare() l'ha calculada abans.
    proj = ((municipals.projected() or {}).get("munis") or {}).get(code)
    rows = []
    for i, (name, pcode, votes, seats) in enumerate(m.get("r") or []):
        pct = 100.0 * votes / m["v"] if votes is not None and m.get("v") else None
        p27, s27 = proj["p"][i] if proj else (None, None)
        if not seats and not s27 and (pct is None or pct < 1):
            continue
        fam = municipals.family(name, pcode, code)
        color = (parties.meta(pcode, "ES").get("color") if pcode and not pcode.startswith("?")
                 else parties.meta(fam, "ES").get("color") if fam and fam != "CS" else None) or "#9e9e9e"
        rows.append({"name": name, "pct": pct, "seats": seats, "color": color,
                     "pct27": p27, "seats27": s27, "brand": _brand(name, pcode, code, fam),
                     # per a l'hemicicle: el partit (o la familia) per seure'l a l'eix
                     "code": pcode if pcode and not pcode.startswith("?") else (fam or "")})
    est = None
    poll = ((municipals.projected() or {}).get("polls") or {}).get(code)
    if poll:
        # Amb enquestes propies: la mitjana d'enquestes, no el swing.
        half = poll["total"] // 2 + 1
        prow = [r for r in poll["rows"] if r["seats"] or r["share"] >= 1]
        maj = next((r["name"] for r in prow if r["seats"] >= half), None)
        est = {"poll": True, "rows": prow, "maj": maj, "half": half,
               "first": max(prow, key=lambda r: r["share"])["name"] if prow else None,
               "polls": poll["polls"], "stale": poll["stale"],
               "last": "/".join(reversed(poll["last"].split("-"))) if poll["last"] else None}
        for r in rows:
            r["pct27"] = r["seats27"] = None
    elif proj:
        r = m["r"]
        est = {"maj": municipals.label(r[proj["maj"]][0], r[proj["maj"]][1], code)
               if proj["maj"] is not None else None,
               "first": municipals.label(r[proj["first"]][0], r[proj["first"]][1], code),
               "half": m["s27"] // 2 + 1}
    return {**m, "rows": rows, "pop_year": m.get("py") or d.get("pop_year"), "est": est,
            "polled": municipals.polled().get(code)}


def _social(code, lang):
    """Poblacio, edat, estrangers (INE ADRH) i atur registrat (SEPE) del municipi."""
    from .. import social as sociallib
    d = sociallib.load().get(code)
    if not d:
        return None
    return {**d, "month": sociallib.month_label(d.get("mes_atur"), lang)}


from jinja2 import Undefined as _Undefined
from jinja2.exceptions import UndefinedError as _UndefinedError
from jinja2.utils import missing as _missing


class _LangUndefined(_Undefined):
    """Com l'Undefined de sempre, pero apunta a i18n.MISSING les claus fr/en/it
    (o name_fr, note_en...) que falten en una pagina d'un idioma nou (fase 2)."""
    __slots__ = ()

    def __init__(self, hint=None, obj=_missing, name=None, exc=_UndefinedError):
        super().__init__(hint=hint, obj=obj, name=name, exc=exc)
        lang = i18n.CURRENT.get()
        if lang in i18n.EXTRA and isinstance(name, str) and (name == lang or name.endswith("_" + lang)):
            ca = name[:-len(lang)] + "ca"
            if isinstance(obj, dict) and ca in obj:     # hi ha text en catala i no en aquest idioma
                i18n.MISSING.add((f"{name}: {str(obj[ca])[:60]}", lang))


def make_env():
    env = Environment(loader=FileSystemLoader(str(WEB / "templates")),
                      undefined=_LangUndefined,
                      autoescape=select_autoescape(["html", "xml"]),
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["thousands"] = thousands
    env.filters["vis"] = visible
    from .build import url_slug
    env.filters["urlslug"] = url_slug
    # Text curt en cinc idiomes, tambe dins de macros importades sense context
    # (fase 2, 26/12/2026): L(es="…", ca="…", fr="…", en="…", it="…"). Torna text pla,
    # que l'autoescapat tracta igual que els literals d'abans.
    env.globals["L"] = i18n.pick
    env.filters["contract"] = i18n.contract
    env.filters["pct"] = pct
    env.filters["title_name"] = title_name
    env.filters["chamber_json"] = chamber_json
    env.globals["hemicycle"] = hemicycle
    env.globals["hemi_svg"] = hemi_svg

    def _anchor():
        from .pages import result_anchor
        return result_anchor() is not None
    # Despres del 29N sense enquestes noves (veda.py, 1/12/2026): els avisos
    # d'estimacio diuen que la xifra parteix del resultat estatal.
    env.globals["result_anchor"] = _anchor

    def _real29():
        # 06/12/2026: amb el recompte del 29N per municipi (vm29n.py), la columna
        # «Avui» de les fitxes es el resultat real del 29N i no una estimacio.
        from .. import vm29n
        return _anchor() and vm29n.available()
    env.globals["real29"] = _real29

    def _base29():
        # Amb enquestes posteriors al 29N: la projeccio parteix del 29N real de
        # cada territori (build._post_29n) i l'avis ho ha de dir.
        from .. import vm29n
        return (not _anchor()) and vm29n.available()
    env.globals["base29"] = _base29
    return env


# Posicio de Wikidata -> eix esquerra-dreta, per ordenar els escons de
# l'hemicicle (cambra.js). Les que no son a l'eix queden sense posicio.
_POSITION = {"extrema izquierda": -3, "izquierda radical": -2.5, "izquierda": -2,
             "centroizquierda": -1, "centrismo": 0, "centroderecha": 1, "derecha": 2,
             "extrema derecha": 3, "izquierda a extrema izquierda": -2.5}


def chamber_json(rows, country="", key="seats"):
    """Els grups d'una cambra per a <figure class="chamber">: nom, color, escons
    i posicio ideologica."""
    out = []
    for r in rows or []:
        n = r.get(key) or 0
        if not n:
            continue
        ideo = r.get("ideo")
        if ideo is None and r.get("code") and country:
            ideo = parties.ideology(r["code"], country)
        pos = _POSITION.get(((ideo or {}).get("es") or {}).get("position"))
        out.append({"n": r.get("person") or r.get("name") or "", "c": r.get("color") or "#9E9E9E",
                    "s": int(n), "p": pos, "k": r.get("code") or ""})
    return json.dumps(out, ensure_ascii=False)


# Hemicicle senzill (20/12/2026): un punt per esco, els partits d'esquerra a
# dreta i, a sota, els blocs i la calculadora de majories (web/hemi.js). Torna
# en lloc de la barra d'escons del 16/12. Idea presa de globalelectionsimulator.com
# (nomes la idea: el codi i el dibuix son propis). La disposicio ha de ser la
# mateixa que la de PBHemi.layout a web/hemi.js: si canvia aqui, canvia alla.
_BLOCS = {"left": ("#d8443a", "Esquerra", "Izquierda"), "centre": ("#d9a227", "Centre", "Centro"),
          "right": ("#2f6fd0", "Dreta", "Derecha"), "none": ("#8a8f9c", "Sense posició", "Sin posición"),
          "other": ("#8a8f9c", "Altres", "Otros")}


def _bloc_name(b, lang):
    """Nom d'un bloc de l'hemicicle en l'idioma de la pagina."""
    return i18n.tx({"es": _BLOCS[b][2], "ca": _BLOCS[b][1]}).get(lang, _BLOCS[b][1])


@lru_cache(maxsize=1)
def _coalitions() -> dict:
    """{pais: [{id, name_ca, name_es, parties}]}: les coalicions declarades a
    config/sources.yaml (Italia: centredreta i centreesquerra)."""
    raw = yaml.safe_load((ROOT / "config" / "sources.yaml").read_text(encoding="utf-8")) or {}
    out = {}
    for e in raw.get("elections") or []:
        co = ((e.get("chamber") or {}).get("coalitions") or e.get("coalitions"))
        if co and e.get("country"):
            out.setdefault(e["country"], co)
    return out


def hemi_layout(n):
    """Posicions (x, y) de `n` escons en un semicercle de radi 100, d'esquerra a
    dreta, i el radi de cada punt. Files proporcionals al radi, com sempre."""
    if n <= 0:
        return [], 0
    rows = max(1, round(math.sqrt(0.273 * n) + 0.5))
    inner = 0.4 if rows > 1 else 1.0
    radii = [inner + (1 - inner) * i / (rows - 1) for i in range(rows)] if rows > 1 else [1.0]
    tot = sum(radii)
    raw = [n * r / tot for r in radii]
    counts = [int(x) for x in raw]
    for i in sorted(range(rows), key=lambda i: raw[i] - counts[i], reverse=True)[:n - sum(counts)]:
        counts[i] += 1
    seats = []
    for r, c in zip(radii, counts):
        for j in range(c):
            th = math.pi * (1 - j / (c - 1)) if c > 1 else math.pi / 2
            seats.append((th, r))
    seats.sort(key=lambda s: (-round(s[0], 9), s[1]))
    arc = min(math.pi * r / max(c - 1, 1) for r, c in zip(radii, counts) if c)
    gap = (1 - inner) / (rows - 1) if rows > 1 else arc
    dot = 100 * 0.44 * min(arc, gap)
    return [(round(100 * r * math.cos(th), 2), round(-100 * r * math.sin(th), 2)) for th, r in seats], round(dot, 2)


_POSITION_CA = {"extrema esquerra": -3, "esquerra radical": -2.5, "esquerra": -2, "centreesquerra": -1,
                "centrisme": 0, "centredreta": 1, "dreta": 2, "ultradreta": 3, "extrema dreta": 3,
                "esquerra a extrema esquerra": -2.5}


def _wpos(code, country):
    ideo = (parties.ideology(code, country) if code and country else None) or {}
    p = _POSITION.get((ideo.get("es") or {}).get("position"))
    return p if p is not None else _POSITION_CA.get((ideo.get("ca") or {}).get("position"))


def hemicycle(rows, country="", key="seats", majority=None, total=None, lang="ca", blocs=True):
    """Les dades de l'hemicicle: grups en ordre esquerra-dreta, blocs (les
    coalicions declarades o, si no n'hi ha, la posicio de Wikidata), punts i
    majoria."""
    es = lang == "es"
    co = _coalitions().get(country) or []
    in_co = {p: c for c in co for p in c["parties"]}
    order = parties._order().get(country) or {}
    groups = []
    for r in rows or []:
        s = int(r.get(key) or 0)
        if not s:
            continue
        code = r.get("code") or ""
        if r.get("fam") and code not in order:          # enquestes municipals: "?BCOMU" -> la familia
            code = r["fam"]
        pos = r["lr"] if r.get("lr") is not None else _wpos(code, country)
        if code == "OTHER":
            bloc = "other"
        elif co:
            bloc = in_co[code]["id"] if code in in_co else "other"
        else:
            bloc = "none" if pos is None else "left" if pos < 0 else "right" if pos > 0 else "centre"
        groups.append({"k": code, "n": r.get("person") or r.get("name") or _bloc_name("other", lang),
                       "c": r.get("color") or "#9E9E9E", "s": s, "pos": pos, "b": bloc})
    if not groups:
        return None
    # Eix: l'ordre curat de parties.yaml (_order) si el pais en te; si no, la
    # posicio de Wikidata. Les coalicions van juntes, al lloc mitja dels seus.
    known = [order[g["k"]] for g in groups if g["k"] in order]
    mid = sum(known) / len(known) if known else 0
    # Un partit que no es a _order pero te posicio: al costat dels de _order
    # que tenen la mateixa posicio (o la mes propera) a Wikidata.
    anchors = [(p, i) for c, i in order.items() if (p := _wpos(c, country)) is not None] if order else []

    def val(g):
        if order:
            if g["k"] in order:
                return order[g["k"]]
            if g["pos"] is not None and anchors:
                d = min(abs(p - g["pos"]) for p, _ in anchors)
                near = [i for p, i in anchors if abs(p - g["pos"]) == d]
                return sum(near) / len(near) + 0.5
            return mid
        return g["pos"] if g["pos"] is not None else 0
    cmean = {}
    for c in co:
        vs = [val(g) for g in groups if g["b"] == c["id"]]
        cmean[c["id"]] = sum(vs) / len(vs) if vs else mid
    groups.sort(key=lambda g: (g["k"] == "OTHER", cmean.get(g["b"], val(g)), val(g)))
    seated = sum(g["s"] for g in groups)
    n = max(seated, int(total or 0))
    if n > seated:
        groups.append({"k": "", "n": i18n.tr2(es, "Sin asignar", "Sense assignar"), "c": "#c9c6bf",
                       "s": n - seated, "pos": None, "b": "free"})
    pts, dot = hemi_layout(n)
    dots, i = [], 0
    for gi, g in enumerate(groups):
        for _ in range(g["s"]):
            x, y = pts[i]; i += 1
            dots.append((x, y, gi, g["c"]))
    out_blocs = []
    if not blocs:
        defs = []
    elif co:
        defs = [(c["id"], "#d8443a" if c["id"] == "csx" else "#2f6fd0" if c["id"] == "cdx" else "#d9a227",
                 i18n.tx({"es": c["name_es"], "ca": c["name_ca"]}).get(lang, c["name_ca"])) for c in co]
        defs.sort(key=lambda d: cmean.get(d[0], 0))
        defs.append(("other", _BLOCS["other"][0], _bloc_name("other", lang)))
    else:
        defs = [(b, _BLOCS[b][0], _bloc_name(b, lang)) for b in ("left", "centre", "right", "none", "other")]
    for bid, color, name in defs:
        s = sum(g["s"] for g in groups if g["b"] == bid)
        if s:
            out_blocs.append({"id": bid, "c": color, "n": name, "s": s, "maj": bool(majority and s >= majority)})
    return {"groups": groups, "dots": dots, "dot": dot, "n": n, "majority": majority,
            "blocs": out_blocs, "coalitions": bool(co), "has_blocs": bool(blocs)}


def hemi_svg(h, label="", mini=False) -> str:
    """El semicercle en SVG (tambe per als grafics per inserir, sense JS)."""
    if not h:
        return ""
    pad = h["dot"] + 2
    circ = "".join(f'<circle cx="{x}" cy="{y}" r="{h["dot"]}" fill="{c}" data-g="{g}"/>' for x, y, g, c in h["dots"])
    maj = h["majority"]
    mid = (f'<line class="hm" x1="0" y1="-{100 + pad}" x2="0" y2="-34" />' if maj else "")
    txt = (f'<text class="hn" x="0" y="-8" text-anchor="middle">{maj}</text>' if maj else "")
    lab = escape(label)
    return (f'<svg class="hemisvg{" mini" if mini else ""}" viewBox="{-100 - pad} {-100 - pad} {200 + 2 * pad} {100 + 2 * pad}" '
            f'role="img" aria-label="{lab}">{mid}<g>{circ}</g>{txt}</svg>')


_PARTICLES = {"de", "del", "la", "las", "los", "i", "y", "e", "da", "das", "dos"}


def title_name(name):
    """Infoelectoral escriu alguns noms del 2023 en majuscules ("MERITXELL BATET
    LAMAÑA"): els passa a "Meritxell Batet Lamaña". La resta, tal qual."""
    if not name or name.upper() != name:
        return name
    words = []
    for i, w in enumerate(name.lower().split()):
        words.append(w if (i and w in _PARTICLES) else "-".join(x[:1].upper() + x[1:] for x in w.split("-")))
    return " ".join(words)


def ad_block(cfg, name, lang):
    """Un bloc d'anunci.

    Si no hi ha identificador d'AdSense configurat no escriu res: aixi el lloc
    es pot desenvolupar, provar i fins i tot publicar sense carregar cap
    rastrejador ni demanar consentiment de res.
    """
    client = (cfg.get("publicidad") or {}).get("adsense_client") or ""
    slot = ((cfg.get("publicidad") or {}).get("slots") or {}).get(name) or ""
    if not client or not slot:
        return ""
    return (
        '<aside class="ad">'
        f'<span class="adlabel">{i18n.t("ad_label", lang)}</span>'
        '<ins class="adsbygoogle" style="display:block" '
        f'data-ad-client="{client}" data-ad-slot="{slot}" '
        'data-ad-format="auto" data-full-width-responsive="true"></ins>'
        '</aside>')


def render_page(env, cfg, template, lang, canonical, alternates, title,
                description, structured=None, **ctx):
    site = cfg["site"]
    depth = len([p for p in canonical.strip("/").split("/") if p])
    # Les xifres i les dates de la pagina, amb el format del seu idioma (25/12/2026).
    i18n.CURRENT.set(lang)
    if lang in i18n.EXTRA:
        # Fase 2: cada {es, ca} de les dades, completat amb el frances, l'angles i l'italia.
        i18n.fill(ctx)
    if lang in i18n.RENDERED and not ctx.get("noindex"):
        i18n.RENDERED[lang].add(canonical)
    # Selector d'idioma: els idiomes en que existeix aquesta pagina, en ordre fix.
    langs = [(code, i18n.NAMES[code], alternates[code]) for code in i18n.ALL if code in alternates]
    return env.get_template(template).render(
        lang=lang,
        fr=lang == "fr", en=lang == "en", it=lang == "it",
        langs=langs,
        locale=i18n.LOCALES.get(lang, "es_ES"),
        root="../" * depth,
        base_url=site["base_url"].rstrip("/"),
        site_name=site["name"],
        canonical=canonical,
        alternates=alternates,
        other_lang_url=alternates.get("ca" if lang == "es" else "es", "/"),
        title=title,
        description=description,
        structured_data=structured,
        built_on=dt.date.today().strftime("%d/%m/%Y"),
        adsense_client=(cfg.get("publicidad") or {}).get("adsense_client") or "",
        ga_id=(cfg.get("analitica") or {}).get("ga_measurement_id") or "",
        paths={k: v for k, v in i18n.PATHS.items() if k in i18n.LANGS or k == lang},
        t=lambda key: i18n.t(key, lang),
        page=lambda key: i18n.page_for(key, lang),
        link=lambda key, lg=None: i18n.link(key, lg or lang),
        # Text curt en cinc idiomes dins d'una plantilla: tr(es="…", ca="…", fr="…").
        # Si en falta un, el castella. Nomes literals escrits a la plantilla.
        tr=lambda **kw: Markup(kw.get(lang) or kw.get("es", "")),
        ad=lambda name: Markup(ad_block(cfg, name, lang)),
        abroad=cfg.get("_abroad") or [],
        **ctx)


def write(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _qualifier(area, level, parent, kind):
    """Que va entre parentesis darrere del nom, per distingir pagines homonimes.

    Hi ha vint-i-un municipis que comparteixen nom amb un altre d'una altra
    provincia, i set comunitats uniprovincials on comunitat i provincia es diuen
    igual. Amb el nom sol, dues pagines diferents tenen el mateix titol i
    competeixen entre elles al cercador.
    """
    if level == "municipality" and parent and parent != area["name"]:
        return parent
    return kind


def _titles(area, kind, top, lang, level, parent, year=None):
    tag = _qualifier(area, level, parent, kind)
    year = year or BASELINE_YEAR
    if lang == "es":
        return (f"{area['name']} ({tag}): resultados electorales {year} "
                f"y estimación de voto",
                f"Resultados de {area['name']} ({tag}) en las generales de "
                f"{year}: {top} fue la fuerza más votada. Datos oficiales "
                f"del Ministerio del Interior y estimación de voto actualizada.")
    return (f"{area['name']} ({tag}): resultats electorals {year} "
            f"i estimació de vot",
            f"Resultats de {area['name']} ({tag}) a les generals del "
            f"{year}: {top} va ser la força més votada. Dades oficials "
            f"del Ministeri de l'Interior i estimació de vot actualitzada.")


def territory_pages(env, cfg, data, urls, prov_region):
    """Una pagina per territori i idioma. Es el gruix del lloc."""
    # Nomes territoris que existeixen de debo. es-atlas porta uns quants codis
    # municipals amb prefixos 53 i 54 que no corresponen a cap provincia real,
    # i sense aquest filtre el generador els buscaria i petaria.
    municipalities_of, provinces_of = {}, {}
    for code in data["names"]["municipality"]:
        if ("municipality", code) in urls:
            municipalities_of.setdefault(code[:2], []).append(code)
    for prov, region in prov_region.items():
        if ("province", prov) in urls and ("region", region) in urls:
            provinces_of.setdefault(region, []).append(prov)
    for prov in municipalities_of:
        municipalities_of[prov].sort(key=lambda c: data["names"]["municipality"].get(c, ""))

    # Quins territoris acaben tenint pagina de debo. es-atlas inclou Gibraltar i
    # uns quants codis amb prefix 53 i 54 que no son municipis espanyols i no
    # tenen cap resultat electoral. Sense retornar aquest conjunt, el sitemap i
    # la portada els enllacen i el lloc surt amb 168 adreces mortes.
    written_keys = set()
    for level in ("region", "province", "municipality"):
        for code, name in sorted(data["names"][level].items()):
            rows = area_rows(data, level, code)
            if not rows:
                continue          # territoris sense dades: no es publica una pagina buida
            info = data["meta"].get((level, code)) or {}
            area = {"code": code, "name": info.get("name") or name,
                    "census": (censuslib.total("es-general", level, code) or info.get("census")),
                    # CER / CERA del cens del 29N (INE), per al desglossament de la capcalera.
                    "census_split": censuslib.load("es-general").get((level, code)),
                    "valid_votes": info.get("valid_votes")}
            dh = dhondt_for(data, code) if level == "province" else None
            sim = (simulator_for(data, level, code)
                   if level in ("province", "region") else None)
            # Autoescape esta desactivat en aquestes plantilles (acaben en .j2),
            # aixi que el JSON surt tal qual. Escapar `<` evita que un nom amb
            # `</script>` a dins tanqui l'etiqueta abans d'hora.
            sim_json = (json.dumps(sim, ensure_ascii=False).replace("<", "\\u003c")
                        if sim else None)
            dep = deputies_for(data, code) if level == "province" else None
            sen = senate_for(data, code) if level == "province" else None
            mesas = mesa_table(data, code, rows) if level == "municipality" else None
            districts = district_table(data, code, rows) if level == "municipality" else None
            secmap = section_map(data, code, rows) if level == "municipality" else None
            if secmap:
                # Contorns + dades en un sol fitxer, que el navegador nomes
                # baixa quan algu obre la fitxa (no va dins de l'HTML).
                geo_doc = json.loads((SECCIONS / f"{code}.json").read_text(encoding="utf-8"))
                geo_doc["d"] = secmap
                if len({k.split("-")[0] for k in geo_doc["s"]}) > 1:
                    geo_doc["db"], geo_doc["dl"] = seccions.district_outlines(geo_doc)
                write(DIST / "assets" / "seccions" / f"{code}.json",
                      json.dumps(geo_doc, ensure_ascii=False, separators=(",", ":")))
            mag = data["magnitude"].get(code) if level == "province" else None

            for lang in i18n.LANGS:
                canonical = urls[(level, code)][lang]
                crumbs, children, siblings = [], [], []
                ch_title = si_title = ""

                if level == "municipality":
                    region = (data["region_of"]["municipality"].get(code)
                              or prov_region.get(code[:2]))
                    if region and ("region", region) in urls:
                        crumbs.append({"name": data["names"]["region"].get(region, region),
                                       "url": urls[("region", region)][lang]})
                    if ("province", code[:2]) in urls:
                        crumbs.append({"name": data["names"]["province"].get(code[:2], code[:2]),
                                       "url": urls[("province", code[:2])][lang]})
                    # Enllacos cap als veins de la mateixa provincia. Son el cami
                    # pel qual un cercador arriba als municipis petits: a Cabra de
                    # Mora no hi enllaca ningu mes.
                    peers = municipalities_of.get(code[:2], [])
                    pos = peers.index(code) if code in peers else 0
                    ring = [c for c in peers[max(0, pos - 12):pos + 13] if c != code]
                    siblings = [{"name": data["names"]["municipality"][c],
                                 "url": urls[("municipality", c)][lang]} for c in ring]
                    si_title = (i18n.t("municipalities_of", lang) + " "
                                + data["names"]["province"].get(code[:2], ""))

                elif level == "province":
                    region = prov_region.get(code)
                    if region and ("region", region) in urls:
                        crumbs.append({"name": data["names"]["region"].get(region, region),
                                       "url": urls[("region", region)][lang]})
                    children = [{"name": data["names"]["municipality"][c],
                                 "url": urls[("municipality", c)][lang]}
                                for c in municipalities_of.get(code, [])]
                    ch_title = i18n.t("municipalities_of", lang) + " " + area["name"]

                else:
                    children = [{"name": data["names"]["province"].get(p, p),
                                 "url": urls[("province", p)][lang]}
                                for p in sorted(provinces_of.get(code, []),
                                                key=lambda p: data["names"]["province"].get(p, ""))]
                    ch_title = i18n.t("provinces_of", lang) + " " + area["name"]

                kind = LEVEL_NAME[level][lang]
                with_real = [x for x in rows if x["share"] is not None]
                winner = max(with_real, key=lambda x: x["share"])["name"] if with_real                     else rows[0]["name"]
                parent = (data["names"]["province"].get(code[:2])
                          if level == "municipality" else None)
                title, desc = _titles(area, kind, winner, lang, level, parent, info.get("year"))
                structured = json.dumps({
                    "@context": "https://schema.org",
                    "@type": "Dataset",
                    "name": title,
                    "description": desc,
                    "isAccessibleForFree": True,
                    "creator": {"@type": "Organization", "name": cfg["site"]["name"]},
                    "spatialCoverage": {"@type": "Place", "name": area["name"]},
                    "license": "https://creativecommons.org/licenses/by/4.0/",
                }, ensure_ascii=False)

                html = render_page(
                    env, cfg, "territory.html.j2", lang, canonical,
                    urls[(level, code)], title, desc, structured,
                    area=area, rows=[r for r in rows if not r["minor"]],
                    minor_rows=[r for r in rows if r["minor"]],
                    no_seat=unrepresented(rows, level, area["valid_votes"]),
                    level=level,
                    lede=lede_for(data, level, code, rows, lang),
                    baseline_year=info.get("year") or BASELINE_YEAR, magnitude=mag,
                    dhondt=dh, deputies=dep, senate=sen, simulator=sim_json, mesas=mesas,
                    secmap=bool(secmap), districts=districts,
                    renda=(rendalib.load().get((level, code)) if level == "municipality" else None),
                    social=_social(code, lang) if level == "municipality" else None,
                    municipal=_municipal(code) if level == "municipality" else None,
                    crumbs=crumbs, children=children, children_title=ch_title,
                    siblings=siblings, siblings_title=si_title)
                write(DIST / canonical.strip("/") / "index.html", html)
                written_keys.add((level, code))
    return written_keys


def visible(color):
    """Un color de partit gairebe negre (la CDU, per exemple) no es veu sobre el
    fons fosc: es pinta amb el color del text, que canvia amb el tema."""
    c = (color or "").lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    try:
        r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    except ValueError:
        return color
    return "var(--ink)" if 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.13 else color

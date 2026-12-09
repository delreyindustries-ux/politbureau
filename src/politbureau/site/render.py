"""Renderitzat de les pagines: plantilles, blocs d'anunci i fitxes de territori."""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

from .. import census as censuslib
from .. import parties
from .. import renda as rendalib
from ..geo import seccions
from . import i18n
from .build import (BASELINE_YEAR, DIST, LEVEL_NAME, SECCIONS, WEB, area_rows, deputies_for, senate_for,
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
                     "pct27": p27, "seats27": s27, "brand": _brand(name, pcode, code, fam)})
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


def make_env():
    env = Environment(loader=FileSystemLoader(str(WEB / "templates")),
                      autoescape=select_autoescape(["html", "xml"]),
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["thousands"] = thousands
    env.filters["vis"] = visible
    env.filters["pct"] = pct
    env.filters["title_name"] = title_name
    env.filters["chamber_json"] = chamber_json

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
             "extrema derecha": 3}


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
    return env.get_template(template).render(
        lang=lang,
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
        paths=i18n.PATHS,
        t=lambda key: i18n.t(key, lang),
        page=lambda key: i18n.page_for(key, lang),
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


def _titles(area, kind, top, lang, level, parent):
    tag = _qualifier(area, level, parent, kind)
    if lang == "es":
        return (f"{area['name']} ({tag}): resultados electorales {BASELINE_YEAR} "
                f"y estimación de voto",
                f"Resultados de {area['name']} ({tag}) en las generales de "
                f"{BASELINE_YEAR}: {top} fue la fuerza más votada. Datos oficiales "
                f"del Ministerio del Interior y estimación de voto actualizada.")
    return (f"{area['name']} ({tag}): resultats electorals {BASELINE_YEAR} "
            f"i estimació de vot",
            f"Resultats de {area['name']} ({tag}) a les generals del "
            f"{BASELINE_YEAR}: {top} va ser la força més votada. Dades oficials "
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
                title, desc = _titles(area, kind, winner, lang, level, parent)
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
                    baseline_year=BASELINE_YEAR, magnitude=mag,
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

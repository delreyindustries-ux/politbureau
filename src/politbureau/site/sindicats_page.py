"""Pagina "Eleccions sindicals" (09/12/2026): nomes resultats, per regions i
sectors, de totes les fonts obertes que hi ha (sindicats.py):

- Catalunya, personal amb l'Estatut dels treballadors (Idescat 15320), des del
  1999, amb provincies i comarques.
- Catalunya, funcionaris (Idescat 15321), des del 1999, amb provincies i comarques.
- Illes Balears, per sector d'activitat (CNAE) i per conveni (Govern balear, CC BY).
- Navarra, Administracio de la Comunitat Foral per ambit (Govern de Navarra, CC BY 4.0).
"""
from __future__ import annotations

from .. import sindicats
from . import i18n
from .build import DIST
from .render import render_page, write

ALT = "ALT"
GREY = "#9e9e9e"
COLORS = {"CCOO": "#c62828", "UGT": "#ef6c00", "USOC": "#1565c0", "USO": "#1565c0",
          "CGT": "#8e44ad", "IAC": "#2e7d32", "CSIF": "#00838f", "LAB": "#6a1b9a",
          "ELA": "#2e7d32", "AFAPNA": "#d81b60", "SMN-CESM": "#5d4037", "ANPE": "#3949ab",
          "INTERSINDICAL": "#2e7d32", "STEI INTERSINDICAL": "#558b2f", "FSIE": "#3949ab",
          "FETICO": "#00838f", ALT: GREY}
EXTRA = ["#5d4037", "#3949ab", "#00897b", "#ad1457", "#827717", "#455a64"]

# Noms sencers (atribut title). La resta de sigles es mostren tal qual.
FULL = {
    "CCOO": ("Comissions Obreres", "Comisiones Obreras"),
    "UGT": ("Unió General de Treballadors", "Unión General de Trabajadores"),
    "USOC": ("Unió Sindical Obrera de Catalunya", "Unión Sindical Obrera de Cataluña"),
    "USO": ("Unió Sindical Obrera", "Unión Sindical Obrera"),
    "CGT": ("Confederació General del Treball", "Confederación General del Trabajo"),
    "IAC": ("Intersindical Alternativa de Catalunya", "Intersindical Alternativa de Catalunya"),
    "CSIF": ("Central Sindical Independent i de Funcionaris",
             "Central Sindical Independiente y de Funcionarios"),
    "ELA": ("Eusko Langileen Alkartasuna", "Eusko Langileen Alkartasuna"),
    "LAB": ("Langile Abertzaleen Batzordeak", "Langile Abertzaleen Batzordeak"),
    "SMN-CESM": ("Sindicat Mèdic de Navarra", "Sindicato Médico de Navarra"),
    "AFAPNA": ("Associació de Funcionaris de l'Administració Pública de Navarra",
               "Asociación de Funcionarios de la Administración Pública de Navarra"),
}

CNAE = {  # seccio: (ca, es, gran sector)
    "A": ("Agricultura, ramaderia i pesca", "Agricultura, ganadería y pesca", "agri"),
    "B": ("Indústries extractives", "Industrias extractivas", "ind"),
    "C": ("Indústria manufacturera", "Industria manufacturera", "ind"),
    "D": ("Energia elèctrica i gas", "Energía eléctrica y gas", "ind"),
    "E": ("Aigua, sanejament i residus", "Agua, saneamiento y residuos", "ind"),
    "F": ("Construcció", "Construcción", "cons"),
    "G": ("Comerç i reparació de vehicles", "Comercio y reparación de vehículos", "serv"),
    "H": ("Transport i emmagatzematge", "Transporte y almacenamiento", "serv"),
    "I": ("Hostaleria", "Hostelería", "serv"),
    "J": ("Informació i comunicacions", "Información y comunicaciones", "serv"),
    "K": ("Finances i assegurances", "Finanzas y seguros", "serv"),
    "L": ("Activitats immobiliàries", "Actividades inmobiliarias", "serv"),
    "M": ("Activitats professionals i tècniques", "Actividades profesionales y técnicas", "serv"),
    "N": ("Activitats administratives i auxiliars", "Actividades administrativas y auxiliares", "serv"),
    "O": ("Administració pública", "Administración pública", "serv"),
    "P": ("Educació", "Educación", "serv"),
    "Q": ("Sanitat i serveis socials", "Sanidad y servicios sociales", "serv"),
    "R": ("Activitats artístiques i recreatives", "Actividades artísticas y recreativas", "serv"),
    "S": ("Altres serveis", "Otros servicios", "serv"),
    "T": ("Llars que ocupen personal domèstic", "Hogares que emplean personal doméstico", "serv"),
    "U": ("Organismes extraterritorials", "Organismos extraterritoriales", "serv"),
}
BROAD = {"agri": ("Agricultura", "Agricultura"), "ind": ("Indústria", "Industria"),
         "cons": ("Construcció", "Construcción"), "serv": ("Serveis", "Servicios")}

# Ambits de l'Administracio foral de Navarra: el fitxer nomes en dona les sigles.
NA_AREAS = {
    "NUCL": ("Administració nucli", "Administración núcleo"),
    "SNSO": ("Servei Navarrès de Salut-Osasunbidea", "Servicio Navarro de Salud-Osasunbidea"),
    "DOC": ("Personal docent", "Personal docente"),
    "PF": ("Policia Foral", "Policía Foral"),
    "BBPC": ("Bombers i Protecció Civil", "Bomberos y Protección Civil"),
    "JUST": ("Justícia", "Justicia"),
    "HFN": ("Hisenda Foral", "Hacienda Foral"),
    "SNE": ("Servei Navarrès d'Ocupació", "Servicio Navarro de Empleo"),
    "ANADAP": ("Agència d'Autonomia i Desenvolupament de les Persones",
               "Agencia de Autonomía y Desarrollo de las Personas"),
    "ISPLN": ("Institut de Salut Pública i Laboral", "Instituto de Salud Pública y Laboral"),
    "IND": ("Institut de l'Esport i la Joventut", "Instituto del Deporte y Juventud"),
    "EUSK": ("Euskarabidea", "Euskarabidea"),
    "ANE": ("Agència d'Emergències", "Agencia de Emergencias"),
    "INAFI": ("Institut per a la Família i la Igualtat", "Instituto para la Familia e Igualdad"),
}
# El mateix sindicat amb sigles diferents segons l'any (fitxers de Navarra).
NA_UNION_ALIAS = {"SMN": "SMN-CESM", "STEE-EILAS": "STEILAS", "CSI-CSIF": "CSIF"}


def _pct(n, tot):
    return 100 * n / tot if n is not None and tot else None


def _row(name, values, total, codes, title=None, zero=False):
    """Fila de taula: `values` = {sindicat: representants} (tots els que hi ha);
    `codes` = columnes que es mostren; la resta va a ALT. `first` es el
    sindicat amb mes representants (entre tots, no nomes les columnes).
    `zero`: un sindicat que no hi es te 0 (Balears, Navarra); a l'Idescat, en
    canvi, una casella buida es una dada confidencial."""
    shown = {c: values.get(c, 0 if zero else None) for c in codes}
    known = [v for v in shown.values() if v is not None]
    alt = total - sum(known) if total is not None and len(known) == len(codes) else None
    cells = {c: {"n": n, "pct": _pct(n, total)} for c, n in shown.items()}
    cells[ALT] = {"n": alt, "pct": _pct(alt, total)}
    real = {c: v for c, v in values.items() if v and c not in ("Altres", ALT)}
    first = max(real, key=real.get) if real else None
    return {"name": name, "title": title, "elected": total, "cells": cells, "first": first}


def _color(code, i=0):
    return COLORS.get(code) or EXTRA[i % len(EXTRA)]


def _cols(codes, alt_ca, alt_es):
    out = [{"code": c, "color": _color(c, i), "ca": c, "es": c,
            "full_ca": FULL.get(c, (c, c))[0], "full_es": FULL.get(c, (c, c))[1]}
           for i, c in enumerate(codes)]
    out.append({"code": ALT, "color": GREY, "ca": alt_ca, "es": alt_es,
                "full_ca": alt_ca, "full_es": alt_es})
    return out


def _summary(now, before, cols):
    out = []
    for col in cols:
        a = now["cells"][col["code"]]
        b = before["cells"][col["code"]] if before else None
        out.append({**col, "n": a["n"], "pct": a["pct"],
                    "dn": a["n"] - b["n"] if b and a["n"] is not None and b["n"] is not None else None,
                    "dp": a["pct"] - b["pct"] if b and a["pct"] is not None and b["pct"] is not None else None})
    return out


def _chart(by_year, cols):
    """Linies SVG del % de cada columna, any a any. Coordenades ja calculades."""
    w, h, pad = 640, 220, 28
    ys = sorted(by_year)
    peak = max((by_year[y]["cells"][c["code"]]["pct"] or 0) for y in ys for c in cols)
    top = max(10, 10 * int(peak / 10 + 0.999))
    def x(i):
        return pad + i * (w - 2 * pad) / max(1, len(ys) - 1)
    def y(p):
        return h - pad - p * (h - 2 * pad) / top
    lines = []
    for col in cols:
        pts = [f"{x(i):.1f},{y(p):.1f}" for i, yr in enumerate(ys)
               if (p := by_year[yr]["cells"][col["code"]]["pct"]) is not None]
        lines.append({"color": col["color"], "points": " ".join(pts)})
    step = 10 if top <= 50 else 20
    grid = [{"y": f"{y(p):.1f}", "label": f"{p:.0f} %"} for p in range(0, top + 1, step)]
    ticks = [{"x": f"{x(i):.1f}", "label": yr} for i, yr in enumerate(ys)
             if int(yr) % 5 == 0 or i == len(ys) - 1]
    return {"w": w, "h": h, "pad": pad, "lines": lines, "grid": grid, "ticks": ticks,
            "first": ys[0], "last": ys[-1]}


def _slug_sort(name):
    from .. import parties
    return parties.slug(name)


def _idescat_block(data, codes, alt_ca, alt_es):
    """Bloc de l'Idescat (15320 o 15321): resum de l'ultim any, serie, provincies, comarques."""
    years = data.get("years") or {}
    by_year = {}
    for yr, g in years.items():
        tot = next((r for r in g["rows"] if r["kind"] == "total"), None)
        if tot:
            by_year[yr] = _row(tot["name"], tot["values"], tot["elected"], codes)
    if not by_year:
        return None
    last = max(by_year)
    prev = str(int(last) - 1) if str(int(last) - 1) in by_year else None
    g = years[last]
    cols = _cols(codes, alt_ca, alt_es)
    return {
        "last": last, "prev": prev, "first_year": min(by_year),
        "total": by_year[last]["elected"],
        "total_prev": by_year[prev]["elected"] if prev else None,
        "cols": cols, "summary": _summary(by_year[last], by_year.get(prev), cols),
        "chart": _chart(by_year, cols),
        "series": [{"year": y, **by_year[y]} for y in sorted(by_year, reverse=True)],
        "provinces": [_row(r["name"], r["values"], r["elected"], codes)
                      for r in g["rows"] if r["kind"] == "province"],
        "comarques": sorted((_row(r["name"], r["values"], r["elected"], codes)
                             for r in g["rows"] if r["kind"] == "comarca"),
                            key=lambda r: _slug_sort(r["name"])),
        "lead": by_year[last]["first"],
        "source": data.get("source"), "url": data.get("url"),
        "updated": g.get("updated"), "retrieved": data.get("retrieved"),
    }


def _sum(dicts):
    out = {}
    for d in dicts:
        for k, v in d.items():
            out[k] = out.get(k, 0) + v
    return out


def _balears_block(data):
    if not data.get("by_union"):
        return None
    by_union = data["by_union"]
    total = sum(by_union.values())
    ranked = sorted(by_union, key=lambda c: -by_union[c])
    big = [c for c in ranked if by_union[c] / total >= 0.01]        # >= 1 % del total
    table_codes = [c for c in ranked if by_union[c] / total >= 0.04]  # columnes de les taules
    cols_sum = _cols(big, "Altres", "Otros")
    head = _row("Illes Balears", by_union, total, big, zero=True)
    cols = _cols(table_codes, "Altres", "Otros")
    sec = data["by_section"]
    sectors = [{**_row(k, sec[k], sum(sec[k].values()), table_codes, zero=True),
                "ca": CNAE[k][0], "es": CNAE[k][1], "letter": k}
               for k in sorted(sec) if k in CNAE]
    broad = []
    for b, (ca, es) in BROAD.items():
        d = _sum(sec[k] for k in sec if k in CNAE and CNAE[k][2] == b)
        if d:
            broad.append({**_row(b, d, sum(d.values()), table_codes, zero=True), "ca": ca, "es": es})
    agreements = [_row(a["name"], a["by_union"], sum(a["by_union"].values()), table_codes, zero=True)
                  for a in data.get("by_agreement", [])[:15]]
    return {"total": total, "acts": data.get("acts"), "agreements_n": data.get("agreements"),
            "cols_sum": cols_sum, "summary": _summary(head, None, cols_sum), "cols": cols,
            "broad": broad, "sectors": sorted(sectors, key=lambda r: -(r["elected"] or 0)),
            "agreements": agreements, "lead": head["first"],
            "unions": data.get("unions", {}), "processes": sorted(data.get("by_process", {})),
            "source": data.get("source"), "url": data.get("url"), "license": data.get("license"),
            "file_updated": data.get("file_updated"), "retrieved": data.get("retrieved")}


def _navarra_block(data):
    years = data.get("years") or {}
    if not years:
        return None
    per_year = {}
    for yr, g in years.items():
        union_tot, union_area = {}, {}
        for grp in g["reps"].values():
            for u, x in grp.items():
                u = NA_UNION_ALIAS.get(u, u)
                union_tot[u] = union_tot.get(u, 0) + (x["total"] or 0)
                for a, n in x["areas"].items():
                    union_area.setdefault(a, {})
                    union_area[a][u] = union_area[a].get(u, 0) + n
        cen = g.get("census", {})
        per_year[yr] = {"tot": union_tot, "areas": union_area, "order": g["areas"],
                        "electors": sum((c.get("electors") or 0) for c in cen.values()),
                        "voters": sum((c.get("voters") or 0) for c in cen.values())}
    last = max(per_year)
    prevs = sorted(y for y in per_year if y < last)
    prev = prevs[-1] if prevs else None
    L = per_year[last]
    total = sum(L["tot"].values())
    ranked = sorted((u for u in L["tot"] if L["tot"][u]), key=lambda u: -L["tot"][u])
    big = [u for u in ranked if L["tot"][u] / total >= 0.03]
    table_codes = [u for u in ranked if L["tot"][u] / total >= 0.05]
    cols_sum = _cols(big, "Altres", "Otros")
    head = _row("Navarra", L["tot"], total, big, zero=True)
    before = (_row("Navarra", per_year[prev]["tot"], sum(per_year[prev]["tot"].values()), big, zero=True)
              if prev else None)
    cols = _cols(table_codes, "Altres", "Otros")
    areas = []
    for a in L["order"]:
        d = L["areas"].get(a)
        if not d or not sum(d.values()):
            continue
        ca, es = NA_AREAS.get(a, (a, a))
        areas.append({**_row(a, d, sum(d.values()), table_codes, zero=True), "ca": ca, "es": es})
    areas.sort(key=lambda r: -(r["elected"] or 0))
    series = []
    for y in sorted(per_year, reverse=True):
        t = per_year[y]["tot"]
        series.append({"year": y, **_row(y, t, sum(t.values()), big, zero=True),
                       "turnout": _pct(per_year[y]["voters"], per_year[y]["electors"])})
    return {"last": last, "prev": prev, "total": total,
            "total_prev": sum(per_year[prev]["tot"].values()) if prev else None,
            "electors": L["electors"], "voters": L["voters"],
            "turnout": _pct(L["voters"], L["electors"]),
            "cols_sum": cols_sum, "summary": _summary(head, before, cols_sum),
            "cols": cols, "areas": areas, "series": series,
            "years": sorted(per_year), "lead": head["first"],
            "source": data.get("source"), "url": data.get("url"), "license": data.get("license"),
            "retrieved": data.get("retrieved")}


def sindicats_page(env, cfg) -> int:
    from .pages import _fdate, _fmt
    cat = _idescat_block(sindicats.load("catalunya"), ["CCOO", "UGT", "USOC", "CGT"],
                         "Altres i no afiliats", "Otros y no afiliados")
    if not cat:
        return 0
    func = _idescat_block(sindicats.load("catalunya_funcionaris"), ["CCOO", "UGT", "IAC", "CSIF"],
                          "Altres", "Otros")
    ib = _balears_block(sindicats.load("balears"))
    na = _navarra_block(sindicats.load("navarra"))
    ctx = dict(cat=cat, func=func, ib=ib, na=na, fdate=_fdate, fmt=_fmt)
    for lang in i18n.langs_for("unions"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("unions", lang)
        es = lang == "es"
        title = (i18n.tr2(es, "Elecciones sindicales: resultados por regiones y sectores", "Eleccions sindicals: resultats per regions i sectors"))
        desc = (i18n.tr2(es, "Delegados elegidos en las elecciones sindicales, sindicato a sindicato: Cataluña "
                "(empresas y funcionarios, desde 1999, por provincias y comarcas), Illes Balears por "
                "sector de actividad y Navarra por ámbito de la Administración foral. Datos oficiales abiertos.", "Delegats elegits a les eleccions sindicals, sindicat a sindicat: Catalunya (empreses i "
                "funcionaris, des del 1999, per províncies i comarques), les Illes Balears per sector "
                "d'activitat i Navarra per àmbit de l'Administració foral. Dades oficials obertes."))
        html = render_page(env, cfg, "unions.html.j2", lang, canonical,
                           {lg: i18n.page_url("unions", lg) for lg in i18n.langs_for("unions")},
                           title, desc, **ctx)
        write(DIST / canonical.strip("/") / "index.html", html)
    cfg.setdefault("_extra_pages", []).append("unions")
    return 1


# Fase 4 (26/12/2026): taules de text en frances, angles i italia.
i18n.fill_constants(globals())

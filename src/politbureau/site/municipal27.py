"""Pagina de l'estimacio de les municipals del 23/05/2027 (03/12/2026).

Tot surt de municipals.prepare(): el resultat de cada municipi el 2023, mogut
partit a partit com van canviar les generals entre el 23J i el 29N, i repartit
amb la llei d'Hondt. Als ajuntaments amb enquestes propies (Barcelona, Madrid,
Valencia, Saragossa) mana la mitjana d'enquestes. Aqui nomes se suma i es mostra.
"""
from __future__ import annotations

from .. import municipals, parties
from . import i18n
from .build import DIST
from .render import render_page, write

ORDER = ("PP", "PSOE", "VOX", "SUMAR", "ERC", "JUNTS", "EHB", "PNV", "BNG", "CC", "UPN", "CUP", "AC",
         "CS", None)
NAMES = {
    "SUMAR": {"es": "Espacio de Sumar y Podemos", "ca": "Espai de Sumar i Podemos"},
    "CS": {"es": "Ciudadanos", "ca": "Ciutadans"},
    "AC": {"es": "Aliança Catalana", "ca": "Aliança Catalana"},
    None: {"es": "Listas locales y otras", "ca": "Llistes locals i altres"},
}
META = {"AC": "ALIANCA"}
COLORS = {"CS": "#EB6109", None: "#BDBDBD"}


def _fam_meta(f, lang):
    name = NAMES[f][lang] if f in NAMES else parties.meta(f, "ES")["name"]
    color = COLORS.get(f) or (parties.meta(META.get(f, f), "ES")["color"] if f else "#BDBDBD")
    return name, color


def _fdate(iso):
    return "/".join(reversed(iso.split("-"))) if iso else None


def context(lang, urls):
    proj = municipals.projected()
    data = municipals.load()
    if not proj or not data.get("munis"):
        return None
    munis = data["munis"]
    polls = proj.get("polls") or {}
    agg = {f: {"s23": 0, "s27": 0, "maj23": 0, "maj27": 0, "first27": 0} for f in ORDER}
    cities = []
    n_none23 = n_none27 = 0
    for code, pr in proj["munis"].items():
        m = munis[code]
        fams = [municipals.family(r[0], r[1], code) for r in m["r"]]
        won23 = [r[3] or 0 for r in m["r"]]
        for i, f in enumerate(fams):
            agg[f]["s23"] += won23[i]
        maj23 = next((i for i, s in enumerate(won23) if s > sum(won23) / 2), None)
        if maj23 is not None:
            agg[fams[maj23]]["maj23"] += 1
        else:
            n_none23 += 1
        poll = polls.get(code)
        if poll:
            # Ajuntament amb enquestes propies: els regidors de la mitjana.
            est = [(r["name"], r["seats"], r["share"], r["color"], r["fam"]) for r in poll["rows"]]
        else:
            est = [(municipals.label(m["r"][i][0], m["r"][i][1], code), pr["p"][i][1], pr["p"][i][0],
                    _fam_meta(fams[i], lang)[1] if fams[i]
                    else parties.meta(m["r"][i][1] or "?", "ES")["color"], fams[i])
                   for i in range(len(m["r"]))]
        total = sum(e[1] for e in est)
        for _n, s, _p, _c, f in est:
            agg[f]["s27"] += s
        maj = next((e for e in est if e[1] > total / 2), None)
        first = max(est, key=lambda e: e[2])
        if maj:
            agg[maj[4]]["maj27"] += 1
        else:
            n_none27 += 1
        agg[first[4]]["first27"] += 1
        if (m.get("pop") or 0) >= 50000:
            polled = municipals.polled().get(code)
            cities.append({"code": code, "name": m["n"], "pop": m["pop"], "s27": m["s27"],
                           "seats": [{"name": n, "seats": s, "color": c}
                                     for n, s, _p, c, _f in sorted(est, key=lambda e: -e[1]) if s],
                           "maj": maj[0] if maj else None, "first": first[0],
                           "url": (urls.get(("municipality", code)) or {}).get(lang),
                           "polled": (polled.get(lang) or polled["es"]) if polled else None,
                           "poll": ({"n": poll["polls"], "last": _fdate(poll["last"]),
                                     "stale": poll["stale"]} if poll else None)})
    rows = []
    fac = proj["factors"]
    before, after = proj["before"], proj["after"]
    for f in ORDER:
        a = agg[f]
        if not (a["s23"] or a["s27"]):
            continue
        name, color = _fam_meta(f, lang)
        rows.append({"key": f or "LOCAL", "name": name, "color": color, **a,
                     "diff": a["s27"] - a["s23"], "factor": fac.get(f)})
    open_munis = [m for m in munis.values() if m.get("open")]
    cities.sort(key=lambda c: -c["pop"])
    swing = []
    for f in ("PP", "PSOE", "VOX", "SUMAR", "ERC", "JUNTS", "EHB", "PNV", "BNG", "CC"):
        if f not in fac:
            continue
        name, color = _fam_meta(f, lang)
        b = before.get(f, 0) + (before.get("UPN", 0) if f == "PP" else 0)
        a = after.get(f, 0) + (after.get("PODEMOS", 0) if f == "SUMAR" else 0)
        swing.append({"name": name, "color": color, "before": b, "after": a, "factor": fac[f]})
    polled_cities = [c for c in cities if c["poll"]]
    return {"rows": rows, "cities": [c for c in cities if c["pop"] >= 100000],
            "cities_mid": [c for c in cities if c["pop"] < 100000], "swing": swing,
            "polled_cities": polled_cities,
            "n_est": len(proj["munis"]), "s27_est": sum(r["s27"] for r in rows),
            "s23_est": sum(r["s23"] for r in rows),
            "n_open": len(open_munis), "s27_open": sum(m.get("s27") or 0 for m in open_munis),
            "n_none23": n_none23, "n_none27": n_none27, "pop_year": data.get("pop_year"), "capitals_2026": bool(data.get("capitals_2026")),
            "provisional": proj.get("provisional"), "n_all": len(munis)}


def municipals_page(env, cfg, urls) -> bool:
    if not municipals.projected():
        return False
    from .pages import _fmt
    done = False
    for lang in i18n.langs_for("municipals"):
        i18n.CURRENT.set(lang)
        ctx = context(lang, urls)
        if not ctx:
            return False
        canonical = i18n.page_url("municipals", lang)
        html = render_page(
            env, cfg, "municipals.html.j2", lang, canonical,
            {lg: i18n.page_url("municipals", lg) for lg in i18n.langs_for("municipals")},
            (i18n.tr2(lang == "es", "Elecciones municipales de 2027: estimación de concejales", "Eleccions municipals del 2027: estimació de regidors")),
            (i18n.tr2(lang == "es", "Estimación de los concejales de cada partido en los municipios españoles para el 23 de mayo "
             "de 2027, con las encuestas de cada ciudad donde las hay y, en el resto, el resultado de 2023 "
             "y el cambio de voto entre las generales del 23J y el 29N.", "Estimació dels regidors de cada partit als municipis espanyols per al 23 de maig del 2027, amb "
             "les enquestes de cada ciutat on n'hi ha i, a la resta, el resultat del 2023 i el canvi de vot "
             "entre les generals del 23J i el 29N.")),
            None, fmt=_fmt, **ctx)
        write(DIST / canonical.strip("/") / "index.html", html)
        done = True
    if done:
        cfg.setdefault("_extra_pages", []).append("municipals")
    return done


# Fase 4 (26/12/2026): taules de text en frances, angles i italia.
i18n.fill_constants(globals())

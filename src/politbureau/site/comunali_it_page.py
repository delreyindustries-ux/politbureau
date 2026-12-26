"""Pagina "Municipals italianes 2027" (10/12/2026): la tanda de la primavera, les
capitals de provincia que voten i qui hi va guanyar l'ultima vegada
(data/comunali_it/2027.json, que fa politbureau.comunali_it). Les grans ciutats
enllacen la seva fitxa d'enquestes (sub-it-*) quan existeix."""
from __future__ import annotations

from .. import comunali_it
from . import i18n
from .build import DIST
from .render import render_page, write


def comunali_it_page(env, cfg) -> int:
    from .pages import _fdate, _fmt, abroad_elections, abroad_url
    data = comunali_it.load()
    if not data.get("capitals"):
        return 0
    live = set(cfg.get("_abroad") or [])
    elections = abroad_elections()
    italy = elections.get("it-general")
    for lang in i18n.langs_for("comunali_it"):
        i18n.CURRENT.set(lang)
        rows = []
        for c in sorted(data["capitals"], key=lambda r: (-(r.get("pop") or 0), r["it"])):
            sub = c.get("sub")
            rows.append({**dict.fromkeys(("pop", "mayor", "party", "r1", "r2", "y")), **c, "name": c.get(lang) or c.get("it") or c["es"], "region_name": i18n.tx(dict(c["region"])).get(lang) or c["region"]["es"], "inh": c.get("pop"),
                         "url": abroad_url(elections[sub], lang) if sub in live and sub in elections else None})
        canonical = i18n.page_url("comunali_it", lang)
        html = render_page(
            env, cfg, "comunali_it.html.j2", lang, canonical,
            {lg: i18n.page_url("comunali_it", lg) for lg in i18n.langs_for("comunali_it")},
            (i18n.tr2(lang == "es", "Elecciones municipales en Italia 2027: ciudades que votan", "Eleccions municipals a Itàlia 2027: ciutats que voten")),
            (i18n.tr2(lang == "es", "Las municipales italianas de la primavera de 2027: calendario, las 42 capitales de provincia "
             "que votan (Roma, Milán, Nápoles, Turín…) y quién ganó la última vez.", "Les municipals italianes de la primavera del 2027: calendari, les 42 capitals de província "
             "que voten (Roma, Milà, Nàpols, Torí…) i qui hi va guanyar l'última vegada.")),
            d=data, rows=rows, rnd=data["round"],
            italy_url=abroad_url(italy, lang) if italy and "it-general" in live else None,
            fdate=_fdate, fmt=_fmt)
        write(DIST / canonical.strip("/") / "index.html", html)
    cfg.setdefault("_extra_pages", []).append("comunali_it")
    return len(data["capitals"])


# Fase 4 (26/12/2026): taules de text en frances, angles i italia.
i18n.fill_constants(globals())

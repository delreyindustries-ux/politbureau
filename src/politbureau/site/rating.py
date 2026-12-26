"""Pagina de valoracio dels instituts d'enquestes (pla de ruta, fase 1).

Nomes llegeix config/pollster_ratings.json, que fa `politbureau instituts`.
"""
from __future__ import annotations

from .. import parties, pollsters
from . import i18n
from .build import DIST
from .render import render_page, write

LABEL = {"congreso-2016": "26J 2016", "congreso-2019a": "28A 2019",
         "congreso-2019n": "10N 2019", "congreso-2023": "23J 2023",
         "congreso-2026": "29N 2026"}
# Colors i noms de partits que ja no son al cataleg actual.
STYLE = {"CS": ("Cs", "#EB6109"), "PODEMOS": ("Unidas Podemos", "#683064")}
MIN_ELECTIONS = 2


def _party(code):
    if code in STYLE:
        name, color = STYLE[code]
        return {"code": code, "name": name, "color": color}
    m = parties.meta(code, "ES")
    return {"code": code, "name": m["name"], "color": m["color"]}


def context(live=None):
    data = pollsters.load()
    if not data:
        return None
    elections = []
    for e in data["elections"]:
        elections.append({**e, "label": LABEL.get(e["id"], e["id"]),
                          "parties": [_party(c) for c in e["main"]]})
    rated = [r for r in data["ratings"] if r["n"] >= MIN_ELECTIONS]
    others = sorted((r for r in data["ratings"] if r["n"] < MIN_ELECTIONS),
                    key=lambda r: r["pollster"].lower())
    for r in rated + others:
        r["labels"] = [LABEL.get(x, x) for x in r["elections"]]
    from .pages import _fdate, _fmt

    def signed(v):
        return "—" if v is None else ("+" if v > 0.05 else "−" if v < -0.05 else "") + _fmt(abs(v))

    return {"fmt": _fmt, "fdate": _fdate, "signed": signed, "world": world(live),
            "elections": elections, "rated": rated, "others": others,
            "computed": data["computed"], "window": data["window_days"],
            "main_share": data["main_share"], "min_elections": MIN_ELECTIONS,
            "beat": sum(1 for e in elections if e["average_mae"] < e["mean_mae"])}


def world(live=None):
    """L'institut que mes la va encertar a l'ultima eleccio de cada pais
    (config/last_error.json, `politbureau error-anterior`; 26/11/2026).
    `live`: les eleccions que tenen pagina aquesta vegada (cfg["_abroad"]); les
    altres no s'enllacen."""
    from .. import lasterror
    from .pages import abroad_elections
    els = abroad_elections()
    out = []
    for eid, r in (lasterror.load().get("elections") or {}).items():
        ps = r.get("pollsters") or []
        e = els.get(eid)
        if r.get("status") != "ok" or len(ps) < 2 or not e or not e.get("pub") or (live is not None and eid not in live):
            continue
        pub = e["pub"]
        from .pages import abroad_url
        out.append({"name": {"ca": pub["name_ca"], "es": pub["name_es"],
                             **{lg: i18n.country({**e, "id": eid}, lg)[0] for lg in i18n.EXTRA if i18n.has_country({**e, "id": eid}, lg)}},
                    "url": {"ca": f"/ca/enquestes-{pub['ca']}/#valoracio-instituts",
                            "es": f"/es/encuestas-{pub['es']}/#valoracio-instituts",
                            **{lg: abroad_url({**e, "id": eid}, lg) + "#valoracio-instituts" for lg in i18n.abroad_langs({**e, "id": eid}) if lg in i18n.EXTRA}},
                    "year": r["date"][:4], "n": len(ps), "best": ps[0], "worst": ps[-1],
                    "avg_mae": r["mae"], "mean_mae": round(sum(p["mae"] for p in ps) / len(ps), 2),
                    "beat": r["mae"] < sum(p["mae"] for p in ps) / len(ps)})
    return sorted(out, key=lambda x: x["name"]["ca"])


def rating_page(env, cfg):
    ctx = context(set(cfg.get("_abroad") or []) if "_abroad" in cfg else None)
    if not ctx:
        return 0
    for lang in i18n.langs_for("pollsters"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("pollsters", lang)
        html = render_page(
            env, cfg, "pollsters.html.j2", lang, canonical,
            {lg: i18n.page_url("pollsters", lg) for lg in i18n.langs_for("pollsters")},
            (i18n.tr2(lang == "es", "Valoración de los institutos de encuestas: quién acierta más", "Valoració dels instituts d'enquestes: qui l'encerta més")),
            (i18n.tr2(lang == "es", "Cuánto se equivocó cada instituto en las elecciones generales de 2016, 2019 y 2023, "
             "comparado con el resultado oficial.", "Quant es va equivocar cada institut a les eleccions generals del 2016, el 2019 i "
             "el 2023, comparat amb el resultat oficial.")),
            **ctx)
        write(DIST / canonical.strip("/") / "index.html", html)
    return len(ctx["rated"]) + len(ctx["others"])


# Fase 4 (26/12/2026): taules de text en frances, angles i italia.
i18n.fill_constants(globals())

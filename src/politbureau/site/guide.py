"""Guia del sistema electoral del Congres (21/11/2026).

Idea presa de les "guies de camp" dels simuladors electorals: com funciona el
sistema, amb l'aritmetica feta sobre un resultat real. Tot surt del resultat
oficial del 23/07/2023 (Ministeri de l'Interior) que ja fa servir la web:

  * quants vots valids hi ha per cada esco a cada provincia;
  * el repartiment d'Hondt pas a pas en una provincia petita (Avila, 3 escons);
  * on el llindar del 3 % canvia alguna cosa i on no.

Les regles: LOREG, arts. 162 (350 escons, 2 per provincia i 1 a Ceuta i a
Melilla, la resta per poblacio) i 163 (d'Hondt i 3 % a cada circumscripcio).
"""
from __future__ import annotations

from .. import parties
from . import i18n
from .build import DIST, ELECTION
from .render import render_page, write

EXAMPLE = "05"          # Avila: 3 escons, cinc partits amb vots seriosos
NAME_2023 = {"SUMAR": "Sumar"}   # el 2023 es presentava com a Sumar


def _name(p):
    return NAME_2023.get(p) or parties.meta(p, "ES", ELECTION)["name"]


def guide_page(env, cfg, data, conn=None) -> int:
    from .pages import _fdate                                  # noqa: F401
    mags = data.get("magnitude_real") or data["magnitude"]
    rows = []
    for code, m in mags.items():
        meta = data["meta"].get(("province", code)) or {}
        valid = meta.get("valid_votes")
        if not m or not valid:
            continue
        votes = data["real"].get(("province", code)) or {}
        top = sorted(votes.items(), key=lambda kv: -kv[1])
        # Quant vot cal en aquesta provincia per entrar (el quocient de l'ultim esco).
        def dh(run):
            won = {p: 0 for p in run}
            last = None
            for _ in range(m):
                w = max(run, key=lambda p: (run[p] / (won[p] + 1), run[p]))
                last = run[w] / (won[w] + 1)
                won[w] += 1
            return {p: n for p, n in won.items() if n}, last
        with_thr, last = dh({p: v for p, v in votes.items() if v >= 0.03 * valid})
        without, _ = dh(dict(votes))
        # El llindar nomes canvia alguna cosa si sense ell un partit hauria entrat.
        lost = [_name(p) for p in without if p not in with_thr]
        rows.append({"code": code, "name": data["names"]["province"].get(code, code), "seats": m,
                     "valid": valid, "per_seat": valid / m, "last": last,
                     "last_pct": 100.0 * last / valid if last else None, "lost": lost})
        _ = top
    if not rows:
        return 0
    rows.sort(key=lambda r: r["per_seat"])
    cheapest, dearest = rows[0], rows[-1]
    # Exemple pas a pas
    ex_votes = data["real"].get(("province", EXAMPLE)) or {}
    ex_m = mags.get(EXAMPLE)
    ex_valid = (data["meta"].get(("province", EXAMPLE)) or {}).get("valid_votes") or 1
    ex_parties = [p for p, v in sorted(ex_votes.items(), key=lambda kv: -kv[1]) if v >= 0.01 * ex_valid][:6]
    cells = []
    for p in ex_parties:
        cells += [(ex_votes[p] / d, p, d) for d in range(1, ex_m + 2)]
    winners = sorted(cells, key=lambda c: -c[0])[:ex_m]
    win_set = {(p, d) for _, p, d in winners}
    example = {"name": data["names"]["province"].get(EXAMPLE, EXAMPLE), "seats": ex_m, "valid": ex_valid,
               "divs": list(range(1, ex_m + 2)),
               "rows": [{"name": _name(p),
                         "color": parties.meta(p, "ES", ELECTION)["color"], "votes": ex_votes[p],
                         "pct": 100.0 * ex_votes[p] / ex_valid,
                         "q": [{"v": ex_votes[p] / d, "win": (p, d) in win_set,
                                "order": next((i + 1 for i, (_, pp, dd) in enumerate(winners) if pp == p and dd == d), None)}
                               for d in range(1, ex_m + 2)]} for p in ex_parties]}
    big = [r for r in rows if r["seats"] >= 15]
    # Guies dels parlaments autonomics (25/11/2026)
    from . import guide_regional
    try:
        regional = guide_regional.pages(env, cfg, data)
    except Exception as exc:                              # noqa: BLE001
        print(f"     avis: guies autonomiques no generades ({type(exc).__name__}: {exc})")
        regional = []
    # Guies dels parlaments estrangers (25/11/2026)
    foreign = []
    if conn is not None:
        from . import guide_foreign
        try:
            foreign = guide_foreign.pages(env, cfg, conn)
        except Exception as exc:                          # noqa: BLE001
            print(f"     avis: guies estrangeres no generades ({type(exc).__name__}: {exc})")
    for lang in i18n.langs_for("guide"):
        i18n.CURRENT.set(lang)
        es = lang == "es"
        canonical = i18n.page_url("guide", lang)
        html = render_page(
            env, cfg, "guide.html.j2", lang, canonical, {lg: i18n.page_url("guide", lg) for lg in i18n.langs_for("guide")},
            (i18n.tr2(es, "Cómo se vota al Congreso: provincias, d'Hondt y el umbral del 3 %", "Com es vota al Congrés: províncies, d'Hondt i el llindar del 3 %")),
            (i18n.tr2(es, "Guía del sistema electoral del Congreso con los números de 2023: cuántos votos cuesta un escaño en "
             "cada provincia y un reparto d'Hondt paso a paso.", "Guia del sistema electoral del Congrés amb els números del 2023: quants vots costa un escó a cada "
             "província i un repartiment d'Hondt pas a pas.")),
            rows=rows, cheapest=cheapest, dearest=dearest, example=example, big=big, regional=_x(regional), foreign=_x(foreign))
        write(DIST / canonical.strip("/") / "index.html", html)
    return len(rows)


# Fase 4 (26/12/2026): taules de text en frances, angles i italia.
i18n.fill_constants(globals())


def _x(items):
    """Fase 4: les guies de cada parlament encara son en castella i catala; des de
    les pagines en frances, angles i italia s'hi enllaca la castellana."""
    out = []
    for it in items or []:
        it = dict(it)
        for k in ("url", "urls", "name"):
            v = it.get(k)
            if isinstance(v, dict) and "es" in v:
                v = dict(i18n.tx(dict(v))) if k == "name" else dict(v)
                for lg in i18n.EXTRA:
                    v.setdefault(lg, v["es"])
                it[k] = v
        out.append(it)
    return out

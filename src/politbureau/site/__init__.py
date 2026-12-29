"""Generacio del lloc public estatic."""
from __future__ import annotations

import gzip
import shutil

from .. import db, parties
from . import pages as pagemod
from .build import DIST, ELECTION, gather, load_config, build_urls, thousands
from .render import make_env, territory_pages, write


def export_data(cfg):
    """Bolca les respostes de l'API a fitxers JSON.

    Es fa amb el client de proves del propi Flask en comptes de repetir les
    consultes: aixi el que serveix el lloc estatic es exactament el que servia
    l'API, i no hi ha dues implementacions que puguin acabar dient coses diferents.
    """
    from ..server import create_app
    client = create_app().test_client()

    endpoints = {
        "geoinfo": "/api/geoinfo",
        "elections": "/api/elections",
        "summary": f"/api/summary/{ELECTION}",
        "trend": f"/api/trend/{ELECTION}",
        "polls": f"/api/polls/{ELECTION}",
        "seats": f"/api/seats/{ELECTION}",
    }
    for level in ("municipality", "province", "region"):
        for layer in ("real", "projection"):
            endpoints[f"map-{level}-{layer}"] = \
                f"/api/map/{ELECTION}?level={level}&layer={layer}"

    out = DIST / "data"
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name, url in endpoints.items():
        resp = client.get(url, headers={"Accept-Encoding": "identity"})
        if resp.status_code != 200:
            print(f"     AVIS: {url} ha respost {resp.status_code}, es salta")
            continue
        body = resp.get_data()
        (out / f"{name}.json").write_bytes(body)
        (out / f"{name}.json.gz").write_bytes(gzip.compress(body, 6))
        written.append((name, len(body)))
    return written


def summary_highlights(cfg):
    """Les xifres estatals per a la portada: % i escons de cada partit."""
    conn = db.connect()
    seats = {r["party"]: r["seats"] for r in conn.execute(
        """SELECT party, seats FROM seat_projection
           WHERE election_id = ? AND level = 'chamber'""", (ELECTION,))}
    rows = conn.execute(
        """SELECT party, share FROM aggregate
           WHERE election_id = ? AND scope_code = '' ORDER BY share DESC LIMIT 10""",
        (ELECTION,)).fetchall()
    return [{**parties.meta(r["party"], "ES", ELECTION), "share": r["share"],
             "seats": seats.get(r["party"]), "ideo": parties.ideology(r["party"], "ES")} for r in rows if r["share"] >= 0.5]


def site_stats(conn):
    def q(s, *a):
        row = conn.execute(s, a).fetchone()
        if row is None or row[0] is None:
            raise RuntimeError(
                "La base de dades no porta resultats reals, no es pot generar el "
                "lloc.\n  Consulta sense resposta: " + " ".join(s.split())
                + "\n  Executa `politbureau build` abans de `politbureau site`."
            )
        return row[0]
    return {
        "municipalities": thousands(q(
            "SELECT COUNT(DISTINCT code) FROM election_result "
            "WHERE election='congreso-2023' AND level='municipality'")),
        "valid_votes": thousands(q(
            "SELECT valid_votes FROM election_result "
            "WHERE election='congreso-2023' AND level='national' LIMIT 1")),
        "polls": thousands(q("SELECT COUNT(*) FROM poll WHERE election_id=?", ELECTION)),
        "pollsters": q("SELECT COUNT(DISTINCT pollster) FROM poll WHERE election_id=?", ELECTION),
        "pollsters_used": _polls_in_average(conn),
        "pollster_weights": _pollster_weights(),
    }


def _polls_in_average(conn):
    """Enquestes que entren avui a la mitjana estatal: l'ultima de cada casa,
    amb els mateixos filtres d'antiguitat i mostra que aplica aggregate()."""
    import datetime as dt
    from ..build import load_polls
    today = dt.date.today()
    return sum(1 for p in load_polls(conn, ELECTION)
               if p["fieldwork_end"]
               and (today - dt.date.fromisoformat(p["fieldwork_end"])).days <= 90
               and not (p["sample_size"] and p["sample_size"] < 300))


def _pollster_weights():
    from ..build import pollster_weights
    return {k: (int(v) if float(v).is_integer() else v)
            for k, v in pollster_weights(ELECTION).items() if v != 1}


def run(clean=True):
    cfg = load_config()
    site = cfg["site"]
    if str(site.get("owner", "")).startswith("PENDENT"):
        print("  AVIS: config/site.yaml encara no te titular ni contacte.")
        print("        La LSSI-CE els exigeix a qualsevol web amb publicitat.")

    if clean and DIST.exists():
        # A Windows, si algu esta servint dist/ el rmtree falla a mitges i deixa
        # l'arbre trencat sense dir res. Val mes aturar-se i avisar que publicar
        # un lloc incomplet.
        failures = []
        shutil.rmtree(DIST, onerror=lambda f, p, e: failures.append(p))
        if failures:
            raise RuntimeError(
                f"no s'ha pogut esborrar dist/ ({len(failures)} fitxers en us). "
                "Segurament hi ha un servidor obert damunt d'aquesta carpeta: "
                "atura'l i torna-ho a provar.")
    DIST.mkdir(parents=True, exist_ok=True)

    conn = db.connect()
    print("1/6  Llegint la base de dades")
    data = gather(conn)
    urls, slugs, prov_region = build_urls(data)
    print(f"     {len(urls):,} territoris")

    env = make_env()

    # Franca i Italia: nomes si tenen mitjana. Es decideix abans de res perque
    # el menu de TOTES les pagines hi enllaca, i un enllac a una pagina que no
    # s'escriu tombaria la revisio.
    cfg["_abroad"] = [e for e in pagemod.abroad_elections() if pagemod.abroad_data(conn, e)]

    # Municipals del 2027 (03/12/2026): l'estimacio es calcula abans de les fitxes
    # de municipi, que la mostren, i de la portada, que enllaca a la pagina.
    from .. import municipals as _mun
    try:
        _mun.prepare(conn)
    except Exception as exc:                           # noqa: BLE001
        print(f"     avis: estimacio de les municipals no calculada ({type(exc).__name__}: {exc})")
    env.globals["mun27"] = bool(_mun.projected())

    print("2/6  Fitxes de territori")
    written = territory_pages(env, cfg, data, urls, prov_region)
    langs = len(cfg["site"]["languages"])
    print(f"     {len(written) * langs:,} pagines ({len(written):,} per idioma)")

    # A partir d'aqui nomes existeixen els territoris que TENEN pagina: el
    # sitemap, la portada i el cercador no poden enllacar el que no s'ha escrit.
    skipped = len(urls) - len(written)
    urls = {key: value for key, value in urls.items() if key in written}
    if skipped:
        print(f"     {skipped} territoris sense dades, exclosos de tot el lloc")

    print("3/6  Portada, mapa, metodologia i legals")
    fc = pagemod.home_page(env, cfg, data, urls, summary_highlights(cfg))
    pagemod.map_page(env, cfg)
    pagemod.method_page(env, cfg, site_stats(conn))
    n_part = pagemod.participation_page(env, cfg, urls)
    pagemod.strongholds_page(env, cfg, urls)
    # Les tres pestanyes per a municipals i autonomiques (05/12/2026).
    from . import tipus
    try:
        kinds = tipus.map_pages(env, cfg)
        n_k = tipus.strongholds_pages(env, cfg, urls) + tipus.participation_pages(env, cfg, urls)
        print(f"     mapa, feus i participacio per tipus d'eleccio: {', '.join(kinds)} ({n_k + 2 * len(kinds)} pagines mes)")
    except Exception as exc:                              # noqa: BLE001
        print(f"     avis: pestanyes per tipus d'eleccio no generades ({type(exc).__name__}: {exc})")
    pagemod.senate_page(env, cfg, urls, data.get("senate"))
    pagemod.society_page(env, cfg, conn)
    from . import sandbox
    from .build import as_2023
    if sandbox.sandbox_page(env, cfg, as_2023(data), conn=conn):
        print("     simulador electoral: pagina generada")
    from . import guide
    try:
        if guide.guide_page(env, cfg, as_2023(data), conn=conn):
            print("     guia del sistema electoral: generada")
    except Exception as exc:                              # noqa: BLE001
        print(f"     avis: guia no generada ({type(exc).__name__}: {exc})")
    from . import embeds
    try:
        if embeds.embed_pages(env, cfg, conn, fc):
            print("     grafics per inserir i pagina per a mitjans: generats")
    except Exception as exc:                              # noqa: BLE001
        print(f"     avis: grafics per inserir no generats ({type(exc).__name__}: {exc})")
    from . import governs_page
    if governs_page.governs_page(env, cfg):
        print("     qui governa el mon: pagina generada")
    from . import sindicats_page
    try:
        if sindicats_page.sindicats_page(env, cfg):
            print("     eleccions sindicals: pagina generada")
    except Exception as exc:                              # noqa: BLE001
        print(f"     avis: eleccions sindicals no generada ({type(exc).__name__}: {exc})")
    if pagemod.conversation_page(env, cfg, conn):
        print("     termometre de conversa: pagina generada")
    if pagemod.groups_page(env, cfg):
        print("     vot per col·lectius: pagina generada")
    from . import perfils_page
    try:
        if perfils_page.perfils_page(env, cfg):
            print("     perfils de votants: pagina generada")
    except Exception as exc:                              # noqa: BLE001
        print(f"     avis: perfils de votants no generats ({type(exc).__name__}: {exc})")
    from . import encert, historic, opendata, rating
    if encert.accuracy_page(env, cfg, conn):
        print("     encert del 29N: pagina generada")
    n_hist = historic.historic_page(env, cfg)
    print(f"     generals 1977-2023: {n_hist} eleccions")
    # Municipals del 2027 (19/11/2026): resultat del 2023 i regidors de cada municipi.
    from .. import municipals
    mun = municipals.load()
    if mun.get("munis"):
        import json as _json
        api = DIST / "api" / "v1"
        api.mkdir(parents=True, exist_ok=True)
        (api / "municipals-2027.json").write_bytes(_json.dumps(
            {"licence": {"name": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/",
                         "attribution": "Polit Bureau (politbureau.es), amb dades del Ministeri de "
                                        "l'Interior i de l'INE"},
             "fields": {"n": "nom", "pop": "habitants (padro)", "s27": "regidors 2027",
                        "s23": "regidors 2023", "v": "vots valids 2023",
                        "open": "llistes obertes (250 habitants o menys)",
                        "r": "[sigles, codi de partit, vots, regidors] del 2023",
                        "e27": "estimacio 2027: [% estimat, regidors estimats] per a cada fila de r"},
             **{k: v for k, v in mun.items() if k != "munis"},
             "estimate": ({"method": "swing proporcional 23J -> 29N per partit; llei d'Hondt, barrera del 5 %",
                           "factors": (_mun.projected() or {}).get("factors"),
                           "polls": {c: {"polls": v["polls"], "last": v["last"],
                                         "rows": [[r["name"], r["share"], r["seats"]] for r in v["rows"]]}
                                     for c, v in ((_mun.projected() or {}).get("polls") or {}).items()},
                           "polls_note": "als ajuntaments de 'polls' mana la mitjana d'enquestes, no e27"}
                          if _mun.projected() else None),
             "munis": {c: ({**m, "e27": ((_mun.projected() or {}).get("munis") or {})[c]["p"]}
                           if c in ((_mun.projected() or {}).get("munis") or {}) else m)
                       for c, m in mun["munis"].items()}},
            ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        print(f"     municipals 2027: {len(mun['munis'])} municipis a l'API")
    from . import municipal27
    if municipal27.municipals_page(env, cfg, urls):
        print("     municipals 2027: pagina de l'estimacio generada")
    n_rated = rating.rating_page(env, cfg)
    print(f"     valoracio d'instituts: {n_rated} instituts")
    n_files = opendata.opendata_page(env, cfg, conn, fc)
    print(f"     dades obertes: {n_files} fitxers CSV a dist/dades/")
    abroad = pagemod.abroad_pages(env, cfg, conn)
    if abroad:
        print(f"     enquestes d'Europa: {len(abroad)} ({', '.join(abroad)})")
    # Municipals italianes del 2027 (10/12/2026): despres de les fitxes de pais,
    # perque les grans ciutats enllacen la seva si ja te enquestes.
    from . import comunali_it_page
    try:
        if comunali_it_page.comunali_it_page(env, cfg):
            print("     municipals italianes 2027: pagina generada")
    except Exception as exc:                              # noqa: BLE001
        print(f"     avis: municipals italianes no generades ({type(exc).__name__}: {exc})")
    if n_part:
        print(f"     participacio: {n_part} municipis")
    pagemod.legal_pages(env, cfg)

    print("4/6  Dades del mapa")
    for name, size in export_data(cfg):
        print(f"     {name:<26} {size/1024:>8.0f} kB")

    print("5/6  Recursos i index de cerca")
    indexed = pagemod.assets(data, urls)
    print(f"     {indexed:,} territoris indexats per al cercador")

    print("6/6  Sitemap i robots")
    for name, count in pagemod.sitemaps(cfg, urls):
        print(f"     {name:<18} {count:,} adreces")
    # Idiomes nous (25/12/2026): textos comuns que encara falten, que surten en castella.
    from . import i18n
    if i18n.MISSING:
        print(f"     sense traduir: {len(i18n.MISSING)} textos ("
              + ", ".join(sorted({lg for _k, lg in i18n.MISSING})) + ")")

    files = sum(1 for _ in DIST.rglob("*") if _.is_file())
    size = sum(f.stat().st_size for f in DIST.rglob("*") if f.is_file())
    print(f"\nFet: {files:,} fitxers, {size/1e6:.1f} MB a dist/")
    if files > 20000:
        print("  AVIS: Cloudflare Pages nomes admet 20.000 fitxers per desplegament.")
        print("        Amb aquest nombre cal fer servir GitHub Pages o Netlify.")
    return files

"""Orquestra la ingesta: llegeix config/sources.yaml i omple la base de dades."""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

import requests
import yaml
from bs4 import BeautifulSoup

from .. import db, veda
from . import wikipedia as wk

ROOT = Path(__file__).resolve().parents[3]
SOURCES = ROOT / "config" / "sources.yaml"


# Resta d'Europa (group: europa): cada Wikipedia titula a la seva manera la
# seccio d'enquestes, i moltes hi pengen taules per regio, d'escons o
# d'escenaris que no son intencio de vot estatal.
EUROPA_SECTIONS = ("opinion polls", "opinion poll", "poll results", "polling results",
                   "polls", "vote share", "party standings")
EUROPA_DENY = ("by state", "by region", "regional", "sub-national", "subnational",
               "constituenc", "by county", "by district", "seat", "chancellor",
               "coalition polls", "age group", "pollster bias", "acceptability",
               "other polls", "cdu and csu", "england", "scotland", "wales", "london",
               "hypothetical", "second round", "run-off", "runoff",
               # Austràlia i Canadà: enquestes d'un sol districte i projeccions d'escons.
               "electorate", "projection", "riding", "by province")


WORLD = ("europa", "mon", "sub")   # grups d'eleccions estrangeres (03/11/2026)
# `group: sub` (06/11/2026): eleccions regionals i municipals. La seva pagina ja es
# d'una regio o una ciutat: les seccions amb el nom de la regio no s'han de treure.
SUB_KEEP = ("regional", "sub-national", "subnational", "england", "scotland", "wales",
            "london", "by region", "by district")
# I el que en una regional no es vot als partits: el president, l'alcalde o el
# primer ministre preferit (taules amb noms de persones en comptes de partits).
SUB_DENY = ("preferred", "leader", "president", "premier", "minister-president",
            "first minister", "mayor", "approval", "satisfaction", "scenario", "two-party",
            "two party", "2pp")
# Regions: el que no es intencio de vot de la regio. Escocia porta, a mes de les
# enquestes escoceses, les submostres escoceses d'enquestes de tot el Regne Unit
# (centenars de persones) i projeccions MRP: fora.
REGION_DENY = ("hypothetical", "seat", "projection", "second round", "run-off", "runoff",
               "scenario", "leadership", "approval", "preferred", "sub-sample", "subsample",
               "mrp", "constituenc", "electorate", "chancellor")


def load_config():
    with SOURCES.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def store(conn, election, country, scope, scope_code, scope_name, page, polls):
    """Insereix enquestes. La clau UNIQUE fa que re-executar la ingesta
    sigui idempotent: les que ja hi son no es dupliquen."""
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    inserted = 0
    for poll in polls:
        if not poll.fieldwork_end:
            continue
        cur = conn.execute(
            """INSERT OR IGNORE INTO poll
               (election_id, country, scope, scope_code, scope_name, pollster, client,
                fieldwork_start, fieldwork_end, sample_size, turnout,
                source_url, source_title, fetched_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (election, country, scope, scope_code, scope_name, poll.pollster, poll.client,
             poll.fieldwork_start, poll.fieldwork_end, poll.sample_size, poll.turnout,
             page["url"], page["title"], now),
        )
        if not cur.rowcount:
            continue
        poll_id = cur.lastrowid
        conn.executemany(
            "INSERT OR REPLACE INTO poll_result (poll_id, party, share, seats_lo, seats_hi, label) "
            "VALUES (?,?,?,?,?,?)",
            [(poll_id, code, share, lo, hi, poll.labels.get(code))
             for code, (share, lo, hi) in poll.results.items()],
        )
        inserted += 1
    conn.commit()
    return inserted


def read_page(conn, session, election_id, country, scope, page_name,
              scope_code=None, scope_name=None, sections=(), deny=(), match=None, lang="en",
              force=()):
    try:
        # `lang`: les enquestes que nomes son a una altra Viquipedia (Suissa, Turquia).
        page = wk.fetch(page_name, session, lang=lang)
    except Exception as exc:                      # noqa: BLE001
        # Una pagina caiguda o un tall de xarxa no pot fer perdre les altres
        # trenta que ja s'havien llegit be.
        db.log_ingest(conn, election_id, page_name, "error", 0,
                      f"{type(exc).__name__}: {exc}")
        return 0, []
    if page is None:
        db.log_ingest(conn, election_id, page_name, "skipped", 0, "la pagina no existeix")
        return 0, []
    soup = BeautifulSoup(page["html"], "lxml")
    this_year = dt.date.today().year
    polls, unknown = [], set()
    # Cada Wikipedia titula les seccions a la seva manera ("Party standings",
    # "Poll results"...): l'eleccio en pot afegir de permeses i de prohibides.
    tables = wk.poll_tables(soup, wk.DEFAULT_SECTIONS + tuple(sections),
                            wk.DENIED_SECTIONS + tuple(deny), force=tuple(force))
    if match:
        # Una regio dins de la pagina de l'eleccio ("wales > sub-national poll
        # results"): mana el nom de la regio, no la llista de seccions permeses.
        tables = [(t, s, y) for t, s, y in wk.poll_tables(soup, (), wk.DENIED_SECTIONS + tuple(deny))
                  if match in s]
    for i, (table, _section, year) in enumerate(tables):
        # La mateixa regla que per a una pagina caiguda, aplicada a cada taula:
        # una taula mal formada fa perdre aquella taula, no la pagina ni la resta
        # de la descarrega. El 02/10/2026 un `rowspan="2""` d'un estat americà
        # va fer petar l'ingest sencer, governadors inclosos.
        try:
            got, unk = wk.parse_table(table, country, year or this_year)
        except Exception as exc:                  # noqa: BLE001
            msg = f"taula {i}: {type(exc).__name__}: {exc}"
            db.log_ingest(conn, election_id, page["url"], "error", 0, msg)
            print(f"   AVIS {election_id} {page_name}: {msg}", flush=True)
            continue
        polls += got
        unknown.update(unk)
    n = store(conn, election_id, country, scope, scope_code, scope_name, page, polls)
    colors = {}
    for poll in polls:
        colors.update(poll.colors)
    if colors:
        conn.execute("""CREATE TABLE IF NOT EXISTS party_style (election_id TEXT NOT NULL,
            party TEXT NOT NULL, color TEXT NOT NULL, PRIMARY KEY (election_id, party))""")
        conn.executemany("INSERT OR REPLACE INTO party_style VALUES (?,?,?)",
                         [(election_id, code, c) for code, c in colors.items()])
        conn.commit()
    db.log_ingest(conn, election_id, page["url"], "ok", n,
                  {"parsed": len(polls), "new": n, "unmapped": sorted(unknown)[:40]})
    return n, sorted(unknown)


def discover_pages(session, hub_page, pattern):
    """Troba les pagines per estat enllacades des d'una pagina index.

    Els EUA no tenen una sola taula amb tots els estats: cada cursa te el seu
    article. Seguim els enllacos en comptes de mantenir una llista a ma.
    """
    resp = wk._throttled_get(session, {
        "action": "parse", "page": hub_page, "prop": "links",
        "format": "json", "formatversion": "2"})
    payload = resp.json()
    if "error" in payload:
        return []
    rx = re.compile(pattern)
    found = []
    for link in payload["parse"].get("links", []):
        if link.get("ns") != 0 or not link.get("exists"):
            continue
        title = link["*"] if "*" in link else link.get("title", "")
        key = title.replace(" ", "_")
        m = rx.match(key)
        if m:
            found.append((key, m.group(1).replace("_", " ")))
    return sorted(set(found))


def run(conn, only=None):
    cfg = load_config()
    session = requests.Session()
    summary, unmapped = [], set()

    for election in cfg["elections"]:
        eid = election["id"]
        if only and eid not in only:
            continue
        country, scope = election["country"], election.get("scope", "national")

        # Veda electoral (LOREG 69.7): ni una enquesta nova fins que tanquin els
        # col.legis. La web es queda amb les que ja tenia. ATENCIO: a GitHub la
        # base de dades es fa de zero a cada execucio, aixi que saltar-se la
        # lectura deixava la web sense cap enquesta durant la veda (11/11/2026).
        # Ara es llegeix igual i despres es treuen les enquestes amb el camp
        # acabat el primer dia de veda o despres (purge_veda, a sota).
        in_veda = veda.active(election)

        if election.get("national", True):
            n, unk = read_page(conn, session, eid, country, scope, election["page"],
                               sections=tuple(election.get("sections") or ())
                               + (EUROPA_SECTIONS if election.get("group") in WORLD else ()),
                               deny=tuple(election.get("deny_sections") or ())
                               + (tuple(x for x in EUROPA_DENY
                                        if election.get("group") != "sub" or x not in SUB_KEEP)
                                  if election.get("group") in WORLD else ())
                               + (tuple(x for x in SUB_DENY if election.get("kind") != "mayoral"
                                        or x != "mayor")
                                  if election.get("group") == "sub" else ()),
                               lang=election.get("lang", "en"),
                               force=election.get("force_sections") or ())
            unmapped.update(unk)
            summary.append((eid, election["page"], n))

        # Segona volta de les presidencials (`second_round`, 06/12/2026): els duels
        # de la mateixa pagina (duels.py). Una fallada no atura la resta.
        if election.get("second_round"):
            from .. import duels
            try:
                n7 = duels.ingest(conn, session, election)
            except Exception as exc:                  # noqa: BLE001
                n7 = 0
                print(f"   AVIS {eid} segona volta: {type(exc).__name__}: {exc}", flush=True)
            summary.append((eid, f"{election['page']} (segona volta)", n7))

        # Enquestes de coalicio (`coalition_polls`, 22/12/2026): les que nomes donen
        # el total de cada coalicio (coalpolls.py). Una fallada no atura la resta.
        if election.get("coalition_polls"):
            from .. import coalpolls
            try:
                n9 = coalpolls.ingest(conn, session, election)
            except Exception as exc:                  # noqa: BLE001
                n9 = 0
                print(f"   AVIS {eid} coalicions: {type(exc).__name__}: {exc}", flush=True)
            summary.append((eid, f"{election['coalition_polls']['page']} (coalicions)", n9))

        # Primaries (`candidates_page`, 09/12/2026): qui ha dit que no es presenta.
        # build.load_polls el treu de cada enquesta. Una fallada no atura la resta.
        if election.get("candidates_page"):
            from .. import withdrawn
            try:
                n8 = withdrawn.ingest(conn, session, election)
            except Exception as exc:                  # noqa: BLE001
                n8 = 0
                print(f"   AVIS {eid} retirats: {type(exc).__name__}: {exc}", flush=True)
            summary.append((eid, f"{election['candidates_page']} (retirats)", n8))

        # Properes eleccions (`next_page`, 1/12/2026): la pagina de Wikipedia de
        # les enquestes de la propera eleccio. Mentre sigui una redireccio a
        # `page` (passa just despres d'unes eleccions) no es llegeix, per no
        # duplicar-les. Quan existeix, es llegeix A MES de `page`: les enquestes
        # d'abans queden per a l'historic i a la mitjana nomes hi entren les
        # posteriors al dia de la votacio (veda.select_polls).
        if election.get("next_page"):
            target = next_title(session, election["next_page"])
            if target and target != election["page"].replace("_", " "):
                n6, unk6 = read_page(conn, session, eid, country, scope, election["next_page"])
                unmapped.update(unk6)
                summary.append((eid, election["next_page"], n6))
            else:
                summary.append((eid, f"{election['next_page']} (encara redirigeix a {target})", 0))

        # Regions de les eleccions estrangeres (`regions:` a sources.yaml).
        for reg in (cfg.get("regions") or {}).get(eid, []):
            n4, unk4 = read_page(conn, session, eid, country, "region",
                                 reg.get("page") or election["page"],
                                 scope_code=reg["key"], scope_name=reg["name_ca"],
                                 sections=EUROPA_SECTIONS, deny=REGION_DENY,
                                 match=reg.get("match"))
            unmapped.update(unk4)
            summary.append((eid, f"  {reg['key']} {reg.get('page') or reg.get('match')}", n4))

        # Comunitats dins de la pagina de l'eleccio (`section_regions`, 22/11/2026):
        # la seccio de cada una, amb el seu codi.
        # Amb `province`, una circumscripcio (codi "P" + INE).
        for reg in election.get("section_regions", []):
            n5, unk5 = read_page(conn, session, eid, country,
                                 "province" if reg.get("province") else "region", election["page"],
                                 scope_code=reg["code"], scope_name=reg.get("name"),
                                 deny=(tuple(d for d in REGION_DENY if d != "constituenc")
                                       if reg.get("province") else REGION_DENY),
                                 match=reg["match"])
            unmapped.update(unk5)
            summary.append((eid, f"  {reg['code']} {reg['match']}", n5))

        for extra in election.get("regional_pages", []):
            region = extra.split("(")[-1].rstrip(")").replace("_", " ") if "(" in extra else None
            n2, unk2 = read_page(conn, session, eid, country, "region", extra,
                                 scope_code=region, scope_name=region)
            unmapped.update(unk2)
            summary.append((eid, extra, n2))

        disc = election.get("discover")
        if disc:
            for page_name, state in discover_pages(session, election["page"], disc["pattern"]):
                n3, unk3 = read_page(conn, session, eid, country, "state", page_name,
                                     scope_code=state, scope_name=state)
                unmapped.update(unk3)
                summary.append((eid, page_name, n3))

        if in_veda:
            gone = purge_veda(conn, eid, veda.window(election)[0].date().isoformat())
            summary.append((eid, f"VEDA ELECTORAL: fora {gone} enquestes del {veda.window(election)[0].date():%d/%m} o posteriors", -gone))

    return summary, sorted(unmapped)


def next_title(session, page: str) -> str | None:
    """Titol real d'una pagina de Wikipedia (seguint redireccions), o None si no existeix."""
    resp = wk._throttled_get(session, {"action": "query", "titles": page, "redirects": "1",
                                       "format": "json", "formatversion": "2"},
                             api="https://en.wikipedia.org/w/api.php")
    pages = resp.json().get("query", {}).get("pages") or []
    if not pages or pages[0].get("missing"):
        return None
    return pages[0]["title"]


def purge_veda(conn, election_id, first_day: str) -> int:
    """Treu les enquestes amb el camp acabat el primer dia de veda o despres,
    i les que no porten data: no se sap si es van fer abans de la veda."""
    ids = [r[0] for r in conn.execute(
        """SELECT id FROM poll WHERE election_id = ?
           AND (fieldwork_end IS NULL OR fieldwork_end = '' OR fieldwork_end >= ?)""",
        (election_id, first_day)).fetchall()]
    if ids:
        marks = ",".join("?" * len(ids))
        conn.execute(f"DELETE FROM poll_result WHERE poll_id IN ({marks})", ids)
        conn.execute(f"DELETE FROM poll WHERE id IN ({marks})", ids)
        conn.commit()
    db.log_ingest(conn, election_id, "veda", "ok", 0,
                  f"veda electoral (LOREG art. 69.7): fora {len(ids)} enquestes des del {first_day}")
    return len(ids)

"""Candidats que han dit que no es presenten a unes primaries (09/12/2026).

Les enquestes de primaries pregunten per noms que despres renuncien. Wikipedia
en porta la llista a la pagina de l'eleccio ("Declined to run", "Withdrawn",
"Outgoing incumbent"): es llegeix a cada ingest (`candidates_page` a
sources.yaml) i aquests noms es treuen de cada enquesta abans de fer la mitjana
(build.load_polls). Els percentatges dels que queden no es toquen: es el que
l'enquesta els dona, no un repartiment inventat del vot dels que marxen.

Qui surt tambe a "Declared" (s'hi ha tornat a presentar) es queda.
"""
from __future__ import annotations

from bs4 import BeautifulSoup

from . import parties
from .ingest import wikipedia as wk

OUT = ("declined", "withdrawn", "withdrew", "outgoing incumbent", "disqualified",
       "suspended")
IN = ("declared", "formally announced", "running")

SCHEMA = """CREATE TABLE IF NOT EXISTS withdrawn (
    election_id TEXT NOT NULL, code TEXT NOT NULL, name TEXT NOT NULL,
    section TEXT NOT NULL, PRIMARY KEY (election_id, code))"""


def _heading(node):
    """(nivell, text) si `node` es un encapcalament de seccio, si no None."""
    if node.name in ("h2", "h3", "h4"):
        return int(node.name[1]), node.get_text(" ", strip=True)
    if node.name == "div" and "mw-heading" in (node.get("class") or []):
        h = node.find(["h2", "h3", "h4"])
        if h:
            return int(h.name[1]), h.get_text(" ", strip=True)
    return None


def sections(html):
    """{nom de seccio: [persones]} de les seccions de candidats de la pagina.
    Persona = primer enllac de cada element de llista."""
    soup = BeautifulSoup(html, "lxml")
    body = soup.select_one(".mw-parser-output") or soup
    out, current = {}, None
    for node in body.find_all(recursive=False):
        h = _heading(node)
        if h:
            level, text = h
            low = text.lower()
            current = text if level >= 3 and any(k in low for k in OUT + IN) else None
            continue
        if not current:
            continue
        for li in node.find_all("li") if node.name != "li" else [node]:
            a = li.find("a")
            name = a.get_text(strip=True) if a else ""
            if name and not name.startswith("["):
                out.setdefault(current, []).append(name)
    return out


def ingest(conn, session, election) -> int:
    page = wk.fetch(election["candidates_page"], session)
    if page is None:
        return 0
    found = sections(page["html"])
    keep = {n for s, names in found.items() if any(k in s.lower() for k in IN) for n in names}
    rows = {}
    for sec, names in found.items():
        if not any(k in sec.lower() for k in OUT):
            continue
        for name in names:
            if name in keep:
                continue
            code, _ = parties.resolve(name, election["country"])
            if code and code != "OTHER":
                rows[code] = (election["id"], code, name, sec)
    conn.execute(SCHEMA)
    conn.execute("DELETE FROM withdrawn WHERE election_id = ?", (election["id"],))
    conn.executemany("INSERT INTO withdrawn VALUES (?,?,?,?)", list(rows.values()))
    conn.commit()
    return len(rows)


def codes(conn, election_id) -> dict:
    """{codi: nom} dels candidats retirats d'una eleccio ({} si no n'hi ha)."""
    try:
        return dict(conn.execute("SELECT code, name FROM withdrawn WHERE election_id = ?",
                                 (election_id,)).fetchall())
    except Exception:                       # base antiga sense la taula
        return {}

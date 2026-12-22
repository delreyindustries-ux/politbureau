"""Enquestes de coalicio (22/12/2026, demanat per a Italia).

Algunes cases nomes publiquen el total de cada coalicio (centreesquerra contra
centredreta), sense el vot de cada partit: no poden entrar a la mitjana, que es
fa partit a partit, ni s'hi poden sumar sense comptar el mateix vot dues
vegades. Es mostren a part, escenari per escenari, tal com les agrupa Wikipedia
(«CSX vs. CDX vs. FN vs. CX», «CSX (with IV) vs. CDX (without FN)»...).

Font: la pagina d'enquestes hipotetiques de Wikipedia de l'eleccio (CC BY-SA
4.0), seccio `section`. Les taules canvien sovint (escenaris nous, files
corregides): a cada lectura es reescriu tot el de l'eleccio.

`fixes` (sources.yaml): una fila que la font oficial contradiu. Exemple: Only
Numbers per a Mediaset, que Wikipedia data el 16-17 de novembre amb 1.000
entrevistats i el registre de la Presidenza del Consiglio, el 16-17 de desembre
amb 800 (consultat el 21/12/2026).

S'activa amb `coalition_polls: {page, section}` a l'eleccio de sources.yaml.
"""
from __future__ import annotations

import datetime as dt
import json
import re

SCHEMA = """CREATE TABLE IF NOT EXISTS coalition_poll (
    election_id TEXT NOT NULL, scenario TEXT NOT NULL, sorder INTEGER NOT NULL,
    pollster TEXT NOT NULL, fieldwork_start TEXT, fieldwork_end TEXT NOT NULL,
    sample_size INTEGER, cols TEXT NOT NULL, vals TEXT NOT NULL,
    source_url TEXT, source_title TEXT, fetched_at TEXT,
    PRIMARY KEY (election_id, scenario, pollster, fieldwork_end))"""

_SKIP_COLS = ("lead", "others", "other", "undecided", "don't know")


def _header(grid, wk):
    """(index de la fila de capcalera, columnes [(index, sigla, descripcio)])."""
    for i, row in enumerate(grid[:4]):
        texts = [wk.cell_text(c).lower() for c in row]
        if any("polling firm" in t or "pollster" in t for t in texts):
            cols, seen = [], set()
            for j, cell in enumerate(row):
                if cell is None or id(cell) in seen:
                    continue
                seen.add(id(cell))
                text = wk.cell_text(cell)
                low = text.lower()
                if (not text or j < 3 or "fieldwork" in low or "polling" in low or "sample" in low
                        or low in _SKIP_COLS):
                    continue
                tip = cell.find(attrs={"title": True})
                cols.append((j, text, tip.get("title") if tip else None))
            return i, cols
    return None, []


def parse(html, url, title, section, year):
    """[(escenari, ordre, enquesta)] de les taules de la seccio."""
    from bs4 import BeautifulSoup
    from .ingest import wikipedia as wk
    soup = BeautifulSoup(html, "lxml")
    out = []
    for order, (table, sec, yr) in enumerate(wk.poll_tables(soup, (), (), force=(section,))):
        if section not in sec:
            continue
        scenario = wk.heading_chain(table)[0].strip() if wk.heading_chain(table) else sec
        g = wk.grid(table)
        h, cols = _header(g, wk)
        if h is None or not cols:
            continue
        for row in g[h + 1:]:
            if len(row) < 3 or row[0] is None or row[0].name == "th":
                continue
            start, end = wk.parse_fieldwork(wk.cell_text(row[0]), yr or year)
            if not end:
                continue
            vals = []
            for j, _abbr, _desc in cols:
                share = wk.parse_cell(wk.cell_text(row[j]))[0] if j < len(row) and row[j] is not None else None
                vals.append(share)
            if sum(v is not None for v in vals) < 2:
                continue
            out.append({"scenario": scenario, "order": order,
                        "pollster": re.sub(r"\s+", " ", wk.cell_text(row[1])),
                        "start": start, "end": end, "n": wk.parse_int(wk.cell_text(row[2])),
                        "cols": [[a, d] for _j, a, d in cols], "vals": vals,
                        "url": url, "title": title})
    return out


def _fix(polls, fixes):
    for f in fixes or []:
        for p in polls:
            if p["pollster"] == f["pollster"] and p["end"] == str(f["was_end"]):
                p["start"], p["end"] = str(f["start"]), str(f["end"])
                if f.get("n"):
                    p["n"] = f["n"]
                if f.get("url"):
                    p["url"], p["title"] = f["url"], f.get("title") or p["title"]
    return polls


def ingest(conn, session, election) -> int:
    from .ingest import wikipedia as wk
    cfg = election["coalition_polls"]
    page = wk.fetch(cfg["page"], session)
    if not page:
        return 0
    polls = _fix(parse(page["html"], page["url"], page.get("title") or cfg["page"],
                       cfg.get("section", "coalitions composition"), dt.date.today().year),
                 cfg.get("fixes"))
    if not polls:
        # Una pagina que canvia d'estructura no ha d'esborrar el que ja teniem.
        return 0
    conn.execute(SCHEMA)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    conn.execute("DELETE FROM coalition_poll WHERE election_id = ?", (election["id"],))
    conn.executemany(
        "INSERT OR REPLACE INTO coalition_poll VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        [(election["id"], p["scenario"], p["order"], p["pollster"], p["start"], p["end"], p["n"],
          json.dumps(p["cols"], ensure_ascii=False), json.dumps(p["vals"]), p["url"], p["title"], now)
         for p in polls])
    conn.commit()
    return len(polls)


# Colors de les sigles habituals (les de l'hemicicle per al centreesquerra i el centredreta).
COLORS = {"CSX": "#d8443a", "SX": "#d8443a", "CDX": "#2f6fd0", "DX": "#2f6fd0",
          "FN": "#1d2b4f", "CX": "#d9a227", "M5S": "#f2c200"}


def view(conn, election_id, days=90, today=None, per=8):
    """Escenaris amb alguna enquesta dels ultims `days` dies; primer el de l'enquesta mes recent.
    [{scenario, cols:[{abbr, desc, color}], rows:[{pollster, start, end, n, vals, lead, url}]}]"""
    try:
        rows = conn.execute(
            """SELECT scenario, sorder, pollster, fieldwork_start, fieldwork_end, sample_size,
                      cols, vals, source_url FROM coalition_poll WHERE election_id = ?
               ORDER BY fieldwork_end DESC""", (election_id,)).fetchall()
    except Exception:                                   # noqa: BLE001  (taula encara no creada)
        return []
    today = today or dt.date.today()
    cut = (today - dt.timedelta(days=days)).isoformat()
    by = {}
    for sc, order, firm, start, end, n, cols, vals, url in rows:
        if end < cut:
            continue
        cols, vals = json.loads(cols), json.loads(vals)
        s = by.setdefault(sc, {"scenario": sc, "order": order, "rows": [],
                               "cols": [{"abbr": a, "desc": d, "color": COLORS.get(a, "#8a8f9c")}
                                        for a, d in cols]})
        top = sorted((v for v in vals if v is not None), reverse=True)
        s["rows"].append({"pollster": firm, "start": start, "end": end, "n": n, "vals": vals,
                          "max": top[0] if top else None,
                          "lead": round(top[0] - top[1], 1) if len(top) > 1 else None, "url": url})
    out = sorted(by.values(), key=lambda s: (s["rows"][0]["end"], len(s["rows"]), -s["order"]), reverse=True)
    for s in out:
        s["total"] = len(s["rows"])
        s["rows"] = s["rows"][:per]
    return out

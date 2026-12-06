"""Segona volta de les presidencials: duels de dos candidats (06/12/2026).

Les enquestes de segona volta de Wikipedia estan partides per duels ("Melenchon
vs. Le Pen", "Philippe vs. Le Pen"...), cada un amb la seva taula. Es llegeixen
amb el mateix lector que la primera volta (ingest/wikipedia.py) i es desen a la
taula `duel_poll`, un registre per enquesta i duel.

La mitjana de cada duel es fa amb el mateix metode que la de primera volta
(model/aggregate.py: pes per data i mostra, ultims 90 dies). Els duels que ja no
es pregunten ("No longer candidates") no s'hi llegeixen.

S'activa amb `second_round: true` a l'eleccio de sources.yaml.
"""
from __future__ import annotations

import datetime as dt
import re

SCHEMA = """CREATE TABLE IF NOT EXISTS duel_poll (
    election_id TEXT NOT NULL, duel TEXT NOT NULL, pollster TEXT NOT NULL,
    fieldwork_end TEXT NOT NULL, sample_size INTEGER,
    party_a TEXT NOT NULL, label_a TEXT, share_a REAL NOT NULL,
    party_b TEXT NOT NULL, label_b TEXT, share_b REAL NOT NULL,
    source_url TEXT, fetched_at TEXT,
    PRIMARY KEY (election_id, duel, pollster, fieldwork_end))"""

DENY = ("no longer", "re-run", "scenario", "hypothetical")


def ingest(conn, session, election) -> int:
    """Llegeix els duels de la pagina de l'eleccio i els desa. Torna quants n'ha llegit."""
    from bs4 import BeautifulSoup
    from .ingest import wikipedia as wk
    page = wk.fetch(election["page"], session)
    if not page:
        return 0
    soup = BeautifulSoup(page["html"], "lxml")
    conn.execute(SCHEMA)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    rows = []
    for table, section, year in wk.poll_tables(soup, allowed=("second round",), denied=DENY):
        duel = section.split(" > ")[0].strip()
        if " vs" not in duel:
            continue
        try:
            polls, _unk = wk.parse_table(table, election["country"], year or dt.date.today().year)
        except Exception:                             # noqa: BLE001
            continue
        for p in polls:
            res = [(k, v[0]) for k, v in p.results.items() if v and v[0] is not None]
            if len(res) != 2 or not p.fieldwork_end:
                continue
            (a, sa), (b, sb) = res
            rows.append((election["id"], duel, p.pollster, p.fieldwork_end, p.sample_size,
                         a, (p.labels or {}).get(a), sa, b, (p.labels or {}).get(b), sb,
                         page["url"], now))
    # Les taules canvien d'un dia per l'altre (una enquesta corregida, un duel
    # que passa a "No longer candidates"): es reescriu tot el de l'eleccio.
    conn.execute("DELETE FROM duel_poll WHERE election_id = ?", (election["id"],))
    conn.executemany("INSERT OR REPLACE INTO duel_poll VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    conn.commit()
    return len(rows)


def _surname(label: str | None) -> str:
    """'Melenchon LFI' -> 'Melenchon' (l'etiqueta de la capcalera porta el partit al final)."""
    words = (label or "").split()
    if len(words) > 1 and re.fullmatch(r"[A-Z0-9-]{1,6}", words[-1]):
        words = words[:-1]
    return " ".join(words)


def averages(conn, election_id, persons=None, colors=None, today=None) -> list[dict]:
    """[{duel, a, b, n, last, pollsters}] amb a/b = {code, name, color, share}, del
    duel amb mes enquestes al que en te menys. Cada parella sumada a 100."""
    from .model import aggregate as agg
    try:
        rows = conn.execute("SELECT * FROM duel_poll WHERE election_id = ?", (election_id,)).fetchall()
    except Exception:                                 # noqa: BLE001  (base sense la taula)
        return []
    persons, colors = persons or {}, colors or {}
    by_duel: dict = {}
    for r in rows:
        by_duel.setdefault(r["duel"], []).append(r)
    out = []
    for duel, polls in by_duel.items():
        # El candidat de RN (o el que es repeteix a tots els duels) va sempre a la dreta.
        first = polls[0]
        a_code, b_code = first["party_a"], first["party_b"]
        a_name = _surname(first["label_a"])
        b_name = _surname(first["label_b"])
        plist = []
        for r in polls:
            sa, sb = (r["share_a"], r["share_b"]) if r["party_a"] == a_code else (r["share_b"], r["share_a"])
            tot = (sa or 0) + (sb or 0)
            if not tot:
                continue
            plist.append({"fieldwork_end": r["fieldwork_end"], "sample_size": r["sample_size"],
                          "pollster": r["pollster"],
                          "results": {"A": (sa * 100 / tot, None, None), "B": (sb * 100 / tot, None, None)}})
        got = agg.aggregate(plist, today=today)
        if not got or "A" not in got or "B" not in got:
            continue
        recent = [p for p in plist
                  if (dt.date.today() - dt.date.fromisoformat(p["fieldwork_end"])).days <= 90]
        sa, sb = got["A"]["share"], got["B"]["share"]
        k = 100.0 / ((sa + sb) or 1)
        out.append({
            "duel": duel,
            "a": {"code": a_code, "name": a_name, "color": colors.get(a_code), "share": round(sa * k, 1),
                  "lo": round(got["A"]["lo"], 1), "hi": round(got["A"]["hi"], 1)},
            "b": {"code": b_code, "name": b_name, "color": colors.get(b_code), "share": round(sb * k, 1)},
            "n": len(recent), "last": max(p["fieldwork_end"] for p in recent),
            "pollsters": sorted({p["pollster"] for p in recent})})
    out.sort(key=lambda d: (-d["n"], d["duel"]))
    return out


def likely(duels: list[dict], avg: list[dict]) -> dict | None:
    """El duel dels dos primers de la mitjana de primera volta, si hi ha enquestes que el preguntin."""
    top = [a["code"] for a in avg if a.get("code") != "OTHER"][:2]
    if len(top) < 2:
        return None
    for d in duels:
        if {d["a"]["code"], d["b"]["code"]} == set(top):
            return d
    return None

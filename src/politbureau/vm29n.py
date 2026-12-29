"""Resultat del 29N per municipi, provincia i comunitat (06/12/2026).

Infoelectoral (Ministeri de l'Interior) encara no ha publicat els fitxers per
municipi de les generals del 29/11/2026, i el seu web esta darrere d'una
proteccio de Cloudflare que no esquivem. votomunicipal.es republica el recompte
provisional del Ministeri (repositori per a mitjans) municipi per municipi, amb
llicencia CC BY 4.0 i sense modificar les xifres:
https://votomunicipal.es/datos-abiertos/ (fitxer congreso-202611.json, a
data/raw/votomunicipal/).

Les candidatures es passen als codis de la web amb les mateixes agrupacions que
config/resultat-29n.yaml (PP = PP + UPN-PP; SUMAR = FA + Compromis-EUPV-Podem +
NC-BC...; CC = les dues llistes de Coalicio Canaria). Percentatges sobre el vot
valid (candidatures + en blanc), com el Ministeri.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data" / "raw" / "votomunicipal" / "congreso-202611.json"
CREDIT = {"url": "https://votomunicipal.es/datos-abiertos/",
          "label": "votomunicipal.es (CC BY 4.0)"}

# Codi de «cabecera nacional» de votomunicipal -> codi de la web.
NAC = {"000007": "PP", "000067": "PP", "000001": "PSOE", "000006": "VOX",
       "000013": "SUMAR", "000077": "SUMAR", "000030": "SUMAR", "000043": "ERC",
       "000004": "AA", "000133": "EHB", "000003": "SALF", "000042": "JUNTS",
       "000109": "BNG", "000070": "PNV", "000012": "PODEMOS", "000002": "FO",
       "000005": "PACMA", "000137": "CC", "000028": "CC", "000048": "ALHORA",
       "000047": "D21"}

_DATA = None


def available() -> bool:
    return SOURCE.exists()


def raw() -> dict | None:
    global _DATA
    if _DATA is None and SOURCE.exists():
        _DATA = json.loads(SOURCE.read_text(encoding="utf-8"))
    return _DATA


def _codes(d: dict) -> dict:
    """{codi de candidatura (provincial o nacional): codi de la web}."""
    from . import parties
    out = {}
    for code, c in (d.get("candidaturas") or {}).items():
        nac = c.get("nac") or code
        party = NAC.get(nac) or NAC.get(code)
        if not party:
            siglas = (d["candidaturas"].get(nac) or c).get("siglas") or code
            party, _known = parties.resolve(siglas, "ES")
            # Sense codi conegut, les sigles ("?DRG"), no el numero de candidatura.
            party = party or "?" + (re.sub(r"[^A-Z0-9]", "", siglas.upper()) or code)
        out[code] = party
    return out


def _shares(unit: dict, codes: dict) -> dict:
    valid = unit.get("validos") or ((unit.get("a_cand") or 0) + (unit.get("blanco") or 0))
    acc: dict = {}
    for code, votes in (unit.get("votos") or {}).items():
        p = codes.get(code, "?" + code)
        acc[p] = acc.get(p, 0) + (votes or 0)
    return {p: round(100.0 * v / valid, 2) for p, v in acc.items() if valid and v}


def shares(level: str) -> dict:
    """{codi INE: {partit: % sobre vot valid}} per a municipality, province, region o national ("00")."""
    d = raw()
    if not d:
        return {}
    codes = _codes(d)
    if level == "national":
        return {"00": _shares(d["espana"], codes)}
    key = {"municipality": "municipios", "province": "provincias",
           "region": "comunidades"}[level]
    return {code: _shares(unit, codes) for code, unit in (d.get(key) or {}).items()}


def votes(level: str) -> dict:
    """{codi: {"valid": n, "census": n, "votes": {partit: vots}}}."""
    d = raw()
    if not d:
        return {}
    codes = _codes(d)
    key = {"municipality": "municipios", "province": "provincias",
           "region": "comunidades", "national": "espana"}[level]
    units = {"00": d["espana"]} if level == "national" else (d.get(key) or {})
    out = {}
    for code, u in units.items():
        acc: dict = {}
        for c, v in (u.get("votos") or {}).items():
            p = codes.get(c, "?" + c)
            acc[p] = acc.get(p, 0) + (v or 0)
        out[code] = {"valid": u.get("validos") or ((u.get("a_cand") or 0) + (u.get("blanco") or 0)),
                     "census": u.get("censo"), "votes": acc}
    return out


def meta() -> dict | None:
    d = raw()
    if not d:
        return None
    return {"provisional": bool(d.get("provisional")), "counted": d.get("escrutado"),
            "sent": d.get("envio"), "source": d.get("fuente"), **CREDIT}


ELECTION = "congreso-2026"
DATE = "2026-11-29"


def store(conn) -> int:
    """Desa el 29N com una eleccio mes (29/12/2026): `election_result` per
    municipi, provincia, comunitat i Espanya, i `constituency` /
    `constituency_result` amb els escons oficials de cada provincia
    (config/resultat-29n-congres.yaml). Aixi el mapa i la resta de consultes
    poden fer servir el 29N com a resultat real. Torna les files desades."""
    d = raw()
    if not d:
        return 0
    import yaml
    names = {(r[0], r[1]): r[2] for r in conn.execute(
        """SELECT DISTINCT level, code, name FROM election_result
           WHERE election = 'congreso-2023' AND name IS NOT NULL""")}
    src = CREDIT["url"]
    conn.execute("DELETE FROM election_result WHERE country = 'ES' AND election = ?", (ELECTION,))
    n = 0
    for level in ("municipality", "province", "region", "national"):
        for code, unit in votes(level).items():
            code = "ES" if level == "national" else code
            name = names.get((level, code))
            conn.executemany(
                """INSERT INTO election_result (country, election, date, level, code, name, party,
                                                votes, valid_votes, census, source)
                   VALUES ('ES', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                [(ELECTION, DATE, level, code, name, p, v, unit["valid"], unit["census"], src)
                 for p, v in unit["votes"].items() if v])
            n += sum(1 for v in unit["votes"].values() if v)
    seats_path = ROOT / "config" / "resultat-29n-congres.yaml"
    if seats_path.exists():
        circ = (yaml.safe_load(seats_path.read_text(encoding="utf-8")) or {}).get("circumscripcions") or {}
        prov = votes("province")
        conn.execute("DELETE FROM constituency WHERE election = ?", (ELECTION,))
        conn.execute("DELETE FROM constituency_result WHERE election = ?", (ELECTION,))
        for code, c in circ.items():
            won = {p: int(k) for p, k in (c.get("partits") or {}).items()}
            conn.execute("INSERT INTO constituency (election, level, code, seats) VALUES (?, 'province', ?, ?)",
                         (ELECTION, code, sum(won.values())))
            got = (prov.get(code) or {}).get("votes") or {}
            conn.executemany(
                """INSERT INTO constituency_result (election, level, code, party, votes, seats)
                   VALUES (?, 'province', ?, ?, ?, ?)""",
                [(ELECTION, code, p, got.get(p), won.get(p, 0)) for p in set(got) | set(won)])
    conn.commit()
    return n

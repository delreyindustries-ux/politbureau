"""Municipals italianes de la primavera del 2027 (10/12/2026).

Creua la llista de capitals que voten (config/comunali_it.yaml) amb el resultat de
la seva ultima eleccio a les taules "Mayoral election results" de la Viquipedia
anglesa (2021 i 2022 Italian local elections, CC BY-SA 4.0). El resultat queda a
data/comunali_it/2027.json, que es el que llegeix la pagina (site/comunali_it_page.py).

    PYTHONPATH=src py -X utf8 -m politbureau.comunali_it
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "comunali_it.yaml"
DATA = ROOT / "data" / "comunali_it" / "2027.json"
PAGES = {2021: "2021 Italian local elections", 2022: "2022 Italian local elections"}


def config() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def load() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}


def _grid(table) -> list[list]:
    """Les files de la taula amb els rowspan i colspan desplegats (la regio
    ocupa diverses files)."""
    out, pend = [], {}
    for tr in table.find_all("tr"):
        cells, row, col, k = tr.find_all(["th", "td"]), {}, 0, 0
        while k < len(cells) or col in pend:
            if col in pend:
                c, n = pend[col]
                row[col] = c
                if n > 1:
                    pend[col] = (c, n - 1)
                else:
                    del pend[col]
                col += 1
                continue
            c = cells[k]
            k += 1
            rs = int(c.get("rowspan", 1) or 1)
            for _ in range(int(c.get("colspan", 1) or 1)):
                row[col] = c
                if rs > 1:
                    pend[col] = (c, rs - 1)
                col += 1
        out.append([row[i] for i in sorted(row)])
    return out


def _person(text: str) -> tuple[str, str | None]:
    """"Stefano Lo Russo ( PD )" -> ("Stefano Lo Russo", "PD"). Treu les crides
    de nota ("[ a ]") i els enllacos a la Viquipedia italiana ("[ it ]")."""
    text = re.sub(r"\s*\[\s*[^\]]*\]", "", text).strip()
    m = re.match(r"(.*?)\s*\(\s*(.*?)\s*\)\s*$", text)
    return (m.group(1).strip(), m.group(2)) if m else (text, None)


def _num(text: str) -> float | None:
    text = text.strip()
    if not text or text in ("—", "-"):
        return None
    return float(text.replace(",", "")) if "." in text else float(text.replace(",", "").replace(".", ""))


def parse(html: str) -> dict:
    """{ciutat en angles: fila} de la primera taula de resultats d'alcaldia."""
    from bs4 import BeautifulSoup
    table = BeautifulSoup(html, "html.parser").find("table", class_="wikitable")
    res = {}
    for row in _grid(table)[2:]:
        txt = [c.get_text(" ", strip=True) for c in row]
        if len(txt) < 12:
            continue
        name, party = _person(txt[6])
        before, before_party = _person(txt[4])
        res[txt[1]] = {
            "pop": int(re.sub(r"[^\d]", "", txt[2]) or 0) or None,
            "mayor": name, "party": party,
            "before": before, "before_party": before_party,
            "r1": _num(txt[8]), "r2": _num(txt[10]),
        }
    return res


def update(session=None) -> dict:
    import requests
    from .ingest import wikipedia as wk
    session = session or requests.Session()
    cfg = config()
    results, sources = {}, []
    for year, page in PAGES.items():
        got = wk.fetch(page, session)
        if got is None:
            raise RuntimeError(f"No s'ha trobat la pagina «{page}» a la Viquipedia")
        results[year] = parse(got["html"])
        sources.append({"year": year, "title": got["title"], "url": got["url"], "revid": got["revid"]})
    rows = []
    for c in cfg["capitals"]:
        reg = cfg["regions"][c["region"]]
        hit = results.get(c.get("y"), {}).get(c.get("en")) if c.get("en") else None
        rows.append({
            "it": c["it"], "ca": c.get("ca", c["it"]), "es": c.get("es", c["it"]),
            "region": {"it": c["region"], "ca": reg["ca"], "es": reg["es"]},
            "special": bool(reg.get("special")), "regcap": bool(c.get("regcap")),
            "sub": c.get("sub"), "y": c.get("y"),
            **dict.fromkeys(("pop", "mayor", "party", "before", "before_party", "r1", "r2")), **(hit or {}),
        })
    missing = [c["it"] for c in cfg["capitals"] if c.get("en") and not results.get(c.get("y"), {}).get(c["en"])]
    if missing:
        raise RuntimeError("Capitals que no surten a la taula de la Viquipedia: " + ", ".join(missing))
    data = {"round": cfg["round"], "capitals": rows, "sources": sources,
            "computed": dt.date.today().isoformat()}
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return data


if __name__ == "__main__":
    d = update()
    n = sum(1 for r in d["capitals"] if r.get("mayor"))
    print(f"{len(d['capitals'])} capitals, {n} amb resultat de la Viquipedia -> {DATA}")

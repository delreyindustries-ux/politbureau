"""Dades de les municipals del 23/05/2027, municipi a municipi (19/11/2026).

Per a cada un dels 8.131 municipis:

  * Resultat del 28/05/2023: vots i regidors de cada candidatura. Ministeri de
    l'Interior, fitxers de la carpeta data/raw (04202305_MUNI.zip):
      - fitxer 06: vots i electes per candidatura als municipis de mes de 250
        habitants (llistes tancades);
      - fitxer 12: candidat a candidat als de 250 o menys (llistes obertes), amb
        la marca d'electe ('S'). Alla no se sumen vots per partit: cada elector
        pot votar diversos candidats i la suma no vol dir res.
  * Poblacio oficial de l'INE (Revisio del Padro, taula 29005, l'ultima
    publicada) i els regidors que li toquen segons l'escala de la LOREG (art.
    179), la mateixa que reprodueix Wikipedia a cada article de les municipals.

ATENCIO: els regidors del 2027 es fixen amb el padro de l'1/1/2026, que l'INE
publica al desembre del 2026. Fins aleshores es calculen amb l'ultim publicat
(1/1/2025) i el fitxer ho diu (`pop_year`). Cal tornar-ho a executar quan surti:
`politbureau municipals`.

Escriu data/municipals/municipis.json (va al repositori: la web no depen de cap
servidor alie per generar-se).
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "municipals" / "municipis.json"
INE = "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/29005?nult=1&tip=AM"
UA = {"User-Agent": "politbureau (politbureau.es)"}


def councillors(pop: int) -> int:
    """Regidors segons la poblacio (LOREG art. 179.1)."""
    for limit, n in ((100, 3), (250, 5), (1000, 7), (2000, 9), (5000, 11), (10000, 13),
                     (20000, 17), (50000, 21), (100000, 25)):
        if pop <= limit:
            return n
    n = 25 + math.ceil((pop - 100000) / 100000)
    return n + 1 if n % 2 == 0 else n


def population(session=None) -> tuple[dict, int]:
    """({codi INE: habitants}, any) de l'ultima Revisio del Padro de l'INE."""
    import requests
    s = session or requests.Session()
    r = s.get(INE, headers=UA, timeout=300)
    r.raise_for_status()
    out, year = {}, None
    for row in r.json():
        meta = {m["T3_Variable"]: m for m in row.get("MetaData") or []}
        if (meta.get("Sexo") or {}).get("Codigo") != "0":
            continue
        code = (meta.get("Municipios") or {}).get("Codigo")
        data = (row.get("Data") or [None])[0]
        if not code or len(code) != 5 or not data or data.get("Valor") is None:
            continue
        out[code] = int(data["Valor"])
        year = data.get("Anyo") or year
    return out, year


def results_2023() -> dict:
    """{codi: {"n": nom, "v": vots valids o None, "r": [[sigla, codi, vots, regidors]]}}."""
    from . import parties
    from .ingest import infoelectoral as ie
    tipo, year, month = ie.PROCESSES["municipales-2023"]
    zf = ie.download("municipales-2023")
    munis = ie.municipalities(zf, tipo, year, month)
    sig = ie.candidacies(zf, tipo, year, month)
    out: dict = {}
    for code, m in munis.items():
        out[code] = {"n": m["name"], "v": m["valid"], "r": {}}
    # Mes de 250 habitants: vots i electes per candidatura (fitxer 06).
    for rec in ie._records(ie._member(zf, "06", tipo, year, month), 33):
        if rec[14:16] != "99":
            continue
        code, cand = rec[9:11] + rec[11:14], rec[16:22]
        votes, won = int(rec[22:30]), int(rec[30:33])
        row = out.setdefault(code, {"n": "", "v": None, "r": {}})["r"].setdefault(cand, [0, 0])
        row[0] += votes
        row[1] += won
    # 250 habitants o menys: candidat a candidat (fitxer 12), electes marcats 'S'.
    # Format (FICHEROS.doc del mateix ZIP): tipus(2) any(4) mes(2) volta(1)
    # provincia(2) municipi(3) candidatura(6) vots de la candidatura(3)
    # regidors de la candidatura(2) i despres el candidat. Aquest fitxer acaba
    # les linies amb CR+LF: per aixo splitlines i no _records.
    small = set()
    for rec in ie._member(zf, "12", tipo, year, month).decode("latin-1").splitlines():
        if len(rec) < 25:
            continue
        code, cand = rec[9:11] + rec[11:14], rec[14:20]
        small.add(code)
        entry = out.setdefault(code, {"n": "", "v": None, "r": {}})
        entry["r"][cand] = [None, int(rec[23:25])]
    for code in small:
        out[code]["v"] = None                 # llistes obertes: sense vot per partit
        out[code]["open"] = True
    for code, entry in out.items():
        rows = []
        for cand, (votes, won) in entry["r"].items():
            name = sig.get(cand, cand)
            rows.append([name, parties.resolve(name, "ES")[0], votes, won])
        rows.sort(key=lambda r: (-r[3], -(r[2] or 0)))
        entry["r"] = rows
    return out


def run() -> dict:
    pop, pop_year = population()
    res = results_2023()
    munis = {}
    for code in sorted(set(pop) | set(res)):
        r = res.get(code) or {}
        p = pop.get(code)
        won = sum(x[3] for x in r.get("r", []))
        munis[code] = {k: v for k, v in {
            "n": r.get("n") or None, "pop": p,
            "s27": councillors(p) if p else None,
            "s23": won or None, "v": r.get("v"), "open": r.get("open"),
            "r": r.get("r") or None}.items() if v is not None}
    data = {"computed": dt.date.today().isoformat(), "election": "2027-05-23",
            "pop_year": pop_year,
            "sources": {
                "results": "Ministerio del Interior, infoelectoral (04202305_MUNI.zip)",
                "population": f"INE, Revisión del Padrón Municipal a 1/1/{pop_year} (tabla 29005)",
                "scale": "LOREG, art. 179.1"},
            "munis": munis}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    return data


# Padro oficial de l'1/1/2026 (09/12/2026). El Reial decret 1089/2026 (BOE del
# 3/12/2026) declara oficials les xifres de l'1/1/2026, que son les que fixaran
# els regidors del 2027. L'annex porta la poblacio de les capitals de provincia;
# la de cada municipi la publica l'INE a la seva API, que el 09/12/2026 no
# responia (503). Mentrestant, les capitals agafen la xifra del BOE (`py`: 2026)
# i la resta es queda amb l'ultim padro de l'INE. Quan l'API torni, `run()` ho
# refa tot amb el 2026 i aixo ja no cal.
BOE_2026 = "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-25458"


def _norm(s: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c)).strip()


def boe_capitals(session=None) -> list[tuple[str, int]]:
    """[(nom, habitants)] de les capitals a l'annex del RD 1089/2026."""
    import html as _html
    import requests
    s = session or requests.Session()
    r = s.get(BOE_2026, headers=UA, timeout=60)
    r.raise_for_status()
    t = _html.unescape(re.sub(r"<[^>]+>", " ", r.text))
    t = re.sub(r"\s+", " ", t)
    i = t.find("Capitales Población")
    j = t.find("Islas Total", i)
    if i < 0 or j < 0:
        return []
    body = t[i + len("Capitales Población "):j] + " "
    return [(n.strip(), int(v.replace(".", ""))) for n, v in re.findall(r"(.+?)\. ([\d.]+) ", body)]


def update_capitals() -> list[tuple]:
    """Posa la poblacio oficial del 2026 a les capitals de municipis.json."""
    data = json.loads(OUT.read_text(encoding="utf-8"))
    if (data.get("pop_year") or 0) >= 2026:
        return []
    munis = data["munis"]
    idx: dict = {}
    for code, m in munis.items():
        for part in (m.get("n") or "").split("/"):
            idx.setdefault(_norm(part), []).append(code)
    changed = []
    for name, pop in boe_capitals():
        found = set()
        for part in name.split("/"):
            p = part.strip()
            mm = re.match(r"(.+), (La|Las|Los|El|A)$", p)
            for a in [p] + ([f"{mm.group(2)} {mm.group(1)}"] if mm else []):
                found |= set(idx.get(_norm(a), []))
        found = [c for c in found if (munis[c].get("pop") or 0) > 30000]
        if len(found) != 1:
            print(f"  sense codi INE clar per a {name}: {found}")
            continue
        m = munis[found[0]]
        old = m.get("s27")
        m.update({"pop": pop, "s27": councillors(pop), "py": 2026})
        if old != m["s27"]:
            changed.append((m["n"], old, m["s27"]))
    data["capitals_2026"] = {"source": "Real Decreto 1089/2026, de 2 de diciembre (BOE 3/12/2026), anexo",
                             "url": BOE_2026, "applied": dt.date.today().isoformat()}
    OUT.write_bytes(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    return changed


_CACHE = None


def load() -> dict:
    global _CACHE
    if _CACHE is None:
        try:
            _CACHE = json.loads(OUT.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _CACHE = {}
    return _CACHE


# ---------------------------------------------------------------- estimacio 2027
# Estimacio de les municipals del 2027 (03/12/2026). No hi ha enquestes
# municipals d'ambit estatal (la pagina de la Viquipedia nomes en te de ciutats
# concretes). La senyal mes recent i mes solida de com ha canviat el vot de cada
# partit des del maig del 2023 son les dues generals: la del 23J (dos mesos
# despres de les municipals) i la del 29N. A cada municipi amb llistes tancades
# (mes de 250 habitants) el vot de cada candidatura del 2023 es multiplica pel
# factor del seu partit (vot del 29N / vot del 23J a tot Espanya), es torna a
# escalar perque sumi el mateix i els regidors del 2027 es reparteixen amb la llei
# d'Hondt i la barrera del 5 % (LOREG, arts. 179 i 180). Les candidatures que no
# son de cap partit amb resultat a totes dues generals (locals, independents, Cs,
# CUP...) es queden com estaven.

CAT = {"08", "17", "25", "43"}
VAL = {"03", "12", "46"}
CANARIES = {"35", "38"}
ANDALUSIA = {"04", "11", "14", "18", "21", "23", "29", "41"}

# Familia de cada candidatura a efectes del factor. Les sigles de les municipals
# son molt variades i el classificador general (parties.resolve) en deixa moltes
# sense partit o en posa alguna on no toca («Compromiso con El Saucejo» no es
# Compromis): per aixo aqui hi ha regles propies, mirant la provincia.
FAMILIES = ("PP", "UPN", "PSOE", "VOX", "SUMAR", "ERC", "JUNTS", "EHB", "PNV", "BNG", "CC",
            "CUP", "CS")
_SUMAR = re.compile(
    r"\b(COMU|COMUNS|COMUNES|EN COMU|PODEMOS|PODEM|IU|EUPV|EQUO|SUMAR|MAS MADRID|MASMADRID|"
    r"MAS PAIS|MM-VQ|ZEC|ELKARREKIN|EZKER ANITZA|CON ANDALUCIA|POR ANDALUCIA|"
    r"ACORD PER GUANYAR|IZQUIERDA UNIDA|ESQUERRA UNIDA|UNIDAS)\b")
_PSOE = re.compile(r"\b(PSOE|PSC|PSIB|PSPV|PSDEG|PSE|PSN)\b")


def _norm(s: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).upper()


_CONFLU = None


def _confluencia() -> set:
    """Sigles de les candidatures dels Comuns a Catalunya (06/12/2026). Moltes nomes
    es diuen «ECPM-C» o «LHECP - C»: el partit nomes surt al nom llarg del fitxer 03
    del Ministeri («MATARO EN COMU PODEM - CONFLUENCIA»)."""
    global _CONFLU
    if _CONFLU is None:
        _CONFLU = set()
        try:
            import zipfile
            with zipfile.ZipFile(ROOT / "data" / "raw" / "04202305_MUNI.zip") as zf:
                text = zf.read("03042305.DAT").decode("latin-1")
            for line in text.splitlines():
                full = _norm(line[64:214])
                if "EN COMU" in full and "NFLU" in full:
                    _CONFLU.add(_norm(line[14:64]).strip())
        except (OSError, KeyError):
            pass
    return _CONFLU


def family(name: str, code: str | None, muni: str) -> str | None:
    """Partit estatal de referencia d'una candidatura municipal, o None (local)."""
    n = _norm(name)
    prov = muni[:2]
    if prov in CAT and n.strip() in _confluencia() and "ERC" not in n:
        return "SUMAR"
    words = set(re.findall(r"[A-Z0-9.]+", n))
    if "VOX" in words:
        return "VOX"
    if "BILDU" in words:
        return "EHB"
    if "PNV" in words or "EAJ-PNV" in n:
        return "PNV"
    if "BNG" in words or "B.N.G." in words:
        return "BNG"
    if "CUP" in words:
        return "CUP"
    if _PSOE.search(n) or (code == "PSOE" and "ASG" not in words):
        return "PSOE"
    if prov in CAT and (words & {"CM", "JUNTS", "JXCAT"} or "TRIASXBCN" in n):
        return "JUNTS"
    if "ERC" in words or "ESQUERRA REPUBLICANA" in n:
        return "ERC"
    if (_SUMAR.search(n.replace(".", "")) or (prov in VAL and "COMPROMIS" in words)
            or (prov == "28" and words & {"MM", "MM-VQ"})
            or (prov == "07" and n.startswith("MES")) or n == "CHA"):
        return "SUMAR"
    if "UPN" in words or "UNION DEL PUEBLO NAVARRO" in n:
        return "UPN"
    if "PP" in words or "PARTIDO POPULAR" in n or "PARTIT POPULAR" in n:
        return "PP"
    if prov in CANARIES and (code == "CC" or n.startswith("CC")):
        return "CC"
    if "CS" in words or "CIUDADANOS" in n or "CIUTADANS" in n:
        return "CS"
    return None


def factors(before: dict, after: dict) -> dict:
    """{familia: vot del 29N / vot del 23J}. `before`: % del 23J; `after`: % del 29N.

    El PP i UPN es van presentar junts el 29N (UPN-PP a Navarra) i per separat el
    23J: es compara la suma. El 29N, Podemos va anar sol i el 23J era dins de Sumar:
    es compara Sumar + Podemos amb el Sumar del 23J."""
    groups = {"PP": ("PP", "UPN"), "UPN": ("PP", "UPN"), "PSOE": ("PSOE",), "VOX": ("VOX",),
              "SUMAR": ("SUMAR", "PODEMOS"), "ERC": ("ERC",), "JUNTS": ("JUNTS",),
              "EHB": ("EHB",), "PNV": ("PNV",), "BNG": ("BNG",), "CC": ("CC",)}
    out = {}
    for fam, codes in groups.items():
        b = sum(before.get(c, 0) for c in codes if c != "PODEMOS")
        a = sum(after.get(c, 0) for c in codes)
        if b > 0.2 and a > 0:
            out[fam] = round(a / b, 4)
    return out


def project(fac: dict, threshold: float = 0.05, prov_fac: dict | None = None) -> dict:
    """{codi: {"p": [[% 2027, regidors 2027] per fila de "r"], "maj": fila amb majoria
    absoluta o None, "first": fila mes votada}} per als municipis amb llistes tancades."""
    from .model.seats import dhondt
    out = {}
    for code, m in (load().get("munis") or {}).items():
        if m.get("open") or not m.get("r") or not m.get("v") or not m.get("s27"):
            continue
        raw = {}
        local = (prov_fac or {}).get(code[:2]) or {}
        for i, (name, pcode, votes, _won) in enumerate(m["r"]):
            f = family(name, pcode, code)
            raw[i] = (votes or 0) * local.get(f, fac.get(f, 1.0))
        tot = sum(raw.values())
        if not tot:
            continue
        seats = dhondt(raw, m["s27"], threshold)
        p = [[round(100.0 * raw[i] / tot, 2), seats[i]] for i in range(len(m["r"]))]
        first = max(raw, key=raw.get)
        maj = next((i for i, s in seats.items() if s > m["s27"] / 2), None)
        out[code] = {"p": p, "maj": maj, "first": first}
    return out


_PROJ = None


# Ajuntaments amb enquestes propies (Barcelona, Madrid, Valencia, Saragossa):
# alla mana la mitjana d'enquestes, no el swing. Les enquestes ja saben el que el
# swing no pot saber: que Trias no es torna a presentar (Junts hi va com a «Junts
# per Barcelona») o que Alianca Catalana s'hi presenta. Codi de partit de les
# enquestes -> familia, per sumar els regidors a la taula estatal.
POLL_FAMILY = {"PP": "PP", "PSOE": "PSOE", "VOX": "VOX", "ERC": "ERC", "JUNTS": "JUNTS",
               "CUP": "CUP", "EHB": "EHB", "PNV": "PNV", "BNG": "BNG", "CC": "CC", "UPN": "UPN",
               "SUMAR": "SUMAR", "PODEMOS": "SUMAR", "MASMADRID": "SUMAR", "?BCOMU": "SUMAR",
               "?UNIDESPODEME": "SUMAR", "?ZGZZEC": "SUMAR", "CHA": "SUMAR",
               "ALIANCA": "AC", "?CS": "CS", "CS": "CS"}


def poll_estimates(conn) -> dict:
    """{codi INE: {"rows": [{code, name, share, seats, color, fam}], "polls": n,
    "last": data, "stale": bool}} dels ajuntaments amb pagina d'enquestes."""
    from .site import pages
    out = {}
    for eid, e in pages.abroad_elections().items():
        ine = (e.get("chamber") or {}).get("ine")
        if not ine:
            continue
        try:
            d = pages.abroad_data(conn, eid)
        except Exception:                               # noqa: BLE001
            d = None
        if not d or not d.get("avg") or not d.get("seat_total"):
            continue
        rows = [{"code": a["code"], "name": a.get("name") or a["code"], "share": a["share"],
                 "seats": a.get("seats") or 0, "color": a.get("color") or "#9e9e9e",
                 "fam": POLL_FAMILY.get(a["code"])}
                for a in d["avg"] if a["code"] != "OTHER"]
        last = max((p.get("end") or p.get("fieldwork_end") or "" for p in d.get("polls") or []),
                   default="") or None
        out[ine] = {"rows": rows, "polls": d.get("total_polls"), "last": last,
                    "stale": bool(d.get("stale")), "total": d["seat_total"]}
    return out


def prepare(conn=None) -> dict | None:
    """Calcula l'estimacio i la deixa en memoria per a les fitxes i la pagina.

    El vot del 23J surt de la base de dades (resultat oficial per municipi del
    Ministeri, sumat); el del 29N, de config/resultat-29n.yaml."""
    global _PROJ
    import yaml
    from . import db
    conn = conn or db.connect()
    rows = conn.execute("""SELECT party, SUM(votes) FROM election_result
                           WHERE election = 'congreso-2023' AND level = 'municipality'
                           GROUP BY party""").fetchall()
    tot = sum(v or 0 for _, v in rows)
    path = ROOT / "config" / "resultat-29n.yaml"
    if not tot or not path.exists():
        _PROJ = None
        return None
    # La base de dades dona el vot a candidatures; el 29N es % sobre el vot valid
    # (candidatures + en blanc). Es passa el 23J a la mateixa base amb el vot en
    # blanc oficial (config/history_es.json): el PP queda en el 33,05 % oficial.
    share = 1.0
    try:
        hist = json.loads((ROOT / "config" / "history_es.json").read_text(encoding="utf-8"))
        e23 = next(e for e in hist["elections"] if e["date"] == "2023-07-23")
        share = (e23["valid"] - e23["blank"]) / e23["valid"]
    except (OSError, ValueError, KeyError, StopIteration):
        pass
    before = {p: 100.0 * (v or 0) / tot * share for p, v in rows}
    res = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    after = res.get("shares") or {}
    fac = factors(before, after)
    prov_fac = province_factors(conn)
    try:
        polls = poll_estimates(conn)
    except Exception:                                   # noqa: BLE001
        polls = {}
    _PROJ = {"factors": fac, "before": {k: round(v, 2) for k, v in before.items() if v >= 0.2},
             "after": after, "provisional": bool(res.get("provisional")),
             "province_factors": prov_fac,
             "munis": project(fac, prov_fac=prov_fac), "polls": polls}
    return _PROJ


def province_factors(conn) -> dict:
    """{provincia: {familia: factor}} amb el resultat real del 29N per provincia
    (vm29n.py, 06/12/2026). Un partit no es mou igual a tot arreu: entre el 23J i
    el 29N, Sumar va perdre molt mes a Madrid que els Comuns a Barcelona. Sense
    el fitxer, {} i es fa servir el factor estatal."""
    from . import vm29n
    after_votes = vm29n.votes("province")
    if not after_votes:
        return {}
    before: dict = {}
    for prov, party, votes, valid in conn.execute(
            """SELECT code, party, votes, valid_votes FROM election_result
               WHERE election = 'congreso-2023' AND level = 'province'"""):
        if valid:
            before.setdefault(prov, {})[party] = 100.0 * (votes or 0) / valid
    out = {}
    for prov, b in before.items():
        a = after_votes.get(prov)
        if not a or not a["valid"]:
            continue
        after = {p: 100.0 * v / a["valid"] for p, v in a["votes"].items()}
        # Adelante Andalucia no es va presentar el 23J i el 29N va recollir bona
        # part del vot que el 23J era de Sumar: a Andalusia compta dins l'espai.
        if prov in ANDALUSIA and "AA" in after:
            after["SUMAR"] = after.get("SUMAR", 0) + after.pop("AA")
        out[prov] = factors(b, after)
    return out


# Nom de la candidatura a l'estimacio del 2027. La sigla del 2023 pot portar el
# nom d'un cap de llista que ja no hi es (TRIASXBCN): per als partits estatals i
# nacionalistes es fa servir el nom del partit, amb la marca de cada territori.
_PSOE_BRAND = {**{p: "PSC" for p in CAT}, **{p: "PSdeG" for p in ("15", "27", "32", "36")},
               **{p: "PSE-EE" for p in ("01", "20", "48")}, "07": "PSIB",
               **{p: "PSPV" for p in VAL}, "31": "PSN"}
_SHORT = {"PP": "PP", "VOX": "Vox", "JUNTS": "Junts", "ERC": "ERC", "EHB": "EH Bildu",
          "PNV": "PNV", "BNG": "BNG", "CC": "CC", "UPN": "UPN", "CUP": "CUP"}


def label(name: str, code: str | None, muni: str) -> str:
    f = family(name, code, muni)
    if f == "PSOE":
        return _PSOE_BRAND.get(muni[:2], "PSOE")
    return _SHORT.get(f) or name


def projected() -> dict | None:
    return _PROJ


_POLLED = None


def polled() -> dict:
    """{codi INE: {"es": url, "ca": url}} dels ajuntaments amb enquestes propies
    (Madrid, Barcelona, Valencia, Saragossa, Sevilla: config/chambers.yaml)."""
    global _POLLED
    if _POLLED is None:
        _POLLED = {}
        try:
            from .site import pages
            for e in pages.abroad_elections().values():
                ine = (e.get("chamber") or {}).get("ine")
                if ine and e.get("pub"):
                    _POLLED[ine] = {lg: pages.abroad_url(e, lg) for lg in ("es", "ca")}
        except Exception:                               # noqa: BLE001
            _POLLED = {}
    return _POLLED

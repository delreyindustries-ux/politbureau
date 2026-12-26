"""Cada pais amb el seu sistema electoral (14/11/2026).

Els escons orientatius de config/chambers.yaml nomes servien per als sistemes
proporcionals. Aqui hi ha el que cal per als altres:

  * Majoritari uninominal (Regne Unit): el guanyador de cada circumscripcio
    s'emporta l'esco. Es projecta circumscripcio per circumscripcio a partir
    del resultat del 2024 amb el swing proporcional (el mateix metode que els
    municipis d'Espanya): el vot de cada partit es multiplica pel que ha
    crescut o caigut a les enquestes.
    Escocia, Gal.les i Londres fan servir la seva mitjana propia si n'hi ha.
    Irlanda del Nord (18 escons) no te enquestes de Westminster: es queda com
    el 2024. Dades: House of Commons Library, candidatures del 2024 (Open
    Parliament Licence v3.0).
  * Presidencials: la regla de cada constitucio per guanyar a la primera
    volta (majoria absoluta, majoria simple, el 45 % de l'Argentina...).

`politbureau sistemes` regenera config/fptp/gb-2024.json des del CSV de
data/raw/gb (que no es puja al repositori); la web nomes llegeix el JSON.
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1].parent
GB_CSV = ROOT / "data" / "raw" / "gb" / "ge2024_candidacies.csv"
GB_JSON = ROOT / "config" / "fptp" / "gb-2024.json"

# Sigla de la House of Commons Library -> codi de les enquestes (eu-gb).
GB_CODES = {"Lab": "?LABOURPARTY", "Con": "?CONSERVATIVEPARTY", "LD": "?LIBERALDEMOCRATS",
            "Green": "?GREENPARTIESINTHEUNITEDKINGDOM", "RUK": "?REFORMUK",
            "SNP": "?SCOTTISHNATIONALPARTY", "PC": "?PLAIDCYMRU"}
# Escons que no surten de cap enquesta britanica: nom i color per a la cambra.
GB_EXTRA = {
    "SF": ("Sinn Féin", "#326760"), "DUP": ("DUP", "#D46A4C"), "SDLP": ("SDLP", "#2AA82C"),
    "APNI": ("Alliance", "#F6CB2F"), "UUP": ("UUP", "#48A5EE"), "TUV": ("TUV", "#0C3A6A"),
    "IND": ("Independents", "#B4B4B4"), "SPK": ("Speaker", "#4a4a4a"),
    "WPB": ("Workers Party", "#8E1B1B"),
}
# Les enquestes d'Escocia i Gal.les porten les federacions dels partits.
GB_ALIAS = {"?SCOTTISHLABOUR": "?LABOURPARTY", "?WELSHLABOUR": "?LABOURPARTY",
            "?SCOTTISHCONSERVATIVES": "?CONSERVATIVEPARTY", "?WELSHCONSERVATIVES": "?CONSERVATIVEPARTY",
            "?SCOTTISHLIBERALDEMOCRATS": "?LIBERALDEMOCRATS", "?WELSHLIBERALDEMOCRATS": "?LIBERALDEMOCRATS",
            "?SCOTTISHGREENS": "?GREENPARTIESINTHEUNITEDKINGDOM",
            "?WALESGREENPARTY": "?GREENPARTIESINTHEUNITEDKINGDOM",
            "?GREENPARTYOFENGLANDANDWALES": "?GREENPARTIESINTHEUNITEDKINGDOM",
            "?REFORMUKSCOTLAND": "?REFORMUK", "?REFORMUKWALES": "?REFORMUK"}
REGIONS = {"Scotland": "SCT", "Wales": "WLS", "Northern Ireland": "NI"}


def build_gb() -> dict:
    """CSV de candidatures del 2024 -> JSON compacte per circumscripcio."""
    seats: dict[str, dict] = {}
    for r in csv.DictReader(GB_CSV.open(encoding="utf-8-sig")):
        name = r["Constituency name"]
        region = REGIONS.get(r["Country name"]) or ("LDN" if r["English region name"] == "London" else "ENG")
        # `g`: nacio o regio d'Anglaterra, per al mapa d'escons (16/12/2026).
        c = seats.setdefault(name, {"n": name, "r": region, "v": {}, "w": None,
                                    "g": r["English region name"] or r["Country name"]})
        if r["Candidate is standing as Commons Speaker"] == "true":
            party = "SPK"
        elif r["Candidate is standing as independent"] == "true" or not r["Main party abbreviation"]:
            party = "IND"
        else:
            party = r["Main party abbreviation"]
        code = GB_CODES.get(party, party)
        share = round(float(r["Candidate vote share"]) * 100, 2)
        # Dos independents a la mateixa circumscripcio no son el mateix
        # candidat: compta el millor, no la suma.
        c["v"][code] = max(c["v"].get(code, 0), share) if code == "IND" else round(c["v"].get(code, 0) + share, 2)
        # Vots per a la base regional (la suma de vots, no la mitjana de %).
        c.setdefault("votes", {})
        c["votes"][code] = c["votes"].get(code, 0) + int(r["Candidate vote count"] or 0)
        if r["Candidate result position"] == "1":
            c["w"] = code
    out = {"source": "House of Commons Library, general election 2024 candidacies "
                     "(Open Parliament Licence v3.0)",
           "date": "2024-07-04", "seats": sorted(seats.values(), key=lambda c: c["n"])}
    GB_JSON.parent.mkdir(parents=True, exist_ok=True)
    GB_JSON.write_bytes(json.dumps(out, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    return out


def _load_gb():
    try:
        return json.loads(GB_JSON.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def fptp_gb(national: dict, regional: dict | None = None):
    """Escons de la Cambra dels Comuns amb el swing proporcional.

    `national`: {codi: %} de la mitjana estatal; `regional`: {"SCT"|"WLS"|"LDN":
    {codi: %}}. Retorna ({codi: escons}, {codi: (nom, color)} dels que no son a
    les enquestes, {"changed": escons que canvien de mans}) o None sense dades."""
    data = _load_gb()
    if not data:
        return None
    def canon(d):
        out = defaultdict(float)
        for code, v in (d or {}).items():
            out[GB_ALIAS.get(code, code)] += v
        return dict(out)
    national = canon(national)
    regional = {k: canon(v) for k, v in (regional or {}).items() if v}
    # Resultat del 2024 de cada ambit amb mitjana propia (i de GB sencera).
    base: dict[str, dict] = defaultdict(lambda: defaultdict(int))
    total: dict[str, int] = defaultdict(int)
    for c in data["seats"]:
        if c["r"] == "NI":
            continue
        for key in ("GB", c["r"]):
            for code, v in c["votes"].items():
                base[key][code] += v
                total[key] += v
    pct = {k: {code: 100 * v / total[k] for code, v in d.items()} for k, d in base.items()}

    seats: dict[str, int] = defaultdict(int)
    by_region: dict[str, dict] = defaultdict(lambda: defaultdict(int))
    changed = 0
    # Circumscripcio a circumscripcio (26/12/2026): qui guanya, el segon i per
    # quants punts, com el marge de l'ultim esco a la pagina d'Espanya.
    rows = []
    for c in data["seats"]:
        now = None
        if c["r"] == "NI" or c["w"] == "SPK":
            # Irlanda del Nord es queda com el 2024; el Speaker no es disputa.
            winner = c["w"]
        else:
            key = c["r"] if c["r"] in regional else "GB"
            avg = regional.get(key) or national
            ref = pct[key]
            now = dict(c["v"])
            # Swing proporcional, el mateix que als municipis d'Espanya: si un
            # partit passa del 14 al 21 % (x1,5), a cada circumscripcio el seu
            # vot es multiplica per 1,5. Amb el swing uniforme (+7 a tot
            # arreu) un partit que creix molt guanya massa poc on era fort i
            # un que cau perd vots fins i tot on no en tenia.
            for code, share in avg.items():
                if code == "OTHER":
                    continue
                r0 = ref.get(code, 0.0)
                if code in now and r0 >= 0.5:
                    now[code] = now[code] * share / r0
                elif r0 < 0.5 and share >= 1:
                    # Partit nou (Restore Britain): el seu % a tot arreu.
                    now[code] = share
            tot = sum(now.values())
            now = {k: 100 * v / tot for k, v in now.items()}
            winner = max(now, key=now.get)
        seats[winner] += 1
        if c.get("g"):
            by_region[c["g"]][winner] += 1
        changed += winner != c["w"]
        row = {"n": c["n"], "g": c.get("g") or "", "w": winner, "w0": c["w"]}
        if now:
            top = sorted(now.items(), key=lambda kv: -kv[1])
            if len(top) > 1:
                row.update(s=round(top[0][1], 1), r=top[1][0], m=round(top[0][1] - top[1][1], 2))
        rows.append(row)
    extra = {code: GB_EXTRA.get(code, (code, "#9E9E9E")) for code in seats
             if not code.startswith("?") and code != "OTHER"}
    return dict(seats), extra, {"changed": changed, "source": data["source"], "date": data["date"],
                                "regions": {k: dict(v) for k, v in by_region.items()}, "rows": rows}


# ------------------------------------------------------------ presidencials

# Regla de cada pais per guanyar a la primera volta. Fonts: les constitucions
# (FR art. 7, AR arts. 97-98, GT art. 184, ID art. 6A, PH art. VII.4, VE art.
# 228) i les lleis electorals (KR, UA, GM), resumides a la seccio "Electoral
# system" de l'article de Wikipedia de cada eleccio.
PRESIDENTIAL = {
    "FR": {"rule": "majority"},
    "GT": {"rule": "majority"},
    "UA": {"rule": "majority"},
    "SV": {"rule": "majority"},
    "ID": {"rule": "majority", "extra": "id"},
    "AR": {"rule": "ar"},
    "KR": {"rule": "plurality"},
    "PH": {"rule": "plurality"},
    "VE": {"rule": "plurality"},
    "GM": {"rule": "plurality"},
    "MX": {"rule": "plurality"},
}


# ---------------------------------------------------------------- Italia
# Llei electoral del 2026 («Stabilicum», aprovada el 8/10/2026; substitueix el
# Rosatellum): proporcional estatal amb premi de majoria. Cambra: 400 escons,
# 8 de la circumscripcio Estero (no es modelen), 1 de la Vall d'Aosta i 7 del
# Trentino-Alto Adige, que voten a part (art. 2 del DPR 361/1957), i 384 a les
# altres 26 circumscripcions. Llindars: 3 % per llista i 10 % per coalicio; de
# cada coalicio compta, a mes de les llistes del 3 %, la primera que queda per
# sota. El vot d'una coalicio es el de TOTES les seves llistes (canvi del Senat,
# 15/09/2026). Si la llista o coalicio guanyadora arriba al 42 %, s'emporta 70
# escons de premi i els altres 314 es reparteixen en proporcio; el guanyador no
# pot passar de 220. Sense el 42 %, els 384 son proporcionals. Repartiment:
# quocient enter i restes mes grans (Hare), primer entre coalicions i llistes
# soles i despres dins de cada coalicio (art. 83). Fonts: DPR 361/1957 vigent
# (Normattiva, 11/12/2026); dossier A.C. 2822-B del Servizio Studi (16/09/2026).


def _hare(votes: dict, seats: int) -> dict:
    out = {k: 0 for k in votes}
    total = sum(v for v in votes.values() if v > 0)
    if seats <= 0 or total <= 0:
        return out
    quota = total / seats
    for k, v in votes.items():
        out[k] = int(v // quota) if v > 0 else 0
    left = seats - sum(out.values())
    for k in sorted(votes, key=lambda k: -(votes[k] / quota - out[k]))[:max(left, 0)]:
        out[k] += 1
    return out


def stabilicum(shares: dict, chamber: dict, info: dict | None = None,
               taa_votes: dict | None = None) -> dict:
    """{partit: escons} amb la llei italiana del 2026. `info` (opcional) rep el
    detall per a la pagina: coalicions, % que compta per al premi, si hi ha premi
    i els escons proporcionals de cada bloc i partit (per a stab_districts).
    `taa_votes`: {partit: vots} estimats al Trentino-Alto Adige; sense, els seus
    escons es reparteixen amb el vot estatal."""
    prem = chamber.get("premium") or {}
    abroad = int(chamber.get("abroad", 0))
    aosta = int(chamber.get("aosta", 0))
    taa = int(chamber.get("taa", 0))
    domestic = int(chamber["seats"]) - abroad - aosta - taa
    bonus, need, cap = int(prem.get("seats", 70)), float(prem.get("threshold", 42)), int(prem.get("cap", 220))
    shares = {p: v for p, v in shares.items() if p != "OTHER" and v and v > 0}
    blocks, rows, cifra = _blocks(shares, chamber)
    if not blocks:
        return {}
    taa_seats = _taa(shares, blocks, chamber, taa, taa_votes) if taa else {}
    return _stab_alloc(blocks, rows, cifra, info, domestic, abroad, aosta,
                       bonus, need, cap, taa_seats)


def _blocks(shares: dict, chamber: dict):
    """Coalicions i llistes que passen els llindars estatals de la llei del 2026:
    ({bloc: {llista admesa: %}}, files de coalicio per a la pagina, {bloc: vot}).
    El vot d'una coalicio compta totes les seves llistes, tambe les que no entren."""
    thr = float(chamber.get("threshold", 0.03)) * 100
    cthr = float(chamber.get("coalition_threshold", 0.10)) * 100
    blocks, rows, inside, cifra = {}, [], set(), {}
    for c in chamber.get("coalitions") or []:
        members = {p: shares[p] for p in c["parties"] if p in shares}
        inside |= set(members)
        if not members:
            continue
        above = {p: v for p, v in members.items() if v >= thr}
        below = sorted((p for p in members if members[p] < thr), key=lambda p: -members[p])
        lists = dict(above)
        if below:
            lists[below[0]] = members[below[0]]
        total = sum(members.values())
        ok = total >= cthr and bool(above)
        rows.append({"id": c["id"], "name_es": c.get("name_es", c["id"]), "name_ca": c.get("name_ca", c["id"]),
                     "parties": list(members), "votes": round(total, 2),
                     "cifra": round(total, 2) if ok else None, "ok": ok})
        if ok:
            blocks[c["id"]] = lists
            cifra[c["id"]] = total
        else:
            # Coalicio sota el 10 %: les llistes del 3 % hi van soles.
            for p, v in above.items():
                blocks[p] = {p: v}
                cifra[p] = v
    for p, v in shares.items():
        if p not in inside and v >= thr:
            blocks[p] = {p: v}
            cifra[p] = v
    return blocks, rows, cifra


def _taa(shares, blocks, chamber, seats, votes):
    """Els 7 escons del Trentino-Alto Adige. La llei els tria amb col.legis
    uninominals i un col.legi proporcional propi (titol VI del DPR 361/1957);
    aqui, nomes un ordre de magnitud: tots set en proporcio al vot estimat de la
    regio, entre les llistes que entren a tot l'Estat i les de minoria
    linguistica (SVP) que hi passen del 20 % (art. 83.1.e)."""
    admitted = {p for lists in blocks.values() for p in lists}
    v = votes or {p: shares[p] for p in admitted}
    tot = sum(v.values()) or 1
    pick = {p: n for p, n in v.items()
            if p in admitted or (p in (chamber.get("minority") or []) and 100 * n / tot >= 20)}
    return {p: n for p, n in _hare(pick, seats).items() if n}


def _stab_alloc(blocks, rows, cifra, info, domestic, abroad, aosta, bonus, need, cap, taa_seats):
    winner = max(cifra, key=cifra.get)
    premium = cifra[winner] >= need
    capped = False
    # El sostre de 220 compta tambe el que el guanyador treu al Trentino (art. 83.1.f-bis).
    win_taa = sum(n for p, n in taa_seats.items() if p in blocks[winner])
    if premium:
        prop = _hare(cifra, domestic - bonus)
        if prop[winner] + bonus + win_taa > cap:
            capped = True
            mine = cap - win_taa - bonus
            prop = {**_hare({b: v for b, v in cifra.items() if b != winner}, domestic - bonus - mine),
                    winner: mine}
    else:
        prop = _hare(cifra, domestic)
    party_prop, party_bonus = {}, {}
    for b, lists in blocks.items():
        for p, n in _hare(lists, prop.get(b, 0)).items():
            if n:
                party_prop[p] = n
    if premium:
        party_bonus = {p: n for p, n in _hare(blocks[winner], bonus).items() if n}
    seats = {}
    for part in (party_prop, party_bonus, taa_seats):
        for p, n in part.items():
            seats[p] = seats.get(p, 0) + n
    if abroad:
        seats["ESTERO"] = abroad
    if aosta:
        seats["AOSTA"] = aosta
    if info is not None:
        info.update({"coalitions": rows, "winner": winner, "winner_cifra": round(cifra[winner], 2),
                     "winner_is_coalition": winner in {r["id"] for r in rows},
                     "premium": premium, "capped": capped, "need": need, "bonus": bonus, "cap": cap,
                     "abroad": abroad, "domestic": domestic, "aosta": aosta,
                     "taa": sum(taa_seats.values()), "taa_seats": taa_seats,
                     "blocks": {b: list(l) for b, l in blocks.items()}, "cifra": cifra,
                     "block_prop": prop, "party_prop": party_prop, "party_bonus": party_bonus,
                     "gap": round(need - max([r["cifra"] or 0 for r in rows] + [0]), 2)})
    return seats


# ----- Italia: dels escons estatals a les circumscripcions i als col.legis

def _spread(target: dict, votes: dict, unit_seats: dict, order: dict) -> dict:
    """Reparteix els escons estatals de cada llista (`target`) entre unitats
    (circumscripcions o col.legis) que ja tenen fixat quants escons els toquen
    (`unit_seats`), com fa l'art. 83.1.h del DPR 361/1957:

    1. a cada unitat, quocient = vots de les llistes / escons (sense decimals);
       cada llista en treu la part entera de vots/quocient, i els escons que
       queden van a les parts decimals mes altes, saltant les llistes que ja
       tenen tots els seus escons estatals;
    2. si una llista en te de mes («eccedentaria»), en cedeix un alla on l'ha
       tret amb la part decimal mes baixa i on una llista que en te de menys
       («deficitaria») te una part decimal sense fer servir: hi va a la que la
       te mes alta. Es comenca per la llista amb mes escons de sobres.

    `votes`: {unitat: {llista: vots}}; `order`: {llista: vot estatal}, per als
    empats. Torna {unitat: {llista: escons}}. Les sumes per unitat i per llista
    sempre quadren amb `unit_seats` i `target`."""
    units = [u for u in unit_seats if unit_seats[u] > 0]
    got = {u: {} for u in units}
    dec = {u: {} for u in units}          # parts decimals
    used = {u: set() for u in units}      # llistes que hi han tret un esco per decimals
    lists = [k for k in target if target[k] > 0]
    have = {k: 0 for k in lists}
    for u in units:
        v = {k: votes.get(u, {}).get(k, 0) for k in lists}
        tot = sum(v.values())
        if tot <= 0:
            continue
        quota = int(tot / unit_seats[u]) or 1
        for k, n in v.items():
            q = n / quota
            got[u][k] = int(q)
            dec[u][k] = q - int(q)
            have[k] += int(q)
    for u in units:
        left = unit_seats[u] - sum(got[u].values())
        for k in sorted(dec[u], key=lambda k: (-dec[u][k], -order.get(k, 0))):
            if left <= 0:
                break
            if have[k] >= target[k]:
                continue
            got[u][k] += 1
            have[k] += 1
            used[u].add(k)
            left -= 1
        if left > 0:
            # Totes les llistes amb decimals ja eren plenes: van a les de mes
            # decimal igualment, i la compensacio ho arregla.
            for k in sorted(dec[u], key=lambda k: (-dec[u][k], -order.get(k, 0)))[:left]:
                got[u][k] += 1
                have[k] += 1
                used[u].add(k)
    for _ in range(10 * sum(unit_seats.values())):
        over = sorted((k for k in lists if have[k] > target[k]),
                      key=lambda k: (-(have[k] - target[k]), -order.get(k, 0)))
        if not over:
            break
        k = over[0]
        short = {j for j in lists if have[j] < target[j]}
        move = None
        # Unitats on k ha tret un esco per decimals, de la part decimal mes baixa a la mes alta.
        for u in sorted((u for u in units if k in used[u]), key=lambda u: dec[u].get(k, 0)):
            cand = [j for j in short if j not in used[u] and dec[u].get(j, 0) > 0]
            if cand:
                move = (u, max(cand, key=lambda j: (dec[u][j], order.get(j, 0))))
                break
        if move is None:
            # Sense parella a la mateixa unitat amb decimals: es cedeix on k te
            # escons i la deficitaria hi te mes vot relatiu (aixi les sumes de
            # cada unitat no es mouen).
            best = None
            for u in units:
                if got[u].get(k, 0) <= 0:
                    continue
                for j in short:
                    score = (dec[u].get(j, 0) - dec[u].get(k, 0), votes.get(u, {}).get(j, 0))
                    if best is None or score > best[0]:
                        best = (score, u, j)
            if best is None:
                break
            move = best[1:]
        u, j = move
        got[u][k] -= 1
        got[u][j] = got[u].get(j, 0) + 1
        used[u].discard(k)
        used[u].add(j)
        have[k] -= 1
        have[j] += 1
    return {u: {k: n for k, n in g.items() if n} for u, g in got.items()}


def stab_districts(info: dict, votes: dict, cfg: dict) -> dict:
    """Escons de cada circumscripcio i de cada col.legi plurinominal amb la llei
    del 2026, a partir del repartiment estatal (`info` de stabilicum).

    `votes`: {col.legi (codi ISTAT): {partit: vots}} dels 49 col.legis;
    `cfg`: config/collegi_it.yaml. Passos: art. 83.1.h (coalicions i llistes
    soles entre circumscripcions), 83.1.i (llistes de cada coalicio) i 83-bis
    (col.legis), amb la compensacio de _spread. Els 70 escons del premi es
    trien a cada circumscripcio amb una llista propia de la coalicio
    guanyadora (art. 83-bis.1.a); aqui es reparteixen entre els seus partits
    com al total estatal, per circumscripcio segons el vot de cada partit."""
    premium = bool(info.get("premium"))
    key = "s314" if premium else "s384"
    circ = {c["mid"]: c for c in cfg["circoscrizioni"]}
    cvotes = {m: {} for m in circ}
    for m, c in circ.items():
        for col in c["collegi"]:
            for p, n in votes.get(col["istat"], {}).items():
                cvotes[m][p] = cvotes[m].get(p, 0) + n
    cseats = {m: c["seats"] - (c["premium"] if premium else 0) for m, c in circ.items()}
    blocks, cifra = info["blocks"], info["cifra"]
    # 83.1.h: el vot de coalicio a la circumscripcio son totes les seves llistes.
    members = {r["id"]: r["parties"] for r in info["coalitions"] if r["id"] in blocks}
    bvotes = {m: {b: sum(v.get(p, 0) for p in members.get(b, blocks[b])) for b in blocks}
              for m, v in cvotes.items()}
    by_block = _spread(info["block_prop"], bvotes, cseats, cifra)
    # 83.1.i: dins de cada coalicio, entre les seves llistes admeses.
    order = {p: cifra.get(b, 0) for b, l in blocks.items() for p in l}
    by_list = {m: {} for m in circ}
    for b, lists in blocks.items():
        if len(lists) == 1:
            for m in circ:
                if by_block[m].get(b):
                    by_list[m][lists[0]] = by_block[m][b]
            continue
        target = {p: info["party_prop"].get(p, 0) for p in lists}
        units = {m: by_block[m].get(b, 0) for m in circ}
        lv = {m: {p: cvotes[m].get(p, 0) for p in lists} for m in circ}
        for m, g in _spread(target, lv, units, order).items():
            by_list[m].update(g)
    # 83-bis: dins de cada circumscripcio, entre els col.legis.
    collegi = {}
    for m, c in circ.items():
        cols = {col["istat"]: col[key] for col in c["collegi"]}
        if len(cols) == 1:
            collegi[next(iter(cols))] = dict(by_list[m])
            continue
        lv = {code: {p: votes.get(code, {}).get(p, 0) for p in by_list[m]} for code in cols}
        collegi.update(_spread(by_list[m], lv, cols, {p: cvotes[m].get(p, 0) for p in by_list[m]}))
    bonus = {}
    if premium and info.get("party_bonus"):
        pseats = {m: c["premium"] for m, c in circ.items()}
        bonus = _spread(info["party_bonus"], cvotes, pseats, order)
    return {"premium": premium, "key": key, "circ": by_list, "collegi": collegi, "bonus": bonus}


def stabilicum_senate(shares: dict, votes: dict, chamber: dict, senate: dict,
                      info: dict | None = None) -> dict:
    """Senat amb la llei del 2026. Els llindars i les coalicions son els de la
    Camera (estatals); el repartiment es fa regio per regio (art. 57 de la
    Constitucio): a cada regio, entre coalicions i llistes amb quocient i restes
    mes grans, i despres dins de cada coalicio. Si la guanyadora arriba al 42 %,
    35 escons de premi: aqui es treuen de les regions en proporcio als seus
    escons (la manera exacta no es modela) i el guanyador no passa de 113.
    `votes`: {regio: {partit: vots}}. Torna {partit: escons} i, a `info`, el
    detall per regio."""
    prem = senate.get("premium") or {}
    bonus, cap = int(prem.get("seats", 35)), int(prem.get("cap", 113))
    need = float((chamber.get("premium") or {}).get("threshold", 42))
    shares = {p: v for p, v in shares.items() if p != "OTHER" and v and v > 0}
    blocks, rows, cifra = _blocks(shares, chamber)
    want = {r: int(n) for r, n in (senate.get("region_seats") or {}).items() if r in votes}
    if not blocks or not want:
        return {}
    members = {r["id"]: r["parties"] for r in rows}
    winner = max(cifra, key=cifra.get)
    premium = cifra[winner] >= need
    if premium:
        want = _hare(want, sum(want.values()) - bonus)
    detail, seats = {}, {}
    for r, n in want.items():
        v = votes[r]
        # Vot de coalicio: totes les seves llistes (art. 83.1.c).
        bv = {b: sum(v.get(p, 0) for p in members.get(b, lists)) for b, lists in blocks.items()}
        got = {}
        for b, k in _hare(bv, n).items():
            for p, m in _hare({p: v.get(p, 0) for p in blocks[b]}, k).items():
                if m:
                    got[p] = got.get(p, 0) + m
                    seats[p] = seats.get(p, 0) + m
        detail[r] = got
    extra_win = {}
    if premium:
        extra_win = {p: m for p, m in _hare(blocks[winner], bonus).items() if m}
        for p, m in extra_win.items():
            seats[p] = seats.get(p, 0) + m
        over = sum(seats.get(p, 0) for p in blocks[winner]) - cap
        if over > 0:
            # Sostre: el que passa de 113 va a la resta, en proporcio al vot estatal.
            mine = {p: seats.get(p, 0) for p in blocks[winner]}
            keep = _hare(mine, cap)
            for p in mine:
                seats[p] = keep[p]
            others = {b: c for b, c in cifra.items() if b != winner}
            for b, k in _hare(others, over).items():
                for p, m in _hare(blocks[b], k).items():
                    seats[p] = seats.get(p, 0) + m
    seats = {p: n for p, n in seats.items() if n}
    if senate.get("abroad"):
        seats["ESTERO"] = int(senate["abroad"])
    if senate.get("aosta"):
        seats["AOSTA"] = int(senate["aosta"])
    if info is not None:
        info.update({"regions": detail, "region_seats": want, "premium": premium,
                     "bonus": bonus, "cap": cap, "premium_seats": extra_win,
                     "abroad": int(senate.get("abroad", 0)), "aosta": int(senate.get("aosta", 0))})
    return seats


def by_region(seats: dict, votes: dict, region_seats: dict) -> dict:
    """Reparteix els escons estatals de cada partit entre les regions.

    `seats`: {partit: escons a tot Italia}; `votes`: {regio: {partit: vots}};
    `region_seats`: {regio: escons que li toquen}. Com fa la llei (art. 83 del
    DPR 361/1957), primer cada partit reparteix els seus escons entre les regions
    amb el quocient i les restes mes grans; despres, les regions que en tenen de
    mes els passen a les que en tenen de menys, movent cada cop l'esco del partit
    que hi perd menys. Torna {regio: {partit: escons}}."""
    regions = [r for r in region_seats if r in votes]
    want = {r: int(region_seats[r]) for r in regions}
    if sum(want.values()) != sum(seats.values()):
        return {}
    x = {r: {} for r in regions}
    ideal = {r: {} for r in regions}
    for p, n in seats.items():
        tot = sum(votes[r].get(p, 0) for r in regions)
        if n <= 0 or tot <= 0:
            continue
        q = tot / n
        for r in regions:
            ideal[r][p] = votes[r].get(p, 0) / q
        got = _hare({r: votes[r].get(p, 0) for r in regions}, n)
        for r, k in got.items():
            if k:
                x[r][p] = k
    for _ in range(1000):
        have = {r: sum(x[r].values()) for r in regions}
        over = [r for r in regions if have[r] > want[r]]
        under = [r for r in regions if have[r] < want[r]]
        if not over or not under:
            break
        best = None
        for ro in over:
            for p, k in x[ro].items():
                if k <= 0:
                    continue
                for ru in under:
                    gain = (ideal[ru].get(p, 0) - x[ru].get(p, 0)) - (ideal[ro].get(p, 0) - k)
                    if best is None or gain > best[0]:
                        best = (gain, p, ro, ru)
        if best is None:
            break
        _, p, ro, ru = best
        x[ro][p] -= 1
        x[ru][p] = x[ru].get(p, 0) + 1
    return {r: {p: k for p, k in x[r].items() if k} for r in regions}


# ---------------------------------------------------------------- Alemanya
# Bundestag amb la llei del 2023 (BWahlG reformada el 17/03/2023) i la sentencia
# del Tribunal Constitucional del 30/07/2024, que va mantenir la clausula dels
# tres mandats directes. 630 escons i prou: ja no hi ha escons excedentaris ni de
# compensacio. Entren al repartiment els partits amb el 5 % del segon vot a tot
# l'Estat o amb 3 circumscripcions guanyades; els partits de minories nacionals
# (SSW) no tenen llindar. Repartiment amb Sainte-Laguë: primer els 630 entre
# partits amb el vot estatal (Oberverteilung) i despres els de cada partit entre
# els estats federats (Unterverteilung). A cada estat, els guanyadors de
# circumscripcio del partit entren per ordre de % de primer vot fins on arriben
# els escons del partit en aquell estat (Zweitstimmendeckung); els altres
# guanyadors es queden sense esco. CDU i CSU es tracten com un sol bloc (la CSU
# nomes es presenta a Baviera, i el bloc te els mateixos escons a un esco de
# rodoneig com a molt). Dades del 2025: kerg2.csv de la Bundeswahlleiterin
# (dl-de/by-2-0): segon vot per estat (web/de/bundestag-2025.json) i primer vot
# per circumscripcio (web/de/wahlkreise-2025.json).

import heapq as _heapq


def _sainte_lague(votes: dict, seats: int) -> dict:
    out = {k: 0 for k in votes}
    heap = [(-v, k) for k, v in votes.items() if v > 0]
    _heapq.heapify(heap)
    for _ in range(max(seats, 0)):
        if not heap:
            break
        _, k = _heapq.heappop(heap)
        out[k] += 1
        _heapq.heappush(heap, (-votes[k] / (2 * out[k] + 1), k))
    return out


_DE = {}


def _de_data(chamber: dict):
    key = (chamber.get("base"), chamber.get("wk"))
    if key not in _DE:
        import json
        from pathlib import Path
        web = Path(__file__).resolve().parents[2] / "web"
        _DE[key] = (json.loads((web / chamber["base"]).read_text(encoding="utf-8")),
                    json.loads((web / chamber["wk"]).read_text(encoding="utf-8")))
    return _DE[key]


def _de_factors(shares: dict, before: dict) -> dict:
    return {p: (shares.get(p, 0) / before[p]) if before.get(p) else 1.0
            for p in before if p != "OTHER"}


def bundestag(shares: dict, chamber: dict, info: dict | None = None) -> dict:
    """{partit: escons} del Bundestag amb la mitjana `shares` ({partit: %}).
    `info` (opcional) rep el detall per a la pagina: estats, circumscripcions
    guanyades i guanyadors sense esco."""
    base, wkdata = _de_data(chamber)
    before = base["national"]
    minority = set(chamber.get("minority") or [])
    shares = {p: v for p, v in shares.items() if p != "OTHER" and v and v > 0}
    for p in minority:
        # La SSW no surt a les enquestes: es queda amb el vot del 2025.
        shares.setdefault(p, wkdata.get("ssw_share", 0.15) if p == "SSW" else 0)
    fac = _de_factors(shares, before)
    # Circumscripcions: el primer vot del 2025 de cada partit, multiplicat pel
    # que ha pujat o baixat a la mitjana (swing proporcional, com al Regne Unit).
    wins, won_by = {}, {}
    for k, w in wkdata["wk"].items():
        proj = {p: n * fac.get(p, 1.0) for p, n in w["e"].items()}
        tot = sum(proj.values()) or 1
        top = max((p for p in proj if p != "OTHER"), key=lambda p: proj[p])
        won_by[k] = (top, 100 * proj[top] / tot)
        wins[top] = wins.get(top, 0) + 1
    thr = float(chamber.get("threshold", 0.05)) * 100
    need = int(chamber.get("grundmandat", 3))
    inside = {p: v for p, v in shares.items()
              if v >= thr or wins.get(p, 0) >= need or p in minority}
    seats = _sainte_lague(inside, int(chamber["seats"]))
    seats = {p: n for p, n in seats.items() if n}
    if info is None:
        return seats
    # Estats federats: el segon vot de cada estat (swing sobre el 2025) per
    # repartir els escons de cada partit entre els estats.
    from .model import seats as seatlib
    votes = {}
    for land, b in base["dep"].items():
        proj = seatlib.proportional_swing(b, shares, before)
        proj = {p: s for p, s in proj.items() if p != "OTHER"}
        tot = sum(proj.values()) or 1
        valid = base["valid"].get(land, 0)
        votes[land] = {p: s / tot * valid for p, s in proj.items()}
    for p in minority:
        # La SSW nomes es presenta a Slesvig-Holstein.
        for land in votes:
            votes[land][p] = 0
        if "01" in votes:
            votes["01"][p] = 1
    lands = {l: {} for l in votes}
    for p, n in seats.items():
        for l, k in _sainte_lague({l: v.get(p, 0) for l, v in votes.items()}, n).items():
            if k:
                lands[l][p] = k
    # Zweitstimmendeckung: a cada estat, els guanyadors del partit per ordre de %.
    covered, orphan = {}, []
    for p in {t for t, _ in won_by.values()}:
        for l in lands:
            mine = sorted((k for k, (t, _) in won_by.items()
                           if t == p and wkdata["wk"][k]["l"] == l),
                          key=lambda k: -won_by[k][1])
            quota = lands[l].get(p, 0) if p in inside else 0
            covered[p] = covered.get(p, 0) + min(len(mine), quota)
            for k in mine[quota:]:
                orphan.append({"wk": k, "name": wkdata["wk"][k]["n"], "land": l, "party": p,
                               "pct": round(won_by[k][1], 1)})
    orphan.sort(key=lambda o: (o["land"], o["wk"]))
    info.update({"lands": lands, "wins": wins, "covered": covered, "orphan": orphan,
                 "inside": sorted(inside, key=lambda p: -inside[p]),
                 "by_mandate": [p for p in inside if shares[p] < thr and p not in minority],
                 "minority": sorted(minority), "threshold": thr, "need": need,
                 "n_wk": len(wkdata["wk"]), "won_by": won_by})
    return seats


def presidential(country: str, avg: list[dict]) -> dict | None:
    """Que passaria amb la mitjana: guanyador a la primera volta o segona volta.

    `avg`: files de la mitjana (code, share, name/person, color). Els % es
    recalculen sobre els candidats (sense indecisos), com el vot valid."""
    rule = PRESIDENTIAL.get(country)
    rows = [a for a in avg if a.get("code") != "OTHER" and a.get("share")]
    if not rule or len(rows) < 2:
        return None
    tot = sum(a["share"] for a in avg if a.get("share"))
    if not tot:
        return None
    rows = sorted(rows, key=lambda a: -a["share"])
    first, second = rows[0], rows[1]
    p1, p2 = 100 * first["share"] / tot, 100 * second["share"] / tot
    kind = rule["rule"]
    if kind == "plurality":
        wins = True
    elif kind == "majority":
        wins = p1 > 50
    else:                                   # Argentina: 45 %, o 40 % amb 10 punts
        wins = p1 >= 45 or (p1 >= 40 and p1 - p2 >= 10)
    pick = lambda a: {"name": a.get("person") or a.get("name"), "color": a.get("color")}
    return {"rule": kind, "extra": rule.get("extra"), "wins": wins,
            "first": {**pick(first), "share": round(p1, 1)},
            "second": {**pick(second), "share": round(p2, 1)},
            "lead": round(p1 - p2, 1)}

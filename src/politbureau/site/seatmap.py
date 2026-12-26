"""Mapa d'escons per circumscripcio (16/12/2026).

Cada circumscripcio del mapa porta, al seu centre, un grup de punts: un per
esco, del color del partit que se l'endu a l'estimacio d'avui. La idea (no el
codi ni les dades) ve de Global Election Simulator, que dibuixa aixi els seus
mapes d'enquestes.

Nomes es dibuixa on la llei reparteix els escons per circumscripcions i el
calcul ja es fa circumscripcio a circumscripcio (regional.projector, la
Cambra dels Comuns i el Congres). On els escons es reparteixen a escala
estatal no hi ha res a posar a cada territori, i no s'inventa.

La geometria son els mateixos `units.json` del mapa de vot (SVG amb M, l i z)
o els camins de les provincies d'Espanya (M, L i Z absoluts).
"""
from __future__ import annotations

import math
import re

from .render import visible

_TOKEN = re.compile(r"[MmLlHhVvZz]|-?\d*\.?\d+(?:e-?\d+)?")


def _rings(d: str) -> list[list[tuple[float, float]]]:
    """Anells d'un camí SVG fet de segments rectes."""
    rings, cur = [], []
    x = y = x0 = y0 = 0.0
    cmd, nums = None, []

    def flush():
        nonlocal x, y, x0, y0, cur
        if cmd is None:
            return
        vals = [float(v) for v in nums]
        if cmd in "Mm":
            for i in range(0, len(vals) - 1, 2):
                dx, dy = vals[i], vals[i + 1]
                if i == 0:
                    if cur:
                        rings.append(cur)
                    x, y = (x + dx, y + dy) if cmd == "m" else (dx, dy)
                    x0, y0 = x, y
                    cur = [(x, y)]
                else:                      # parelles extra d'un M: son L
                    x, y = (x + dx, y + dy) if cmd == "m" else (dx, dy)
                    cur.append((x, y))
        elif cmd in "Ll":
            for i in range(0, len(vals) - 1, 2):
                x, y = (x + vals[i], y + vals[i + 1]) if cmd == "l" else (vals[i], vals[i + 1])
                cur.append((x, y))
        elif cmd in "Hh":
            for v in vals:
                x = x + v if cmd == "h" else v
                cur.append((x, y))
        elif cmd in "Vv":
            for v in vals:
                y = y + v if cmd == "v" else v
                cur.append((x, y))
        elif cmd in "Zz":
            x, y = x0, y0
            if cur:
                rings.append(cur)
            cur = []

    for tok in _TOKEN.findall(d.replace(",", " ")):
        if tok.isalpha():
            flush()
            cmd, nums = tok, []
        else:
            nums.append(tok)
    flush()
    if cur:
        rings.append(cur)
    return [r for r in rings if len(r) >= 3]


def _area_centroid(ring):
    a = cx = cy = 0.0
    n = len(ring)
    for i in range(n):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % n]
        c = x0 * y1 - x1 * y0
        a += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    if abs(a) < 1e-9:
        xs, ys = zip(*ring)
        return 0.0, sum(xs) / n, sum(ys) / n
    return abs(a) / 2, cx / (3 * a), cy / (3 * a)


def centre(d: str):
    """Centre on van els punts: el centroide de l'anell mes gran (la peninsula,
    no les illes). None si el camí es buit."""
    best = None
    for ring in _rings(d or ""):
        a, x, y = _area_centroid(ring)
        if best is None or a > best[0]:
            best = (a, x, y)
    return (best[1], best[2]) if best else None


def _cluster(n: int, r: float, square: bool = False):
    """Posicions de n punts en un rusc compacte al voltant de (0, 0); amb
    `square`, en files rectes, com una graella (Italia, a l'estil de GES)."""
    if n <= 0:
        return []
    cols = max(1, math.ceil(math.sqrt(n * 1.15)))
    rows = math.ceil(n / cols)
    step, dy = 2.25 * r, 2.25 * r * (1.0 if square else 0.88)
    pts = []
    for k in range(n):
        row, col = divmod(k, cols)
        in_row = cols if row < rows - 1 else n - cols * (rows - 1)
        # Cada fila centrada; les senars, mig pas de costat (rusc).
        shift = 0 if square else (step / 4 if row % 2 else -step / 4)
        pts.append(((col - (in_row - 1) / 2) * step + (shift if rows > 1 else 0),
                    (row - (rows - 1) / 2) * dy))
    return pts


def _relax(centres: dict, counts: dict, r: float, w: float, h: float, rounds: int = 60) -> dict:
    """Separa els grups que es trepitgen (Londres dins del sud-est): cada grup
    es un cercle de la seva mida i, a cada volta, els que se solapen s'aparten
    la meitat del solapament cadascun, en proporcio inversa a la seva mida."""
    pos = {k: list(c) for k, c in centres.items() if c and counts.get(k)}
    rad = {k: 1.25 * r * math.sqrt(counts[k] * 1.3) + r for k in pos}
    keys = list(pos)
    for _ in range(rounds):
        moved = False
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                dx, dy = pos[b][0] - pos[a][0], pos[b][1] - pos[a][1]
                dist = math.hypot(dx, dy) or 0.01
                over = rad[a] + rad[b] - dist
                if over <= 0:
                    continue
                moved = True
                ux, uy = (dx / dist, dy / dist) if dist > 0.01 else (1.0, 0.0)
                wa = rad[b] / (rad[a] + rad[b])          # el petit es mou mes
                pos[a][0] -= ux * over * wa * 0.5
                pos[a][1] -= uy * over * wa * 0.5
                pos[b][0] += ux * over * (1 - wa) * 0.5
                pos[b][1] += uy * over * (1 - wa) * 0.5
        for k in keys:
            pos[k][0] = min(max(pos[k][0], rad[k]), w - rad[k])
            pos[k][1] = min(max(pos[k][1], rad[k]), h - rad[k])
        if not moved:
            break
    return {k: (tuple(pos[k]) if k in pos else c) for k, c in centres.items()}


def build(units: list[dict], by_unit: dict, meta: dict, order: list, w: float, h: float,
          offmap: dict | None = None, names: dict | None = None,
          rings: dict | None = None, scale: float = 1.0, fills: dict | None = None,
          square: bool = False, leaders: bool = False, notes: dict | None = None) -> dict | None:
    """Dades del mapa per a la plantilla.

    `units`: [{code, name, d}] (la geometria); `by_unit`: {code: {partit: escons}};
    `meta`: {partit: {name, color}}; `order`: ordre dels partits dins de cada grup
    (el de la mitjana estatal); `offmap`: {etiqueta: {partit: escons}} per als
    escons sense lloc al mapa (l'emigracio de Portugal, illes sense dibuix);
    `rings`: {code: {partit: escons}} que es dibuixen amb anella al mateix grup
    (el premi de majoria italia, 18/12/2026); `fills`: {code: (color, opacitat)}
    per pintar cada unitat del color de qui hi va primer; `leaders`: una ratlla
    discontinua del grup al seu lloc quan s'ha hagut d'apartar (Roma, Mila)."""
    rings = {c: {p: n for p, n in v.items() if n} for c, v in (rings or {}).items()}
    if rings:
        merged = {c: dict(v) for c, v in by_unit.items()}
        for c, v in rings.items():
            for p, n in v.items():
                merged.setdefault(c, {})[p] = merged.get(c, {}).get(p, 0) + n
        plain, by_unit = by_unit, merged
    else:
        plain = by_unit
    total = sum(sum(v.values()) for v in by_unit.values()) + \
        sum(sum(v.values()) for v in (offmap or {}).values())
    if not total:
        return None
    rank = {p: i for i, p in enumerate(order)}
    # Mida del punt: la que fa que el grup de cada circumscripcio ocupi com a
    # molt el 30 % de la seva superficie, i d'aquestes mides, la del primer
    # quartil (si no, Londres o Istanbul farien els punts minusculs a tot arreu).
    fits = []
    for u in units:
        n = sum((by_unit.get(u["code"]) or {}).values())
        area = sum(_area_centroid(ring)[0] for ring in _rings(u.get("d") or ""))
        if n and area:
            fits.append(math.sqrt(0.3 * area / (n * 4.45)))
    fits.sort()
    r = fits[len(fits) // 4] if fits else 0.18 * math.sqrt(w * h / total)
    # `scale`: mes gran on els col.legis petits (Mila, Roma) no haurien de
    # fixar la mida de tot el mapa; _relax aparta els grups que es toquen.
    r = max(2.2, min(9.0, r * scale))
    home = {u["code"]: centre(u.get("d") or "") for u in units}
    centres = _relax(dict(home),
                     {u["code"]: sum((by_unit.get(u["code"]) or {}).values()) for u in units}, r, w, h)
    out, placed = [], 0
    for u in units:
        got = {p: n for p, n in (by_unit.get(u["code"]) or {}).items() if n}
        c = centres.get(u["code"])
        fill = (fills or {}).get(u["code"])
        if not got:
            out.append({"code": u["code"], "name": u["name"], "d": u.get("d") or "", "dots": [], "n": 0,
                        "fill": fill})
            continue
        if c is None:
            offmap = dict(offmap or {})
            offmap[u["name"]] = got
            continue
        base = {p: n for p, n in (plain.get(u["code"]) or {}).items() if n}
        ring = rings.get(u["code"]) or {}
        seq = [(p, False) for p in sorted(base, key=lambda p: (rank.get(p, 999), -base[p])) for _ in range(base[p])]
        seq += [(p, True) for p in sorted(ring, key=lambda p: (rank.get(p, 999), -ring[p])) for _ in range(ring[p])]
        dots = [{"x": round(c[0] + dx, 1), "y": round(c[1] + dy, 1),
                 "c": visible((meta.get(p) or {}).get("color", "#9e9e9e")), "ring": rg}
                for (dx, dy), (p, rg) in zip(_cluster(len(seq), r, square), seq)]
        rows = sorted(got.items(), key=lambda kv: (-kv[1], rank.get(kv[0], 999)))
        title = (names or {}).get(u["code"], u["name"]) + " · " + str(len(seq)) + "\n" + "\n".join(
            f"{(meta.get(p) or {}).get('name', p)}: {n}" for p, n in rows)
        if (notes or {}).get(u["code"]):
            title += "\n" + notes[u["code"]]
        h0, lead = home.get(u["code"]), None
        if leaders and h0 and math.dist(h0, c) > 2.25 * r * (math.sqrt(len(seq)) + 1):
            # La ratlla surt del lloc real i s'atura a la vora del grup.
            gap = 2.25 * r * math.sqrt(len(seq)) * 0.6
            f = max(0.0, 1 - gap / math.dist(h0, c))
            lead = {"x1": round(h0[0], 1), "y1": round(h0[1], 1),
                    "x2": round(h0[0] + (c[0] - h0[0]) * f, 1), "y2": round(h0[1] + (c[1] - h0[1]) * f, 1)}
        out.append({"code": u["code"], "name": u["name"], "d": u.get("d") or "", "dots": dots,
                    "n": len(seq), "title": title, "fill": fill, "lead": lead})
        placed += len(seq)
    extra = []
    for label, got in (offmap or {}).items():
        seq = [p for p in sorted(got, key=lambda p: (rank.get(p, 999), -got[p])) for _ in range(got[p]) if got[p]]
        if seq:
            extra.append({"name": label, "n": len(seq),
                          "dots": [visible((meta.get(p) or {}).get("color", "#9e9e9e")) for p in seq],
                          "title": label + "\n" + "\n".join(
                              f"{(meta.get(p) or {}).get('name', p)}: {n}"
                              for p, n in sorted(got.items(), key=lambda kv: (-kv[1], rank.get(kv[0], 999), kv[0])) if n)})
    # Totals a partir del que s'ha dibuixat (les unitats sense dibuix ja son a `offmap`).
    drawn = [by_unit[u["code"]] for u in out if u["n"]]
    totals: dict = {}
    for v in drawn + list((offmap or {}).values()):
        for p, n in v.items():
            totals[p] = totals.get(p, 0) + n
    legend = [{"name": (meta.get(p) or {}).get("name", p), "color": (meta.get(p) or {}).get("color", "#9e9e9e"),
               "n": n} for p, n in sorted(totals.items(), key=lambda kv: (-kv[1], rank.get(kv[0], 999))) if n]
    return {"w": w, "h": h, "r": round(r, 2), "units": out, "extra": extra, "legend": legend,
            "total": sum(totals.values())}

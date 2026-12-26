"""Blocs de partits a Espanya per als plafons del mapa (06/12/2026).

Tres blocs i, a les municipals, un quart per a les llistes locals:

- Esquerra estatal: el PSOE (amb el PSC, el PSdeG...) i l'espai de Sumar i
  Podemos, amb les seves confluencies territorials (Comuns, Mas Madrid, Por
  Andalucia, Convocatoria por Asturies...).
- Dreta estatal: PP, Vox, UPN, Se Acabo La Fiesta i Ciutadans.
- Nacionalistes i regionalistes: la resta de partits d'ambit autonomic, d'esquerra
  o de dreta (ERC, Junts, EH Bildu, PNV, BNG, CC, Alianca Catalana, PRC, UPL...).

Es una classificacio per ambit, no per ideologia: ERC i EH Bildu son d'esquerra
pero van al tercer bloc, com Junts o el PNV. Es la manera habitual de comptar
majories al Congres, on aquests partits decideixen investidures.
"""
from __future__ import annotations

LEFT = {"PSOE", "SUMAR", "PODEMOS", "IU", "COMUNS", "MASMADRID", "?PORA", "?CXAST", "?UXE",
        "?IUMS", "?IU", "?EQUO", "?PODEM", "?WECANUNITEDL", "?PCPE", "?PCTE", "PCTE"}
RIGHT = {"PP", "VOX", "UPN", "SALF", "CS", "?CS", "?CITIZENSPART", "FE"}
ORDER = ("left", "nat", "right", "local")
LABEL = {"left": {"es": "Izquierda estatal", "ca": "Esquerra estatal"},
         "right": {"es": "Derecha estatal", "ca": "Dreta estatal"},
         "nat": {"es": "Nacionalistas y regionalistas", "ca": "Nacionalistes i regionalistes"},
         "local": {"es": "Listas locales", "ca": "Llistes locals"}}
# Frances, angles i italia (fase 4 de la traduccio, 26/12/2026).
for _k, _v in {"left": ("Gauche nationale", "Nationwide left", "Sinistra nazionale"),
               "right": ("Droite nationale", "Nationwide right", "Destra nazionale"),
               "nat": ("Nationalistes et régionalistes", "Nationalists and regionalists", "Nazionalisti e regionalisti"),
               "local": ("Listes locales", "Local lists", "Liste locali")}.items():
    LABEL[_k].update(zip(("fr", "en", "it"), _v))
COLOR = {"left": "#d8443a", "right": "#2f6fd0", "nat": "#d9a227", "local": "#8a8f9c"}
NOTE = {"es": "Bloques por ámbito, no por ideología: ERC, EH Bildu o BNG son de izquierda, pero "
              "cuentan con los nacionalistas y regionalistas, como Junts o el PNV.",
        "ca": "Blocs per àmbit, no per ideologia: ERC, EH Bildu o el BNG són d'esquerra, però "
              "compten amb els nacionalistes i regionalistes, com Junts o el PNV."}
NOTE.update({"fr": "Blocs par champ d'action, non par idéologie : ERC, EH Bildu ou le BNG sont de gauche, mais "
                   "comptent avec les nationalistes et régionalistes, comme Junts ou le PNV.",
             "en": "Blocs by scope, not by ideology: ERC, EH Bildu and the BNG are left-wing, but "
                   "count with the nationalists and regionalists, like Junts or the PNV.",
             "it": "Blocchi per ambito, non per ideologia: ERC, EH Bildu o il BNG sono di sinistra, ma "
                   "contano con i nazionalisti e regionalisti, come Junts o il PNV."})


def bloc(code: str | None) -> str:
    """Bloc d'un codi de partit de la web (o d'una familia municipal; None = local)."""
    if code is None or code in ("LOCAL", ""):
        return "local"
    if code in LEFT:
        return "left"
    if code in RIGHT:
        return "right"
    return "nat"


def totals(seats: dict, lang: str) -> list[dict]:
    """[{key, name, color, seats}] en l'ordre dels blocs, sense els buits."""
    acc: dict = {}
    for code, n in seats.items():
        if n:
            b = bloc(code)
            acc[b] = acc.get(b, 0) + n
    return [{"key": b, "name": LABEL[b][lang], "color": COLOR[b], "seats": acc[b]}
            for b in ORDER if acc.get(b)]

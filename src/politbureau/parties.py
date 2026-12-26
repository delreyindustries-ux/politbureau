"""Normalització de noms de partit a codis canònics."""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "parties.yaml"

# Etiquetes de columna que no són partits i s'han d'ignorar.
# Es comparen ja passades per slug(), per això no hi ha accents ni barres.
_NON_PARTY_RAW = [
    "lead", "turnout", "sample size", "polling firm/commissioner", "polling firm",
    "commissioner", "fieldwork date", "date", "pollster", "sample", "margin",
    "undecided", "abstention", "n", "moe", "margin of error", "question",
    "x mark", "check mark", "candidate", "party", "scenario", "source",
    "poll source", "seats", "total", "others",
]


def slug(text: str) -> str:
    """'Coalición Canaria' -> 'coalicion canaria'. Sense accents ni signes."""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\[[^\]]*\]", "", text)          # referències [12]
    text = re.sub(r"\([^)]*\)", "", text)           # desambiguacions "(Spain)"
    text = re.sub(r"[^\w\s+.'-]", " ", text)
    return re.sub(r"\s+", " ", text).strip().lower()


# Si una etiqueta CONTÉ un d'aquests fragments no és cap partit. Cal comprovar-ho
# després del diccionari d'àlies, o "others" deixaria de resoldre's a OTHER.
_NON_PARTY_SUBSTRINGS = (
    "date", "sample", "polling firm", "poll source", "pollster", "administered",
    "margin of error", "turnout", "lead", "size", "moe", "link", "ref",
    "commissioner", "updated", "question", "scenario", "mark",
    # CDX/CSX son coalicions italianes: sumen partits que ja comptem per separat.
    "cdx", "csx", "coalition", "centre-right", "centre-left",
    # Columnes de les enquestes dels EUA que no son cap candidat.
    # "Generic Opponent" arriba com a "opponent": resolve() treu "generic " abans.
    "rcv round", "opponent", "someone else", "not ranked",
)
# Els paisos on el filtre de sota funciona per trossos de paraula, com sempre.
_SUBSTRING_COUNTRIES = {"ES", "FR", "IT", "US", "BR"}
_ITALY_ONLY = {"cdx", "csx", "coalition", "centre-right", "centre-left"}
# Columnes de les taules europees que no son partits: metode de l'enquesta,
# abstencio ("Abs."), indecisos, blancs.
_EUROPE_NON_PARTY = ("abs", "abs.", "method", "mode", "undecided", "don't know", "dont know",
                     "invalid", "blank", "none", "neither", "no one", "would not vote",
                     "unsure", "not sure", "will not vote", "no answer",
                     "other", "other candidates", "polling organisation", "polling organization",
                     # Viquipedies francesa i turca (Suissa i Turquia, 04/11/2026).
                     "autres", "institut", "echantillon", "diger", "fark", "tarih",
                     "anket sirketi", "orneklem", "polling agency", "date published",
                     # Viquipedia islandesa (05/11/2026).
                     "fyrirtæki", "siðasti dagur", "urtak", "svarhlutfall", "aðrir", "forskot")
# Sumes de blocs (Finlandia, Suecia...): "Gov." i "Opp." no son partits.
_BLOCS = {"gov", "gov.", "govt", "govt.", "opp", "opp.", "government", "opposition",
          "blue", "red", "blue bloc", "red bloc", "red-green", "red-greens", "tido parties",
          "tido", "blue-yellow", "blue yellow", "blueyellow", "bloc", "blocs", "sup.", "parties", "polling execution", "client",
          "responses", "resp.", "o/i", "o i", "others/independents", "others independents", "lead"}
# Trossos del filtre de sempre que a Europa son sigles de partit: "Ref" (Reform
# UK, Partit Reformista estonià), "Linke", "Danmarksdemokraterne".
_EUROPE_KEEP = {"ref", "link", "mark"}

# Als EUA la capçalera és el nom del candidat amb el partit entre parèntesis.
# Això ens estalvia un diccionari de centenars de noms.
_US_TAG = re.compile(r"\(\s*(D|R|I|L|G|DFL|IND)\s*\)\s*$", re.IGNORECASE)
_US_MAP = {"D": "DEM", "DFL": "DEM", "R": "REP", "I": "IND", "IND": "IND",
           "L": "IND", "G": "IND"}


@lru_cache(maxsize=1)
def _non_party() -> set[str]:
    return {slug(x) for x in _NON_PARTY_RAW}


@lru_cache(maxsize=1)
def _candidates() -> dict:
    """Mapa nom_de_candidat -> codi de partit, per a França (i qualsevol altre
    país on les enquestes es facin per persona i no per sigla)."""
    with CONFIG.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}
    out = {}
    for country, mapping in (raw.get("_candidates") or {}).items():
        out[country] = {slug(name): code for name, code in mapping.items()}
    return out


@lru_cache(maxsize=1)
def _contains() -> dict:
    with CONFIG.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}
    return {country: {slug(k): v for k, v in rules.items()}
            for country, rules in (raw.get("_contains") or {}).items()}


@lru_cache(maxsize=1)
def _catalog() -> dict:
    with CONFIG.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    catalog = {}
    for country, parties in raw.items():
        if country.startswith("_"):     # blocs auxiliars com _candidates
            continue
        index = {}
        for code, meta in parties.items():
            keys = {slug(code), slug(meta["name"])}
            keys.update(slug(a) for a in meta.get("aliases", []))
            for key in keys:
                if key:
                    index[key] = code
        catalog[country] = {"index": index, "meta": parties}
    return catalog


def is_noise(label: str) -> bool:
    """Per a la resta d'Europa: el text visible de la capcalera diu que la
    columna no es cap partit ("Others", "Lead", "Gov.")? L'enllac de "Others"
    porta sovint a "Llista de partits de...", que es llegiria com un partit."""
    key = slug(label)
    return bool(key) and (key in _BLOCS or key in _non_party() or any(
        re.search(rf"(?<![\w]){re.escape(frag)}s?(?![\w])", key)
        for frag in _NON_PARTY_SUBSTRINGS + _EUROPE_NON_PARTY if frag not in _ITALY_ONLY and frag not in _EUROPE_KEEP))


def resolve(label: str, country: str) -> tuple[str | None, bool]:
    """Retorna (codi, conegut). Si no el reconeix, inventa un codi provisional
    perquè la dada no es perdi, i marca conegut=False perquè l'ingest ho registri."""
    raw = str(label).strip()
    # El sufix (D)/(R) s'ha de llegir abans que slug() esborri els parèntesis.
    tag = _US_TAG.search(raw)
    if country == "US" and tag:
        return _US_MAP[tag.group(1).upper()], True

    key = slug(raw)
    if not key:
        return None, True
    # Les enquestes franceses fan servir "Generic LR", "Generic NFP"... per a un
    # candidat encara sense nom. El prefix no aporta res: el que compta és la sigla.
    key = re.sub(r"^generic\s+", "", key)

    # El diccionari mana per damunt de qualsevol heurística: si no, sigles d'una
    # sola lletra com la "A" d'Azione les descartaria el filtre de sota.
    index = _catalog().get(country, {}).get("index", {})
    if key in index:
        return index[key], True
    # Les sigles arriben amb i sense punts segons la font: infoelectoral escriu
    # "B.N.G." i "U.P.N." on Wikipedia posa "BNG" i "UPN".
    undotted = key.replace(".", "")
    if undotted != key and undotted in index:
        return index[undotted], True
    if key in _candidates().get(country, {}):
        return _candidates()[country][key], True
    if key in _non_party():
        return None, True
    if country in _SUBSTRING_COUNTRIES:
        if any(frag in key for frag in _NON_PARTY_SUBSTRINGS):
            return None, True
    # Resta d'Europa (03/11/2026): paraula sencera i sense les coalicions
    # italianes. Per trossos, "ref" es menjava Reform UK, "mark" els Demòcrates
    # de Dinamarca i "coalition" la Coalicio Civica polonesa, el primer partit.
    elif key in _BLOCS or any(re.search(rf"(?<![\w]){re.escape(frag)}s?(?![\w])", key)
                              for frag in _NON_PARTY_SUBSTRINGS + _EUROPE_NON_PARTY
                              if frag not in _ITALY_ONLY and frag not in _EUROPE_KEEP):
        return None, True
    # Xarxa de seguretat: xifres, percentatges i mides de mostra no són partits.
    if not re.search(r"[a-z]{2}", key) or re.fullmatch(r"[\d\s.,%-]+", raw.strip()):
        return None, True
    # Coincidència per prefix: "psoe-psc" resol a "psoe"; "pp" no ha de menjar-se "ppcv".
    for alias, code in index.items():
        if key.startswith(alias + " ") or key.startswith(alias + "-"):
            return code, True
    # slug() esborra els parentesis, i aixo amagaria el "PSOE" de "PSE-EE (PSOE)".
    # Per a la regla per contingut mirem tambe l'etiqueta amb els parentesis intactes.
    loose = re.sub(r"[^\w\s+.'-]", " ", raw).lower()
    for fragment, code in _contains().get(country, {}).items():
        if fragment in key or fragment in loose:
            return code, True
    # 12 lletres basten per als paisos de sempre; a la resta d'Europa "Social
    # Democratic Party of Croatia" i "Social Democrats (Croatia)" quedarien amb
    # el mateix codi i se sumarien. Alli, 40.
    width = 12 if country in _SUBSTRING_COUNTRIES else 40
    provisional = re.sub(r"[^A-Z0-9]", "", key.upper())[:width] or "UNK"
    return f"?{provisional}", False


@lru_cache(maxsize=1)
def _display() -> dict:
    """{eleccio: {codi: nom}}: noms de presentacio propis d'una eleccio
    (`display` a sources.yaml). A les generals del 2026 el codi SUMAR es diu
    "Frente Amplio", pero el resultat del 2023 i les altres eleccions segueixen
    dient-se Sumar perque es el nom amb que es van presentar."""
    from .ingest.runner import load_config   # aqui per no fer una importacio circular
    # A França `display` es "candidates" (que es mostra), no un diccionari de noms.
    return {e["id"]: e["display"] if isinstance(e.get("display"), dict) else {}
            for e in load_config()["elections"]}


@lru_cache(maxsize=1)
def _regional_display() -> dict:
    """{eleccio: {comunitat: {codi: nom}}}: el mateix que `display`, pero nomes
    dins d'una comunitat (`regional_display` a sources.yaml). A Canaries la llista
    del Frente Amplio va amb Nueva Canarias i es diu "Nueva Canarias-Frente Amplio";
    a la resta d'Espanya, "Frente Amplio"."""
    from .ingest.runner import load_config
    return {e["id"]: {str(r).zfill(2): names for r, names in (e.get("regional_display") or {}).items()}
            for e in load_config()["elections"]}


def regional_names(election: str | None) -> dict:
    """{comunitat: {codi: nom}} propis d'una eleccio (per al mapa)."""
    return _regional_display().get(election, {}) if election else {}


def meta(code: str, country: str, election: str | None = None, region: str | None = None) -> dict:
    entry = _catalog().get(country, {}).get("meta", {}) .get(code) or {}
    # Amb .get() i no amb []: una errada de picatge a parties.yaml ha de deixar
    # el partit en gris, no tombar el servidor sencer amb un KeyError.
    name = entry.get("name") or code.lstrip("?")
    if election:
        name = _display().get(election, {}).get(code, name)
        if region:
            name = _regional_display().get(election, {}).get(str(region).zfill(2), {}).get(code, name)
    return {
        "code": code,
        "name": name,
        "color": entry.get("color") or "#9E9E9E",
    }


@lru_cache(maxsize=1)
def _ideologies() -> dict:
    p = ROOT / "config" / "ideologies.json"
    if not p.exists():
        return {}
    import json
    return json.loads(p.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _ideologies_extra() -> dict:
    p = ROOT / "config" / "ideologies_extra.yaml"
    if not p.exists():
        return {}
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def ideology(code: str, country: str) -> dict | None:
    """{"es": {"position", "ideology", "full"}, "ca": {...}, "qid"} o None.

    Ve de config/ideologies.json (Wikidata, `politbureau ideologia`), completat
    amb config/ideologies_extra.yaml: el nom complet (`full`) i, on Wikidata no
    en te, la posicio i les ideologies (19/12/2026)."""
    wd = _ideologies().get(country, {}).get(code)
    extra = _ideologies_extra().get(country, {}).get(code)
    if not extra:
        return wd
    langs = ("es", "ca", "fr", "en", "it")
    out = {k: v for k, v in (wd or {}).items() if k not in langs}
    for lang in langs:
        w, x = (wd or {}).get(lang) or {}, extra.get(lang) or {}
        out[lang] = {"position": w.get("position") or x.get("position"),
                     "ideology": w.get("ideology") or x.get("ideology") or [],
                     "full": extra.get("full")}
    return out


@lru_cache(maxsize=1)
def _order() -> dict:
    with CONFIG.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}
    return {country: {code: i for i, code in enumerate(codes)}
            for country, codes in (raw.get("_order") or {}).items()}


@lru_cache(maxsize=1)
def _scopes() -> dict:
    with CONFIG.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}
    return {country: {code: set(regions) for code, regions in rules.items()}
            for country, rules in (raw.get("_scope") or {}).items()}


@lru_cache(maxsize=1)
def families() -> dict:
    """{pais: {partit: partit_de_base}} declarat a `_family`."""
    with CONFIG.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}
    return raw.get("_family") or {}


def scopes() -> dict:
    """{pais: {partit: {regions}}} tal com estan declarats a `_scope`."""
    return _scopes()


def stands_in(code: str, country: str, region: str | None) -> bool:
    """Si aquest partit es presenta o no en aquesta regió.

    Nomes diu que no per als partits amb àmbit declarat a `_scope`. La resta
    es donen per estatals, que es el comportament correcte per defecte: si un
    partit no consta com a territorial, cal suposar que concorre a tot arreu.
    """
    allowed = _scopes().get(country, {}).get(code)
    if not allowed:
        return True
    return region in allowed


def position(code: str, country: str) -> int:
    """Lloc del partit a l'eix esquerra-dreta, per asseure'l a l'hemicicle.
    Els que no consten a _order van al final, no barrejats enmig."""
    return _order().get(country, {}).get(code, 999)


def palette(country: str) -> dict:
    parties = _catalog().get(country, {}).get("meta", {})
    return {code: {"name": m.get("name", code), "color": m.get("color", "#9E9E9E")}
            for code, m in parties.items()}

"""Lectura de taules d'enquestes de Wikipedia.

Per que HTML i no `pandas.read_html`: Wikipedia posa els noms dels partits com a
logotips dins les cel.les de capcalera. El text n'es buit; el nom real viu a
l'atribut `title` de l'enllac o a l'`alt` de la imatge. `read_html` els perd tots.
"""
from __future__ import annotations

import datetime as dt
import re
import time
from dataclasses import dataclass, field

import requests
from bs4 import BeautifulSoup

from .. import parties

USER_AGENT = "politbureau/0.1 (projecte educatiu)"
API = "https://en.wikipedia.org/w/api.php"

# Nomes llegim taules sota aquestes seccions. "Hypothetical scenarios" i
# "Voting preferences" mesuren coses diferents i contaminarien la mitjana.
DEFAULT_SECTIONS = (
    "voting intention estimates",
    "voting intention",
    "opinion polling",
    "polling",
    "national polling",
    "statewide polling",
    "general election polling",
    "party vote",        # aixi es diu la seccio a la Wikipedia italiana
    "first round",       # presidencials franceses: la pagina ara les parteix per
                         # dates ("Since September 2026 > First round") i sense
                         # aixo NO es llegia cap enquesta real de primera volta.
)

# Seccions que caldria excloure encara que la cadena de titols contingui un terme
# permes. "Hypothetical scenarios" son coalicions imaginaries i "Voting preferences"
# es una pregunta diferent: barrejar-les amb la intencio de vot falsejaria la mitjana.
DENIED_SECTIONS = (
    "hypothetical",
    "voting preferences",
    "leadership",
    "preferred prime minister",
    "preferred candidate",
    "approval",
    "seat projection",
    # Espanya, 21/10/2026: "Senate projections" penja d'"Electoral polling" i
    # porta ESCONS del Senat (Opina 360: PP 83, EH Bildu 5...). Es llegien com a
    # percentatges: un PP al 83 % que, amb una enquesta per casa, a mes
    # substituia l'enquesta bona d'Opina 360. "Victory likelihood" son
    # probabilitats de guanyar, tampoc intencio de vot.
    "senate projection",
    "victory likelihood",
    "primary",         # primaries dels EUA: hi competeixen candidats del mateix partit
    "convention",       # "Democratic nominating convention" (Maine): una primaria amb un
                        # altre nom. Sis democrates a la mateixa taula; si es colessin, l'estat
                        # sortiria 100% d'un partit.
    "runoff",
    "aggregation",      # mitjanes d'altri: incloure-les seria comptar dues vegades
    "approval rating",
    # Presidencials franceses: el 02/10/2026 les 98 enquestes que es llegien eren
    # TOTES hipotetiques: exploracions d'escenaris d'una sola casa, reedicions del
    # 2022 amb Macron (que no es pot tornar a presentar) i duels de segona volta.
    "scenario",
    "re-run",
    "second round",
)

MONTHS = {m.lower(): i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"], start=1)}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())})
# Les enquestes que nomes son a una altra Viquipedia (04/11/2026): Suissa a la
# francesa ("7 - 19 octobre 2026") i Turquia a la turca ("29 Eyl-4 Eki").
_OTHER_MONTHS = {
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
           "septembre", "octobre", "novembre", "décembre"],
    "de": ["januar", "februar", "märz", "april", "mai", "juni", "juli", "august",
           "september", "oktober", "november", "dezember"],
    "tr": ["ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos",
           "eylül", "ekim", "kasım", "aralık"],
    # Islandia (05/11/2026): "1. nóvember 2026".
    "is": ["janúar", "febrúar", "mars", "apríl", "maí", "júní", "júlí", "ágúst",
           "september", "október", "nóvember", "desember"],
}
for _names in _OTHER_MONTHS.values():
    for _i, _m in enumerate(_names, start=1):
        MONTHS.setdefault(_m, _i)
        MONTHS.setdefault(_m[:3], _i)
MONTHS.update({"janv": 1, "févr": 2, "avr": 4, "juil": 7, "sept": 9, "déc": 12, "okt": 10,
               "dez": 12, "mär": 3})

DASHES = dict.fromkeys(map(ord, "‐‑‒–—―−"), "-")


@dataclass
class Poll:
    pollster: str
    client: str | None
    fieldwork_start: str | None
    fieldwork_end: str | None
    sample_size: int | None
    turnout: float | None
    results: dict = field(default_factory=dict)   # codi -> (share, seats_lo, seats_hi)
    # codi -> com es deia la columna ("Marine Le Pen"). A les presidencials es
    # vota una persona, i el nom del partit no diu qui: cal conservar-lo.
    labels: dict = field(default_factory=dict)
    # codi -> color de la franja de la capcalera ("#E4003B"). Els partits
    # d'altres paisos no son al cataleg: sense aixo sortirien tots en gris.
    colors: dict = field(default_factory=dict)


# --------------------------------------------------------------------------- xarxa

MIN_INTERVAL = 0.35        # segons entre peticions: Wikipedia demana no atropellar
_last_call = 0.0


def _throttled_get(session, params, tries=4, api=None):
    """Peticio educada: espaia les crides i respecta el Retry-After d'un 429.

    Descarregar 35 pagines d'estat seguides fa que la API talli amb un 429. La
    solucio no es insistir mes fort sino esperar el que ens demanen.
    """
    global _last_call
    delay = MIN_INTERVAL
    for attempt in range(tries):
        gap = time.monotonic() - _last_call
        if gap < MIN_INTERVAL:
            time.sleep(MIN_INTERVAL - gap)
        resp = session.get(api or API, params=params, headers={"User-Agent": USER_AGENT},
                           timeout=60)
        _last_call = time.monotonic()
        if resp.status_code not in (429, 503):
            resp.raise_for_status()
            return resp
        wait = float(resp.headers.get("Retry-After") or 0) or delay
        time.sleep(min(wait, 30))
        delay *= 2
    resp.raise_for_status()
    return resp


def fetch(page: str, session: requests.Session | None = None, lang: str = "en") -> dict | None:
    """Retorna {html, url, revid, title} o None si la pagina no existeix.

    `lang`: per als resultats per territori que nomes son a una altra Viquipedia
    (Guatemala, a la castellana). Les enquestes es llegeixen sempre de l'anglesa."""
    session = session or requests.Session()
    resp = _throttled_get(session, {
        "action": "parse", "page": page, "prop": "text|revid",
        "format": "json", "formatversion": "2", "redirects": "1"},
        api=f"https://{lang}.wikipedia.org/w/api.php")
    payload = resp.json()
    if "error" in payload:
        return None
    parsed = payload["parse"]
    title = parsed.get("title", page)
    return {
        "html": parsed["text"],
        "revid": parsed.get("revid"),
        "title": title,
        "url": f"https://{lang}.wikipedia.org/wiki/" + title.replace(" ", "_"),
    }


# ----------------------------------------------------------------------- valors

# Compte amb el `%`: si s'escriu `\s*%?` l'espai opcional es menja el separador
# entre percentatge i escons, i el grup dels escons ja no troba el `\s+` que espera.
_CELL = re.compile(
    r"(?P<share>\d{1,3}(?:[.,]\d+)?)(?:\s?%)?"                 # 31.8 | 31,8 | 48% | 48 %
    r"(?:\s+(?P<lo>\d{1,3})(?:\s*[/-]\s*(?P<hi>\d{1,3}))?)?"   # 130 | 142/144
)

_EMPTY = {"", "-", "?", "n/a", "tie", "—"}


def parse_cell(text):
    """'31.8 130' -> (31.8, 130, 130) | '32.7 142/144' -> (32.7, 142, 144) | '-' -> None*3"""
    text = re.sub(r"\[[^\]]*\]", "", str(text)).translate(DASHES).strip()
    if text.lower() in _EMPTY:
        return None, None, None
    # "? 62": la casa no dona el percentatge, nomes els escons. El numero que
    # queda son ESCONS. Abans es llegia com un 62 % de vot: el 06/10/2026 dues
    # enquestes nomes d'escons (SocioMetrica/PP i la del PSOE) van portar Vox
    # al 28 % de la mitjana. I "? 8" d'ERC entrava com un 8 %.
    if text.startswith("?"):
        s = re.search(r"(\d+)(?:\s*[/–-]\s*(\d+))?", text[1:])
        if not s:
            return None, None, None
        lo = int(s.group(1))
        return None, lo, int(s.group(2)) if s.group(2) else lo
    m = _CELL.search(text)
    if not m:
        return None, None, None
    share = float(m.group("share").replace(",", "."))
    if share > 100:            # gairebe sempre es un nombre d'escons mal llegit
        return None, None, None
    lo = int(m.group("lo")) if m.group("lo") else None
    hi = int(m.group("hi")) if m.group("hi") else lo
    return share, lo, hi


def parse_int(text):
    text = re.sub(r"\[[^\]]*\]", "", str(text))
    m = re.search(r"\d[\d,.\s]*", text)
    if not m:
        return None
    digits = re.sub(r"[^\d]", "", m.group(0))
    return int(digits) if digits else None


# ------------------------------------------------------------------------ dates

def _day_month(fragment):
    fragment = fragment.strip().strip(",")
    month = None
    for name, num in MONTHS.items():
        if re.search(r"\b" + name + r"\b", fragment, re.IGNORECASE):
            month = num
            break
    day = re.search(r"\b(\d{1,2})\b", fragment)
    return (int(day.group(1)) if day else None), month


# Marge per a una data de camp per davant d'avui (zones horaries, avancaments).
FUTURE_SLACK = dt.timedelta(days=7)


def parse_fieldwork(text, anchor_year):
    """Accepta '1 Jul-12 Aug', '22-29 Dec', '31 Dec', 'August 12-14, 2026',
    'September 30 - October 2, 2026'. L'any explicit mana sobre anchor_year."""
    text = re.sub(r"\[[^\]]*\]", "", str(text)).translate(DASHES).strip()
    if not text:
        return None, None
    year_match = re.search(r"\b(?:19|20)\d{2}\b", text)
    year = int(year_match.group(0)) if year_match else anchor_year
    text = re.sub(r"\b(?:19|20)\d{2}\b", "", text)

    parts = [p for p in text.split("-") if p.strip()]
    if not parts:
        return None, None
    # "August 2026" (India Today - CVoter publica el mes, no el dia): tot el mes.
    if len(parts) == 1 and not re.search(r"\d", parts[0]):
        _d, month = _day_month(parts[0])
        if month:
            import calendar
            last = calendar.monthrange(year, month)[1]
            end = dt.date(year, month, last)
            # Mes en curs (YouGov per a ITV Wales, "December 2026", publicada el
            # 15): la data de final seria futura. No entra fins que acaba el mes;
            # retallar-la a avui la canviaria cada dia i duplicaria l'enquesta
            # (la clau UNIQUE porta fieldwork_end). 18/12/2026.
            if end > dt.date.today():
                return None, None
            return dt.date(year, month, 1).isoformat(), end.isoformat()
    end_day, end_month = _day_month(parts[-1])
    start_day, start_month = _day_month(parts[0]) if len(parts) >= 2 else (end_day, end_month)

    # El mes pot faltar a qualsevol banda segons el pais: l'angles escriu
    # "August 16-17" (mes al davant) i el castella "22-29 Dec" (mes al darrere).
    if end_month is None:
        end_month = start_month
    if start_month is None:
        start_month = end_month
    if end_day is None or end_month is None:
        return None, None
    start_day = start_day or end_day

    try:
        end = dt.date(year, end_month, end_day)
        # El treball de camp no pot acabar abans de comencar: si passa, creua l'any nou.
        start_year = year - 1 if (start_month, start_day) > (end_month, end_day) else year
        start = dt.date(start_year, start_month, start_day)
    except ValueError:
        return None, None
    return start.isoformat(), end.isoformat()


# ---------------------------------------------------------------------- taules

HEADINGS = ["h1", "h2", "h3", "h4", "h5", "h6"]


def heading_chain(table):
    """Jerarquia real de seccions sobre una taula, de la mes propera a la mes alta.

    Cal caminar enrere quedant-se nomes amb els encapcalaments de nivell
    estrictament decreixent: si no, un h5 germa anterior es colaria com si fos pare.
    """
    chain, min_level, node = [], 99, table
    while True:
        node = node.find_previous(HEADINGS)
        if node is None:
            break
        level = int(node.name[1])
        if level < min_level:
            min_level = level
            chain.append(node.get_text(strip=True))
            if level <= 2:
                break
    return chain


def _section_of(table):
    return " > ".join(heading_chain(table)).lower()


def poll_tables(soup, allowed=DEFAULT_SECTIONS, denied=DENIED_SECTIONS, force=()):
    """Cedeix (taula, seccio, any_o_None).

    A Wikipedia les taules d'enquestes es parteixen per anys, i l'any es un
    encapcalament propi ('2026'). Quan hi es, val mes que qualsevol deduccio.
    """
    for table in soup.select("table.wikitable"):
        chain = heading_chain(table)
        section = " > ".join(chain).lower()
        forced = any(f in section for f in force)
        if allowed and not any(a in section for a in allowed) and not forced:
            continue
        # `force`: una seccio que el filtre trauria pero que es intencio de vot
        # (India: "seats and vote share projections" porta nomes el % de vot).
        if denied and any(d in section for d in denied) and not forced:
            continue
        # El titol de la taula tambe compta (28/12/2026): al Panjab, la taula de
        # "Opinion polls" porta el titol "Seat Projections" i son ESCONS sobre 117
        # (AAP 47-61), que es llegien com a percentatges de vot. Si el titol parla
        # de vot ("vote share and seat projections"), es llegeix.
        cap = table.find("caption")
        cap = cap.get_text(" ", strip=True).lower() if cap else ""
        if (cap and denied and not forced and "vote" not in cap
                and any(d in cap for d in denied)):
            continue
        # Les mitjanes d'altres agregadors (RealClearPolitics, 270toWin...) surten
        # DINS de la seccio "General election", aixi que el filtre per seccio no
        # les veu. Es reconeixen per la primera capcalera. Incloure-les seria
        # comptar les mateixes enquestes dues vegades (llico 7).
        first = table.find("th")
        if first and "aggregat" in first.get_text(" ", strip=True).lower():
            continue
        year = next((int(h) for h in chain if re.fullmatch(r"(?:19|20)\d{2}", h.strip())), None)
        yield table, section, year


def _span(value, limit=200):
    """Valor de rowspan/colspan tolerant amb l'HTML mal escrit.

    Wikipedia l'escriu a ma i de vegades malament: el 02/10/2026 una taula
    d'enquestes d'un estat americà portava `rowspan="2""`, amb una cometa de
    mes, i `int('2"')` va fer petar TOTA la descarrega, no nomes aquella taula.
    Aquest lector es el mateix de les enquestes espanyoles, aixi que el dia que
    passes amb una taula espanyola, la publicacio de cada mati cauria igual.
    Es llegeixen els digits del davant i es posa un sostre per si de cas.
    """
    m = re.match(r"\s*(\d+)", str(value or ""))
    return min(max(int(m.group(1)), 1), limit) if m else 1


def grid(table):
    """Expandeix la taula a una matriu rectangular resolent rowspan i colspan.

    Sense aixo els indexs de columna es desplacen: el CIS, per exemple, agrupa
    quatre files sota una sola cel.la de data amb rowspan=4, i les tres files
    seguents semblen tenir la data on hi ha la participacio.
    """
    trs = table.find_all("tr")
    matrix = [[] for _ in trs]
    for r, tr in enumerate(trs):
        col = 0
        for cell in tr.find_all(["td", "th"], recursive=False):
            while col < len(matrix[r]) and matrix[r][col] is not None:
                col += 1
            rowspan = _span(cell.get("rowspan"))
            colspan = _span(cell.get("colspan"))
            for dr in range(rowspan):
                if r + dr >= len(matrix):
                    break
                target = matrix[r + dr]
                for dc in range(colspan):
                    idx = col + dc
                    while len(target) <= idx:
                        target.append(None)
                    target[idx] = cell
            col += colspan
    return matrix


def cell_text(cell):
    if cell is None:
        return ""
    return re.sub(r"\[[^\]]*\]", "", cell.get_text(" ", strip=True)).strip()


def _parties_in_row(cells, country):
    mapping, unknown = {}, []
    for col, cell in enumerate(cells):
        if cell is None:
            continue
        if country not in parties._SUBSTRING_COUNTRIES and parties.is_noise(
                cell.get_text(" ", strip=True)):
            continue
        link, img, abbr = cell.find("a"), cell.find("img"), cell.find("abbr")
        for label in (abbr.get("title") if abbr else None,
                      link.get("title") if link else None,
                      img.get("alt") if img else None,
                      cell.get_text(" ", strip=True)):
            if not label:
                continue
            code, known = parties.resolve(label, country)
            if code:
                mapping[col] = code
                if not known:
                    unknown.append(label)
            break
    return mapping, unknown


def header_parties(table, country, max_header_rows=None):
    """{index_columna: codi_partit} llegint title/alt dels logotips.

    Wikipedia sovint parteix la capcalera en dues files: la primera nomes agrupa
    ("Coalitions" / "Parties") i la segona porta les sigles. Provem les primeres
    files i ens quedem amb la que reconegui mes partits.
    """
    rows = grid(table)
    if not rows:
        return {}, [], 0
    best, best_unknown, best_row, best_score = {}, [], 0, (-1, -1)
    # A Noruega la fila de sigles es la quarta ("Polling execution" / "Parties"
    # / blocs / sigles): a la resta d'Europa se'n miren cinc.
    if max_header_rows is None:
        max_header_rows = 3 if country in parties._SUBSTRING_COUNTRIES else 5
    for i, row in enumerate(rows[:max_header_rows]):
        filled = [c for c in row if c is not None]
        if not filled:
            continue
        # Nomes una fila de capcalera de debo. Sense aquesta comprovacio, en taules
        # dels EUA la primera fila de dades guanya i els percentatges (51.0, 43.0)
        # acaben registrats com si fossin partits.
        if sum(1 for c in filled if c.name == "th") < len(filled) / 2:
            continue
        mapping, unknown = _parties_in_row(row, country)
        # Puntuar per codis DISTINTS i reconeguts, mai per nombre de columnes:
        # grid() replica una cel.la amb colspan=12 a dotze columnes, de manera que
        # una fila de grups ("Parties", "Coalitions") guanyaria la de sigles reals.
        codes = set(mapping.values())
        score = (len({c for c in codes if not c.startswith("?")}), len(codes))
        if score > best_score:
            best, best_unknown, best_row, best_score = mapping, unknown, i, score
    return best, best_unknown, best_row


_BG = re.compile(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})(?![0-9a-fA-F])")
_BGCOLOR = re.compile(r"\s*(#[0-9a-fA-F]{6})(?![0-9a-fA-F])")


def header_colors(rows, header_row, party_cols):
    """{codi: "#rrggbb"} de la franja de color sota (o sobre) les sigles.

    Les taules d'enquestes de Wikipedia pinten cada partit amb una cel.la buida
    de color a la fila de sota del logotip; algunes pinten la mateixa cel.la.
    """
    out = {}
    # Dues files per sota quan hi ha una subcapcalera entre les sigles i la franja
    # (Moldavia, 04/11/2026: un "PS" sota "Altres" desplacava els colors avall).
    for r in (header_row + 1, header_row, header_row - 1, header_row + 2):
        if not 0 <= r < len(rows):
            continue
        for col, code in party_cols.items():
            if code in out or col >= len(rows[r]) or rows[r][col] is None:
                continue
            cell = rows[r][col]
            if r != header_row and cell_text(cell):
                continue
            # Algunes taules (Luxemburg) encara fan servir l'atribut antic `bgcolor`.
            m = _BG.search(cell.get("style") or "") or _BGCOLOR.match(cell.get("bgcolor") or "")
            if m:
                out[code] = m.group(1).upper()
    return out


def _best_date_col(data_rows, header_text, party_cols, anchor_year):
    """Tria la columna de dates provant-les, no fiant-se del titol.

    Cada Wikipedia posa el titol d'una manera ("Fieldwork date", "Date(s)
    administered", "Date updated") i a mes hi ha taules amb columnes de data
    duplicades. Comptar quantes files parsegen de debo es molt mes fiable.
    """
    sample = data_rows[:40]
    width = max((len(r) for r in sample), default=0)
    best_col, best_score = 1, -1
    for col in range(min(width, 6)):
        if col in party_cols:
            continue
        hits = sum(1 for row in sample
                   if len(row) > col and parse_fieldwork(cell_text(row[col]), anchor_year)[1])
        hint = 1 if col < len(header_text) and (
            "date" in header_text[col] or "fieldwork" in header_text[col]) else 0
        score = hits * 2 + hint            # el titol nomes desempata
        if score > best_score:
            best_col, best_score = col, score
    return best_col


def parse_table(table, country, anchor_year, results=None):
    """`results`: si es una llista, s'hi afegeixen les files de resultat
    electoral real ("2024 general election"), que no son enquestes. Serveix per
    comparar la mitjana amb el resultat de l'ultima eleccio (14/11/2026)."""
    party_cols, unknown, header_row = header_parties(table, country)
    if not party_cols:
        return [], unknown
    legacy = country in parties._SUBSTRING_COUNTRIES
    if not legacy:
        # Austràlia: la mateixa taula porta el vot directe i el "two-party
        # preferred" (ALP 52 / L-NP 48), amb les mateixes sigles a sota d'un
        # grup "2PP". Sumar-los donava un ALP del 75 %. Fora les columnes d'aquests grups.
        grp = grid(table)
        party_cols = {c: p for c, p in party_cols.items() if not any(
            c < len(grp[r]) and grp[r][c] is not None
            and re.search(r"2pp|two[- ]party|tpp|preferred", cell_text(grp[r][c]), re.I)
            for r in range(header_row))}

    rows = grid(table)
    # grid() replica les cel.les amb rowspan a totes les files que ocupen, aixi que
    # la fila de capcalera escollida ja porta tambe les etiquetes de la fila de dalt.
    header_text = [cell_text(c).lower() for c in rows[header_row]]
    data_rows = rows[header_row + 1:]

    date_col = _best_date_col(data_rows, header_text, party_cols, anchor_year)
    sample_col = next((i for i, h in enumerate(header_text) if "sample" in h), None)
    turnout_col = next((i for i, h in enumerate(header_text) if "turnout" in h), None)
    # La casa enquestadora no sempre es la primera columna: a Italia l'ordre es
    # "Fieldwork date | Polling firm | Sample size | partits...".
    pollster_col = next(
        (i for i, h in enumerate(header_text)
         if any(k in h for k in ("polling firm", "poll source", "pollster",
                                 "source of poll", "aggregator", "polling aggregator"))),
        next((i for i in range(len(header_text))
              if i not in party_cols and i not in (date_col, sample_col, turnout_col)), 0),
    )

    # Vot per ordre de preferencia (Alaska, Maine): cada enquesta surt en tantes
    # files com rondes. Comptar-les totes seria comptar la mateixa enquesta tres
    # vegades, i les rondes 2 i 3 ja no son suport sino vots redistribuits. Es
    # queda la primera, que es la intencio de vot de sortida.
    round_col = next((i for i, h in enumerate(header_text)
                      if re.search(r"\b(rcv )?round\b", h)), None)
    if round_col is not None:
        party_cols = {c: p for c, p in party_cols.items() if c != round_col}

    polls = []
    year, previous_end = anchor_year, None
    colors = header_colors(rows, header_row, party_cols)
    # La franja de color ocupa una fila propia: no es una enquesta.
    if header_row + 1 < len(rows) and all(
            c is None or not cell_text(c) for c in rows[header_row + 1]):
        data_rows = data_rows[1:]

    for cells in data_rows:
        if len(cells) < 4:                     # separadors i files d'esdeveniments
            continue
        if round_col is not None and round_col < len(cells):
            # NOMES la ronda 1. Hi ha files marcades "BA" i altres etiquetes que
            # no son cap numero: deixar-les passar duplicava el mateix sondeig.
            if not re.match(r"\s*1\s*$", cell_text(cells[round_col])):
                continue
        raw = cell_text(cells[pollster_col]) if len(cells) > pollster_col else ""
        if not raw:
            continue
        # Algunes taules repeteixen la capcalera enmig de les dades.
        if raw.lower() in header_text:
            continue
        # Les files de resultat electoral real son baseline, no enquestes.
        # Amb `results`, es llegeixen a part (sense tocar l'any ni la data
        # anterior: les enquestes surten exactament igual que sense).
        is_result = bool(re.search(r"\b(elections?|referendum)\b", raw, re.IGNORECASE))
        if is_result and results is None:
            continue

        date_text = cell_text(cells[date_col]) if len(cells) > date_col else ""
        start, end = parse_fieldwork(date_text, year)
        # Un treball de camp no pot acabar en el futur. Si la taula no porta l'any
        # i l'ancora es l'any en curs, el primer gener la fila de dalt ("29 Nov")
        # sortia al novembre de l'any que ve, i tota la taula amb ella: el
        # 02/01/2027 les 310 enquestes de les generals de 2026 van quedar datades
        # el 2027. Es prova l'any anterior i, si quadra, passa a ser l'ancora.
        if end and dt.date.fromisoformat(end) > dt.date.today() + FUTURE_SLACK:
            s2, e2 = parse_fieldwork(date_text, year - 1)
            if e2 and dt.date.fromisoformat(e2) <= dt.date.today() + FUTURE_SLACK:
                year, start, end = year - 1, s2, e2
        # La taula baixa en el temps: si una data surt molt per davant de l'anterior,
        # hem creuat l'any (de "5 Jan" a "20 Dec"). Nomes si el salt es de mes de
        # 90 dies: dues files una mica desordenades ("26-29 Oct" i a sota "19 Oct-1
        # Nov") no son un canvi d'any, i abans enviaven tota la resta de la taula a
        # l'any anterior (Victoria, 06/11/2026).
        if not is_result and end and previous_end and (dt.date.fromisoformat(end)
                                     - dt.date.fromisoformat(previous_end)).days > 90:
            year -= 1
            start, end = parse_fieldwork(date_text, year)
        if end and not is_result:
            previous_end = end

        pollster, _, client = raw.partition("/")
        turnout = None
        if turnout_col is not None and len(cells) > turnout_col:
            turnout = parse_cell(cell_text(cells[turnout_col]))[0]

        poll = Poll(
            pollster=pollster.strip() or raw,
            client=client.strip() or None,
            fieldwork_start=start,
            fieldwork_end=end,
            sample_size=(parse_int(cell_text(cells[sample_col]))
                         if sample_col is not None and len(cells) > sample_col else None),
            turnout=turnout,
        )
        seen_cells = set()
        for col, code in party_cols.items():
            if col >= len(cells):
                continue
            # grid() replica una cel.la amb colspan a totes les columnes que
            # ocupa. Amb la suma de sota, una cel.la de dues columnes es
            # comptaria dues vegades amb ella mateixa: cada cel.la, un sol cop.
            if id(cells[col]) in seen_cells:
                continue
            seen_cells.add(id(cells[col]))
            share, lo, hi = parse_cell(cell_text(cells[col]))
            name = cell_text(rows[header_row][col]).strip() if col < len(rows[header_row]) else ""
            if not name and col < len(rows[header_row]) and rows[header_row][col] is not None:
                # Capcalera nomes amb logotip (Txequia, Hongria, Portugal): el nom
                # es al text alternatiu de la imatge o al titol de l'enllac.
                hc = rows[header_row][col]
                img, link = hc.find("img"), hc.find("a")
                name = ((img.get("alt") if img else "") or (link.get("title") if link else "")
                        or "").strip()
            if share is None:
                continue
            # Dos candidats del mateix partit a la mateixa enquesta se SUMEN.
            # Abans l'ultim sobreescrivia l'anterior: a Alaska, on la primaria
            # oberta deixa diversos republicans a la general, el senador Dan S.
            # Sullivan (46%) quedava tapat pel 2% d'un homonim, Dan J. Sullivan,
            # i el model llegia "republicans 4%" en un estat republica.
            if code in poll.results and not legacy:
                continue           # resta del mon: una sigla repetida no se suma
            if code in poll.results:
                s0, lo0, hi0 = poll.results[code]
                share = s0 + share
                lo = (lo0 or 0) + (lo or 0) if (lo0 is not None or lo is not None) else None
                hi = (hi0 or 0) + (hi or 0) if (hi0 is not None or hi is not None) else None
            poll.results[code] = (share, lo, hi)
            if name:
                prev = poll.labels.get(code)
                poll.labels[code] = f"{prev} + {name}" if prev and name not in prev else (prev or name)
        # Una enquesta amb el vot d'un sol partit no es una estimacio de vot:
        # gairebe sempre es una fila nomes d'escons mal llegida. Fora.
        if len(poll.results) >= 2:
            poll.colors = {c: v for c, v in colors.items() if c in poll.results}
            (results if is_result else polls).append(poll)
    return polls, unknown

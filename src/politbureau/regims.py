"""Sistema politic i ideologia de cada pais (26/12/2026).

Per als paisos del mapamundi que no tenen enquestes: com es governen (republica
presidencialista, monarquia absoluta, partit unic...) i de quina ideologia es qui
governa. Tres capes, de menys a mes fiable:

  1. La forma de govern de Wikidata (P122, CC0), que `politbureau governs` desa a
     data/governs/governs.json.
  2. La posicio del partit del cap de govern (P1387), al mateix fitxer.
  3. config/regims.yaml: la correccio editorial, amb el funcionament real del regim
     i, per als paisos sense eleccions, el motiu.

Els noms dels sistemes i de les ideologies van en els cinc idiomes del lloc.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1].parent

SISTEMES = {
    "parl_rep": {"es": "República parlamentaria", "ca": "República parlamentària",
                 "fr": "République parlementaire", "en": "Parliamentary republic",
                 "it": "Repubblica parlamentare"},
    "pres": {"es": "República presidencialista", "ca": "República presidencialista",
             "fr": "République présidentielle", "en": "Presidential republic",
             "it": "Repubblica presidenziale"},
    "semi": {"es": "República semipresidencialista", "ca": "República semipresidencialista",
             "fr": "République semi-présidentielle", "en": "Semi-presidential republic",
             "it": "Repubblica semipresidenziale"},
    "parl_mon": {"es": "Monarquía parlamentaria", "ca": "Monarquia parlamentària",
                 "fr": "Monarchie parlementaire", "en": "Parliamentary monarchy",
                 "it": "Monarchia parlamentare"},
    "const_mon": {"es": "Monarquía con poder ejecutivo del rey",
                  "ca": "Monarquia amb poder executiu del rei",
                  "fr": "Monarchie où le roi gouverne", "en": "Monarchy with an executive king",
                  "it": "Monarchia con potere esecutivo del re"},
    "abs_mon": {"es": "Monarquía absoluta", "ca": "Monarquia absoluta",
                "fr": "Monarchie absolue", "en": "Absolute monarchy", "it": "Monarchia assoluta"},
    "one_party": {"es": "Estado de partido único", "ca": "Estat de partit únic",
                  "fr": "État à parti unique", "en": "One-party state",
                  "it": "Stato a partito unico"},
    "theocracy": {"es": "Teocracia", "ca": "Teocràcia", "fr": "Théocratie",
                  "en": "Theocracy", "it": "Teocrazia"},
    "military": {"es": "Gobierno militar", "ca": "Govern militar", "fr": "Régime militaire",
                 "en": "Military government", "it": "Governo militare"},
    "transition": {"es": "Gobierno de transición", "ca": "Govern de transició",
                   "fr": "Gouvernement de transition", "en": "Transitional government",
                   "it": "Governo di transizione"},
    "directorial": {"es": "República directorial (gobierno colegiado)",
                    "ca": "República directorial (govern col·legiat)",
                    "fr": "République directoriale (gouvernement collégial)",
                    "en": "Directorial republic (collective executive)",
                    "it": "Repubblica direttoriale (governo collegiale)"},
    "coprincipality": {"es": "Coprincipado parlamentario", "ca": "Coprincipat parlamentari",
                       "fr": "Coprincipauté parlementaire", "en": "Parliamentary co-principality",
                       "it": "Coprincipato parlamentare"},
}

# Forma de govern de Wikidata -> sistema, per ordre: la primera que coincideix mana.
WIKIDATA = [
    ("absolute monarchy", "abs_mon"), ("islamic theocracy", "theocracy"),
    ("theocracy", "theocracy"), ("papacy", "theocracy"), ("military junta", "military"),
    ("one-party state", "one_party"), ("communist dictatorship", "one_party"),
    ("directorial system", "directorial"), ("parliamentary coprincipality", "coprincipality"),
    ("provisional government", "transition"),
    ("parliamentary monarchy", "parl_mon"), ("federal parliamentary monarchy", "parl_mon"),
    ("constitutional monarchy", "parl_mon"),
    ("semi-presidential system", "semi"),
    ("super-presidential republic", "pres"), ("presidential system", "pres"),
    ("parliamentary republic", "parl_rep"), ("federal parliamentary republic", "parl_rep"),
    ("parliamentary system", "parl_rep"), ("Westminster system", "parl_rep"),
]

# Posicio del partit (-3..3, la de governs.py) -> nom de la familia.
POSICIONS = {
    -3: {"es": "Extrema izquierda", "ca": "Extrema esquerra", "fr": "Extrême gauche",
         "en": "Far left", "it": "Estrema sinistra"},
    -2: {"es": "Izquierda", "ca": "Esquerra", "fr": "Gauche", "en": "Left", "it": "Sinistra"},
    -1: {"es": "Centroizquierda", "ca": "Centreesquerra", "fr": "Centre gauche",
         "en": "Centre-left", "it": "Centrosinistra"},
    0: {"es": "Centro", "ca": "Centre", "fr": "Centre", "en": "Centre", "it": "Centro"},
    1: {"es": "Centroderecha", "ca": "Centredreta", "fr": "Centre droit",
        "en": "Centre-right", "it": "Centrodestra"},
    2: {"es": "Derecha", "ca": "Dreta", "fr": "Droite", "en": "Right", "it": "Destra"},
    3: {"es": "Extrema derecha", "ca": "Extrema dreta", "fr": "Extrême droite",
        "en": "Far right", "it": "Estrema destra"},
}
# Els mateixos colors que la pagina "Qui governa el mon" (governs_page.CATS).
COLORS = {-3: "#8b0000", -2: "#d7191c", -1: "#f07c6c", 0: "#c9b23f", 1: "#6fa8dc",
          2: "#1f5fbf", 3: "#0b2a6f"}

IDEOLOGIES = {
    "communism": {"es": "Comunismo (partido único)", "ca": "Comunisme (partit únic)",
                  "fr": "Communisme (parti unique)", "en": "Communism (single party)",
                  "it": "Comunismo (partito unico)"},
    "juche": {"es": "Juche: comunismo dinástico", "ca": "Juche: comunisme dinàstic",
              "fr": "Juche : communisme dynastique", "en": "Juche: dynastic communism",
              "it": "Juche: comunismo dinastico"},
    "eritrea": {"es": "Nacionalismo revolucionario, partido único",
                "ca": "Nacionalisme revolucionari, partit únic",
                "fr": "Nationalisme révolutionnaire, parti unique",
                "en": "Revolutionary nationalism, single party",
                "it": "Nazionalismo rivoluzionario, partito unico"},
    "shia_islamism": {"es": "Islamismo chií (gobierno del jurisconsulto)",
                      "ca": "Islamisme xiïta (govern del jurisconsult)",
                      "fr": "Islamisme chiite (tutelle du juriste)",
                      "en": "Shia Islamism (rule of the jurist)",
                      "it": "Islamismo sciita (governo del giurista)"},
    "taliban": {"es": "Islamismo talibán", "ca": "Islamisme talibà",
                "fr": "Islamisme taliban", "en": "Taliban Islamism", "it": "Islamismo talebano"},
    "sunni_transition": {"es": "Islamismo suní, tras la caída de Asad",
                         "ca": "Islamisme sunnita, després de la caiguda d'Assad",
                         "fr": "Islamisme sunnite, après la chute d'Assad",
                         "en": "Sunni Islamism, after the fall of Assad",
                         "it": "Islamismo sunnita, dopo la caduta di Assad"},
    "islam_monarchy": {"es": "Conservadurismo monárquico e islámico",
                       "ca": "Conservadorisme monàrquic i islàmic",
                       "fr": "Conservatisme monarchique et islamique",
                       "en": "Monarchist and Islamic conservatism",
                       "it": "Conservatorismo monarchico e islamico"},
    "monarchy": {"es": "Conservadurismo monárquico tradicional",
                 "ca": "Conservadorisme monàrquic tradicional",
                 "fr": "Conservatisme monarchique traditionnel",
                 "en": "Traditional monarchist conservatism",
                 "it": "Conservatorismo monarchico tradizionale"},
    "catholic": {"es": "Doctrina católica (Santa Sede)", "ca": "Doctrina catòlica (Santa Seu)",
                 "fr": "Doctrine catholique (Saint-Siège)", "en": "Catholic doctrine (Holy See)",
                 "it": "Dottrina cattolica (Santa Sede)"},
    "sahel_junta": {"es": "Soberanismo panafricano, sin partidos",
                    "ca": "Sobiranisme panafricà, sense partits",
                    "fr": "Souverainisme panafricain, sans partis",
                    "en": "Pan-African sovereigntism, no parties",
                    "it": "Sovranismo panafricano, senza partiti"},
    "military": {"es": "Militares, sin partido", "ca": "Militars, sense partit",
                 "fr": "Militaires, sans parti", "en": "Military, no party",
                 "it": "Militari, senza partito"},
    "sandinismo": {"es": "Sandinismo (izquierda, autoritario)",
                   "ca": "Sandinisme (esquerra, autoritari)",
                   "fr": "Sandinisme (gauche, autoritaire)",
                   "en": "Sandinismo (left, authoritarian)",
                   "it": "Sandinismo (sinistra, autoritario)"},
    "personalist": {"es": "Autoritarismo personalista", "ca": "Autoritarisme personalista",
                    "fr": "Autoritarisme personnel", "en": "Personalist authoritarianism",
                    "it": "Autoritarismo personalista"},
}

# Per que no hi ha eleccions nacionals previstes.
WHY = {
    "taliban": {"es": "Emirato de los talibanes desde 2021: no hay elecciones.",
                "ca": "Emirat dels talibans des del 2021: no hi ha eleccions.",
                "fr": "Émirat des talibans depuis 2021 : pas d'élections.",
                "en": "Taliban emirate since 2021: no elections.",
                "it": "Emirato dei talebani dal 2021: niente elezioni."},
    "abs_mon": {"es": "Monarquía absoluta: no hay elecciones nacionales.",
                "ca": "Monarquia absoluta: no hi ha eleccions nacionals.",
                "fr": "Monarchie absolue : pas d'élections nationales.",
                "en": "Absolute monarchy: no national elections.",
                "it": "Monarchia assoluta: niente elezioni nazionali."},
    "qatar_2024": {"es": "Un referéndum suprimió en 2024 la elección del Consejo de la Shura.",
                   "ca": "Un referèndum va suprimir el 2024 l'elecció del Consell de la Xura.",
                   "fr": "Un référendum a supprimé en 2024 l'élection du Conseil de la Choura.",
                   "en": "A 2024 referendum abolished elections to the Shura Council.",
                   "it": "Un referendum ha abolito nel 2024 l'elezione del Consiglio della Shura."},
    "never": {"es": "Nunca ha habido elecciones nacionales desde la independencia (1993).",
              "ca": "Mai no hi ha hagut eleccions nacionals des de la independència (1993).",
              "fr": "Aucune élection nationale depuis l'indépendance (1993).",
              "en": "No national election has ever been held since independence (1993).",
              "it": "Nessuna elezione nazionale dall'indipendenza (1993)."},
    "junta_postponed": {"es": "Junta militar desde 2022, que ha aplazado las elecciones sin fecha.",
                        "ca": "Junta militar des del 2022, que ha ajornat les eleccions sense data.",
                        "fr": "Junte militaire depuis 2022, qui a reporté les élections sans date.",
                        "en": "Military junta since 2022, which has postponed elections indefinitely.",
                        "it": "Giunta militare dal 2022, che ha rinviato le elezioni a data da destinarsi."},
    "junta_parties": {"es": "Junta militar desde 2021; los partidos se disolvieron en 2025.",
                      "ca": "Junta militar des del 2021; els partits es van dissoldre el 2025.",
                      "fr": "Junte militaire depuis 2021 ; les partis ont été dissous en 2025.",
                      "en": "Military junta since 2021; political parties were dissolved in 2025.",
                      "it": "Giunta militare dal 2021; i partiti sono stati sciolti nel 2025."},
    "coup_2025": {"es": "Golpe militar en noviembre de 2025; gobierno de transición.",
                  "ca": "Cop militar el novembre del 2025; govern de transició.",
                  "fr": "Coup d'État militaire en novembre 2025 ; gouvernement de transition.",
                  "en": "Military coup in November 2025; transitional government.",
                  "it": "Colpo di Stato militare nel novembre 2025; governo di transizione."},
    "war_sudan": {"es": "Guerra civil desde abril de 2023.",
                  "ca": "Guerra civil des de l'abril del 2023.",
                  "fr": "Guerre civile depuis avril 2023.",
                  "en": "Civil war since April 2023.",
                  "it": "Guerra civile dall'aprile 2023."},
    "war_yemen": {"es": "Guerra desde 2014; las últimas legislativas fueron en 2003.",
                  "ca": "Guerra des del 2014; les últimes legislatives van ser el 2003.",
                  "fr": "Guerre depuis 2014 ; les dernières législatives datent de 2003.",
                  "en": "War since 2014; the last parliamentary election was in 2003.",
                  "it": "Guerra dal 2014; le ultime legislative risalgono al 2003."},
    "indirect_clans": {"es": "Elección indirecta: el Parlamento lo designan los clanes y elige al presidente.",
                       "ca": "Elecció indirecta: el Parlament el designen els clans i tria el president.",
                       "fr": "Élection indirecte : les clans désignent le Parlement, qui élit le président.",
                       "en": "Indirect election: clans pick Parliament, which elects the president.",
                       "it": "Elezione indiretta: i clan designano il Parlamento, che elegge il presidente."},
    "martial_law": {"es": "Ley marcial desde 2022: la Constitución no permite votar mientras dure.",
                    "ca": "Llei marcial des del 2022: la Constitució no permet votar mentre duri.",
                    "fr": "Loi martiale depuis 2022 : la Constitution interdit de voter tant qu'elle dure.",
                    "en": "Martial law since 2022: the Constitution bars elections while it lasts.",
                    "it": "Legge marziale dal 2022: la Costituzione vieta di votare finché dura."},
}

LABELS = {
    "system": {"es": "Sistema", "ca": "Sistema", "fr": "Système", "en": "System", "it": "Sistema"},
    "ideology": {"es": "Ideología de quien gobierna", "ca": "Ideologia de qui governa",
                 "fr": "Idéologie au pouvoir", "en": "Ideology in power",
                 "it": "Ideologia al governo"},
}


@lru_cache(maxsize=1)
def _config() -> dict:
    try:
        return yaml.safe_load((ROOT / "config" / "regims.yaml").read_text(encoding="utf-8")) or {}
    except OSError:
        return {}


@lru_cache(maxsize=1)
def _governs() -> dict:
    from . import governs
    return {c.get("iso"): c for c in (governs.load().get("countries") or {}).values()}


def _system_code(iso: str, c: dict, conf: dict):
    if conf.get("sys"):
        return conf["sys"]
    forms = c.get("forms") or []
    for form, code in WIKIDATA:
        if form in forms:
            return code
    return None


def info(iso: str, lang: str) -> dict:
    """{sys, ide, col, why} d'un pais, en un idioma. Buit si no se'n sap res."""
    if not iso or iso == "RU":
        return {}
    conf = _config().get(iso) or {}
    c = _governs().get(iso) or {}
    out = {}
    code = _system_code(iso, c, conf)
    if code:
        out["sys"] = SISTEMES[code].get(lang) or SISTEMES[code]["es"]
    score = conf.get("score", c.get("score"))
    if conf.get("ide"):
        ide = IDEOLOGIES[conf["ide"]]
        out["ide"] = ide.get(lang) or ide["es"]
    elif score is not None:
        out["ide"] = POSICIONS[score].get(lang) or POSICIONS[score]["es"]
        out["col"] = COLORS[score]
    # El nom del cap de govern no es mostra: el carrec de Wikidata (P6) sovint va
    # endarrerit i, en una autocracia, el primer ministre no es qui mana.
    if conf.get("why"):
        why = WHY[conf["why"]]
        out["why"] = why.get(lang) or why["es"]
    return out


def labels(lang: str) -> dict:
    return {k: v.get(lang) or v["es"] for k, v in LABELS.items()}

"""Frances, angles i italia (fase 1, 25/12/2026).

El lloc va neixer en castella i catala, amb els dos idiomes de costat a i18n.py.
Els tres idiomes nous viuen aqui perque i18n.py no es faci illegible, i s'hi
afegeixen a l'importar-lo. Mateixa regla: els noms dels territoris no es
tradueixen.

Una seccio nomes es publica en un idioma nou quan esta traduida sencera
(`i18n.ENABLED`): una pagina a mig traduir, amb paragrafs en catala enmig del
frances, es pitjor que no tenir-la.
"""
from __future__ import annotations

PATHS = {
    "fr": {"municipality": "commune", "province": "province", "region": "communaute"},
    "en": {"municipality": "municipality", "province": "province", "region": "region"},
    "it": {"municipality": "comune", "province": "provincia", "region": "comunita"},
}

PAGES = {
    "spain":         {"fr": "espagne", "en": "spain", "it": "spagna"},
    "countries":     {"fr": "pays", "en": "countries", "it": "paesi"},
    "map":           {"fr": "carte", "en": "map", "it": "mappa"},
    "method":        {"fr": "methodologie", "en": "methodology", "it": "metodologia"},
    "participation": {"fr": "participation", "en": "turnout", "it": "affluenza"},
    "strongholds":   {"fr": "bastions-progressistes", "en": "progressive-strongholds",
                      "it": "roccaforti-progressiste"},
    "senate":        {"fr": "senat", "en": "senate", "it": "senato"},
    "society":       {"fr": "vote-et-societe", "en": "vote-and-society", "it": "voto-e-societa"},
    "opendata":      {"fr": "donnees-ouvertes", "en": "open-data", "it": "dati-aperti"},
    "pollsters":     {"fr": "instituts", "en": "pollsters", "it": "istituti"},
    "history":       {"fr": "elections-generales-1977-2023", "en": "general-elections-1977-2023",
                      "it": "elezioni-generali-1977-2023"},
    "conversation":  {"fr": "conversation", "en": "conversation", "it": "conversazione"},
    "groups":        {"fr": "vote-par-groupes", "en": "vote-by-group", "it": "voto-per-gruppi"},
    "profiles":      {"fr": "profils-electeurs", "en": "voter-profiles", "it": "profili-elettori"},
    "sandbox":       {"fr": "simulateur", "en": "simulator", "it": "simulatore"},
    "governs":       {"fr": "qui-gouverne", "en": "who-governs", "it": "chi-governa"},
    "unions":        {"fr": "elections-syndicales", "en": "union-elections", "it": "elezioni-sindacali"},
    "media":         {"fr": "medias", "en": "media", "it": "media"},
    "guide":         {"fr": "comment-on-vote", "en": "how-voting-works", "it": "come-si-vota"},
    "accuracy":      {"fr": "precision-29n", "en": "accuracy-29n", "it": "accuratezza-29n"},
    "municipals":    {"fr": "municipales-2027", "en": "local-elections-2027", "it": "comunali-2027"},
    "comunali_it":   {"fr": "municipales-italie-2027", "en": "italy-local-elections-2027",
                      "it": "comunali-italia-2027"},
    "legal":         {"fr": "mentions-legales", "en": "legal-notice", "it": "note-legali"},
    "privacy":       {"fr": "confidentialite", "en": "privacy", "it": "privacy"},
    "cookies":       {"fr": "cookies", "en": "cookies", "it": "cookie"},
}

# Textos comuns de totes les pagines: capçalera, peu, galetes i les etiquetes que
# surten a tot arreu. Els de les fitxes de municipi van a la fase 4.
T = {
    "site_tagline": {
        "fr": "Résultats électoraux et estimation du vote, commune par commune",
        "en": "Election results and vote estimates, municipality by municipality",
        "it": "Risultati elettorali e stima del voto, comune per comune",
    },
    "site_description": {
        "fr": "Résultats électoraux officiels des 8 131 communes d'Espagne et estimation du "
              "vote mise à jour chaque jour avec les sondages publiés.",
        "en": "Official election results for Spain's 8,131 municipalities and a vote estimate "
              "updated every day with the published polls.",
        "it": "Risultati elettorali ufficiali degli 8.131 comuni della Spagna e stima del voto "
              "aggiornata ogni giorno con i sondaggi pubblicati.",
    },
    "nav_map": {"fr": "Carte", "en": "Map", "it": "Mappa"},
    "nav_method": {"fr": "Méthodologie", "en": "Methodology", "it": "Metodologia"},
    "nav_opendata": {"fr": "Données ouvertes", "en": "Open data", "it": "Dati aperti"},
    "nav_pollsters": {"fr": "Instituts de sondage", "en": "Pollsters", "it": "Istituti di sondaggio"},
    "nav_history": {"fr": "Législatives 1977-2023", "en": "General elections 1977-2023",
                    "it": "Elezioni generali 1977-2023"},
    "nav_conversation": {"fr": "Baromètre de la conversation", "en": "Conversation tracker",
                         "it": "Termometro della conversazione"},
    "nav_groups": {"fr": "Vote par groupes", "en": "Vote by group", "it": "Voto per gruppi"},
    "nav_profiles": {"fr": "Profils d'électeurs", "en": "Voter profiles", "it": "Profili degli elettori"},
    "nav_sandbox": {"fr": "Simulateur électoral", "en": "Election simulator", "it": "Simulatore elettorale"},
    "nav_governs": {"fr": "Qui gouverne le monde", "en": "Who governs the world", "it": "Chi governa il mondo"},
    "nav_unions": {"fr": "Élections syndicales", "en": "Union elections", "it": "Elezioni sindacali"},
    "nav_media": {"fr": "Pour les médias et les enseignants", "en": "For media and teachers",
                  "it": "Per media e docenti"},
    "nav_guide": {"fr": "Comment on vote", "en": "How voting works", "it": "Come si vota"},
    "nav_participation": {"fr": "Participation 29N", "en": "Turnout 29N", "it": "Affluenza 29N"},
    "nav_strongholds": {"fr": "Bastions progressistes", "en": "Progressive strongholds",
                        "it": "Roccaforti progressiste"},
    "nav_senate": {"fr": "Sénat 29N", "en": "Senate 29N", "it": "Senato 29N"},
    "nav_polls": {"fr": "Monde", "en": "World", "it": "Mondo"},
    "nav_spain": {"fr": "Espagne", "en": "Spain", "it": "Spagna"},
    "world": {"fr": "Monde", "en": "World", "it": "Mondo"},
    "nav_legal": {"fr": "Mentions légales", "en": "Legal notice", "it": "Note legali"},
    "nav_privacy": {"fr": "Confidentialité", "en": "Privacy", "it": "Privacy"},
    "nav_cookies": {"fr": "Cookies", "en": "Cookies", "it": "Cookie"},
    "lang_menu": {"fr": "Langue", "en": "Language", "it": "Lingua"},

    "real_result": {"fr": "Résultat réel", "en": "Actual result", "it": "Risultato reale"},
    "estimate_today": {"fr": "Estimation du jour", "en": "Today's estimate", "it": "Stima di oggi"},
    "party": {"fr": "Parti", "en": "Party", "it": "Partito"},
    "votes": {"fr": "Voix", "en": "Votes", "it": "Voti"},
    "share": {"fr": "% des suffrages exprimés", "en": "% of valid votes", "it": "% sui voti validi"},
    "today": {"fr": "Aujourd'hui", "en": "Today", "it": "Oggi"},
    "change": {"fr": "Évolution", "en": "Change", "it": "Variazione"},
    "valid_votes": {"fr": "Suffrages exprimés", "en": "Valid votes", "it": "Voti validi"},
    "seat_one": {"fr": "siège", "en": "seat", "it": "seggio"},
    "seat_many": {"fr": "sièges", "en": "seats", "it": "seggi"},
    "see_map": {"fr": "Voir sur la carte", "en": "See on the map", "it": "Vedi sulla mappa"},
    "updated": {"fr": "Mis à jour le", "en": "Updated on", "it": "Aggiornato il"},
    "search_placeholder": {"fr": "Chercher une commune…", "en": "Search a municipality…",
                           "it": "Cerca un comune…"},

    "cookie_title": {"fr": "Cookies", "en": "Cookies", "it": "Cookie"},
    "cookie_text": {
        "fr": "Ce site utilise des cookies publicitaires de Google pour se financer. Aucun "
              "n'est chargé tant que vous ne l'acceptez pas. Si vous refusez, le site "
              "fonctionne de la même façon et vous ne verrez pas d'annonces personnalisées.",
        "en": "This site uses Google advertising cookies to fund itself. None are loaded "
              "until you accept. If you decline, the site works just the same and you will "
              "not see personalised ads.",
        "it": "Questo sito usa i cookie pubblicitari di Google per finanziarsi. Nessuno viene "
              "caricato finché non accetti. Se rifiuti, il sito funziona allo stesso modo e "
              "non vedrai annunci personalizzati.",
    },
    "cookie_accept": {"fr": "Accepter", "en": "Accept", "it": "Accetta"},
    "cookie_reject": {"fr": "Refuser", "en": "Decline", "it": "Rifiuta"},
    "cookie_more": {"fr": "En savoir plus", "en": "More information", "it": "Maggiori informazioni"},
    "ad_label": {"fr": "Publicité", "en": "Advertisement", "it": "Pubblicità"},

    "sources": {"fr": "Sources", "en": "Sources", "it": "Fonti"},
    "source_line": {
        "fr": "Résultats et sièges : ministère de l'Intérieur espagnol. Sondages : Wikipédia. "
              "Cartographie : Institut géographique national espagnol.",
        "en": "Results and seats: Spanish Ministry of the Interior. Polls: Wikipedia. "
              "Maps: Spanish National Geographic Institute.",
        "it": "Risultati e seggi: ministero dell'Interno spagnolo. Sondaggi: Wikipedia. "
              "Cartografia: Istituto geografico nazionale spagnolo.",
    },
}

# Noms dels paisos i territoris de les enquestes d'arreu, per idioma: (nom, on).
# "On" va darrere de "Sondages", "Polls", "Sondaggi" i de "les prochaines
# élections...": per aixo es el locatiu ("en France", "in the UK", "nei Paesi
# Bassi"), no el genitiu del castella ("de Francia"). L'adreca surt del nom.
# Si una eleccio no hi es, la pagina no es genera en aquell idioma.
COUNTRIES = {
    "fr-pres-2027": {"fr": ("France", "en France"), "en": ("France", "in France"), "it": ("Francia", "in Francia")},
    "it-general": {"fr": ("Italie", "en Italie"), "en": ("Italy", "in Italy"), "it": ("Italia", "in Italia")},
    "eu-at": {"fr": ("Autriche", "en Autriche"), "en": ("Austria", "in Austria"), "it": ("Austria", "in Austria")},
    "eu-be": {"fr": ("Belgique", "en Belgique"), "en": ("Belgium", "in Belgium"), "it": ("Belgio", "in Belgio")},
    "eu-bg": {"fr": ("Bulgarie", "en Bulgarie"), "en": ("Bulgaria", "in Bulgaria"), "it": ("Bulgaria", "in Bulgaria")},
    "eu-hr": {"fr": ("Croatie", "en Croatie"), "en": ("Croatia", "in Croatia"), "it": ("Croazia", "in Croazia")},
    "eu-cz": {"fr": ("Tchéquie", "en Tchéquie"), "en": ("Czechia", "in Czechia"), "it": ("Cechia", "in Cechia")},
    "eu-dk": {"fr": ("Danemark", "au Danemark"), "en": ("Denmark", "in Denmark"), "it": ("Danimarca", "in Danimarca")},
    "eu-ee": {"fr": ("Estonie", "en Estonie"), "en": ("Estonia", "in Estonia"), "it": ("Estonia", "in Estonia")},
    "eu-fi": {"fr": ("Finlande", "en Finlande"), "en": ("Finland", "in Finland"), "it": ("Finlandia", "in Finlandia")},
    "eu-de": {"fr": ("Allemagne", "en Allemagne"), "en": ("Germany", "in Germany"), "it": ("Germania", "in Germania")},
    "eu-gr": {"fr": ("Grèce", "en Grèce"), "en": ("Greece", "in Greece"), "it": ("Grecia", "in Grecia")},
    "eu-hu": {"fr": ("Hongrie", "en Hongrie"), "en": ("Hungary", "in Hungary"), "it": ("Ungheria", "in Ungheria")},
    "eu-ie": {"fr": ("Irlande", "en Irlande"), "en": ("Ireland", "in Ireland"), "it": ("Irlanda", "in Irlanda")},
    "eu-lt": {"fr": ("Lituanie", "en Lituanie"), "en": ("Lithuania", "in Lithuania"), "it": ("Lituania", "in Lituania")},
    "eu-lu": {"fr": ("Luxembourg", "au Luxembourg"), "en": ("Luxembourg", "in Luxembourg"), "it": ("Lussemburgo", "in Lussemburgo")},
    "eu-nl": {"fr": ("Pays-Bas", "aux Pays-Bas"), "en": ("Netherlands", "in the Netherlands"), "it": ("Paesi Bassi", "nei Paesi Bassi")},
    "eu-pl": {"fr": ("Pologne", "en Pologne"), "en": ("Poland", "in Poland"), "it": ("Polonia", "in Polonia")},
    "eu-pt": {"fr": ("Portugal", "au Portugal"), "en": ("Portugal", "in Portugal"), "it": ("Portogallo", "in Portogallo")},
    "eu-ro": {"fr": ("Roumanie", "en Roumanie"), "en": ("Romania", "in Romania"), "it": ("Romania", "in Romania")},
    "eu-sk": {"fr": ("Slovaquie", "en Slovaquie"), "en": ("Slovakia", "in Slovakia"), "it": ("Slovacchia", "in Slovacchia")},
    "eu-si": {"fr": ("Slovénie", "en Slovénie"), "en": ("Slovenia", "in Slovenia"), "it": ("Slovenia", "in Slovenia")},
    "eu-se": {"fr": ("Suède", "en Suède"), "en": ("Sweden", "in Sweden"), "it": ("Svezia", "in Svezia")},
    "eu-gb": {"fr": ("Royaume-Uni", "au Royaume-Uni"), "en": ("United Kingdom", "in the United Kingdom"), "it": ("Regno Unito", "nel Regno Unito")},
    "eu-no": {"fr": ("Norvège", "en Norvège"), "en": ("Norway", "in Norway"), "it": ("Norvegia", "in Norvegia")},
    "eu-is": {"fr": ("Islande", "en Islande"), "en": ("Iceland", "in Iceland"), "it": ("Islanda", "in Islanda")},
    "eu-me": {"fr": ("Monténégro", "au Monténégro"), "en": ("Montenegro", "in Montenegro"), "it": ("Montenegro", "in Montenegro")},
    "eu-ch": {"fr": ("Suisse", "en Suisse"), "en": ("Switzerland", "in Switzerland"), "it": ("Svizzera", "in Svizzera")},
    "eu-tr": {"fr": ("Turquie", "en Turquie"), "en": ("Türkiye", "in Türkiye"), "it": ("Turchia", "in Turchia")},
    "eu-md": {"fr": ("Moldavie", "en Moldavie"), "en": ("Moldova", "in Moldova"), "it": ("Moldavia", "in Moldavia")},
    "eu-lv": {"fr": ("Lettonie", "en Lettonie"), "en": ("Latvia", "in Latvia"), "it": ("Lettonia", "in Lettonia")},
    "eu-al": {"fr": ("Albanie", "en Albanie"), "en": ("Albania", "in Albania"), "it": ("Albania", "in Albania")},
    "w-ca": {"fr": ("Canada", "au Canada"), "en": ("Canada", "in Canada"), "it": ("Canada", "in Canada")},
    "w-au": {"fr": ("Australie", "en Australie"), "en": ("Australia", "in Australia"), "it": ("Australia", "in Australia")},
    "w-nz": {"fr": ("Nouvelle-Zélande", "en Nouvelle-Zélande"), "en": ("New Zealand", "in New Zealand"), "it": ("Nuova Zelanda", "in Nuova Zelanda")},
    "w-jp": {"fr": ("Japon", "au Japon"), "en": ("Japan", "in Japan"), "it": ("Giappone", "in Giappone")},
    "w-kr": {"fr": ("Corée du Sud", "en Corée du Sud"), "en": ("South Korea", "in South Korea"), "it": ("Corea del Sud", "in Corea del Sud")},
    "w-mx": {"fr": ("Mexique", "au Mexique"), "en": ("Mexico", "in Mexico"), "it": ("Messico", "in Messico")},
    "w-ar": {"fr": ("Argentine", "en Argentine"), "en": ("Argentina", "in Argentina"), "it": ("Argentina", "in Argentina")},
    "w-gt": {"fr": ("Guatemala", "au Guatemala"), "en": ("Guatemala", "in Guatemala"), "it": ("Guatemala", "in Guatemala")},
    "w-ph": {"fr": ("Philippines", "aux Philippines"), "en": ("Philippines", "in the Philippines"), "it": ("Filippine", "nelle Filippine")},
    "w-tw": {"fr": ("Taïwan", "à Taïwan"), "en": ("Taiwan", "in Taiwan"), "it": ("Taiwan", "a Taiwan")},
    "w-gm": {"fr": ("Gambie", "en Gambie"), "en": ("The Gambia", "in The Gambia"), "it": ("Gambia", "in Gambia")},
    "w-sv": {"fr": ("Salvador", "au Salvador"), "en": ("El Salvador", "in El Salvador"), "it": ("El Salvador", "in El Salvador")},
    "w-za": {"fr": ("Afrique du Sud", "en Afrique du Sud"), "en": ("South Africa", "in South Africa"), "it": ("Sudafrica", "in Sudafrica")},
    "w-ge": {"fr": ("Géorgie", "en Géorgie"), "en": ("Georgia", "in Georgia"), "it": ("Georgia", "in Georgia")},
    "w-ua": {"fr": ("Ukraine", "en Ukraine"), "en": ("Ukraine", "in Ukraine"), "it": ("Ucraina", "in Ucraina")},
    "w-ve": {"fr": ("Venezuela", "au Venezuela"), "en": ("Venezuela", "in Venezuela"), "it": ("Venezuela", "in Venezuela")},
    "w-ps": {"fr": ("Palestine", "en Palestine"), "en": ("Palestine", "in Palestine"), "it": ("Palestina", "in Palestina")},
    "w-in": {"fr": ("Inde", "en Inde"), "en": ("India", "in India"), "it": ("India", "in India")},
    "w-id": {"fr": ("Indonésie", "en Indonésie"), "en": ("Indonesia", "in Indonesia"), "it": ("Indonesia", "in Indonesia")},
    "w-th": {"fr": ("Thaïlande", "en Thaïlande"), "en": ("Thailand", "in Thailand"), "it": ("Thailandia", "in Thailandia")},
    "w-ke": {"fr": ("Kenya", "au Kenya"), "en": ("Kenya", "in Kenya"), "it": ("Kenya", "in Kenya")},
    # Territoris (eleccions regionals, estatals i municipals)
    "sub-es-ct": {"fr": ("Catalogne", "en Catalogne"), "en": ("Catalonia", "in Catalonia"), "it": ("Catalogna", "in Catalogna")},
    "sub-es-vc": {"fr": ("Communauté valencienne", "dans la Communauté valencienne"), "en": ("Valencian Community", "in the Valencian Community"), "it": ("Comunità Valenciana", "nella Comunità Valenciana")},
    "sub-es-an": {"fr": ("Andalousie", "en Andalousie"), "en": ("Andalusia", "in Andalusia"), "it": ("Andalusia", "in Andalusia")},
    "sub-es-ar": {"fr": ("Aragon", "en Aragon"), "en": ("Aragon", "in Aragon"), "it": ("Aragona", "in Aragona")},
    "sub-es-ga": {"fr": ("Galice", "en Galice"), "en": ("Galicia", "in Galicia"), "it": ("Galizia", "in Galizia")},
    "sub-es-as": {"fr": ("Asturies", "dans les Asturies"), "en": ("Asturias", "in Asturias"), "it": ("Asturie", "nelle Asturie")},
    "sub-es-cm": {"fr": ("Castille-La Manche", "en Castille-La Manche"), "en": ("Castilla-La Mancha", "in Castilla-La Mancha"), "it": ("Castiglia-La Mancia", "in Castiglia-La Mancia")},
    "sub-es-mc": {"fr": ("Région de Murcie", "dans la Région de Murcie"), "en": ("Region of Murcia", "in the Region of Murcia"), "it": ("Regione di Murcia", "nella Regione di Murcia")},
    "sub-es-nc": {"fr": ("Navarre", "en Navarre"), "en": ("Navarre", "in Navarre"), "it": ("Navarra", "in Navarra")},
    "sub-es-ri": {"fr": ("La Rioja", "à La Rioja"), "en": ("La Rioja", "in La Rioja"), "it": ("La Rioja", "nella Rioja")},
    "sub-es-ce": {"fr": ("Ceuta", "à Ceuta"), "en": ("Ceuta", "in Ceuta"), "it": ("Ceuta", "a Ceuta")},
    "sub-es-md": {"fr": ("Communauté de Madrid", "dans la Communauté de Madrid"), "en": ("Community of Madrid", "in the Community of Madrid"), "it": ("Comunità di Madrid", "nella Comunità di Madrid")},
    "sub-es-cb": {"fr": ("Cantabrie", "en Cantabrie"), "en": ("Cantabria", "in Cantabria"), "it": ("Cantabria", "in Cantabria")},
    "sub-es-ib": {"fr": ("Îles Baléares", "aux Îles Baléares"), "en": ("Balearic Islands", "in the Balearic Islands"), "it": ("Isole Baleari", "nelle Isole Baleari")},
    "sub-es-cn": {"fr": ("Canaries", "aux Canaries"), "en": ("Canary Islands", "in the Canary Islands"), "it": ("Canarie", "nelle Canarie")},
    "sub-es-pv": {"fr": ("Pays basque", "au Pays basque"), "en": ("Basque Country", "in the Basque Country"), "it": ("Paesi Baschi", "nei Paesi Baschi")},
    "sub-es-ml": {"fr": ("Melilla", "à Melilla"), "en": ("Melilla", "in Melilla"), "it": ("Melilla", "a Melilla")},
    "sub-es-bcn": {"fr": ("Barcelone", "à Barcelone"), "en": ("Barcelona", "in Barcelona"), "it": ("Barcellona", "a Barcellona")},
    "sub-es-vlc": {"fr": ("Valence", "à Valence"), "en": ("Valencia", "in Valencia"), "it": ("Valencia", "a Valencia")},
    "sub-es-zgz": {"fr": ("Saragosse", "à Saragosse"), "en": ("Zaragoza", "in Zaragoza"), "it": ("Saragozza", "a Saragozza")},
    "sub-es-mad": {"fr": ("Madrid", "à Madrid"), "en": ("Madrid", "in Madrid"), "it": ("Madrid", "a Madrid")},
    "sub-es-sev": {"fr": ("Séville", "à Séville"), "en": ("Seville", "in Seville"), "it": ("Siviglia", "a Siviglia")},
    "sub-es-psoe": {"fr": ("Primaires du PSOE", "au PSOE"), "en": ("PSOE primaries", "in the PSOE"), "it": ("Primarie del PSOE", "nel PSOE")},
    "sub-de-nw": {"fr": ("Rhénanie-du-Nord-Westphalie", "en Rhénanie-du-Nord-Westphalie"), "en": ("North Rhine-Westphalia", "in North Rhine-Westphalia"), "it": ("Renania Settentrionale-Vestfalia", "in Renania Settentrionale-Vestfalia")},
    "sub-de-ni": {"fr": ("Basse-Saxe", "en Basse-Saxe"), "en": ("Lower Saxony", "in Lower Saxony"), "it": ("Bassa Sassonia", "in Bassa Sassonia")},
    "sub-de-sl": {"fr": ("Sarre", "en Sarre"), "en": ("Saarland", "in Saarland"), "it": ("Saarland", "nel Saarland")},
    "sub-de-by": {"fr": ("Bavière", "en Bavière"), "en": ("Bavaria", "in Bavaria"), "it": ("Baviera", "in Baviera")},
    "sub-de-bb": {"fr": ("Brandebourg", "dans le Brandebourg"), "en": ("Brandenburg", "in Brandenburg"), "it": ("Brandeburgo", "nel Brandeburgo")},
    "sub-de-he": {"fr": ("Hesse", "en Hesse"), "en": ("Hesse", "in Hesse"), "it": ("Assia", "in Assia")},
    "sub-gb-nir": {"fr": ("Irlande du Nord", "en Irlande du Nord"), "en": ("Northern Ireland", "in Northern Ireland"), "it": ("Irlanda del Nord", "in Irlanda del Nord")},
    "sub-gb-sct": {"fr": ("Écosse", "en Écosse"), "en": ("Scotland", "in Scotland"), "it": ("Scozia", "in Scozia")},
    "sub-gb-wls": {"fr": ("Pays de Galles", "au pays de Galles"), "en": ("Wales", "in Wales"), "it": ("Galles", "in Galles")},
    "sub-au-vic": {"fr": ("Victoria", "dans le Victoria"), "en": ("Victoria", "in Victoria"), "it": ("Victoria", "nel Victoria")},
    "sub-au-nsw": {"fr": ("Nouvelle-Galles du Sud", "en Nouvelle-Galles du Sud"), "en": ("New South Wales", "in New South Wales"), "it": ("Nuovo Galles del Sud", "nel Nuovo Galles del Sud")},
    "sub-au-qld": {"fr": ("Queensland", "dans le Queensland"), "en": ("Queensland", "in Queensland"), "it": ("Queensland", "nel Queensland")},
    "sub-au-tas": {"fr": ("Tasmanie", "en Tasmanie"), "en": ("Tasmania", "in Tasmania"), "it": ("Tasmania", "in Tasmania")},
    "sub-au-wa": {"fr": ("Australie-Occidentale", "en Australie-Occidentale"), "en": ("Western Australia", "in Western Australia"), "it": ("Australia Occidentale", "in Australia Occidentale")},
    "sub-au-sa": {"fr": ("Australie-Méridionale", "en Australie-Méridionale"), "en": ("South Australia", "in South Australia"), "it": ("Australia Meridionale", "in Australia Meridionale")},
    "sub-in-pb": {"fr": ("Pendjab", "au Pendjab"), "en": ("Punjab", "in Punjab"), "it": ("Punjab", "nel Punjab")},
    "sub-in-up": {"fr": ("Uttar Pradesh", "en Uttar Pradesh"), "en": ("Uttar Pradesh", "in Uttar Pradesh"), "it": ("Uttar Pradesh", "nell'Uttar Pradesh")},
    "sub-in-uk": {"fr": ("Uttarakhand", "en Uttarakhand"), "en": ("Uttarakhand", "in Uttarakhand"), "it": ("Uttarakhand", "nell'Uttarakhand")},
    "sub-md-gag": {"fr": ("Gagaouzie", "en Gagaouzie"), "en": ("Gagauzia", "in Gagauzia"), "it": ("Gagauzia", "in Gagauzia")},
    "sub-it-rom": {"fr": ("Rome", "à Rome"), "en": ("Rome", "in Rome"), "it": ("Roma", "a Roma")},
    "sub-it-mil": {"fr": ("Milan", "à Milan"), "en": ("Milan", "in Milan"), "it": ("Milano", "a Milano")},
    "sub-it-nap": {"fr": ("Naples", "à Naples"), "en": ("Naples", "in Naples"), "it": ("Napoli", "a Napoli")},
    "sub-it-tor": {"fr": ("Turin", "à Turin"), "en": ("Turin", "in Turin"), "it": ("Torino", "a Torino")},
    "sub-it-bol": {"fr": ("Bologne", "à Bologne"), "en": ("Bologna", "in Bologna"), "it": ("Bologna", "a Bologna")},
    "sub-it-pal": {"fr": ("Palerme", "à Palerme"), "en": ("Palermo", "in Palermo"), "it": ("Palermo", "a Palermo")},
    "sub-tw-tpe": {"fr": ("Taipei", "à Taipei"), "en": ("Taipei", "in Taipei"), "it": ("Taipei", "a Taipei")},
}

# Prefix de l'adreca de les enquestes d'un pais: /fr/sondages-france/.
POLLS_PREFIX = {"es": "encuestas", "ca": "enquestes", "fr": "sondages", "en": "polls", "it": "sondaggi"}


# Fase 2 (26/12/2026): textos de la configuracio i de les dades que arriben a les
# pagines d'arreu en castella i catala ({"es", "ca"}). Clau: el text catala;
# valor: (frances, angles, italia). i18n.fill() els afegeix als diccionaris.
PYCAT = {
    # Tipus d'eleccio (SUB_KINDS i `kind_ca` de sources.yaml)
    "eleccions regionals": ("élections régionales", "regional election", "elezioni regionali"),
    "eleccions estatals": ("élections régionales", "state election", "elezioni statali"),
    "eleccions provincials": ("élections provinciales", "provincial election", "elezioni provinciali"),
    "eleccions autonòmiques": ("élections autonomiques", "regional election", "elezioni regionali"),
    "eleccions municipals": ("élections municipales", "local election", "elezioni comunali"),
    "eleccions a l'alcaldia": ("élection du maire", "mayoral election", "elezioni del sindaco"),
    "eleccions locals": ("élections locales", "local election", "elezioni locali"),
    "eleccions presidencials": ("élection présidentielle", "presidential election", "elezioni presidenziali"),
    "eleccions generals": ("élections générales", "general election", "elezioni generali"),
    "eleccions legislatives": ("élections législatives", "legislative election", "elezioni politiche"),
    "eleccions a governador de Gagaúsia": ("élection du gouverneur de Gagaouzie", "Gagauzia governor election", "elezioni del governatore della Gagauzia"),
    "eleccions a l'Assemblea d'Irlanda del Nord": ("élections à l'Assemblée d'Irlande du Nord", "Northern Ireland Assembly election", "elezioni dell'Assemblea dell'Irlanda del Nord"),
    "eleccions al Landtag": ("élections au Landtag", "Landtag election", "elezioni del Landtag"),
    "eleccions al Parlament d'Escòcia": ("élections au Parlement écossais", "Scottish Parliament election", "elezioni del Parlamento scozzese"),
    "eleccions al Senedd": ("élections au Senedd", "Senedd election", "elezioni del Senedd"),
    # Unitats dels mapes
    "cantons": ("cantons", "cantons", "cantoni"),
    "circumscripcions": ("circonscriptions", "constituencies", "circoscrizioni"),
    "comtats": ("comtés", "counties", "contee"),
    "comtats i ciutats": ("comtés et villes", "counties and cities", "contee e città"),
    "departaments": ("départements", "departments", "dipartimenti"),
    "districtes": ("districts", "districts", "distretti"),
    "estats": ("États", "states", "stati"),
    "estats federats": ("Länder", "states", "Länder"),
    "estats i territoris": ("États et territoires", "states and territories", "stati e territori"),
    "nacions i regions": ("nations et régions", "nations and regions", "nazioni e regioni"),
    "prefectures": ("préfectures", "prefectures", "prefetture"),
    "províncies": ("provinces", "provinces", "province"),
    "regions": ("régions", "regions", "regioni"),
    "voivodats": ("voïvodies", "voivodeships", "voivodati"),
    "col·legis": ("collèges", "districts", "collegi"),
    # Elecció de base dels mapes
    "la primera volta del 2022": ("le premier tour de 2022", "the 2022 first round", "il primo turno del 2022"),
    "la primera volta del 2023": ("le premier tour de 2023", "the 2023 first round", "il primo turno del 2023"),
    "la primera volta presidencial del 2023": ("le premier tour de la présidentielle de 2023", "the 2023 presidential first round", "il primo turno delle presidenziali del 2023"),
    "la primera volta presidencial del 2024": ("le premier tour de la présidentielle de 2024", "the 2024 presidential first round", "il primo turno delle presidenziali del 2024"),
    "les federals del 2023": ("les fédérales de 2023", "the 2023 federal election", "le federali del 2023"),
    "les federals del 2024": ("les fédérales de 2024", "the 2024 federal election", "le federali del 2024"),
    "les federals del 2025": ("les fédérales de 2025", "the 2025 federal election", "le federali del 2025"),
    "les federals del 2025 (primeres preferències)": ("les fédérales de 2025 (premières préférences)", "the 2025 federal election (first preferences)", "le federali del 2025 (prime preferenze)"),
    "les generals del 2022": ("les générales de 2022", "the 2022 general election", "le politiche del 2022"),
    "les generals del 2024": ("les générales de 2024", "the 2024 general election", "le elezioni generali del 2024"),
    "les generals del 2025": ("les générales de 2025", "the 2025 general election", "le elezioni generali del 2025"),
    "les generals del 2026": ("les générales de 2026", "the 2026 general election", "le elezioni generali del 2026"),
    "les legislatives del 2023": ("les législatives de 2023", "the 2023 legislative election", "le legislative del 2023"),
    "les legislatives del 2024": ("les législatives de 2024", "the 2024 legislative election", "le legislative del 2024"),
    "les legislatives del 2024 (vot de llista)": ("les législatives de 2024 (vote de liste)", "the 2024 legislative election (list vote)", "le legislative del 2024 (voto di lista)"),
    "les legislatives del 2025": ("les législatives de 2025", "the 2025 legislative election", "le legislative del 2025"),
    "les legislatives del 2026": ("les législatives de 2026", "the 2026 legislative election", "le legislative del 2026"),
    "les legislatives del juny del 2023": ("les législatives de juin 2023", "the June 2023 legislative election", "le legislative di giugno 2023"),
    "les presidencials del 2022": ("la présidentielle de 2022", "the 2022 presidential election", "le presidenziali del 2022"),
    "les presidencials del 2024": ("la présidentielle de 2024", "the 2024 presidential election", "le presidenziali del 2024"),
    "les presidencials del 2025": ("la présidentielle de 2025", "the 2025 presidential election", "le presidenziali del 2025"),
    # Escons fora del mapa
    "Emigració: Europa": ("Émigration : Europe", "Emigrants: Europe", "Emigrazione: Europa"),
    "Emigració: fora d'Europa": ("Émigration : hors d'Europe", "Emigrants: outside Europe", "Emigrazione: fuori dall'Europa"),
    "Escons d'anivellament": ("Sièges de compensation", "Levelling seats", "Seggi di compensazione"),
    # Regions amb enquestes propies
    "Alberta": ("Alberta", "Alberta", "Alberta"),
    "Baviera": ("Bavière", "Bavaria", "Baviera"),
    "Brussel·les": ("Bruxelles", "Brussels", "Bruxelles"),
    "Colúmbia Britànica": ("Colombie-Britannique", "British Columbia", "Columbia Britannica"),
    "Escòcia": ("Écosse", "Scotland", "Scozia"),
    "Flandes": ("Flandre", "Flanders", "Fiandre"),
    "Gal·les": ("pays de Galles", "Wales", "Galles"),
    "Londres": ("Londres", "London", "Londra"),
    "Manitoba": ("Manitoba", "Manitoba", "Manitoba"),
    "Mecklemburg-Pomerània Occidental": ("Mecklembourg-Poméranie-Occidentale", "Mecklenburg-Western Pomerania", "Meclemburgo-Pomerania Anteriore"),
    "Ontàrio": ("Ontario", "Ontario", "Ontario"),
    "Quebec": ("Québec", "Quebec", "Québec"),
    "Rin del Nord-Westfàlia": ("Rhénanie-du-Nord-Westphalie", "North Rhine-Westphalia", "Renania Settentrionale-Vestfalia"),
    "Valònia": ("Wallonie", "Wallonia", "Vallonia"),
    # Valoracio dels lideres
    "Aprovació": ("Approbation", "Approval", "Approvazione"),
    "Preferit per governar": ("Préféré pour gouverner", "Preferred to govern", "Preferito per governare"),
    "Nota dels líders (de 0 a 10)": ("Note des dirigeants (de 0 à 10)", "Leader score (0 to 10)", "Voto ai leader (da 0 a 10)"),
    "Sense partit a Wikidata": ("Sans parti dans Wikidata", "No party on Wikidata", "Senza partito su Wikidata"),
    "la circumscripció": ("la circonscription", "the constituency", "la circoscrizione"),
}

# Notes de chambers.yaml (`note_ca`): com es vota on no s'estimen els escons, o el
# que no es modela.
PYCAT.update({
    "141 escons: 71 per circumscripció, a dues voltes, i 70 proporcionals amb un llindar del 5 % (7 % per a les coalicions). Sense resultats per circumscripció no se n'estimen els escons.":
        ("141 sièges : 71 par circonscription, à deux tours, et 70 à la proportionnelle avec un seuil de 5 % (7 % pour les coalitions). Sans résultats par circonscription, les sièges ne sont pas estimés.",
         "141 seats: 71 by constituency, in two rounds, and 70 proportional with a 5% threshold (7% for coalitions). Without constituency results, seats are not estimated.",
         "141 seggi: 71 per circoscrizione, a doppio turno, e 70 proporzionali con una soglia del 5% (7% per le coalizioni). Senza risultati per circoscrizione i seggi non si stimano."),
    "150 escons, un per circumscripció, amb vot preferencial: si ningú no arriba a la meitat, es reparteixen les segones preferències fins que algú la supera. Per això compta més el «vot dels dos partits» que la primera preferència, i aquí no s'estimen els escons.":
        ("150 sièges, un par circonscription, avec vote préférentiel : si personne n'atteint la moitié, les secondes préférences sont redistribuées jusqu'à ce que quelqu'un la dépasse. C'est pourquoi le « vote bipartisan » compte plus que la première préférence, et les sièges ne sont pas estimés ici.",
         "150 seats, one per constituency, with preferential voting: if nobody reaches half, second preferences are distributed until someone passes it. That is why the \"two-party-preferred vote\" matters more than first preferences, and seats are not estimated here.",
         "150 seggi, uno per circoscrizione, con voto preferenziale: se nessuno arriva alla metà, si ripartiscono le seconde preferenze finché qualcuno la supera. Per questo conta più il «voto bipartitico» della prima preferenza, e qui i seggi non si stimano."),
    "174 escons amb vot únic transferible: cada circumscripció tria de 3 a 5 diputats i l'elector ordena els candidats. Els vots es transfereixen d'un candidat a l'altre, i això no es pot simular amb la mitjana estatal.":
        ("174 sièges au vote unique transférable : chaque circonscription élit de 3 à 5 députés et l'électeur classe les candidats. Les voix sont transférées d'un candidat à l'autre, ce qui ne peut pas être simulé avec la moyenne nationale.",
         "174 seats by single transferable vote: each constituency elects 3 to 5 TDs and voters rank the candidates. Votes transfer from one candidate to another, which cannot be simulated from the national average.",
         "174 seggi con voto singolo trasferibile: ogni circoscrizione elegge da 3 a 5 deputati e l'elettore ordina i candidati. I voti si trasferiscono da un candidato all'altro, e questo non si può simulare con la media nazionale."),
    "199 escons: 106 per circumscripció (guanya el més votat) i 93 de llista estatal, que es reparteixen amb els vots de llista més els vots «sobrants» de les circumscripcions. El sistema premia molt el primer partit, i sense resultats per circumscripció no se n'estimen els escons.":
        ("199 sièges : 106 par circonscription (le plus voté gagne) et 93 sur liste nationale, répartis avec les voix de liste plus les voix « excédentaires » des circonscriptions. Le système favorise fortement le premier parti, et sans résultats par circonscription les sièges ne sont pas estimés.",
         "199 seats: 106 by constituency (most votes wins) and 93 from a national list, allocated with the list votes plus the \"surplus\" votes from the constituencies. The system strongly rewards the first party, and without constituency results seats are not estimated.",
         "199 seggi: 106 per circoscrizione (vince il più votato) e 93 di lista nazionale, che si ripartiscono con i voti di lista più i voti «in eccesso» delle circoscrizioni. Il sistema premia molto il primo partito, e senza risultati per circoscrizione i seggi non si stimano."),
    "343 escons, un per circumscripció: guanya el candidat amb més vots. Els resultats per circumscripció d'Elections Canada no tenen una llicència oberta clara, i per això no se n'estimen els escons.":
        ("343 sièges, un par circonscription : le candidat qui a le plus de voix gagne. Les résultats par circonscription d'Élections Canada n'ont pas de licence ouverte claire, et c'est pourquoi les sièges ne sont pas estimés.",
         "343 seats, one per riding: the candidate with the most votes wins. Elections Canada's riding results have no clear open licence, so seats are not estimated.",
         "343 seggi, uno per circoscrizione: vince il candidato con più voti. I risultati per circoscrizione di Elections Canada non hanno una licenza aperta chiara, e per questo i seggi non si stimano."),
    "465 escons en dues parts que no es compensen: 289 per circumscripció (guanya el més votat) i 176 proporcionals en 11 blocs regionals. Sense resultats per circumscripció no se n'estimen els escons.":
        ("465 sièges en deux parties qui ne se compensent pas : 289 par circonscription (le plus voté gagne) et 176 à la proportionnelle dans 11 blocs régionaux. Sans résultats par circonscription, les sièges ne sont pas estimés.",
         "465 seats in two parts that do not compensate each other: 289 by constituency (most votes wins) and 176 proportional in 11 regional blocks. Without constituency results, seats are not estimated.",
         "465 seggi in due parti che non si compensano: 289 per circoscrizione (vince il più votato) e 176 proporzionali in 11 blocchi regionali. Senza risultati per circoscrizione i seggi non si stimano."),
    "500 diputats: 300 per districte (guanya el més votat) i 200 proporcionals en cinc circumscripcions, amb un llindar del 3 % i un límit de 8 punts de sobrerepresentació. Sense resultats per districte no se n'estimen els escons.":
        ("500 députés : 300 par district (le plus voté gagne) et 200 à la proportionnelle dans cinq circonscriptions, avec un seuil de 3 % et une limite de 8 points de surreprésentation. Sans résultats par district, les sièges ne sont pas estimés.",
         "500 deputies: 300 by district (most votes wins) and 200 proportional in five constituencies, with a 3% threshold and an 8-point cap on over-representation. Without district results, seats are not estimated.",
         "500 deputati: 300 per distretto (vince il più votato) e 200 proporzionali in cinque circoscrizioni, con una soglia del 3% e un limite di 8 punti di sovrarappresentazione. Senza risultati per distretto i seggi non si stimano."),
    "500 escons: 400 per circumscripció (guanya el més votat) i 100 de llista estatal, que no compensen. Sense resultats per circumscripció no se n'estimen els escons.":
        ("500 sièges : 400 par circonscription (le plus voté gagne) et 100 sur liste nationale, sans compensation. Sans résultats par circonscription, les sièges ne sont pas estimés.",
         "500 seats: 400 by constituency (most votes wins) and 100 from a national list, with no compensation. Without constituency results, seats are not estimated.",
         "500 seggi: 400 per circoscrizione (vince il più votato) e 100 di lista nazionale, che non compensano. Senza risultati per circoscrizione i seggi non si stimano."),
    "Cada cantó és una circumscripció; la quota Hagenbach-Bischoff de la llei dona els mateixos escons que D'Hondt, i als cantons d'un sol escó guanya el més votat. Les aliances de llistes (apparentements) no es modelen: amb el resultat del 2023, aquest càlcul s'equivoca en fins a 3 escons per partit.":
        ("Chaque canton est une circonscription ; le quotient Hagenbach-Bischoff de la loi donne les mêmes sièges que D'Hondt, et dans les cantons à un seul siège le plus voté l'emporte. Les apparentements ne sont pas modélisés : avec le résultat de 2023, ce calcul se trompe de jusqu'à 3 sièges par parti.",
         "Each canton is a constituency; the law's Hagenbach-Bischoff quota gives the same seats as D'Hondt, and in single-seat cantons the most voted wins. List alliances (apparentements) are not modelled: with the 2023 result, this calculation is off by up to 3 seats per party.",
         "Ogni cantone è una circoscrizione; il quoziente Hagenbach-Bischoff della legge dà gli stessi seggi del D'Hondt, e nei cantoni con un solo seggio vince il più votato. Gli apparentamenti di liste non si modellano: con il risultato del 2023 questo calcolo sbaglia fino a 3 seggi per partito."),
    "El llindar del 7 % s'aplica a les aliances: un partit aliat (el MHP amb l'AKP) pot entrar-hi per sota, i això aquí no es modela.":
        ("Le seuil de 7 % s'applique aux alliances : un parti allié (le MHP avec l'AKP) peut entrer en dessous, ce qui n'est pas modélisé ici.",
         "The 7% threshold applies to alliances: an allied party (the MHP with the AKP) can get in below it, which is not modelled here.",
         "La soglia del 7% si applica alle alleanze: un partito alleato (l'MHP con l'AKP) può entrare anche sotto, e qui non si modella."),
    "Els 3 escons de la diàspora i els 8 de les minories nacionals no es modelen.":
        ("Les 3 sièges de la diaspora et les 8 des minorités nationales ne sont pas modélisés.",
         "The 3 diaspora seats and the 8 national-minority seats are not modelled.",
         "I 3 seggi della diaspora e gli 8 delle minoranze nazionali non si modellano."),
    "L'escó d'Åland, que té partits propis, no es modela.":
        ("Le siège d'Åland, qui a ses propres partis, n'est pas modélisé.",
         "The Åland seat, which has its own parties, is not modelled.",
         "Il seggio delle Åland, che ha partiti propri, non si modella."),
    "La llei reparteix primer a les 14 regions (quota Imperiali) i els escons que queden, amb la suma de les restes de tot el país (quota Hagenbach-Bischoff). El resultat és gairebé el d'un repartiment estatal. Les coalicions necessiten el 8 % (dos partits) o l'11 % (tres o més).":
        ("La loi répartit d'abord dans les 14 régions (quotient Imperiali) et les sièges restants avec la somme des restes de tout le pays (quotient Hagenbach-Bischoff). Le résultat est presque celui d'une répartition nationale. Les coalitions ont besoin de 8 % (deux partis) ou de 11 % (trois ou plus).",
         "The law first allocates in the 14 regions (Imperiali quota) and the remaining seats with the sum of the nationwide remainders (Hagenbach-Bischoff quota). The result is almost that of a national allocation. Coalitions need 8% (two parties) or 11% (three or more).",
         "La legge ripartisce prima nelle 14 regioni (quoziente Imperiali) e i seggi restanti con la somma dei resti di tutto il paese (quoziente Hagenbach-Bischoff). Il risultato è quasi quello di una ripartizione nazionale. Le coalizioni hanno bisogno dell'8% (due partiti) o dell'11% (tre o più)."),
    "La llei reparteix primer a les 39 circumscripcions regionals i als 9 estats, però el repartiment final es fa a tot el país amb el mètode D'Hondt, i per això el resultat estatal és el que compta. També hi entra un partit que guanyi un escó en una circumscripció regional sense el 4 %, i això aquí no es modela.":
        ("La loi répartit d'abord dans les 39 circonscriptions régionales et les 9 Länder, mais la répartition finale se fait dans tout le pays avec la méthode D'Hondt, et c'est donc le résultat national qui compte. Un parti qui gagne un siège dans une circonscription régionale sans les 4 % entre aussi, ce qui n'est pas modélisé ici.",
         "The law first allocates in the 39 regional constituencies and the 9 states, but the final allocation is nationwide with the D'Hondt method, so the national result is what counts. A party that wins a seat in a regional constituency without 4% also gets in, which is not modelled here.",
         "La legge ripartisce prima nelle 39 circoscrizioni regionali e nei 9 Länder, ma la ripartizione finale si fa in tutto il paese con il metodo D'Hondt, e per questo conta il risultato nazionale. Entra anche un partito che vinca un seggio in una circoscrizione regionale senza il 4%, e qui non si modella."),
})

PYCAT.update({
    # Titols de config/leaders.yaml
    "Primera ministra preferida (Meloni o Schlein)": ("Première ministre préférée (Meloni ou Schlein)", "Preferred prime minister (Meloni or Schlein)", "Presidente del Consiglio preferita (Meloni o Schlein)"),
    "Canceller preferit": ("Chancelier préféré", "Preferred chancellor", "Cancelliere preferito"),
    "Valoració dels líders": ("Popularité des dirigeants", "Leader ratings", "Gradimento dei leader"),
    "Apte per ser primer ministre": ("Apte à être Premier ministre", "Fit to be prime minister", "Adatto a fare il primo ministro"),
    "Primer ministre preferit": ("Premier ministre préféré", "Preferred prime minister", "Primo ministro preferito"),
    "Confiança en els líders": ("Confiance dans les dirigeants", "Trust in the leaders", "Fiducia nei leader"),
    # Tipus d'eleccio de les regionals d'Espanya (a la llista de paisos)
    "eleccions a l'Assemblea de Madrid": ("élections à l'Assemblée de Madrid", "Assembly of Madrid election", "elezioni dell'Assemblea di Madrid"),
    "eleccions a l'Assemblea de Melilla": ("élections à l'Assemblée de Melilla", "Assembly of Melilla election", "elezioni dell'Assemblea di Melilla"),
    "eleccions a l'Assemblea de Ceuta": ("élections à l'Assemblée de Ceuta", "Assembly of Ceuta election", "elezioni dell'Assemblea di Ceuta"),
    "eleccions al Parlament de Catalunya": ("élections au Parlement de Catalogne", "Parliament of Catalonia election", "elezioni del Parlamento della Catalogna"),
    "primàries a la secretaria general": ("primaires au secrétariat général", "leadership primary", "primarie per la segreteria generale"),
    # Avis de França (`notice` a sources.yaml)
    "<b>Hipòtesi: el vot de Marine Tondelier sumat al de Jean-Luc Mélenchon.</b> La militància de Les Écologistes va ratificar el 13/12/2026 (67 % dels vots emesos) l'acord de coalició amb La France insoumise, i Tondelier s'ha retirat a favor de Mélenchon. Les enquestes anteriors encara pregunten per tots dos: aquí, a cada enquesta, el percentatge de Tondelier se suma al de Mélenchon. És el màxim que podria treure'n, no una mesura.":
        ("<b>Hypothèse : le vote de Marine Tondelier ajouté à celui de Jean-Luc Mélenchon.</b> Les militants des Écologistes ont ratifié le 13/12/2026 (67 % des suffrages exprimés) l'accord de coalition avec La France insoumise, et Tondelier s'est retirée en faveur de Mélenchon. Les sondages antérieurs interrogent encore sur les deux : ici, dans chaque sondage, le score de Tondelier est ajouté à celui de Mélenchon. C'est le maximum qu'il pourrait en tirer, pas une mesure.",
         "<b>Assumption: Marine Tondelier's vote added to Jean-Luc Mélenchon's.</b> Les Écologistes members ratified on 13/12/2026 (67% of votes cast) the coalition agreement with La France insoumise, and Tondelier has withdrawn in favour of Mélenchon. Earlier polls still ask about both: here, in each poll, Tondelier's share is added to Mélenchon's. It is the most he could gain from it, not a measurement.",
         "<b>Ipotesi: il voto di Marine Tondelier sommato a quello di Jean-Luc Mélenchon.</b> Gli iscritti di Les Écologistes hanno ratificato il 13/12/2026 (67% dei voti espressi) l'accordo di coalizione con La France insoumise, e Tondelier si è ritirata a favore di Mélenchon. I sondaggi precedenti chiedono ancora di entrambi: qui, in ogni sondaggio, la percentuale di Tondelier si somma a quella di Mélenchon. È il massimo che potrebbe ricavarne, non una misura."),
})

PYCAT.update({
    # Coalicions d'Italia (stabilicum)
    "Centredreta": ("Centre droit", "Centre-right", "Centrodestra"),
    "Centreesquerra": ("Centre gauche", "Centre-left", "Centrosinistra"),
})

PYCAT.update({
    # Blocs de l'hemicicle (render.py, _BLOCS) i "Altres" de les taules
    "Esquerra": ("Gauche", "Left", "Sinistra"),
    "Centre": ("Centre", "Centre", "Centro"),
    "Dreta": ("Droite", "Right", "Destra"),
    "Sense posició": ("Sans position", "No position", "Senza posizione"),
    "Altres": ("Autres", "Others", "Altri"),
})

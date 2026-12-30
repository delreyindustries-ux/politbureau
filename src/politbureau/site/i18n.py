"""Textos del lloc public, en castella i catala.

Una sola taula amb els dos idiomes de costat: aixi es veu d'un cop d'ull si un
text s'ha quedat sense traduir, cosa que amb dos fitxers separats passa sempre.

Els noms dels territoris NO es tradueixen: es fan servir els oficials de
l'Institut Geografic Nacional en totes dues versions. Traduir-los a ull seria
inventar-se toponims.
"""
from __future__ import annotations

LANGS = ("es", "ca")

# Els trossos d'URL, que tambe canvien d'idioma perque les adreces siguin
# llegibles i es puguin indexar en cada llengua.
PATHS = {
    "es": {"municipality": "municipio", "province": "provincia", "region": "comunidad"},
    "ca": {"municipality": "municipi", "province": "provincia", "region": "comunitat"},
}

# Les pagines fixes. Tambe en l'idioma de cadascuna: una adreca /ca/privacidad/
# en una pagina en catala queda com un pedac, i els cercadors llegeixen l'URL.
PAGES = {
    # La portada d'Espanya: des del 05/11/2026 l'arrel de cada idioma es el mapamundi.
    "spain":   {"es": "espana", "ca": "espanya"},
    # La llista de paisos, les properes eleccions i el calendari: el que hi havia
    # sota el globus abans que la portada fos nomes el globus (05/11/2026).
    "countries": {"es": "paises", "ca": "paisos"},
    "map":     {"es": "mapa", "ca": "mapa"},
    "method":  {"es": "metodologia", "ca": "metodologia"},
    "participation": {"es": "participacion", "ca": "participacio"},
    "strongholds": {"es": "feudos-progresistas", "ca": "feus-progressistes"},
    "senate": {"es": "senado", "ca": "senat"},
    "society": {"es": "voto-y-sociedad", "ca": "vot-i-societat"},
    "opendata": {"es": "datos-abiertos", "ca": "dades-obertes"},
    "pollsters": {"es": "institutos", "ca": "instituts"},
    "history": {"es": "elecciones-generales-1977-2023", "ca": "eleccions-generals-1977-2023"},
    "conversation": {"es": "conversacion", "ca": "conversa"},
    "groups": {"es": "voto-por-colectivos", "ca": "vot-per-collectius"},
    "profiles": {"es": "perfiles-de-votantes", "ca": "perfils-de-votants"},
    "sandbox": {"es": "simulador", "ca": "simulador"},
    "governs": {"es": "quien-gobierna", "ca": "qui-governa"},
    "unions": {"es": "elecciones-sindicales", "ca": "eleccions-sindicals"},
    "media": {"es": "para-medios", "ca": "per-a-mitjans"},
    "guide": {"es": "como-se-vota", "ca": "com-es-vota"},
    "accuracy": {"es": "acierto-29n", "ca": "encert-29n"},
    "municipals": {"es": "municipales-2027", "ca": "municipals-2027"},
    "comunali_it": {"es": "municipales-italia-2027", "ca": "municipals-italia-2027"},
    "legal":   {"es": "aviso-legal", "ca": "avis-legal"},
    "privacy": {"es": "privacidad", "ca": "privadesa"},
    "cookies": {"es": "cookies", "ca": "galetes"},
}

T = {
    "site_tagline": {
        "es": "Resultados electorales y estimación de voto, municipio a municipio",
        "ca": "Resultats electorals i estimació de vot, municipi a municipi",
    },
    "site_description": {
        "es": "Resultados electorales oficiales de los 8.131 municipios de España y "
              "estimación de voto actualizada cada día con las encuestas publicadas.",
        "ca": "Resultats electorals oficials dels 8.131 municipis d'Espanya i estimació "
              "de vot actualitzada cada dia amb les enquestes publicades.",
    },
    "nav_map": {"es": "Mapa", "ca": "Mapa"},
    "nav_method": {"es": "Metodología", "ca": "Metodologia"},
    "nav_opendata": {"es": "Datos abiertos", "ca": "Dades obertes"},
    "nav_pollsters": {"es": "Institutos de encuestas", "ca": "Instituts d'enquestes"},
    "nav_history": {"es": "Generales 1977-2023", "ca": "Generals 1977-2023"},
    "nav_conversation": {"es": "Termómetro de conversación", "ca": "Termòmetre de conversa"},
    "nav_groups": {"es": "Voto por colectivos", "ca": "Vot per col·lectius"},
    "nav_profiles": {"es": "Perfiles de votantes", "ca": "Perfils de votants"},
    "nav_sandbox": {"es": "Simulador electoral", "ca": "Simulador electoral"},
    "nav_governs": {"es": "Quién gobierna el mundo", "ca": "Qui governa el món"},
    "nav_unions": {"es": "Elecciones sindicales", "ca": "Eleccions sindicals"},
    "nav_media": {"es": "Para medios y docentes", "ca": "Per a mitjans i docents"},
    "nav_guide": {"es": "Cómo se vota", "ca": "Com es vota"},
    "nav_participation": {"es": "Participación 29N", "ca": "Participació 29N"},
    "nav_strongholds": {"es": "Feudos progresistas", "ca": "Feus progressistes"},
    "nav_senate": {"es": "Senado 29N", "ca": "Senat 29N"},
    "nav_polls": {"es": "Mundo", "ca": "Món"},
    "nav_spain": {"es": "España", "ca": "Espanya"},
    "world": {"es": "Mundo", "ca": "Món"},
    "nav_legal": {"es": "Aviso legal", "ca": "Avís legal"},
    "nav_privacy": {"es": "Privacidad", "ca": "Privadesa"},
    "nav_cookies": {"es": "Cookies", "ca": "Galetes"},
    "other_lang": {"es": "Català", "ca": "Castellano"},

    # --- fitxa de territori
    "real_result": {"es": "Resultado real", "ca": "Resultat real"},
    "estimate_today": {"es": "Estimación de hoy", "ca": "Estimació d'avui"},
    "party": {"es": "Partido", "ca": "Partit"},
    "votes": {"es": "Votos", "ca": "Vots"},
    "share": {"es": "% sobre voto válido", "ca": "% sobre vot vàlid"},
    "today": {"es": "Hoy", "ca": "Avui"},
    "change": {"es": "Cambio", "ca": "Canvi"},
    "census": {"es": "electores el 29N", "ca": "electors el 29N"},
    "valid_votes": {"es": "Votos válidos", "ca": "Vots vàlids"},
    # --- districtes i renda
    "renda": {"es": "€ de renta neta por persona (INE, 2023)",
              "ca": "€ de renda neta per persona (INE, 2023)"},
    "districts_title": {"es": "Distritos", "ca": "Districtes"},
    "districts_lede": {
        "es": "Electores del 29N, renta y voto de cada distrito. Los nombres solo salen "
              "donde se ha podido comprobar que el distrito electoral coincide con el "
              "municipal; en el resto, el número del distrito censal.",
        "ca": "Electors del 29N, renda i vot de cada districte. Els noms només surten on "
              "s'ha pogut comprovar que el districte electoral coincideix amb el "
              "municipal; a la resta, el número del districte censal."},
    "district": {"es": "Distrito", "ca": "Districte"},
    "sections_n": {"es": "Secciones", "ca": "Seccions"},
    "mesas_n": {"es": "Mesas", "ca": "Meses"},
    "renda_short": {"es": "Renta/persona", "ca": "Renda/persona"},
    "final_23": {"es": "Particip. 23J", "ca": "Particip. 23J"},
    "first_29": {"es": "1.ª fuerza 29N", "ca": "1a força 29N"},
    "renda_note": {
        "es": "Renta: renta neta media por persona de 2023 (INE, Atlas de Distribución de "
              "Renta de los Hogares). No es el PIB per cápita, que el INE solo calcula por "
              "provincias. Electores del 29N por distrito: estimados como en las mesas.",
        "ca": "Renda: renda neta mitjana per persona del 2023 (INE, Atles de Distribució de "
              "Renda de les Llars). No és el PIB per càpita, que l'INE només calcula per "
              "províncies. Electors del 29N per districte: estimats com a les meses."},
    # --- mapa de la ciutat (carrers d'OpenFreeMap, nomes si es prem el boto)
    "secmap_city": {"es": "Mostrar el mapa de la ciudad", "ca": "Mostrar el mapa de la ciutat"},
    "secmap_city_note": {
        "es": "El mapa de la ciudad (calles de OpenFreeMap, datos de OpenStreetMap) solo se "
              "carga si pulsas el botón: entonces tu navegador se conecta a unpkg.com y a "
              "tiles.openfreemap.org. Más información en",
        "ca": "El mapa de la ciutat (carrers d'OpenFreeMap, dades d'OpenStreetMap) només es "
              "carrega si prems el botó: aleshores el teu navegador es connecta a unpkg.com i "
              "a tiles.openfreemap.org. Més informació a"},
    # --- mapa de seccions
    "secmap_title": {"es": "Mapa de secciones y mesas", "ca": "Mapa de seccions i meses"},
    "secmap_lede": {
        "es": "Cada mancha es una sección censal; sus mesas se reparten a los electores "
              "por orden alfabético, así que no tienen límites propios. Pasa el ratón o toca "
              "una sección para ver sus mesas. Rueda o botones para acercarte.",
        "ca": "Cada taca és una secció censal; les seves meses es reparteixen els electors "
              "per ordre alfabètic, i per això no tenen límits propis. Passa el ratolí o toca "
              "una secció per veure'n les meses. Roda o botons per apropar-t'hi."},
    "secmap_note": {
        "es": "Límites: INE, secciones censales a 1/1/2023 (las del 23J). Las secciones "
              "creadas o cambiadas después salen en gris.",
        "ca": "Límits: INE, seccions censals a 1/1/2023 (les del 23J). Les seccions "
              "creades o canviades després surten en gris."},
    # --- meses electorals
    "mesas_title": {"es": "Mesas electorales", "ca": "Meses electorals"},
    "mesas_show": {"es": "Ver las {n} mesas", "ca": "Veure les {n} meses"},
    "mesa": {"es": "Mesa", "ca": "Mesa"},
    "mesa_district": {"es": "Dist.", "ca": "Dte."},
    "mesa_section": {"es": "Secc.", "ca": "Secc."},
    "mesa_electors": {"es": "Electores 29N*", "ca": "Electors 29N*"},
    "mesa_turnout": {"es": "Participación 23J", "ca": "Participació 23J"},
    "mesa_estimate": {"es": "Estimación 29N", "ca": "Estimació 29N"},
    "mesa_first": {"es": "1.ª fuerza", "ca": "1a força"},
    "mesas_lede": {
        "es": "Censo, participación de 2023 y estimación de voto para el 29N de cada mesa. "
              "La estimación aplica a cada mesa el cambio que tuvo cada partido en todo el "
              "municipio entre el 23J y el 29N (resultado real), a partir de su resultado del 23J: "
              "el Ministerio aún no ha publicado el 29N mesa a mesa.",
        "ca": "Cens, participació del 2023 i estimació de vot per al 29N de cada mesa. "
              "L'estimació aplica a cada mesa el canvi que va tenir cada partit a tot el "
              "municipi entre el 23J i el 29N (resultat real), a partir del seu resultat del 23J: "
              "el Ministeri encara no ha publicat el 29N mesa per mesa."},
    "mesas_note": {
        "es": "* Estimado: el INE publica el censo del 29N por municipio, no por mesa. Es el "
              "censo de cada mesa en 2023 multiplicado por el crecimiento de los residentes del "
              "municipio, sin el voto exterior (CERA), que no se cuenta en ninguna mesa. La "
              "participación del 29N por mesa la publica el Ministerio del Interior semanas "
              "después de la elección; la noche electoral solo la da por municipio.",
        "ca": "* Estimat: l'INE publica el cens del 29N per municipi, no per mesa. És el cens "
              "de cada mesa el 2023 multiplicat pel creixement dels residents del municipi, "
              "sense el vot exterior (CERA), que no es compta a cap mesa. La participació del "
              "29N per mesa la publica el Ministeri de l'Interior setmanes després de "
              "l'elecció; la nit electoral només la dona per municipi."},
    "belongs_to": {"es": "Pertenece a", "ca": "Pertany a"},
    "seats_title": {"es": "Diputados que elige", "ca": "Diputats que elegeix"},
    "seats_in_play": {"es": "Escaños en juego", "ca": "Escons en joc"},
    "coalition": {"es": "¿Y si se presentaran juntos?",
                  "ca": "I si es presentessin junts?"},
    "coalition_preset_left": {"es": "Todo a la izquierda del PSOE",
                             "ca": "Tot a l'esquerra del PSOE"},
    "coalition_preset_leftpsoe": {"es": "La izquierda con el PSOE",
                                  "ca": "L'esquerra amb el PSOE"},
    "coalition_clear": {"es": "Limpiar", "ca": "Netejar"},
    "coalition_scenario": {"es": "Escenario", "ca": "Escenari"},
    "sc_full": {"es": "Todo el voto se transfiere (techo)",
                "ca": "Tot el vot es transfereix (sostre)"},
    "sc_mob": {"es": "La unidad moviliza: +5%", "ca": "La unitat mobilitza: +5%"},
    "sc_leak": {"es": "Se descuelga un 10%", "ca": "Se'n despenja un 10%"},
    "sc_break": {"es": "Se descuelga un 20%", "ca": "Se'n despenja un 20%"},
    "coalition_caveat": {
        "es": "Ningún escenario es una predicción. Una coalición cambia la "
              "campaña, el mensaje y quién se siente representado, y eso no cabe "
              "en un porcentaje. El voto que no sigue a la lista conjunta se "
              "cuenta como abstención, no se reparte entre rivales: repartirlo "
              "sería inventar un trasvase que ningún dato sostiene.",
        "ca": "Cap escenari no és una predicció. Una coalició canvia la campanya, "
              "el missatge i qui s'hi sent representat, i això no cap en un "
              "percentatge. El vot que no segueix la llista conjunta es compta "
              "com a abstenció, no es reparteix entre rivals: repartir-lo seria "
              "inventar-se un transvasament que cap dada no sustenta."},
    "notice_veda": {
        "es": "<b>Veda electoral.</b> La ley (art. 69.7 de la LOREG) prohíbe publicar "
              "encuestas los cinco días anteriores a la votación. Desde el 24 de noviembre "
              "no añadimos ninguna encuesta nueva: la estimación es la del 23 de noviembre "
              "y no se actualizará hasta que cierren los colegios, el 29 a las 20:00.",
        "ca": "<b>Veda electoral.</b> La llei (art. 69.7 de la LOREG) prohibeix publicar "
              "enquestes els cinc dies anteriors a la votació. Des del 24 de novembre no "
              "afegim cap enquesta nova: l'estimació és la del 23 de novembre i no "
              "s'actualitzarà fins que tanquin els col·legis, el 29 a les 20.00.",
    },
    "notice_exit_polls": {
        "es": "<b>Colegios cerrados.</b> Cuando hay sondeos a pie de urna, la estimación "
              "se calcula solo con ellos. Son sondeos, no el recuento oficial.",
        "ca": "<b>Col·legis tancats.</b> Quan hi ha sondeigs a peu d'urna, l'estimació "
              "es calcula només amb ells. Són sondeigs, no el recompte oficial.",
    },
    # Despres del 29N (veda.py, 1/12/2026).
    "notice_result": {
        "es": "<b>Las generales del 29N ya se han celebrado.</b> Abajo, el resultado "
              "provisional del Ministerio del Interior. La media de encuestas de las "
              "próximas generales empezará sola con la primera encuesta publicada; hasta "
              "entonces no hay estimación nueva.",
        "ca": "<b>Les generals del 29N ja s'han fet.</b> A sota, el resultat provisional "
              "del Ministeri de l'Interior. La mitjana d'enquestes de les properes generals "
              "començarà sola amb la primera enquesta publicada; fins aleshores no hi ha "
              "estimació nova.",
    },
    "notice_new_polls": {
        "es": "<b>Próximas generales.</b> Esta estimación solo usa encuestas hechas "
              "después del 29N: las de antes y los sondeos a pie de urna ya no cuentan.",
        "ca": "<b>Properes generals.</b> Aquesta estimació només fa servir enquestes fetes "
              "després del 29N: les d'abans i els sondeigs a peu d'urna ja no hi compten.",
    },
    "coalition_intro": {
        "es": "Pulsa dos o más partidos. La suma de escaños no es la respuesta: "
              "la ley d'Hondt no es aditiva, y los votos que a cada uno le sobraban "
              "por separado pueden sumar para un escaño más. El reparto se hace "
              "circunscripción por circunscripción, como en la realidad. Y como el "
              "electorado no se transfiere entero, verás cuatro escenarios en vez "
              "de una cifra.",
        "ca": "Prem dos o més partits. La suma d'escons no és la resposta: la llei "
              "d'Hondt no és additiva, i els vots que a cadascun li sobraven per "
              "separat poden sumar per a un escó més. El repartiment es fa "
              "circumscripció per circumscripció, com a la realitat. I com que "
              "l'electorat no es transfereix sencer, hi veuràs quatre escenaris en "
              "comptes d'una xifra."},
    "coalition_hint": {"es": "Elige al menos dos partidos.",
                       "ca": "Tria almenys dos partits."},
    "coalition_separate": {"es": "Por separado", "ca": "Per separat"},
    "coalition_together": {"es": "Juntos", "ca": "Junts"},
    "coalition_nochange": {"es": "sin cambios", "ca": "sense canvis"},
    "coalition_from": {"es": "El escaño sale de", "ca": "L'escó surt de"},
    "seat_one": {"es": "escaño", "ca": "escó"},
    "seat_many": {"es": "escaños", "ca": "escons"},
    "other_parties": {"es": "Resto de candidaturas",
                      "ca": "Resta de candidatures"},
    "other_parties_note": {
        "es": "Formaciones por debajo del 0,3%. Aparecen todas: quedarse solo con "
              "las grandes es esconder la mitad de las candidaturas presentadas.",
        "ca": "Formacions per sota del 0,3%. Hi son totes: quedar-se nomes amb les "
              "grans es amagar la meitat de les candidatures presentades."},
    "no_seat": {"es": "Candidaturas sin representación",
                "ca": "Candidatures sense representació"},
    "no_seat_note": {
        "es": "Votos que no eligieron a nadie en esta circunscripción en {year}: "
              "{count} candidaturas, {votes} votos, el {share} del voto válido.",
        "ca": "Vots que no van triar ningu en aquesta circumscripcio el {year}: "
              "{count} candidatures, {votes} vots, el {share} del vot valid."},
    "deputies_elected": {"es": "Diputados electos", "ca": "Diputats electes"},
    "census_cer": {"es": "en España", "ca": "a Espanya"},
    "soc_pop": {"es": "habitantes en", "ca": "habitants el"},
    "soc_age": {"es": "años de edad media", "ca": "anys d'edat mitjana"},
    "soc_65": {"es": "de 65 años o más", "ca": "de 65 anys o més"},
    "soc_foreign": {"es": "de población extranjera", "ca": "de població estrangera"},
    "soc_unemp": {"es": "parados registrados", "ca": "aturats registrats"},
    "soc_unemp_pct": {"es": "de la población de 18 a 64 años", "ca": "de la població de 18 a 64 anys"},
    "soc_link": {"es": "Cómo vota cada tipo de municipio →", "ca": "Com vota cada tipus de municipi →"},
    "census_cera": {"es": "en el extranjero (CERA)", "ca": "a l'estranger (CERA)"},
    "deputies_projected": {"es": "Quién entraría con la estimación de hoy",
                           "ca": "Qui entraria amb l'estimació d'avui"},
    "deputies_projected_lede": {
        "es": "Con las listas proclamadas para el 29 de noviembre (BOE del 3 de noviembre "
              "de 2026). Las listas son cerradas: el escaño número k de un partido es para "
              "el número k de su lista.",
        "ca": "Amb les llistes proclamades per al 29 de novembre (BOE del 3 de novembre "
              "del 2026). Les llistes són tancades: l'escó número k d'un partit és per al "
              "número k de la seva llista."},
    # Despres del 29N, amb els escons oficials per provincia (2/12/2026).
    "deputies_official": {"es": "Diputados elegidos el 29N", "ca": "Diputats escollits el 29N"},
    "deputies_official_lede": {
        "es": "Escaños del recuento provisional del Ministerio del Interior y listas proclamadas "
              "(BOE del 3 de noviembre de 2026). Las listas son cerradas: los escaños de cada "
              "partido son para los primeros de su lista.",
        "ca": "Escons del recompte provisional del Ministeri de l'Interior i llistes proclamades "
              "(BOE del 3 de novembre del 2026). Les llistes són tancades: els escons de cada "
              "partit són per als primers de la seva llista."},
    "deputies_official_warning": {
        "es": "Si alguien renuncia antes de tomar posesión, entra el siguiente de su lista. "
              "«Repite» quiere decir que ya salió elegido en esta provincia en 2023.",
        "ca": "Si algú renuncia abans de prendre possessió, entra el següent de la seva llista. "
              "«Repeteix» vol dir que ja va sortir escollit en aquesta província el 2023."},
    "repeats": {"es": "repite", "ca": "repeteix"},
    "new_deputy": {"es": "nuevo", "ca": "nou"},
    "seats_named_note": {
        "es": "Al lado de cada escaño, quién lo ocuparía según las listas proclamadas "
              "(BOE del 3 de noviembre de 2026).",
        "ca": "Al costat de cada escó, qui l'ocuparia segons les llistes proclamades "
              "(BOE del 3 de novembre del 2026)."},
    "with_estimate": {"es": "Con la estimación de hoy", "ca": "Amb l'estimació d'avui"},
    "enters": {"es": "entra", "ca": "entra"},
    "leaves": {"es": "sale", "ca": "surt"},
    "last_seat": {"es": "último escaño repartido", "ca": "últim escó repartit"},
    "needs": {"es": "le faltan", "ca": "li falten"},
    "municipalities_of": {"es": "Municipios de", "ca": "Municipis de"},
    "provinces_of": {"es": "Provincias de", "ca": "Províncies de"},
    "see_map": {"es": "Ver en el mapa", "ca": "Veure al mapa"},
    "updated": {"es": "Actualizado el", "ca": "Actualitzat el"},
    "search_placeholder": {"es": "Busca un municipio…", "ca": "Cerca un municipi…"},

    # --- avisos (la part honesta, i no es pot treure)
    "estimate_warning": {
        "es": "<b>Esto es una estimación, no un resultado.</b> No existen encuestas "
              "municipales: nadie encuesta este municipio. La cifra parte del "
              "resultado real y le aplica el desplazamiento de voto que marcan las "
              "encuestas de ámbito nacional.",
        "ca": "<b>Això és una estimació, no un resultat.</b> No existeixen enquestes "
              "municipals: ningú no enquesta aquest municipi. La xifra parteix del "
              "resultat real i hi aplica el desplaçament de vot que marquen les "
              "enquestes d'àmbit estatal.",
    },
    # Despres del 29N, sense enquestes noves (veda.py, 1/12/2026).
    "estimate_warning_post": {
        "es": "<b>Esto es una estimación, no un resultado.</b> Las generales del 29N ya se "
              "han celebrado, pero los resultados oficiales por municipio aún no están "
              "publicados en ficheros del Ministerio. Hasta entonces, y hasta que salgan "
              "encuestas nuevas, la cifra aplica el resultado estatal provisional del 29N "
              "al voto real de 2023 de este lugar: puede estar lejos de lo que se votó aquí.",
        "ca": "<b>Això és una estimació, no un resultat.</b> Les generals del 29N ja s'han "
              "fet, però els resultats oficials per municipi encara no són publicats en "
              "fitxers del Ministeri. Fins aleshores, i fins que surtin enquestes noves, la "
              "xifra aplica el resultat estatal provisional del 29N al vot real del 2023 "
              "d'aquest lloc: pot ser lluny del que s'hi va votar.",
    },
    # 06/12/2026: resultat real del 29N per municipi (vm29n.py).
    "estimate_warning_29n": {
        "es": "<b>Esto es una estimación, no un resultado.</b> Nadie encuesta este lugar. La cifra "
              "parte del resultado real del 29N aquí (recuento provisional del Ministerio del Interior, "
              "vía <a href=\"https://votomunicipal.es/datos-abiertos/\" rel=\"noopener\" target=\"_blank\">votomunicipal.es</a>, "
              "CC BY 4.0) y le aplica el cambio que marcan las encuestas nacionales hechas después.",
        "ca": "<b>Això és una estimació, no un resultat.</b> Ningú no enquesta aquest lloc. La xifra "
              "parteix del resultat real del 29N aquí (recompte provisional del Ministeri de l'Interior, "
              "via <a href=\"https://votomunicipal.es/datos-abiertos/\" rel=\"noopener\" target=\"_blank\">votomunicipal.es</a>, "
              "CC BY 4.0) i hi aplica el canvi que marquen les enquestes estatals fetes després.",
    },
    "result_29n_note": {
        "es": "<b>La columna «29N» es el resultado real</b> de las generales del 29 de noviembre "
              "en este lugar: el recuento provisional del Ministerio del Interior (100 % escrutado), "
              "municipio a municipio, tal como lo republica "
              "<a href=\"https://votomunicipal.es/datos-abiertos/\" rel=\"noopener\" target=\"_blank\">votomunicipal.es</a> "
              "(CC BY 4.0). Los ficheros oficiales del escrutinio general todavía no están publicados; "
              "si cambian, se actualizará.",
        "ca": "<b>La columna «29N» és el resultat real</b> de les generals del 29 de novembre en "
              "aquest lloc: el recompte provisional del Ministeri de l'Interior (100 % escrutat), "
              "municipi per municipi, tal com el republica "
              "<a href=\"https://votomunicipal.es/datos-abiertos/\" rel=\"noopener\" target=\"_blank\">votomunicipal.es</a> "
              "(CC BY 4.0). Els fitxers oficials de l'escrutini general encara no són publicats; "
              "si canvien, s'actualitzarà.",
    },
    "col_29n": {"es": "29N", "ca": "29N"},
    "deputies_warning_2026": {
        "es": "Los nombres son reales, pero los escaños son una estimación: si un partido "
              "saca un escaño más o menos, entra o se queda fuera el siguiente de la lista. "
              "«Repite» quiere decir que ya salió elegido en esta provincia en 2023.",
        "ca": "Els noms són reals, però els escons són una estimació: si un partit treu un "
              "escó més o menys, entra o es queda fora el següent de la llista. «Repeteix» "
              "vol dir que ja va sortir escollit en aquesta província el 2023.",
    },
    # Despres del 29N (29/12/2026): l'estimacio de les properes generals amb les
    # llistes del 29N, que son les ultimes que hi ha.
    "deputies_warning_29n": {
        "es": "Los nombres de la estimación suponen que los partidos repetirían "
              "exactamente las listas del 29N, y no tiene por qué ser así. Sirven para ver "
              "cuántos escaños cambian y en qué orden, no para predecir nombres.",
        "ca": "Els noms de l'estimació suposen que els partits repetirien exactament "
              "les llistes del 29N, i no té per què ser així. Serveixen per veure quants "
              "escons canvien i en quin ordre, no per predir noms."},
    "deputies_warning": {
        "es": "Los nombres de la estimación suponen que los partidos repetirían "
              "exactamente las listas de 2023, y no lo harán. Sirven para ver cuántos "
              "escaños cambian y en qué orden, no para predecir nombres.",
        "ca": "Els noms de l'estimació suposen que els partits repetirien exactament "
              "les llistes del 2023, i no ho faran. Serveixen per veure quants escons "
              "canvien i en quin ordre, no per predir noms.",
    },

    # --- consentiment
    "cookie_title": {"es": "Cookies", "ca": "Galetes"},
    "cookie_text": {
        "es": "Este sitio usa cookies de publicidad de Google para financiarse. "
              "No se carga ninguna hasta que lo aceptes. Si rechazas, el sitio "
              "funciona igual y no verás anuncios personalizados.",
        "ca": "Aquest lloc fa servir galetes de publicitat de Google per finançar-se. "
              "No se'n carrega cap fins que ho acceptis. Si ho rebutges, el lloc "
              "funciona igual i no veuràs anuncis personalitzats.",
    },
    "cookie_accept": {"es": "Aceptar", "ca": "Acceptar"},
    "cookie_reject": {"es": "Rechazar", "ca": "Rebutjar"},
    "cookie_more": {"es": "Más información", "ca": "Més informació"},
    "privacy_choices": {"es": "Configurar cookies", "ca": "Configurar galetes"},
    "ad_label": {"es": "Publicidad", "ca": "Publicitat"},

    "sources": {"es": "Fuentes", "ca": "Fonts"},
    "source_line": {
        "es": "Resultados y escaños: Ministerio del Interior. Encuestas: Wikipedia. "
              "Cartografía: Instituto Geográfico Nacional.",
        "ca": "Resultats i escons: Ministeri de l'Interior. Enquestes: Wikipedia. "
              "Cartografia: Institut Geogràfic Nacional.",
    },
}


# ----------------------------------------------------------------- cinc idiomes
# Fase 1 (25/12/2026): frances, angles i italia. `LANGS` continua sent el castella i
# el catala, els idiomes en que es fa TOT el lloc; els nous (`EXTRA`) nomes surten a
# les seccions de `ENABLED`, quan ja estan traduides senceres.
from contextvars import ContextVar as _CV

from . import i18n_extra as _x

EXTRA = ("fr", "en", "it")
ALL = LANGS + EXTRA
# Ordre del selector d'idioma i nom de cada idioma en ell mateix.
NAMES = {"ca": "Català", "es": "Castellano", "fr": "Français", "en": "English", "it": "Italiano"}
LOCALES = {"es": "es_ES", "ca": "ca_ES", "fr": "fr_FR", "en": "en_GB", "it": "it_IT"}
# Seccio -> idiomes nous en que ja es publica. Fase 2 (26/12/2026): el mapamundi,
# la llista de paisos, les enquestes d'arreu (amb les fitxes de territori) i la
# metodologia. La resta (Espanya, pagines legals...) arriba a les fases 3 i 4.
# Fase 3 (26/12/2026): les pagines legals (traduccio informativa; val la castellana).
ENABLED: dict[str, tuple] = {"home": EXTRA, "countries": EXTRA, "abroad": EXTRA, "method": EXTRA,
                             "legal": EXTRA, "privacy": EXTRA, "cookies": EXTRA}
# Fase 4 (26/12/2026): les pagines d'Espanya. Les fitxes de cada territori, les guies
# de cada parlament i els simuladors autonomics continuen en castella i catala.
for _k in ("spain", "map", "participation", "strongholds", "senate", "society", "opendata",
           "pollsters", "history", "conversation", "groups", "profiles", "sandbox", "governs",
           "unions", "media", "guide", "accuracy", "municipals", "comunali_it"):
    ENABLED[_k] = EXTRA

for _k, _v in _x.PATHS.items():
    PATHS[_k] = _v
for _k, _v in _x.PAGES.items():
    PAGES.setdefault(_k, {}).update(_v)
for _k, _v in _x.T.items():
    T.setdefault(_k, {}).update(_v)

# Idioma de la pagina que s'esta generant: el fan servir els formats de xifres i
# dates, que es criden des de les plantilles sense saber-ne l'idioma.
CURRENT: _CV = _CV("pb_lang", default="es")
MISSING: set = set()
# El text sencer de cada MISSING (catala -> castella), per fer-ne la traduccio.
MISSING_FULL: dict = {}
# Adreces generades en cada idioma nou, per al seu sitemap (render_page les apunta).
RENDERED: dict = {code: set() for code in EXTRA}


POLLS_PREFIX = _x.POLLS_PREFIX
PYCAT = _x.PYCAT

# Proves locals (26/12/2026): PB_ENABLE="abroad,countries,home,method" activa
# seccions als tres idiomes nous sense tocar `ENABLED`.
import os as _os
import re
for _sec in filter(None, (_os.environ.get("PB_ENABLE") or "").split(",")):
    ENABLED[_sec.strip()] = EXTRA


def tx(d):
    """{es, ca} de text -> el mateix diccionari amb fr, en i it (de PYCAT). El que
    no hi es queda apuntat a MISSING i, mentrestant, en castella."""
    if not isinstance(d, dict) or not isinstance(d.get("ca"), str):
        return d
    if d["ca"].startswith(("/", "http", "dades/")):     # adreces: es queden com son
        return d
    tr = PYCAT.get(d["ca"])
    for i, lg in enumerate(EXTRA):
        if lg not in d:
            if tr:
                d[lg] = tr[i]
            else:
                MISSING.add((d["ca"][:70], lg))
                MISSING_FULL[d["ca"]] = d.get("es") or ""
                d[lg] = d.get("es") or d["ca"]
    return d


def tr2(es: bool, es_text, ca_text):
    """Substitut de `es_text if es else ca_text` a les pagines d'Espanya: en fr, en i
    it busca el text catala a PYCAT (si no hi es, queda a MISSING i surt en castella)."""
    if es:
        return es_text
    lang = CURRENT.get()
    if lang not in EXTRA or not isinstance(ca_text, str):
        return ca_text
    return tx({"es": es_text, "ca": ca_text})[lang]


def tr3(es: bool, es_text, ca_text, **extra):
    """Com tr2, per a textos amb variables: les traduccions van com a fr=, en=, it=."""
    if es:
        return es_text
    lang = CURRENT.get()
    if lang in EXTRA:
        if lang in extra:
            return extra[lang]
        MISSING.add((str(ca_text)[:70], lang))
        MISSING_FULL[str(ca_text)] = str(es_text)
        return es_text
    return ca_text


def pair(t, es: bool):
    """Substitut de `t[0 if es else 1]` per a una parella (castella, catala)."""
    return tr2(es, t[0], t[1])


def fill_constants(ns: dict) -> None:
    """Fase 4: completa amb fr, en i it (PYCAT) els textos {es, ca} de les taules en
    majuscules d'un modul (`i18n.fill_constants(globals())` al final del modul).
    Les taules d'adreces (SLUG, URL, PAGES, PATHS) no es toquen."""
    for k, v in list(ns.items()):
        if k.isupper() and isinstance(v, (dict, list)) and not re.search(r"SLUG|URL|PAGE|PATH", k):
            fill(v)


def fill(obj, _seen=None):
    """Recorre les dades d'una pagina i completa amb tx() cada {es, ca} de text."""
    _seen = _seen if _seen is not None else set()
    if id(obj) in _seen:
        return obj
    if isinstance(obj, dict):
        _seen.add(id(obj))
        if isinstance(obj.get("es"), str) and isinstance(obj.get("ca"), str):
            tx(obj)
        # Parelles `x_es`/`x_ca` (notes de chambers.yaml, noms de coalicions...).
        for k in [k for k in obj if isinstance(k, str) and k.endswith("_ca")]:
            base = k[:-3]
            if isinstance(obj[k], str) and isinstance(obj.get(base + "_es"), str) and base + "_fr" not in obj:
                n = tx({"es": obj[base + "_es"], "ca": obj[k]})
                for lg in EXTRA:
                    obj[base + "_" + lg] = n[lg]
        for v in obj.values():
            if isinstance(v, (dict, list, tuple)):
                fill(v, _seen)
    elif isinstance(obj, (list, tuple)):
        _seen.add(id(obj))
        for v in obj:
            if isinstance(v, (dict, list, tuple)):
                fill(v, _seen)
    return obj


def abroad_langs(election: dict) -> tuple:
    """Idiomes d'una pagina d'enquestes d'arreu: els de sempre i els nous activats,
    si el pais te nom traduit. Les d'Espanya (parent: spain) son de la fase 4."""
    if election.get("parent") == "spain":
        return LANGS
    return LANGS + tuple(lg for lg in ENABLED.get("abroad", ()) if has_country(election, lg))


def country(election: dict, lang: str) -> tuple:
    """(nom, on) d'un pais o territori de les enquestes d'arreu en un idioma nou."""
    eid = election.get("id") or election.get("_id")
    names = _x.COUNTRIES.get(eid, {})
    if lang in names:
        return names[lang]
    pub = election.get("pub") or {}
    return (pub.get("name_es", ""), "")


def has_country(election: dict, lang: str) -> bool:
    return lang in _x.COUNTRIES.get(election.get("id") or election.get("_id"), {})


def langs_for(section: str) -> tuple:
    """Idiomes en que es genera una seccio: els dos de sempre i els nous activats."""
    return LANGS + tuple(ENABLED.get(section, ()))


def link(key: str, lang: str) -> str:
    """Enllac relatiu a una seccio ("fr/methodologie/"). Si la seccio encara no es
    publica en aquest idioma, l'enllac porta a la versio en castella: millor una
    pagina en un altre idioma que una adreca que no existeix."""
    if lang in EXTRA and lang not in ENABLED.get(key, ()):
        lang = "es"
    return f"{lang}/" if key == "home" else f"{lang}/{page_for(key, lang)}/"


def num(v, digits: int = 1, lang: str | None = None) -> str:
    """Xifra amb la coma o el punt de cada idioma (l'angles fa servir el punt)."""
    if v is None:
        return "—"
    s = f"{v:.{digits}f}"
    return s if (lang or CURRENT.get()) == "en" else s.replace(".", ",")


def thousands_sep(lang: str | None = None) -> str:
    lang = lang or CURRENT.get()
    return {"en": ",", "fr": "\u202f"}.get(lang, ".")


_MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def date(d, lang: str | None = None) -> str:
    """Data curta: 25/12/2026, i en angles 25 Dec 2026 (el 12/25 dels EUA confon)."""
    lang = lang or CURRENT.get()
    if lang == "en":
        return f"{d.day} {_MONTHS_EN[d.month - 1]} {d.year}"
    return d.strftime("%d/%m/%Y")


def pick(**kw) -> str:
    """El text de l'idioma de la pagina que s'esta generant (CURRENT)."""
    lang = CURRENT.get()
    if lang in kw:
        return kw[lang]
    if lang in EXTRA:
        MISSING.add((kw.get("ca", "")[:60], lang))
        MISSING_FULL[kw.get("ca", "")] = kw.get("es", "")
    return kw.get("es", "")


_ART_IT = {"il ": "l ", "lo ": "llo ", "la ": "lla ", "l'": "ll'", "i ": "i ", "gli ": "gli ", "le ": "lle "}
_PREP_IT = {"a": "a", "di": "de", "da": "da", "in": "ne", "su": "su"}


def contract(text: str, lang: str | None = None) -> str:
    """Preposicio + article en frances i italia: "lors de le premier tour" ->
    "lors du premier tour", "a il primo turno" -> "al primo turno"."""
    lang = lang or CURRENT.get()
    if lang == "fr":
        for a, b in (("de le ", "du "), ("de les ", "des "), ("à le ", "au "), ("à les ", "aux ")):
            text = re.sub(r"\b" + a, b, text)
    elif lang == "it":
        for p, stem in _PREP_IT.items():
            for art, tail in _ART_IT.items():
                joined = stem + (tail if not (stem == "a" and tail == "i ") else "i ")
                if art in ("i ", "gli "):
                    joined = {"a": "a", "de": "de", "da": "da", "ne": "ne", "su": "su"}[stem] + art
                text = re.sub(r"(?<![\w'])" + p + " " + re.escape(art), joined, text)
    return text


def t(key: str, lang: str) -> str:
    entry = T.get(key)
    if not entry:
        return key
    if lang in EXTRA and lang not in entry:
        MISSING.add((key, lang))
    return entry.get(lang) or entry.get("es") or key


def path_for(level: str, lang: str) -> str:
    return PATHS.get(lang, PATHS["es"]).get(level, level)


def page_for(key: str, lang: str) -> str:
    return PAGES.get(key, {}).get(lang) or PAGES.get(key, {}).get("es") or key


def page_url(key: str, lang: str) -> str:
    return f"/{lang}/{page_for(key, lang)}/"

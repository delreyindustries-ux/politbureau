"""Les pagines que no son fitxes de territori: portada, mapa, legals i sitemap."""
from __future__ import annotations

import datetime as dt
import gzip
import html
import json
import math
import re
import shutil
from pathlib import Path

import yaml

from .. import parties, veda
from ..ingest.runner import load_config as load_sources
from ..geo import fetch as geo
from . import i18n
from .build import (DIST, ELECTION, ROOT, WEB, BASELINE_YEAR, simulator_for, url_slug,
                    thousands)
from .render import render_page, visible, write

LEGAL = {
    "aviso-legal": {
        "es": ("Aviso legal", """
<h2>Titular</h2>
<p>Este sitio web es titularidad de <b>{owner}</b>. Contacto: <b>{email}</b>.</p>
<p>De acuerdo con el artículo 10 de la Ley 34/2002, de servicios de la sociedad de la
información y de comercio electrónico, se hacen constar estos datos por tratarse de
un sitio que obtiene ingresos por publicidad.</p>

<h2>Qué es este sitio</h2>
<p>Publicamos dos cosas claramente separadas y nunca mezcladas:</p>
<ul>
<li><b>Resultados electorales reales</b>: el escrutinio oficial publicado por el
Ministerio del Interior. Son datos verificados.</li>
<li><b>Estimación de voto</b>: un modelo propio que parte de esos resultados y les
aplica el desplazamiento de voto que indican las encuestas publicadas.
<b>No es una encuesta ni una predicción</b>, y no existen encuestas municipales.</li>
</ul>
<p>La metodología está publicada íntegra y cualquiera puede comprobar el cálculo.</p>

<h2>Origen de los datos y condiciones de reutilización</h2>
<p>Los resultados electorales proceden del portal Infoelectoral del Ministerio del
Interior. Sus condiciones generales de reutilización permiten expresamente el uso
comercial, con la obligación de citar la fuente y no desnaturalizar la información.
Ambas se cumplen: la fuente se cita en cada página y los datos se publican sin alterar.</p>
<p>La cartografía procede del Instituto Geográfico Nacional, con licencia CC BY 4.0.</p>
<p>Los datos de encuestas se recopilan de los artículos de Wikipedia, disponibles bajo
licencia CC BY-SA 4.0. Los datos de las encuestas son hechos y sus fichas técnicas se
citan individualmente.</p>

<h2>Responsabilidad</h2>
<p>La estimación de voto es un modelo estadístico y puede equivocarse. No debe usarse
como base para ninguna decisión que dependa de conocer un resultado electoral futuro.
El titular no responde de las decisiones que terceros tomen a partir de ella.</p>
"""),
        "ca": ("Avís legal", """
<h2>Titular</h2>
<p>El titular d'aquest lloc web és <b>{owner}</b>. Contacte: <b>{email}</b>.</p>
<p>D'acord amb l'article 10 de la Llei 34/2002, de serveis de la societat de la
informació i de comerç electrònic, es fan constar aquestes dades perquè es tracta
d'un lloc que obté ingressos per publicitat.</p>

<h2>Què és aquest lloc</h2>
<p>Publiquem dues coses clarament separades i mai barrejades:</p>
<ul>
<li><b>Resultats electorals reals</b>: l'escrutini oficial publicat pel Ministeri de
l'Interior. Són dades verificades.</li>
<li><b>Estimació de vot</b>: un model propi que parteix d'aquests resultats i hi aplica
el desplaçament de vot que indiquen les enquestes publicades.
<b>No és una enquesta ni una predicció</b>, i no existeixen enquestes municipals.</li>
</ul>
<p>La metodologia està publicada sencera i qualsevol pot comprovar-ne el càlcul.</p>

<h2>Origen de les dades i condicions de reutilització</h2>
<p>Els resultats electorals provenen del portal Infoelectoral del Ministeri de
l'Interior. Les seves condicions generals de reutilització permeten expressament l'ús
comercial, amb l'obligació de citar la font i no desnaturalitzar la informació.
Totes dues es compleixen: la font se cita a cada pàgina i les dades es publiquen
sense alterar.</p>
<p>La cartografia prové de l'Institut Geogràfic Nacional, amb llicència CC BY 4.0.</p>
<p>Les dades d'enquestes es recullen dels articles de Wikipedia, disponibles amb
llicència CC BY-SA 4.0. Les dades de les enquestes són fets i les seves fitxes
tècniques se citen individualment.</p>

<h2>Responsabilitat</h2>
<p>L'estimació de vot és un model estadístic i es pot equivocar. No s'ha de fer servir
com a base de cap decisió que depengui de conèixer un resultat electoral futur.
El titular no respon de les decisions que tercers hi puguin basar.</p>
"""),
    },
    "privacidad": {
        "es": ("Política de privacidad", """
<h2>Qué datos tratamos</h2>
<p>Este sitio <b>no tiene registro de usuarios, ni formularios, ni recoge datos
personales por sí mismo</b>. No hay base de datos de visitantes.</p>

<h2>Publicidad de terceros</h2>
<p>El sitio se financia con publicidad de Google AdSense. Si aceptas las cookies,
Google puede usar cookies e identificadores para mostrar anuncios y medir su
rendimiento, y puede tratar datos como tu dirección IP, el navegador y las páginas
visitadas. Google actúa como responsable independiente de ese tratamiento.</p>
<p>Puedes consultar cómo trata Google esos datos en
<a href="https://policies.google.com/technologies/partner-sites" rel="nofollow noopener"
target="_blank">policies.google.com/technologies/partner-sites</a> y configurar tus
preferencias en <a href="https://adssettings.google.com" rel="nofollow noopener"
target="_blank">adssettings.google.com</a>.</p>

<h2>Mapa de la ciudad</h2>
<p>En la ficha de cada municipio, el botón «Mostrar el mapa de la ciudad» carga los
calles de <a href="https://openfreemap.org" rel="nofollow noopener" target="_blank">OpenFreeMap</a>
(datos de OpenStreetMap) y la librería MapLibre desde
<a href="https://unpkg.com" rel="nofollow noopener" target="_blank">unpkg.com</a>.
<b>Solo si lo pulsas</b>, tu navegador se conecta a esos dos servidores, que reciben
tu dirección IP como cualquier servidor web. No se usan cookies. Si no lo pulsas,
el mapa de secciones se dibuja sin ninguna conexión externa.</p>

<h2>Si rechazas</h2>
<p>Si rechazas las cookies, <b>no se carga ningún script de Google</b> y el sitio
funciona con normalidad. Tu decisión se guarda en el almacenamiento local de tu
navegador, que no se envía a ningún servidor y puedes borrar cuando quieras.</p>

<h2>Tus derechos</h2>
<p>Puedes ejercer los derechos de acceso, rectificación, supresión, oposición,
limitación y portabilidad escribiendo a <b>{email}</b>. También puedes reclamar ante
la Agencia Española de Protección de Datos (<a href="https://www.aepd.es"
rel="nofollow noopener" target="_blank">aepd.es</a>).</p>
"""),
        "ca": ("Política de privadesa", """
<h2>Quines dades tractem</h2>
<p>Aquest lloc <b>no té registre d'usuaris, ni formularis, ni recull dades personals
per si mateix</b>. No hi ha cap base de dades de visitants.</p>

<h2>Publicitat de tercers</h2>
<p>El lloc es finança amb publicitat de Google AdSense. Si acceptes les galetes,
Google pot fer servir galetes i identificadors per mostrar anuncis i mesurar-ne el
rendiment, i pot tractar dades com la teva adreça IP, el navegador i les pàgines
visitades. Google actua com a responsable independent d'aquest tractament.</p>
<p>Pots consultar com tracta Google aquestes dades a
<a href="https://policies.google.com/technologies/partner-sites" rel="nofollow noopener"
target="_blank">policies.google.com/technologies/partner-sites</a> i configurar les
teves preferències a <a href="https://adssettings.google.com" rel="nofollow noopener"
target="_blank">adssettings.google.com</a>.</p>

<h2>Mapa de la ciutat</h2>
<p>A la fitxa de cada municipi, el botó «Mostrar el mapa de la ciutat» carrega els
carrers d'<a href="https://openfreemap.org" rel="nofollow noopener" target="_blank">OpenFreeMap</a>
(dades d'OpenStreetMap) i la llibreria MapLibre des
d'<a href="https://unpkg.com" rel="nofollow noopener" target="_blank">unpkg.com</a>.
<b>Només si el prems</b>, el teu navegador es connecta a aquests dos servidors, que
reben la teva adreça IP com qualsevol servidor web. No es fan servir galetes. Si no
el prems, el mapa de seccions es dibuixa sense cap connexió externa.</p>

<h2>Si ho rebutges</h2>
<p>Si rebutges les galetes, <b>no es carrega cap script de Google</b> i el lloc
funciona amb normalitat. La teva decisió es guarda a l'emmagatzematge local del
navegador, no s'envia a cap servidor i la pots esborrar quan vulguis.</p>

<h2>Els teus drets</h2>
<p>Pots exercir els drets d'accés, rectificació, supressió, oposició, limitació i
portabilitat escrivint a <b>{email}</b>. També pots reclamar davant l'Agència
Espanyola de Protecció de Dades (<a href="https://www.aepd.es" rel="nofollow noopener"
target="_blank">aepd.es</a>).</p>
"""),
    },
    "cookies": {
        "es": ("Política de cookies", """
<h2>Cookies que usamos</h2>
<p>Ninguna es necesaria para que el sitio funcione. Todo el contenido se ve sin
aceptar nada.</p>
<table class="results"><thead><tr><th>Tipo</th><th>Quién</th><th>Para qué</th></tr></thead>
<tbody>
<tr><td>Publicidad</td><td>Google AdSense</td>
    <td>Mostrar anuncios y medir su rendimiento. En la Unión Europea, el Espacio
        Económico Europeo, el Reino Unido y Suiza, Google te pide permiso antes con su
        propio aviso de consentimiento (una plataforma certificada por el marco TCF de
        IAB Europe) y solo usa cookies para los fines que aceptes. Para mostrarte ese
        aviso, tu navegador descarga el código de Google, que recibe tu dirección IP.</td></tr>
<tr><td>Consentimiento</td><td>Google</td>
    <td>Guardar la decisión que tomas en el aviso, para no volver a preguntártela en
        cada página.</td></tr>
</tbody></table>

<h2>Cómo cambiar tu decisión</h2>
<p><button type="button" onclick="pbPrivacyChoices()" class="btn">Volver a decidir</button></p>
<p>También tienes el enlace «Configurar cookies» al pie de todas las páginas, y puedes
borrar las cookies del sitio desde la configuración de tu navegador.</p>
"""),
        "ca": ("Política de galetes", """
<h2>Galetes que fem servir</h2>
<p>Cap no és necessària perquè el lloc funcioni. Tot el contingut es veu sense
acceptar res.</p>
<table class="results"><thead><tr><th>Tipus</th><th>Qui</th><th>Per a què</th></tr></thead>
<tbody>
<tr><td>Publicitat</td><td>Google AdSense</td>
    <td>Mostrar anuncis i mesurar-ne el rendiment. A la Unió Europea, l'Espai Econòmic
        Europeu, el Regne Unit i Suïssa, Google et demana permís abans amb el seu propi
        avís de consentiment (una plataforma certificada pel marc TCF d'IAB Europe) i
        només fa servir galetes per a les finalitats que acceptis. Per mostrar-te aquest
        avís, el navegador baixa el codi de Google, que rep la teva adreça IP.</td></tr>
<tr><td>Consentiment</td><td>Google</td>
    <td>Guardar la decisió que prens a l'avís, per no tornar-te-la a preguntar a cada
        pàgina.</td></tr>
</tbody></table>

<h2>Com canviar la teva decisió</h2>
<p><button type="button" onclick="pbPrivacyChoices()" class="btn">Tornar a decidir</button></p>
<p>També tens l'enllaç «Configurar galetes» al peu de totes les pàgines, i pots
esborrar les galetes del lloc des de la configuració del navegador.</p>
"""),
    },
}


# Frances, angles i italia (fase 3): traduccions a legal_x.py.
from .legal_x import LEGAL_X
for _slug, _tr in LEGAL_X.items():
    LEGAL[_slug].update(_tr)

# La clau d'i18n.PAGES que correspon a cada document legal.
LEGAL_KEY = {"aviso-legal": "legal", "privacidad": "privacy", "cookies": "cookies"}


def legal_pages(env, cfg):
    site = cfg["site"]
    for slug, langs in LEGAL.items():
        key = LEGAL_KEY[slug]
        for lang in i18n.langs_for(key):
            title, body = langs[lang]
            canonical = i18n.page_url(key, lang)
            html = render_page(
                env, cfg, "page.html.j2", lang, canonical,
                {lg: i18n.page_url(key, lg) for lg in i18n.langs_for(key)},
                f"{title} · {site['name']}", title,
                heading=title,
                body=body.format(owner=site.get("owner", ""), email=site.get("email", ""),
                                 es_url="../../" + i18n.link(key, "es")))
            write(DIST / canonical.strip("/") / "index.html", html)


def _switcher(tab, lang):
    """Selector Generals · Municipals · Autonomiques de dalt de les pestanyes (05/12/2026)."""
    from . import tipus
    return tipus.switcher(tab, "general", lang)


def participation_page(env, cfg, urls):
    """Participacio als 500 municipis de tradicio progressista (nit del 29N)."""
    from .. import participation
    rows = participation.load()
    if not rows:
        return 0
    live = participation.live()
    munis = live.get("munis") or {}
    provs = geo.names("ES", "province")
    ref = participation.reference()
    stages = {"14h": ("avance de las 14:00", "avanç de les 14:00"),
              "18h": ("avance de las 18:00", "avanç de les 18:00"),
              "final": ("escrutinio", "escrutini")}

    def fmt_pct(v):
        return "—" if v is None else f"{v:.1f}".replace(".", ",") + " %"

    def fmt_diff(v):
        return ("+" if v >= 0 else "−") + f"{abs(v):.1f}".replace(".", ",")

    def group_now(key):
        """Participacio conjunta dels 500 amb les dades de la nit (ponderada pel cens)."""
        pairs = [((munis.get(r["code"]) or {}).get(key), r["census_2026"] or 0) for r in rows]
        pairs = [(v, w) for v, w in pairs if v is not None and w]
        if not pairs:
            return None
        return round(sum(v * w for v, w in pairs) / sum(w for _, w in pairs), 2)

    c23 = sum(r["c23"] or 0 for r in rows)
    before500 = {k: round(sum(r[f"v23_{s}"] or 0 for r in rows) * 100.0 / c23, 2)
                 for k, s in (("t14", "14"), ("t18", "18"), ("final", "final"))}
    cut = min(r["left_avg"] for r in rows)
    n = 0
    for lang in i18n.langs_for("participation"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("participation", lang)
        view = [{**r, "url": (urls.get(("municipality", r["code"])) or {}).get(lang),
                 "province_name": provs.get(r["province"], r["province"]),
                 "now": munis.get(r["code"]) or {}} for r in rows]
        summary = [
            {"label": (i18n.tr3(lang == "es", f"Los {len(rows)} municipios", f"Els {len(rows)} municipis",
 fr=f"Les {len(rows)} communes",
 en=f"The {len(rows)} municipalities",
 it=f"I {len(rows)} comuni")),
             "before": before500, "now": {k: group_now(k) for k in ("t14", "t18", "final")}},
            {"label": i18n.tr2(lang == "es", "Toda España", "Tot Espanya"),
             "before": {k: ref.get(k) for k in ("t14", "t18", "final")},
             "now": {k: (live.get("national") or {}).get(k) for k in ("t14", "t18", "final")}},
        ]
        stage = i18n.pair(stages.get(live.get("stage"), ("", "")), lang == "es")
        # L'hora de la darrera dada, llegible (al fitxer va en ISO 8601).
        upd = live.get("updated")
        try:
            import datetime as _dt
            upd = _dt.datetime.fromisoformat(upd).strftime("%d/%m/%Y %H:%M") if upd else upd
        except (TypeError, ValueError):
            pass
        html = render_page(
            env, cfg, "participation.html.j2", lang, canonical,
            {lg: i18n.page_url("participation", lg) for lg in i18n.langs_for("participation")},
            (i18n.tr2(lang == "es", "Participación en los feudos progresistas · 29N", "Participació als feus progressistes · 29N")),
            (i18n.tr3(lang == "es", f"Participación en los {len(rows)} municipios con más voto de izquierda de "
             "las últimas generales, hora a hora el 29N y comparada con 2023.", f"Participació als {len(rows)} municipis amb més vot d'esquerres de les darreres "
             "generals, hora a hora el 29N i comparada amb el 2023.",
 fr=f"Participation dans les {len(rows)} communes qui votent le plus à gauche aux dernières législatives, heure par heure le 29N et comparée à 2023.",
 en=f"Turnout in the {len(rows)} municipalities with the highest left-wing vote at the last general election, hour by hour on 29N and compared with 2023.",
 it=f"Affluenza nei {len(rows)} comuni con più voto a sinistra alle ultime politiche, ora per ora il 29N e confrontata con il 2023.")),
            rows=view, summary=summary, cut=cut, pct=fmt_pct, diff=fmt_diff,
            sw=_switcher("participation", lang),
            live={**live, "stage_label": stage, "updated": upd,
                  "missing": sum(1 for r in rows if r["code"] not in munis) if munis else 0})
        write(DIST / canonical.strip("/") / "index.html", html)
        n += 1
    return len(rows)


def strongholds_page(env, cfg, urls):
    """La llista dels 500 feus progressistes, amb el vot a l'esquerra de cada eleccio."""
    from .. import participation
    rows = participation.load()
    if not rows:
        return 0
    provs = geo.names("ES", "province")

    def fmt_pct(v):
        return "—" if v is None else f"{v:.1f}".replace(".", ",") + " %"

    for lang in i18n.langs_for("strongholds"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("strongholds", lang)
        view = [{**r, "url": (urls.get(("municipality", r["code"])) or {}).get(lang),
                 "province_name": provs.get(r["province"], r["province"])} for r in rows]
        html = render_page(
            env, cfg, "strongholds.html.j2", lang, canonical,
            {lg: i18n.page_url("strongholds", lg) for lg in i18n.langs_for("strongholds")},
            (i18n.tr3(lang == "es", f"Los {len(rows)} feudos progresistas de España", f"Els {len(rows)} feus progressistes d'Espanya",
 fr=f"Les {len(rows)} bastions progressistes d'Espagne",
 en=f"Spain's {len(rows)} progressive strongholds",
 it=f"Le {len(rows)} roccaforti progressiste della Spagna")),
            (i18n.tr3(lang == "es", f"Los {len(rows)} municipios con más voto a la izquierda en las generales de 2016, "
             "2019 y 2023, con su porcentaje en cada elección.", f"Els {len(rows)} municipis amb més vot a l'esquerra a les generals del 2016, "
             "2019 i 2023, amb el seu percentatge a cada elecció.",
 fr=f"Les {len(rows)} communes qui votent le plus à gauche aux législatives de 2016, 2019 et 2023, avec leur pourcentage à chaque élection.",
 en=f"The {len(rows)} municipalities with the highest left-wing vote at the 2016, 2019 and 2023 general elections, with their share at each election.",
 it=f"I {len(rows)} comuni con più voto a sinistra alle politiche del 2016, del 2019 e del 2023, con la loro percentuale a ogni elezione.")),
            rows=view, pct=fmt_pct, cut=min(r["left_avg"] for r in rows), sw=_switcher("strongholds", lang),
            total_census=sum(int(r["census_2026"] or 0) for r in rows))
        write(DIST / canonical.strip("/") / "index.html", html)
    return len(rows)


def senate_page(env, cfg, urls, view):
    """El Senat del 29N: qui guanyaria cada escó amb l'estimacio d'avui (09/11/2026)."""
    if not view:
        return 0
    # Qui seu a cada escó (19/11/2026): el mateix clic que al Congrés.
    from . import people as peoplelib
    off = view.get("official")
    try:
        # Amb el resultat oficial no hi ha noms d'electes (el Ministeri dona escons
        # per candidatura): no es fan fitxes fins que hi hagi la llista d'electes.
        people_url = {} if off else peoplelib.write(DIST, peoplelib.senate(view, urls), stem="senadors-2026")
    except Exception as exc:                          # noqa: BLE001
        print(f"      avis: fitxes dels senadors no generades ({type(exc).__name__}: {exc})")
        people_url = {}
    for lang in i18n.langs_for("senate"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("senate", lang)
        consts = [{**c, "url": (urls.get(("province", c["province"])) or {}).get(lang)}
                  for c in view["constituencies"]]
        lead = view["rows"][0]
        html = render_page(
            env, cfg, "senate.html.j2", lang, canonical,
            {lg: i18n.page_url("senate", lg) for lg in i18n.langs_for("senate")},
            ((i18n.tr2(lang == "es", "El Senado el 29N: resultado", "El Senat el 29N: resultat")) if off else
             (i18n.tr2(lang == "es", "El Senado el 29N: quién ganaría cada escaño", "El Senat el 29N: qui guanyaria cada escó"))),
            ((i18n.tr3(lang == "es", f"Resultado provisional de los {view['elected']} senadores elegidos el 29 de noviembre, "
              f"circunscripción a circunscripción: {lead['name']} {lead['now']}.", f"Resultat provisional dels {view['elected']} senadors escollits el 29 de novembre, "
              f"circumscripció a circumscripció: {lead['name']} {lead['now']}.",
 fr=f"Résultat provisoire des {view['elected']} sénateurs élus le 29 novembre, circonscription par circonscription : {lead['name']} {lead['now']}.",
 en=f"Provisional result for the {view['elected']} senators elected on 29 November, constituency by constituency: {lead['name']} {lead['now']}.",
 it=f"Risultato provvisorio dei {view['elected']} senatori eletti il 29 novembre, circoscrizione per circoscrizione: {lead['name']} {lead['now']}.")) if off else
             (i18n.tr3(lang == "es", f"Estimación de los {view['elected']} senadores que se eligen el 29 de noviembre, "
              f"provincia a provincia y con nombres: {lead['name']} {lead['now']}.", f"Estimació dels {view['elected']} senadors que s'escullen el 29 de novembre, "
              f"província a província i amb noms: {lead['name']} {lead['now']}.",
 fr=f"Estimation des {view['elected']} sénateurs élus le 29 novembre, province par province et avec les noms : {lead['name']} {lead['now']}.",
 en=f"Estimate of the {view['elected']} senators elected on 29 November, province by province and with names: {lead['name']} {lead['now']}.",
 it=f"Stima dei {view['elected']} senatori che si eleggono il 29 novembre, provincia per provincia e con i nomi: {lead['name']} {lead['now']}."))),
            v=view, consts=consts, people_url=people_url.get(lang, ""))
        write(DIST / canonical.strip("/") / "index.html", html)
    return len(view["constituencies"])


_DIM_TITLES = {
    "size": {"es": "Por tamaño del municipio (habitantes)", "ca": "Per mida del municipi (habitants)"},
    "renda": {"es": "Por renta neta por persona", "ca": "Per renda neta per persona"},
    "edat": {"es": "Por edad media", "ca": "Per edat mitjana"},
    "estr": {"es": "Por porcentaje de población extranjera", "ca": "Per percentatge de població estrangera"},
    "atur": {"es": "Por paro registrado (sobre la población de 18 a 64 años)",
             "ca": "Per atur registrat (sobre la població de 18 a 64 anys)"},
}


def conversation_page(env, cfg, conn):
    """Termometre de conversa (20/11/2026): atencio a xarxes, premsa i Viquipedia
    de cada partit, al costat del vot de les enquestes. No entra a la mitjana."""
    from .. import conversa
    vote = dict(conn.execute(
        "SELECT party, share FROM aggregate WHERE election_id = ? AND scope_code = ''",
        (ELECTION,)).fetchall())
    s = conversa.summary(vote)
    if not s:
        return 0
    for r in s["rows"]:
        meta = parties.meta(r["code"], "ES", ELECTION)
        r["name"], r["color"] = meta["name"], meta["color"]
        pts = [(i, v) for i, v in enumerate(s["spark"].get(r["code"]) or []) if v is not None]
        top = max((v for row in s["spark"].values() for v in row if v is not None), default=0) or 1
        if len(pts) > 1:
            n = len(s["spark"][r["code"]]) - 1 or 1
            r["path"] = "M" + " L".join(f"{120 * i / n:.1f},{26 - 24 * v / top:.1f}" for i, v in pts)
    for lang in i18n.langs_for("conversation"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("conversation", lang)
        html = render_page(
            env, cfg, "conversa.html.j2", lang, canonical,
            {lg: i18n.page_url("conversation", lg) for lg in i18n.langs_for("conversation")},
            (i18n.tr2(lang == "es", "Termómetro de conversación: quién ocupa la conversación y quién tiene los votos", "Termòmetre de conversa: qui ocupa la conversa i qui té els vots")),
            (i18n.tr2(lang == "es", "Cuánto se habla de cada partido y de su líder en Bluesky, en la prensa y en Wikipedia, "
             "comparado con su voto en las encuestas.", "Quant es parla de cada partit i del seu líder a Bluesky, a la premsa i a la Viquipèdia, "
             "comparat amb el seu vot a les enquestes.")),
            s=s, fdate=_fdate)
        write(DIST / canonical.strip("/") / "index.html", html)
    return len(s["rows"])


def groups_page(env, cfg):
    """Com vota cada col·lectiu (20/11/2026): microdades del CIS (collectius.py)."""
    from .. import collectius
    d = collectius.load()
    if not d.get("dims"):
        return 0
    cols = []
    for p in d["parties"]:
        if p["code"] == "OTHER":
            cols.append({"code": "OTHER", "name": {"ca": "Altres", "es": "Otros"}, "color": "#9e9e9e"})
        else:
            meta = parties.meta(p["code"], "ES", ELECTION)
            name = p["cis"] if p["code"] == "SUMAR" else meta["name"]
            cols.append({"code": p["code"], "name": {"ca": name, "es": name}, "color": meta["color"]})
    months = sorted(s["month"] for s in d["studies"] if s.get("month"))
    for lang in i18n.langs_for("groups"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("groups", lang)
        html = render_page(
            env, cfg, "groups.html.j2", lang, canonical,
            {lg: i18n.page_url("groups", lg) for lg in i18n.langs_for("groups")},
            (i18n.tr2(lang == "es", "Cómo vota cada colectivo: sexo, edad, origen, profesión, clase y religión", "Com vota cada col·lectiu: sexe, edat, origen, professió, classe i religió")),
            (i18n.tr2(lang == "es", "El voto de cada grupo de la sociedad según las entrevistas del CIS: mujeres y hombres, "
             "jóvenes y mayores, nacidos fuera, profesiones, clase social, ingresos y religión.", "El vot de cada grup de la societat segons les entrevistes del CIS: dones i homes, "
             "joves i grans, nascuts fora, professions, classe social, ingressos i religió.")),
            d=d, cols=cols, months=months, fdate=_fdate)
        write(DIST / canonical.strip("/") / "index.html", html)
    return len(d["dims"])


def society_page(env, cfg, conn):
    """Com vota cada tipus de municipi (09/11/2026): mida, renda, edat, estrangers i atur."""
    from .. import social as sociallib
    if not sociallib.load():
        return 0
    g = sociallib.groups(conn, parties_n=4)
    if not g["dims"]:
        return 0
    meta = {p: parties.meta(p, "ES", ELECTION) for p in g["parties"]}
    soc = sociallib.load()
    month = next((d.get("mes_atur") for d in soc.values() if d.get("mes_atur")), None)
    year = next((int(d["any"]) for d in soc.values() if d.get("any")), None)

    def th(v):
        return f"{int(round(v)):,}".replace(",", ".")

    def label(dim, b, lang):
        if dim == "size":
            if b["hi"] >= 10 ** 9:
                return (i18n.tr2(lang == "es", "más de ", "més de ")) + th(b["lo"])
            if b["lo"] == 0:
                return (i18n.tr2(lang == "es", "menos de ", "menys de ")) + th(b["hi"])
            return f"{th(b['lo'])}–{th(b['hi'])}"
        if dim == "renda":
            return f"{th(b['lo'])}–{th(b['hi'])} €"
        if dim == "edat":
            return f"{b['lo']:.1f}–{b['hi']:.1f}".replace(".", ",") + (i18n.tr2(lang == "es", " años", " anys"))
        return f"{b['lo']:.1f}–{b['hi']:.1f} %".replace(".", ",")

    for lang in i18n.langs_for("society"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("society", lang)
        dims = []
        for dim, bins in g["dims"].items():
            rows = []
            for b in bins:
                other_now = 100 - sum(b["now"].values())
                other_before = 100 - sum(b["before"].values())
                rows.append({"label": label(dim, b, lang), "n": b["n"], "votes": b["votes"],
                             "cells": [{"now": b["now"][p], "d": b["now"][p] - b["before"][p]}
                                       for p in g["parties"]]
                             + [{"now": other_now, "d": other_now - other_before}]})
            dims.append({"key": dim, "title": _DIM_TITLES[dim][lang], "rows": rows,
                         "quintiles": dim != "size"})
        html = render_page(
            env, cfg, "society.html.j2", lang, canonical,
            {lg: i18n.page_url("society", lg) for lg in i18n.langs_for("society")},
            (i18n.tr2(lang == "es", "Cómo vota cada tipo de municipio", "Com vota cada tipus de municipi")),
            (i18n.tr2(lang == "es", "Estimación de voto para el 29N y voto real de 2023 según el tamaño, la renta, la edad, "
             "la población extranjera y el paro de cada municipio.", "Estimació de vot per al 29N i vot real del 2023 segons la mida, la renda, l'edat, "
             "la població estrangera i l'atur de cada municipi.")),
            dims=dims, parties=[meta[p] for p in g["parties"]],
            month=sociallib.month_label(month, lang), year=year)
        write(DIST / canonical.strip("/") / "index.html", html)
    return len(g["dims"])


# Registre public de decisions de metode (pla de ruta, fase 1: metode public).
# Cada canvi que mou la mitjana o l'estimacio, amb la data. Fonts: els
# comentaris de config/sources.yaml i build.py, on cada regla porta la seva.
METHOD_LOG = [
    ("2026-10-03", "Més per Mallorca, Més per Menorca y Chunta Aragonesista se cuentan dentro de Sumar, como en 2023.",
     "Més per Mallorca, Més per Menorca i Chunta Aragonesista es compten dins de Sumar, com el 2023."),
    ("2026-10-03", "Aliança Catalana sale de la media: no se presenta a las generales.",
     "Aliança Catalana surt de la mitjana: no es presenta a les generals."),
    ("2026-10-05", "Veda electoral: del 24/11 a las 00:00 al 29/11 a las 20:00 no entra ninguna encuesta nueva.",
     "Veda electoral: del 24/11 a les 00:00 al 29/11 a les 20:00 no hi entra cap enquesta nova."),
    ("2026-10-07", "Podemos pasa a contarse dentro del Frente Amplio.",
     "Podemos passa a comptar-se dins del Frente Amplio."),
    ("2026-10-12", "La CUP sale de la estimación: no se presenta a las generales.",
     "La CUP surt de l'estimació: no es presenta a les generals."),
    ("2026-10-13", "Podemos vuelve a contarse por separado y no se presenta en Cataluña; UPN y PP van juntos en Navarra.",
     "Podemos torna a comptar-se per separat i no es presenta a Catalunya; UPN i PP van junts a Navarra."),
    ("2026-10-14", "Las encuestas del CIS cuentan 10 veces más (decisión editorial). UPL no se presenta en León.",
     "Les enquestes del CIS compten 10 vegades més (decisió editorial). UPL no es presenta a Lleó."),
    ("2026-10-06", "Listas únicas a la izquierda del PSOE en Canarias, Aragón y la Comunidad Valenciana: sus votos se suman.",
     "Llistes úniques a l'esquerra del PSOE a Canàries, l'Aragó i el País Valencià: els seus vots se sumen."),
    ("2026-10-16", "Aragón sale de la lista única: Podemos se presenta por separado.",
     "L'Aragó surt de la llista única: Podemos s'hi presenta per separat."),
    ("2026-10-17", "Recortes Cero va dentro del Frente Amplio en toda España.",
     "Recortes Cero va dins del Frente Amplio a tot Espanya."),
    ("2026-10-18", "Primero Canarias, escindido de Nueva Canarias, va con CC: la mitad del voto de NC en 2023 pasa a CC.",
     "Primero Canarias, escindit de Nueva Canarias, va amb CC: la meitat del vot de NC del 2023 passa a CC."),
    ("2026-10-19", "De cada instituto cuenta solo su encuesta más reciente.",
     "De cada institut només compta la seva enquesta més recent."),
    ("2026-10-21", "CHA-Frente Amplio no se presenta al Congreso por Teruel; su voto se asigna al PSOE.",
     "CHA-Frente Amplio no es presenta al Congrés per Terol; el seu vot s'assigna al PSOE."),
    ("2026-10-25", "Podemos entra en Ara Més-Front Ampli en Baleares.",
     "Podemos entra a Ara Més-Front Ampli a les Balears."),
    ("2026-11-21", "Previsión: el error de cada partido ya no es una hipótesis (0,59 × √%, medido con el error de las medias en la última elección de 26 países); se añade un error común por comunidad autónoma (0,50) y el provincial baja a 0,27, medidos con 2016-2023; los partidos regionales usan su % en su territorio; y cada simulación sortea la participación. Escenarios de participación: probabilidad de votar logística calibrada con el voto declarado de 2023, factores por comunidad e intervalo por remuestreo.",
     "Previsió: l'error de cada partit ja no és una hipòtesi (0,59 × √%, mesurat amb l'error de les mitjanes a l'última elecció de 26 països); s'hi afegeix un error comú per comunitat autònoma (0,50) i el provincial baixa a 0,27, mesurats amb 2016-2023; els partits regionals fan servir el seu % al seu territori; i cada simulació sorteja la participació. Escenaris de participació: probabilitat de votar logística calibrada amb el vot declarat del 2023, factors per comunitat i interval per remostreig."),
    ("2026-11-21", "Perfiles de votantes: para cada colectivo, sus temas, cuánto se mueve su voto y qué partidos compiten por él; para cada partido, los votantes a su alcance (segunda opción o indecisos que lo sienten cercano) y de qué hablan. Microdatos del CIS.",
     "Perfils de votants: per a cada col·lectiu, els seus temes, quant es mou el seu vot i quins partits s'hi disputen; per a cada partit, els votants a l'abast (segona opció o indecisos que el senten proper) i de què parlen. Microdades del CIS."),
    ("2026-12-26", "Las páginas de España, también en francés, inglés e italiano: la página de España, el mapa, la participación, el Senado, los bastiones, el simulador, los perfiles de votantes, los institutos, la guía del sistema electoral, los datos abiertos, las elecciones sindicales, las municipales de 2027 y el resto de secciones estatales. Las cifras y el cálculo son los mismos en los cinco idiomas. Las fichas de cada municipio y provincia, las guías de cada parlamento autonómico, los simuladores autonómicos y las encuestas autonómicas siguen, de momento, en castellano y catalán.",
     "Les pàgines d'Espanya, també en francès, anglès i italià: la pàgina d'Espanya, el mapa, la participació, el Senat, els bastions, el simulador, els perfils de votants, els instituts, la guia del sistema electoral, les dades obertes, les eleccions sindicals, les municipals del 2027 i la resta de seccions estatals. Les xifres i el càlcul són els mateixos en els cinc idiomes. Les fitxes de cada municipi i província, les guies de cada parlament autonòmic, els simuladors autonòmics i les enquestes autonòmiques continuen, de moment, en castellà i català."),
    ("2026-12-26", "Aviso legal, política de privacidad y política de cookies, también en francés, inglés e italiano. Son traducciones informativas del texto en castellano, sin cambios de contenido; si no coinciden, vale la versión en castellano.",
     "Avís legal, política de privadesa i política de galetes, també en francès, anglès i italià. Són traduccions informatives del text en castellà, sense canvis de contingut; si no coincideixen, val la versió en castellà."),
    ("2026-12-26", "La web, también en francés, inglés e italiano: el mapamundi, la lista de países, las páginas de encuestas de cada país (con sus territorios) y esta metodología. Las cifras y el cálculo son los mismos en los cinco idiomas; los nombres de países, partidos, ideologías y diputados en francés, inglés e italiano son las etiquetas de Wikidata (CC0). Las páginas de España, las regionales españolas y las páginas legales siguen, por ahora, en castellano y catalán. Arreglado también el orden de los partidos empatados en los escaños de fuera del mapa (Noruega, Islandia, Portugal), que cambiaba de una vez a otra.",
     "El web, també en francès, anglès i italià: el mapamundi, la llista de països, les pàgines d'enquestes de cada país (amb els seus territoris) i aquesta metodologia. Les xifres i el càlcul són els mateixos en els cinc idiomes; els noms de països, partits, ideologies i diputats en francès, anglès i italià són les etiquetes de Wikidata (CC0). Les pàgines d'Espanya, les regionals espanyoles i les pàgines legals continuen, de moment, en castellà i català. Arreglat també l'ordre dels partits empatats als escons de fora del mapa (Noruega, Islàndia, Portugal), que canviava d'una vegada a l'altra."),
    ("2026-12-26", "Mapas de escaños de otros países, con los mismos datos que el de España: donde la ley reparte por circunscripciones (Portugal, Polonia, Noruega, Suiza, Turquía, Finlandia, Islandia y Luxemburgo), el último escaño de cada una, quién se queda fuera más cerca y a cuántos puntos, con la escala del reparto y el gráfico de lo que le falta a cada partido para ganar o perder un escaño. Las distancias van en puntos del voto de la circunscripción, no en votos, porque solo hay porcentajes. En el Reino Unido, con un escaño por circunscripción, los más ajustados y la tabla de las 650 con el primero, el segundo y el margen. El buscador de arriba busca ahora en el país de la página: en la de un país, sus territorios, circunscripciones y elecciones regionales; en el mapamundi y en las de los países sin territorios, los países; en las de España, los municipios.",
     "Mapes d'escons d'altres països, amb les mateixes dades que el d'Espanya: on la llei reparteix per circumscripcions (Portugal, Polònia, Noruega, Suïssa, Turquia, Finlàndia, Islàndia i Luxemburg), l'últim escó de cadascuna, qui es queda fora més a prop i a quants punts, amb l'escala del repartiment i el gràfic del que li falta a cada partit per guanyar o perdre un escó. Les distàncies van en punts del vot de la circumscripció, no en vots, perquè només hi ha percentatges. Al Regne Unit, amb un escó per circumscripció, els més ajustats i la taula de les 650 amb el primer, el segon i el marge. El cercador de dalt busca ara al país de la pàgina: a la d'un país, els seus territoris, circumscripcions i eleccions regionals; al mapamundi i a les dels països sense territoris, els països; a les d'Espanya, els municipis."),
    ("2026-12-26", "Países sin encuestas: al pasar por el globo y en la lista de países sale su sistema político (república parlamentaria, monarquía absoluta, partido único...) y la ideología de quien gobierna; en los que no tienen elecciones previstas, también por qué no votan. La base es Wikidata (forma de gobierno y posición del partido del jefe de gobierno), corregida a mano donde el régimen real no coincide con el de derecho: Catar o los Emiratos salen como monarquías absolutas y los países con una junta en el poder, como gobiernos militares (decisión editorial). No sale el nombre del jefe de gobierno: el cargo de Wikidata va a menudo atrasado y, en una autocracia, el primer ministro no es quien manda. Arreglada también la cabecera, que en pantallas de unos 1.000 píxeles no cabía y desplazaba la página de lado.",
     "Països sense enquestes: en passar pel globus i a la llista de països surt el seu sistema polític (república parlamentària, monarquia absoluta, partit únic...) i la ideologia de qui governa; als que no tenen eleccions previstes, també per què no voten. La base és Wikidata (forma de govern i posició del partit del cap de govern), corregida a mà on el règim real no coincideix amb el de dret: Qatar o els Emirats surten com a monarquies absolutes i els països amb una junta al poder, com a governs militars (decisió editorial). No surt el nom del cap de govern: el càrrec de Wikidata sovint va endarrerit i, en una autocràcia, el primer ministre no és qui mana. Arreglada també la capçalera, que en pantalles d'uns 1.000 píxels no hi cabia i desplaçava la pàgina de costat."),
    ("2026-12-25", "Gráficos revisados, con ideas de otras webs de medias de encuestas (DAWUM, Europe Elects; el código es propio). En la tabla de la media, cada barra lleva encima la horquilla entre institutos y una columna nueva da el cambio de las últimas cuatro semanas (la línea del gráfico de evolución, que está suavizada). En el gráfico de evolución, el partido más cercano al cursor se destaca con su franja y sus encuestas, y los demás se apagan; cada punto es más grande cuanto mayor es la muestra, y las etiquetas desplazadas para no pisarse llevan una línea hasta su punto. En la tabla de encuestas, cada cifra se tiñe de azul si queda por encima de la media y de naranja si queda por debajo. En los duelos de segunda vuelta, la mitad está marcada. Alemania: el BSW salía dos veces porque Wikipedia lo enlaza de otra manera desde el 11 de diciembre; ahora es un solo partido.",
     "Gràfics revisats, amb idees d'altres webs de mitjanes d'enquestes (DAWUM, Europe Elects; el codi és propi). A la taula de la mitjana, cada barra porta a sobre la forquilla entre instituts i una columna nova dona el canvi de les últimes quatre setmanes (la línia del gràfic d'evolució, que està suavitzada). Al gràfic d'evolució, el partit més proper al cursor es destaca amb la seva franja i les seves enquestes, i els altres s'apaguen; cada punt és més gran com més gran és la mostra, i les etiquetes desplaçades per no trepitjar-se porten una línia fins al seu punt. A la taula d'enquestes, cada xifra es tenyeix de blau si queda per sobre de la mitjana i de taronja si queda per sota. Als duels de segona volta, la meitat està marcada. Alemanya: el BSW sortia dues vegades perquè la Wikipedia l'enllaça d'una altra manera des de l'11 de desembre; ara és un sol partit."),
    ("2026-12-24", "Mapas por territorio (Francia y los demás países con mapa): revisado el cálculo. El swing proporcional solo, sumado territorio a territorio con los votos válidos de la elección de base, no devolvía la media nacional: en Francia, Le Pen salía 1,9 puntos por debajo, Glucksmann 2,3 por debajo y Ensemble 2,2 por encima. Las causas: los topes del factor (×0,2 a ×5) cuando un partido se hunde o se multiplica, y el bloque «otros» de 2022, que se quedaba congelado mientras sus candidatos de hoy ya tenían su parte. Ahora, después del swing, cada partido se multiplica por el mismo factor en todo el país hasta que la suma de los territorios da la media de las encuestas, y cada territorio vuelve a sumar 100. Dónde es más fuerte cada uno sigue saliendo del swing. Dinamarca: fuera de la media una encuesta de Megafon sobre el apoyo al Gobierno (20-24 de noviembre), que Wikipedia pone en la misma tabla que las de voto y que salía como dos partidos, «Support» y «Oppose».",
     "Mapes per territori (França i els altres països amb mapa): revisat el càlcul. El swing proporcional sol, sumat territori a territori amb els vots vàlids de l'elecció de base, no tornava la mitjana estatal: a França, Le Pen sortia 1,9 punts per sota, Glucksmann 2,3 per sota i Ensemble 2,2 per sobre. Les causes: els topalls del factor (×0,2 a ×5) quan un partit s'enfonsa o es multiplica, i el bloc «altres» del 2022, que es quedava congelat mentre els seus candidats d'avui ja tenien la seva part. Ara, després del swing, cada partit es multiplica pel mateix factor a tot el país fins que la suma dels territoris dona la mitjana de les enquestes, i cada territori torna a sumar 100. On és més fort cadascú continua sortint del swing. Dinamarca: fora de la mitjana una enquesta de Megafon sobre el suport al Govern (20-24 de novembre), que la Wikipedia posa a la mateixa taula que les de vot i que sortia com dos partits, «Support» i «Oppose»."),
    ("2026-12-22", "Italia: nuevo apartado de encuestas de coalición, las que solo dan el total del centroizquierda, el centroderecha y los demás bloques, sin el voto de cada partido. No entran en la media, que se hace partido a partido; se muestran aparte, escenario por escenario (fuente: Wikipedia). La de Only Numbers para Mediaset se ha fechado con el registro oficial del Gobierno italiano (16-17 de diciembre, 800 entrevistas), que no coincide con Wikipedia.",
     "Itàlia: apartat nou d'enquestes de coalició, les que només donen el total del centreesquerra, el centredreta i els altres blocs, sense el vot de cada partit. No entren a la mitjana, que es fa partit a partit; surten a part, escenari per escenari (font: Wikipedia). La d'Only Numbers per a Mediaset s'ha datat amb el registre oficial del Govern italià (16-17 de desembre, 800 entrevistes), que no coincideix amb Wikipedia."),
    ("2026-12-20", "El hemiciclo, en todas las elecciones: en la página de cada municipio, el pleno elegido en 2023 y el de la estimación (o la media de encuestas) para 2027; en la de las generales de 1977 a 2023, uno por elección, con la calculadora de mayorías. Allí no hay bloques: los partidos van de izquierda a derecha según el partido de hoy del que vienen, y a los que ya no existen (UCD, CDS, Ciudadanos, UPyD...) se les da un lugar aproximado.",
     "L'hemicicle, a totes les eleccions: a la pàgina de cada municipi, el ple elegit el 2023 i el de l'estimació (o la mitjana d'enquestes) per al 2027; a la de les generals del 1977 al 2023, un per elecció, amb la calculadora de majories. Allà no hi ha blocs: els partits van d'esquerra a dreta segons el partit d'avui del qual vénen, i als que ja no existeixen (UCD, CDS, Ciutadans, UPyD...) se'ls dona un lloc aproximat."),
    ("2026-12-20", "Escaños: vuelve el hemiciclo, más sencillo, por decisión editorial (la idea, de globalelectionsimulator.com; el código es propio). Un punto por escaño, los partidos de izquierda a derecha y la mitad marcada con una raya. Debajo, los bloques (en Italia, las coaliciones que se presentan juntas; en el resto, izquierda, centro y derecha según la posición de cada partido en Wikidata) y una calculadora: clicando partidos o bloques se suman los escaños y se ve si llegan a la mayoría.",
     "Escons: torna l'hemicicle, més senzill, per decisió editorial (la idea, de globalelectionsimulator.com; el codi és propi). Un punt per escó, els partits d'esquerra a dreta i la meitat marcada amb una ratlla. A sota, els blocs (a Itàlia, les coalicions que es presenten juntes; a la resta, esquerra, centre i dreta segons la posició de cada partit a Wikidata) i una calculadora: clicant partits o blocs se sumen els escons i es veu si arriben a la majoria."),
    ("2026-12-19", "Grecia: revisado el sistema electoral, que no ha cambiado (ley de 2020, la de junio de 2023): umbral del 3 %, prima al primer partido de 20 a 50 escaños desde el 25 % y el resto con cuota Hare. La página lo explica mejor, y cada partido lleva debajo de las siglas su nombre completo; en los tres nuevos (Tsipras, Karystianou y Symmachia Ellinon), también la posición y las ideologías de su ficha en la Wikipedia, porque Wikidata aún no las tiene.",
     "Grècia: revisat el sistema electoral, que no ha canviat (llei del 2020, la del juny del 2023): llindar del 3 %, prima al primer partit de 20 a 50 escons des del 25 % i la resta amb quota Hare. La pàgina ho explica millor, i cada partit porta sota les sigles el seu nom complet; als tres nous (Tsipras, Karystianou i Symmachia Ellinon), també la posició i les ideologies de la seva fitxa a la Viquipèdia, perquè Wikidata encara no les té."),
    ("2026-12-18", "Italia: el mapa de escaños por colegio plurinominal pasa a ser como los de los demás países, a la manera de Global Election Simulator (la idea, no el código ni los datos): cada colegio del color del partido que va primero, más claro cuanto más ajustado, y encima un grupo de puntos por colegio, ordenados de izquierda a derecha y con borde blanco, con leyenda de los escaños de cada partido. Antes los puntos de Fratelli d'Italia, azul oscuro sobre azul oscuro, casi no se veían.",
     "Itàlia: el mapa d'escons per col·legi plurinominal passa a ser com els dels altres països, a la manera de Global Election Simulator (la idea, no el codi ni les dades): cada col·legi del color del partit que hi va primer, més clar com més ajustat, i a sobre un grup de punts per col·legi, ordenats d'esquerra a dreta i amb vora blanca, amb llegenda dels escons de cada partit. Abans els punts de Fratelli d'Italia, blau fosc sobre blau fosc, gairebé no es veien."),
    ("2026-12-18", "Encuestas fechadas solo con el mes (\"December 2026\"): si el mes aún no ha terminado, la encuesta no entra en la media hasta que termine. Antes se fechaba el último día del mes, que podía ser una fecha futura (YouGov para ITV Wales, publicada el 15 de diciembre, salía con fecha del 31).",
     "Enquestes datades només amb el mes (\"December 2026\"): si el mes encara no s'ha acabat, l'enquesta no entra a la mitjana fins que s'acabi. Abans es datava l'últim dia del mes, que podia ser una data futura (YouGov per a ITV Wales, publicada el 15 de desembre, sortia amb data del 31)."),
    ("2026-12-16", "Escaños: fuera los hemiciclos, por decisión editorial. En su lugar, una barra con los escaños de cada partido y la raya de la mayoría. En las páginas de los países donde la ley reparte los escaños por circunscripciones y el cálculo ya se hace una por una (España, Reino Unido, Portugal, Finlandia, Islandia, Luxemburgo, Suiza, Polonia, Noruega y Turquía), un mapa con un punto por escaño en cada circunscripción, del color del partido que lo gana con la estimación de hoy. La idea viene de los mapas de encuestas de Global Election Simulator; ni el código ni los datos. Donde los escaños se reparten con el voto de todo el país no hay mapa, porque ningún escaño pertenece a un territorio. Croacia tampoco: sus circunscripciones no coinciden con los condados del mapa. Se pierde la ficha que salía al hacer clic en un diputado del hemiciclo; las listas completas siguen.",
     "Escons: fora els hemicicles, per decisió editorial. En lloc seu, una barra amb els escons de cada partit i la ratlla de la majoria. A les pàgines dels països on la llei reparteix els escons per circumscripcions i el càlcul ja es fa una per una (Espanya, Regne Unit, Portugal, Finlàndia, Islàndia, Luxemburg, Suïssa, Polònia, Noruega i Turquia), un mapa amb un punt per escó a cada circumscripció, del color del partit que el guanya amb l'estimació d'avui. La idea ve dels mapes d'enquestes de Global Election Simulator; ni el codi ni les dades. On els escons es reparteixen amb el vot de tot el país no hi ha mapa, perquè cap escó pertany a un territori. Croàcia tampoc: les seves circumscripcions no coincideixen amb els comtats del mapa. Es perd la fitxa que sortia en clicar un diputat de l'hemicicle; les llistes completes continuen."),
    ("2026-12-13", "Francia: la militancia de Les Écologistes ratifica el acuerdo de coalición con La France insoumise (67 % de los votos emitidos, participación del 75 %) y Marine Tondelier se retira a favor de Jean-Luc Mélenchon. Se mantiene la hipótesis del 6 de diciembre: en cada encuesta que todavía pregunta por los dos, el porcentaje de Tondelier se suma al de Mélenchon. Es el máximo que podría sacar de ello, no una medida.",
     "França: la militància de Les Écologistes ratifica l'acord de coalició amb La France insoumise (67 % dels vots emesos, participació del 75 %) i Marine Tondelier es retira a favor de Jean-Luc Mélenchon. Es manté la hipòtesi del 6 de desembre: a cada enquesta que encara pregunta per tots dos, el percentatge de Tondelier se suma al de Mélenchon. És el màxim que en podria treure, no una mesura."),
    ("2026-12-09", "Nueva página de elecciones sindicales: solo resultados, por regiones y sectores, con todas las fuentes oficiales abiertas que hay. Cataluña, empresas y funcionarios por separado, desde 1999, con provincias y comarcas (Idescat, sin modificar). Illes Balears por sector de actividad (CNAE) y por convenio, sumando las actas que publica el Govern balear (CC BY). Navarra, la Administración foral por ámbitos en 2015, 2019 y 2023 (Gobierno de Navarra, CC BY 4.0). Para toda España no hay una serie oficial abierta; la Generalitat Valenciana no permite reproducir la suya y otras comunidades solo publican PDF.",
     "Pàgina nova d'eleccions sindicals: només resultats, per regions i sectors, amb totes les fonts oficials obertes que hi ha. Catalunya, empreses i funcionaris per separat, des del 1999, amb províncies i comarques (Idescat, sense modificar). Illes Balears per sector d'activitat (CNAE) i per conveni, sumant les actes que publica el Govern balear (CC BY). Navarra, l'Administració foral per àmbits el 2015, el 2019 i el 2023 (Govern de Navarra, CC BY 4.0). Per a tot Espanya no hi ha cap sèrie oficial oberta; la Generalitat Valenciana no permet reproduir la seva i altres comunitats només publiquen PDF."),
    ("2026-12-09", "Primarias del PSOE a la secretaría general, tras la dimisión de Pedro Sánchez: media de las encuestas a votantes del PSOE (Wikipedia, página del congreso federal de 2027), con la misma fórmula que el resto. Las primarias las votan los militantes, no los votantes, y todavía no hay fecha ni candidatos oficiales: la página lo avisa. Quien ha dicho que no se presenta (lista de Wikipedia, leída en cada actualización) se quita de cada encuesta antes de hacer la media, y la página dice quién.",
     "Primàries del PSOE a la secretaria general, després de la dimissió de Pedro Sánchez: mitjana de les enquestes a votants del PSOE (Wikipedia, pàgina del congrés federal del 2027), amb la mateixa fórmula que la resta. Les primàries les voten els militants, no els votants, i encara no hi ha data ni candidats oficials: la pàgina ho avisa. Qui ha dit que no s'hi presenta (llista de Wikipedia, llegida a cada actualització) es treu de cada enquesta abans de fer la mitjana, i la pàgina diu qui."),
    ("2026-12-09", "Segunda vuelta también en Ucrania (Zelenski contra Zaluzhni, Budánov, Poroshenko, Biletski y Fedorov) e Indonesia (Prabowo contra Dedi Mulyadi), los otros países de la web con dos vueltas y encuestas de duelo; Guatemala tiene dos vueltas pero ninguna encuesta de duelo. Como allí se pregunta muy de vez en cuando, un duelo sin encuestas de los últimos 90 días usa las de los últimos 12 meses, como las autonómicas, y la tabla lo marca. No entran las encuestas ucranianas de antes de la invasión rusa de 2022. Italia: la nueva ley no tiene segunda vuelta (el primer borrador la preveía) y la página lo dice.",
     "Segona volta també a Ucraïna (Zelenski contra Zaluzhni, Budànov, Poroixenko, Biletski i Fedorov) i Indonèsia (Prabowo contra Dedi Mulyadi), els altres països de la web amb dues voltes i enquestes de duel; Guatemala té dues voltes però cap enquesta de duel. Com que allà es pregunta molt de tant en tant, un duel sense enquestes dels últims 90 dies fa servir les dels últims 12 mesos, com les autonòmiques, i la taula ho marca. No hi entren les enquestes ucraïneses d'abans de la invasió russa del 2022. Itàlia: la nova llei no té segona volta (el primer esborrany la preveia) i la pàgina ho diu."),
    ("2026-12-06", "Francia: segunda vuelta de las presidenciales, con la media de cada duelo que preguntan las encuestas (misma fórmula que la primera vuelta, últimos 90 días) y el duelo de los dos primeros destacado. Primera vuelta: hipótesis del acuerdo de coalición entre Les Écologistes y La France insoumise (30/11/2026, pendiente del voto de la militancia ecologista del 10 al 13 de diciembre): en cada encuesta, el porcentaje de Marine Tondelier se suma al de Jean-Luc Mélenchon. Es el máximo que podría sacar de ello, no una medida, y la página lo avisa.",
     "França: segona volta de les presidencials, amb la mitjana de cada duel que pregunten les enquestes (la mateixa fórmula que la primera volta, últims 90 dies) i el duel dels dos primers destacat. Primera volta: hipòtesi de l'acord de coalició entre Les Écologistes i La France insoumise (30/11/2026, pendent del vot de la militància ecologista del 10 al 13 de desembre): a cada enquesta, el percentatge de Marine Tondelier se suma al de Jean-Luc Mélenchon. És el màxim que en podria treure, no una mesura, i la pàgina ho avisa."),
    ("2026-12-06", "Primera encuesta posterior al 29N (EM-Analytics, del 30 de noviembre al 4 de diciembre): desde ahora la estimación de cada territorio parte del resultado real del 29N en ese lugar y le aplica el cambio entre la media de encuestas y el resultado estatal del 29N, no el cambio respecto al 23J. Corrección: la proyección territorial y los escaños usaban todas las encuestas, también las de antes del 29N, aunque la media publicada ya solo contaba las posteriores; ahora usan las mismas. La tabla de mesas sigue siendo la del 29N.",
     "Primera enquesta posterior al 29N (EM-Analytics, del 30 de novembre al 4 de desembre): des d'ara l'estimació de cada territori parteix del resultat real del 29N en aquell lloc i hi aplica el canvi entre la mitjana d'enquestes i el resultat estatal del 29N, no el canvi respecte del 23J. Correcció: la projecció territorial i els escons feien servir totes les enquestes, també les d'abans del 29N, tot i que la mitjana publicada ja només comptava les posteriors; ara fan servir les mateixes. La taula de meses continua sent la del 29N."),
    ("2026-12-06", "Resultado del 29N territorio a territorio: el mapa, las fichas de cada municipio, provincia y comunidad y la tabla de mesas usan el recuento provisional del Ministerio del Interior municipio a municipio (100 % escrutado), tal como lo republica votomunicipal.es (CC BY 4.0), en lugar de repartir el cambio estatal sobre el voto de 2023. Las mesas, que el Ministerio todavía no ha publicado, reciben el cambio real de su municipio. Municipales de 2027: cada candidatura se mueve como su partido en su provincia (y no en toda España) entre el 23J y el 29N; en Andalucía, Adelante Andalucía cuenta dentro del espacio de Sumar. Mapa: nueva capa de cambio (cuánto sube o baja un partido entre el resultado real y el 29N o la estimación), bloques (izquierda estatal, nacionalistas y regionalistas, derecha estatal y, en las municipales, listas locales) en el panel lateral de las tres elecciones y escaños de cada parlamento autonómico, el de la última elección y el de la media de encuestas.",
     "Resultat del 29N territori per territori: el mapa, les fitxes de cada municipi, província i comunitat i la taula de meses fan servir el recompte provisional del Ministeri de l'Interior municipi per municipi (100 % escrutat), tal com el republica votomunicipal.es (CC BY 4.0), en lloc de repartir el canvi estatal sobre el vot del 2023. Les meses, que el Ministeri encara no ha publicat, reben el canvi real del seu municipi. Municipals del 2027: cada candidatura es mou com el seu partit a la seva província (i no a tot Espanya) entre el 23J i el 29N; a Andalusia, Adelante Andalucía compta dins de l'espai de Sumar. Mapa: nova capa de canvi (quant puja o baixa un partit entre el resultat real i el 29N o l'estimació), blocs (esquerra estatal, nacionalistes i regionalistes, dreta estatal i, a les municipals, llistes locals) al plafó lateral de les tres eleccions i escons de cada parlament autonòmic, el de la darrera elecció i el de la mitjana d'enquestes."),
    ("2026-12-06", "Municipales de 2027: 119 candidaturas de los Comuns en Cataluña solo se llamaban por sus siglas («ECPM-C» en Mataró, «LHECP - C» en L'Hospitalet) y la estimación las trataba como listas locales, con el voto quieto. Ahora se reconocen por el nombre completo que publica el Ministerio del Interior («… en Comú Podem - Confluència») y se mueven como Sumar, igual que las demás candidaturas de su espacio. En la tabla de cada municipio, al lado de las siglas sale el partido cuando no se ve en ellas: «CM · Junts», «ECPM-C · Comuns», «Acord per guanyar · Compromís».",
     "Municipals del 2027: 119 candidatures dels Comuns a Catalunya només es deien per les sigles («ECPM-C» a Mataró, «LHECP - C» a l'Hospitalet) i l'estimació les tractava com a llistes locals, amb el vot quiet. Ara es reconeixen pel nom complet que publica el Ministeri de l'Interior («… en Comú Podem - Confluència») i es mouen com Sumar, igual que la resta de candidatures del seu espai. A la taula de cada municipi, al costat de les sigles surt el partit quan no s'hi veu: «CM · Junts», «ECPM-C · Comuns», «Acord per guanyar · Compromís»."),
    ("2026-12-05", "Mapa, feudos y participación para cada tipo de elección: un mismo selector arriba (generales, municipales, autonómicas) cambia las tres pestañas a la vez, y cambiar de pestaña conserva la elección. Municipales: el mapa pinta la candidatura más votada en 2023 en cada municipio (en los de listas abiertas, por concejales) y la estimación de 2027; los feudos son los 500 municipios con más voto a la izquierda en las municipales de 2023 donde se presentaron dos listas o más, con su participación de aquel día y la de las generales. Autonómicas: el mapa pinta, por provincia y por comunidad, la última elección de cada comunidad y la media de encuestas de hoy; los feudos son las circunscripciones de los parlamentos autonómicos ordenadas por voto a la izquierda; la participación, la de la última elección de cada comunidad comparada con la anterior y con las generales de 2023. Datos: Ministerio del Interior (municipales y generales de 2023) y Wikipedia (CC BY-SA 4.0) para las autonómicas.",
     "Mapa, feus i participació per a cada tipus d'elecció: un mateix selector a dalt (generals, municipals, autonòmiques) canvia les tres pestanyes alhora, i canviar de pestanya conserva l'elecció. Municipals: el mapa pinta la candidatura més votada el 2023 a cada municipi (als de llistes obertes, pels regidors) i l'estimació del 2027; els feus són els 500 municipis amb més vot a l'esquerra a les municipals del 2023 on es van presentar dues llistes o més, amb la seva participació d'aquell dia i la de les generals. Autonòmiques: el mapa pinta, per província i per comunitat, la darrera elecció de cada comunitat i la mitjana d'enquestes d'avui; els feus són les circumscripcions dels parlaments autonòmics ordenades pel vot a l'esquerra; la participació, la de la darrera elecció de cada comunitat comparada amb l'anterior i amb les generals del 2023. Dades: Ministeri de l'Interior (municipals i generals del 2023) i Wikipedia (CC BY-SA 4.0) per a les autonòmiques."),
    ("2026-12-05", "Europa: los escaños orientativos de Polonia, Portugal, Finlandia, Croacia, Suiza, Noruega, Islandia, Luxemburgo y Turquía se reparten circunscripción a circunscripción, como manda la ley de cada país, y no con la media nacional en una sola circunscripción. En cada circunscripción, el resultado de la última elección de cada partido se multiplica por lo que ha subido o bajado en la media. Umbral nacional en Polonia (5 %) y Turquía (7 %); umbral del 5 % en cada circunscripción en Croacia; Sainte-Laguë modificado en Noruega; escaños de compensación para los partidos que pasan el umbral nacional en Noruega (19, con el 4 %) e Islandia (9, con el 5 %). Con el resultado de la elección anterior, el cálculo reproduce los escaños de cada partido en Polonia, Noruega, Islandia, Luxemburgo, Finlandia y Croacia, falla por uno en Portugal y por hasta 3 en Turquía y Suiza (las alianzas de listas suizas no se modelan). En Turquía, Estambul, Ankara, Esmirna y Bursa van como una sola circunscripción cada una, y el Yeni Parti de Özgür Özel, escisión del CHP, se proyecta sobre el voto del CHP de 2023. Austria y Chequia siguen con el reparto nacional, porque su ley acaba repartiendo los restos en todo el país. Nuevo: escaños por circunscripción en cada uno de estos países. Datos: tablas por circunscripción de Wikipedia (CC BY-SA 4.0).",
     "Europa: els escons orientatius de Polònia, Portugal, Finlàndia, Croàcia, Suïssa, Noruega, Islàndia, Luxemburg i Turquia es reparteixen circumscripció per circumscripció, com mana la llei de cada país, i no amb la mitjana estatal en una sola circumscripció. A cada circumscripció, el resultat de l'última elecció de cada partit es multiplica pel que ha pujat o baixat a la mitjana. Llindar estatal a Polònia (5 %) i Turquia (7 %); llindar del 5 % a cada circumscripció a Croàcia; Sainte-Laguë modificat a Noruega; escons d'anivellament per als partits que passen el llindar estatal a Noruega (19, amb el 4 %) i Islàndia (9, amb el 5 %). Amb el resultat de l'elecció anterior, el càlcul reprodueix els escons de cada partit a Polònia, Noruega, Islàndia, Luxemburg, Finlàndia i Croàcia, falla per un a Portugal i per fins a 3 a Turquia i Suïssa (les aliances de llistes suïsses no es modelen). A Turquia, Istanbul, Ankara, Esmirna i Bursa hi van com una sola circumscripció cadascuna, i el Yeni Parti d'Özgür Özel, escissió del CHP, es projecta sobre el vot del CHP del 2023. Àustria i Txèquia continuen amb el repartiment estatal, perquè la seva llei acaba repartint les restes a tot el país. Nou: escons per circumscripció a cadascun d'aquests països. Dades: taules per circumscripció de la Viquipèdia (CC BY-SA 4.0)."),
    ("2026-12-04", "Alemania: los escaños orientativos del Bundestag se calculan con la ley electoral de 2023 y la sentencia del Tribunal Constitucional de julio de 2024: entran los partidos con el 5 % del segundo voto o con tres circunscripciones ganadas, y el SSW (minoría danesa) no tiene umbral; los 630 escaños se reparten con Sainte-Laguë entre partidos y después entre estados federados, y los ganadores de circunscripción que su partido no puede cubrir en su estado se quedan sin escaño. Nuevo: escaños por estado y las 299 circunscripciones, proyectadas con el primer voto de 2025 y el cambio de cada partido en la media. CDU y CSU se cuentan como un solo bloque. Con el resultado de 2025 el cálculo reproduce los escaños de cada partido.",
     "Alemanya: els escons orientatius del Bundestag es calculen amb la llei electoral del 2023 i la sentència del Tribunal Constitucional del juliol del 2024: hi entren els partits amb el 5 % del segon vot o amb tres circumscripcions guanyades, i l'SSW (minoria danesa) no té llindar; els 630 escons es reparteixen amb Sainte-Laguë entre partits i després entre estats federats, i els guanyadors de circumscripció que el seu partit no pot cobrir al seu estat es queden sense escó. Nou: escons per estat i les 299 circumscripcions, projectades amb el primer vot del 2025 i el canvi de cada partit a la mitjana. CDU i CSU es compten com un sol bloc. Amb el resultat del 2025 el càlcul reprodueix els escons de cada partit."),
    ("2026-12-03", "Municipales de 2027: estimación de concejales en los municipios con listas cerradas (más de 250 habitantes). Cada candidatura de 2023 se mueve como su partido entre las generales del 23J y las del 29N en toda España y los concejales de 2027 (padrón del INE y escala de la LOREG) se reparten con la ley d'Hondt y la barrera del 5 %. Las listas locales, Ciudadanos y la CUP se quedan como estaban. En Barcelona, Madrid, València y Zaragoza, que tienen encuestas propias, manda la media de encuestas (así se recoge, por ejemplo, que Xavier Trias no repite como candidato de Junts). Las tablas usan el nombre del partido y no el de la lista de 2023. Página nueva, tabla en cada ficha de municipio y datos en /api/v1/municipals-2027.json.",
     "Municipals del 2027: estimació de regidors als municipis amb llistes tancades (més de 250 habitants). Cada candidatura del 2023 es mou com el seu partit entre les generals del 23J i les del 29N a tot Espanya i els regidors del 2027 (padró de l'INE i escala de la LOREG) es reparteixen amb la llei d'Hondt i la barrera del 5 %. Les llistes locals, Ciutadans i la CUP es queden com estaven. A Barcelona, Madrid, València i Saragossa, que tenen enquestes pròpies, mana la mitjana d'enquestes (així es recull, per exemple, que Xavier Trias no repeteix com a candidat de Junts). Les taules fan servir el nom del partit i no el de la llista del 2023. Pàgina nova, taula a cada fitxa de municipi i dades a /api/v1/municipals-2027.json."),
    ("2026-12-03", "Italia: los escaños orientativos se calculan con la ley electoral de 2026 (el «Stabilicum», aprobado el 8 de octubre), que sustituye al Rosatellum: reparto proporcional nacional con umbrales del 3 % por lista y del 10 % por coalición, premio de 70 escaños a quien llegue al 42 % y un máximo de 220. Las coaliciones son las de hoy, como en la simulación del CISE (Luiss): centroderecha (FdI, Lega, Forza Italia y Noi Moderati) y centroizquierda (PD, M5S y AVS). Con la media del 3 de diciembre nadie llega al 42 % y no hay premio. Nuevo: los escaños por región (cada región con los escaños que tuvo en 2022 y el voto estimado del mapa) y el Senado, que se reparte región por región como manda la Constitución, con un premio de 35 escaños y un máximo de 113. Los escaños del extranjero (8 y 4) y los del Valle de Aosta no se modelan.",
     "Itàlia: els escons orientatius es calculen amb la llei electoral del 2026 (l'«Stabilicum», aprovat el 8 d'octubre), que substitueix el Rosatellum: repartiment proporcional estatal amb llindars del 3 % per llista i del 10 % per coalició, premi de 70 escons a qui arribi al 42 % i un màxim de 220. Les coalicions són les d'avui, com a la simulació del CISE (Luiss): centredreta (FdI, Lega, Forza Italia i Noi Moderati) i centreesquerra (PD, M5S i AVS). Amb la mitjana del 3 de desembre ningú no arriba al 42 % i no hi ha premi. Nou: els escons per regió (cada regió amb els escons que va tenir el 2022 i el vot estimat del mapa) i el Senat, que es reparteix regió per regió com mana la Constitució, amb un premi de 35 escons i un màxim de 113. Els escons de l'estranger (8 i 4) i els de la Vall d'Aosta no es modelen."),
    ("2026-12-02", "Las encuestas del CIS dejan de contar 10 veces más: desde hoy todas las casas encuestadoras pesan igual en la media (decisión editorial). La comparación con el resultado del 29N no cambia: es la media tal como estaba antes de la veda.",
     "Les enquestes del CIS deixen de comptar 10 vegades més: des d'avui totes les cases enquestadores pesen igual a la mitjana (decisió editorial). La comparació amb el resultat del 29N no canvia: és la mitjana tal com era abans de la veda."),
    ("2026-12-02", "Participación del 29N en los 500 feudos progresistas: la participación final de cada municipio, del escrutinio provisional del Ministerio del Interior, sustituye a las columnas vacías. Los avances de las 14:00 y las 18:00 solo están para el total de España.",
     "Participació del 29N als 500 feus progressistes: la participació final de cada municipi, de l'escrutini provisional del Ministeri de l'Interior, substitueix les columnes buides. Els avanços de les 14:00 i les 18:00 només hi són per al total d'Espanya."),
    ("2026-12-02", "Senadores elegidos el 29N: la página del Senado y las fichas de provincia dan el nombre de los 209 senadores elegidos, los candidatos que el recuento provisional del Ministerio del Interior marca como elegidos, en lugar de solo los escaños de cada candidatura.",
     "Senadors escollits el 29N: la pàgina del Senat i les fitxes de província donen el nom dels 209 senadors escollits, els candidats que el recompte provisional del Ministeri de l'Interior marca com a escollits, en lloc de només els escons de cada candidatura."),
    ("2026-12-02", "Diputados elegidos el 29N: con los escaños de cada provincia del recuento provisional del Ministerio del Interior y las listas cerradas proclamadas en el BOE, la ficha de cada provincia y la página de España dicen quién ha salido elegido, en lugar de quién entraría con la estimación. En las fichas de provincia ya no se muestra el reparto de escaños por cocientes, que se calculaba con la estimación y no con los votos reales.",
     "Diputats escollits el 29N: amb els escons de cada província del recompte provisional del Ministeri de l'Interior i les llistes tancades proclamades al BOE, la fitxa de cada província i la pàgina d'Espanya diuen qui ha sortit escollit, en lloc de qui entraria amb l'estimació. A les fitxes de província ja no es mostra el repartiment d'escons per quocients, que es calculava amb l'estimació i no amb els vots reals."),
    ("2026-12-02", "Senado del 29N: la página y las fichas de provincia mostraban todavía la estimación (130 escaños para Senado de Progreso y 68 para el PP, calculados con el resultado del Congreso). Ahora muestran el recuento provisional del Ministerio del Interior, circunscripción a circunscripción: PP 126 y UPN-PP 2; Senado de Progreso y las demás listas del PSOE, 70; ERC-EH Bildu 9; AHI y ASG, 1 cada una. Con los designados, el PP tiene 152 de 266 escaños. El simulador avisa de que, con el 29N como punto de partida, el reparto por provincia es una estimación, y la página de participación, de que la participación del 29N por municipio todavía no se ha incorporado.",
     "Senat del 29N: la pàgina i les fitxes de província encara mostraven l'estimació (130 escons per a Senado de Progreso i 68 per al PP, calculats amb el resultat del Congrés). Ara mostren el recompte provisional del Ministeri de l'Interior, circumscripció a circumscripció: PP 126 i UPN-PP 2; Senado de Progreso i les altres llistes del PSOE, 70; ERC-EH Bildu 9; AHI i ASG, 1 cadascuna. Amb els designats, el PP té 152 de 266 escons. El simulador avisa que, amb el 29N com a punt de partida, el repartiment per província és una estimació, i la pàgina de participació, que la participació del 29N per municipi encara no s'ha incorporat."),
    ("2026-12-02", "Mapa después del 29N: los escaños del panel lateral eran todavía los del modelo (PSOE 124, PP 121) en lugar de los oficiales (PP 134, PSOE 116). Ahora el mapa muestra el recuento oficial provisional del Ministerio del Interior: la cámara, los porcentajes estatales y la fecha. Los colores por municipio, provincia y comunidad siguen siendo un reparto estimado del cambio estatal sobre 2023, y así se dice, hasta que se incorpore el resultado oficial por territorio. Corregido también: algunos textos del mapa salían en catalán en la versión en castellano.",
     "Mapa després del 29N: els escons del plafó lateral encara eren els del model (PSOE 124, PP 121) en lloc dels oficials (PP 134, PSOE 116). Ara el mapa mostra el recompte oficial provisional del Ministeri de l'Interior: la cambra, els percentatges estatals i la data. Els colors per municipi, província i comunitat continuen sent un repartiment estimat del canvi estatal sobre el 2023, i així es diu, fins que s'incorpori el resultat oficial per territori. Corregit també: alguns textos del mapa sortien en català a la versió en castellà."),
    ("2026-12-01", "Francia e Italia, con las funciones de los demás países: quién gobierna, qué instituto acertó más en su última elección (en Italia, las generales de 2022) y, en Italia, los diputados de hoy. La composición que salió de la última elección y la tabla de elecciones anteriores no se publican en estos dos países: el cuadro resumen de Wikipedia da los votos de una vuelta (Francia) o el porcentaje y los escaños de cada coalición con el nombre de su partido principal (Italia). Corregido: (1) si la tabla de encuestas incluye el resultado de unas europeas, ya no se toma como la última elección (Italia y Estonia, que ahora también tiene su valoración); (2) quién gobierna: cuando Wikidata tiene más de un jefe de gobierno sin fecha de fin, cuenta el nombramiento más reciente, y el partido es el vigente (antes, Péter Magyar salía como de Fidesz y Luxemburgo tenía un primer ministro del siglo XIX); (3) diputados: una afiliación a un partido disuelto ya no cuenta (en Italia, el Pueblo de la Libertad o Alianza Nacional). Los diputados de los demás países se han vuelto a leer de Wikidata.",
     "França i Itàlia, amb les funcions dels altres països: qui governa, quin institut la va encertar més a la seva última elecció (a Itàlia, les generals del 2022) i, a Itàlia, els diputats d'avui. La composició que va sortir de l'última elecció i la taula d'eleccions anteriors no es publiquen en aquests dos països: el quadre resum de la Viquipèdia dona els vots d'una volta (França) o el percentatge i els escons de cada coalició amb el nom del seu partit principal (Itàlia). Corregit: (1) si la taula d'enquestes inclou el resultat d'unes europees, ja no es pren com l'última elecció (Itàlia i Estònia, que ara també té la seva valoració); (2) qui governa: quan Wikidata té més d'un cap de govern sense data de fi, compta el nomenament més recent, i el partit és el vigent (abans, Péter Magyar sortia com de Fidesz i Luxemburg tenia un primer ministre del segle XIX); (3) diputats: una afiliació a un partit dissolt ja no compta (a Itàlia, el Poble de la Llibertat o Aliança Nacional). Els diputats dels altres països s'han tornat a llegir de Wikidata."),
    ("2026-12-01", "Después del 29N (decisión editorial): en la media de las generales ya no cuentan ni las encuestas de antes del 29N ni los sondeos a pie de urna, solo las hechas después, que son las de las próximas generales; se leerán de la página de Wikipedia de la próxima elección en cuanto exista. Mientras no haya ninguna, la página de España muestra el resultado provisional del Ministerio del Interior en lugar de una estimación, sin previsión ni reparto por provincia: aplicado a los resultados de 2023 de cada provincia, el resultado estatal da PSOE 127 y PP 117, lejos de los 116 y 134 reales, y no se puede presentar como estimación. Las fichas de cada territorio lo avisan.",
     "Després del 29N (decisió editorial): a la mitjana de les generals ja no hi compten ni les enquestes d'abans del 29N ni els sondeigs a peu d'urna, només les fetes després, que són les de les properes generals; es llegiran de la pàgina de la Viquipèdia de la propera elecció tan bon punt existeixi. Mentre no n'hi hagi cap, la pàgina d'Espanya mostra el resultat provisional del Ministeri de l'Interior en lloc d'una estimació, sense previsió ni repartiment per província: aplicat als resultats del 2023 de cada província, el resultat estatal dona PSOE 127 i PP 117, lluny dels 116 i 134 reals, i no es pot presentar com a estimació. Les fitxes de cada territori ho avisen."),
    ("2026-11-28", "Valoración de los líderes en tres países más: Suecia (confianza en cada líder), Tailandia e India (primer ministro preferido), de las tablas de Wikipedia. Y qué instituto acertó más en la última elección también en Dinamarca y Grecia: ahora se busca la página de encuestas de la elección anterior por el nombre real del artículo (el «previous_election» del cuadro resumen o la última elección conocida), y si la fila del resultado no tiene fecha, se toma la de esa elección.",
     "Valoració dels líders a tres països més: Suècia (confiança en cada líder), Tailàndia i l'Índia (primer ministre preferit), de les taules de la Viquipèdia. I quin institut la va encertar més a l'última elecció també a Dinamarca i Grècia: ara es busca la pàgina d'enquestes de l'elecció anterior pel nom real de l'article (el «previous_election» del quadre resum o l'última elecció coneguda), i si la fila del resultat no porta data, es pren la d'aquella elecció."),
    ("2026-11-27", "Más países con elecciones anteriores (Canadá, Dinamarca, Hungría, Japón, Países Bajos y Tailandia), con la composición que salió de la última elección (también Bulgaria y Corea del Sur) y con los diputados de hoy (Canadá, Hungría y Países Bajos; en los Países Bajos, si Wikidata no da el partido de un diputado, se toma su grupo parlamentario). Cuando a Wikidata le falta una elección, se sigue la «elección anterior» del cuadro resumen de cada artículo de Wikipedia, desde el de la próxima elección; en los sistemas mixtos (Japón, Hungría, Tailandia) se toma el voto de lista; los nombres en inglés que no se encuentran se buscan también entre los alias de Wikidata. En Dinamarca no se cuentan los escaños de las Feroe y Groenlandia, que llevan el porcentaje de su territorio.",
     "Més països amb eleccions anteriors (Canadà, Dinamarca, Hongria, Japó, Països Baixos i Tailàndia), amb la composició que va sortir de l'última elecció (també Bulgària i Corea del Sud) i amb els diputats d'avui (Canadà, Hongria i Països Baixos; als Països Baixos, si Wikidata no dona el partit d'un diputat, es pren el seu grup parlamentari). Quan a Wikidata li falta una elecció, se segueix l'«elecció anterior» del quadre resum de cada article de la Viquipèdia, des del de la propera elecció; als sistemes mixtos (Japó, Hongria, Tailàndia) es pren el vot de llista; els noms en anglès que no es troben es busquen també entre els àlies de Wikidata. A Dinamarca no es compten els escons de les Fèroe i Groenlàndia, que porten el percentatge del seu territori."),
    ("2026-11-26", "Diputados de hoy en los parlamentos de otros países: en la página de cada país, un hemiciclo con las personas que hoy tienen el escaño, agrupadas por partido; al hacer clic en un escaño sale su ficha (circunscripción, nacimiento, estudios y profesión) y hay la lista completa. Todo de Wikidata (CC0): los cargos de diputado sin fecha de fin y el partido sin fecha de fin. Solo se publica un país si Wikidata tiene entre el 90 % y el 105 % de los escaños y conoce el partido de al menos el 80 % de los diputados; si no, se queda sin fichas.",
     "Diputats d'avui als parlaments d'altres països: a la pàgina de cada país, un hemicicle amb les persones que avui tenen l'escó, agrupades per partit; en clicar un escó en surt la fitxa (circumscripció, naixement, estudis i professió) i hi ha la llista completa. Tot de Wikidata (CC0): els càrrecs de diputat sense data de fi i el partit sense data de fi. Només es publica un país si Wikidata hi té entre el 90 % i el 105 % dels escons i coneix el partit d'almenys el 80 % dels diputats; si no, es queda sense fitxes."),
    ("2026-11-26", "Elecciones anteriores en otros países: en la página de cada país, el voto de los principales partidos en las elecciones legislativas desde el 2000 (gráfico y tabla, con los escaños y la participación). Las elecciones salen de Wikidata (CC0) y los resultados, del cuadro resumen de cada artículo de Wikipedia (CC BY-SA 4.0); los escaños solo se muestran si suman la cámara.",
     "Eleccions anteriors a altres països: a la pàgina de cada país, el vot dels principals partits a les eleccions legislatives des del 2000 (gràfic i taula, amb els escons i la participació). Les eleccions surten de Wikidata (CC0) i els resultats, del quadre resum de cada article de la Viquipèdia (CC BY-SA 4.0); els escons només es mostren si sumen la cambra."),
    ("2026-11-26", "Valoración de institutos en otros países: en la página de cada país, qué instituto acertó más en su última elección (la última encuesta de cada uno del mes anterior contra el resultado: error medio por partido y error en la distancia entre los dos primeros), y un resumen de todos los países en la página de valoración de institutos. Encuestas y resultados de Wikipedia.",
     "Valoració d'instituts a altres països: a la pàgina de cada país, quin institut la va encertar més a la seva última elecció (l'última enquesta de cadascun del mes d'abans contra el resultat: error mitjà per partit i error en la distància entre els dos primers), i un resum de tots els països a la pàgina de valoració d'instituts. Enquestes i resultats de la Viquipèdia."),
    ("2026-11-25", "Guías «Cómo se vota» de 24 parlamentos de otros países (los proporcionales que la web simula), con la media de encuestas de hoy: las reglas de cada ley (método, primer divisor, umbral, prima de mayoría), los escaños con la ley y con otros métodos y sin umbral, el voto que se queda sin escaño y el índice de Gallagher; y una página con todos los países, que explica en texto cómo se vota donde los escaños no se pueden simular. Corregido: en Suecia, la columna «Blue-Yellow» de las tablas de Wikipedia es la suma de un bloque de partidos y se contaba como un partido más (52 % y 124 escaños); ahora se descarta, como los otros bloques.",
     "Guies «Com es vota» de 24 parlaments d'altres països (els proporcionals que la web simula), amb la mitjana d'enquestes d'avui: les regles de cada llei (mètode, primer divisor, llindar, prima de majoria), els escons amb la llei i amb altres mètodes i sense llindar, el vot que es queda sense escó i l'índex de Gallagher; i una pàgina amb tots els països, que explica en text com es vota allà on els escons no es poden simular. Corregit: a Suècia, la columna «Blue-Yellow» de les taules de Wikipedia és la suma d'un bloc de partits i es comptava com un partit més (52 % i 124 escons); ara es descarta, com els altres blocs."),
    ("2026-11-25", "Guías «Cómo se vota» de los diez parlamentos autonómicos con varias circunscripciones (Andalucía, Aragón, Asturias, Baleares, Canarias, Castilla-La Mancha, Cataluña, Comunidad Valenciana, Galicia y País Vasco): reglas, electores por escaño, el porcentaje que hacía falta para entrar, un reparto d'Hondt paso a paso, quién se quedó fuera por el umbral y el mismo voto con una sola circunscripción (índice de Gallagher). Con el resultado de cada circunscripción de la última elección (Wikipedia); repartido con esos porcentajes salen los mismos escaños que en la realidad en las diez.",
     "Guies «Com es vota» dels deu parlaments autonòmics amb diverses circumscripcions (Andalusia, Aragó, Astúries, les Balears, Canàries, Castella-la Manxa, Catalunya, la Comunitat Valenciana, Galícia i el País Basc): regles, electors per escó, el percentatge que calia per entrar, un repartiment d'Hondt pas a pas, qui es va quedar fora pel llindar i el mateix vot amb una sola circumscripció (índex de Gallagher). Amb el resultat de cada circumscripció de l'última elecció (Wikipedia); repartit amb aquests percentatges surten els mateixos escons que en la realitat a les deu."),
    ("2026-11-25", "Corregido: en la prueba del método con las generales anteriores y en la valoración de institutos, cuando un instituto publica dos filas con la misma fecha y muestra (el CIS pone la estimación y, debajo, el voto directo), el cálculo se quedaba con la segunda; ahora, con la primera, como la base de datos de la web. Cambia el error del método de la web en abril de 2019 (de 1,23 a 1,27 puntos) y en noviembre de 2019 (de 1,77 a 1,49); los institutos no cambian. Preparado para el 29N: en cuanto esté el resultado, la valoración de institutos incluye el 29N y el error de la previsión se calibra también con las generales españolas de 2016 a 2026.",
     "Corregit: a la prova del mètode amb les generals anteriors i a la valoració d'instituts, quan un institut publica dues files amb la mateixa data i mostra (el CIS hi posa l'estimació i, a sota, el vot directe), el càlcul es quedava la segona; ara, la primera, com la base de dades de la web. Canvia l'error del mètode de la web a l'abril del 2019 (d'1,23 a 1,27 punts) i al novembre del 2019 (d'1,77 a 1,49); els instituts no canvien. Preparat per al 29N: tan bon punt hi hagi el resultat, la valoració d'instituts inclou el 29N i l'error de la previsió es calibra també amb les generals espanyoles del 2016 al 2026."),
    ("2026-11-23", "Perfiles de votantes, más concretos (decisión editorial). Grupos nuevos: dieciocho perfiles cruzados (jóvenes que trabajan, autónomos, jubilados con pocos ingresos, gente del campo, católicos practicantes mayores, militares y policías…), los nacidos fuera de España por región de origen (Venezuela; Colombia, Ecuador, Perú y Bolivia; Cono Sur; Caribe, Centroamérica, México y Brasil; Europa occidental y Norteamérica; resto del mundo) y por cómo tienen la nacionalidad, y el eje nacional: en Cataluña, Euskadi y Navarra y Galicia, quien vota un partido independentista o nacionalista y quien vota uno estatal (los barómetros del CIS no preguntan por la independencia: sale del partido que votarían). Las fichas de partido incluyen también los grupos por origen, religión e ideología. Cada grupo tiene propuestas concretas para sus temas, y cada ficha un catálogo de entre 46 y 117 propuestas en veintinueve temas, en la orientación del partido: son de redacción editorial, no preguntas del CIS. Ocho preguntas más de los barómetros (decretos de vivienda, competencias de vivienda e incendios, Marruecos, Ceuta y Melilla, el papa y la polarización). Todo son agregados; el aviso del Reglamento (UE) 2024/900, artículo 18, sigue en cada ficha.",
     "Perfils de votants, més concrets (decisió editorial). Grups nous: divuit perfils creuats (joves que treballen, autònoms, jubilats amb pocs ingressos, gent del camp, catòlics practicants grans, militars i policies…), els nascuts fora d'Espanya per regió d'origen (Veneçuela; Colòmbia, l'Equador, el Perú i Bolívia; el Con Sud; el Carib, Centreamèrica, Mèxic i el Brasil; l'Europa occidental i l'Amèrica del Nord; la resta del món) i per com tenen la nacionalitat, i l'eix nacional: a Catalunya, Euskadi i Navarra i Galícia, qui vota un partit independentista o nacionalista i qui en vota un d'estatal (els baròmetres del CIS no pregunten per la independència: surt del partit que votarien). Les fitxes de partit inclouen també els grups per origen, religió i ideologia. Cada grup té propostes concretes per als seus temes, i cada fitxa un catàleg d'entre 46 i 117 propostes en vint-i-nou temes, en l'orientació del partit: són de redacció editorial, no preguntes del CIS. Vuit preguntes més dels baròmetres (decrets d'habitatge, competències d'habitatge i d'incendis, el Marroc, Ceuta i Melilla, el papa i la polarització). Tot són agregats; l'avís del Reglament (UE) 2024/900, article 18, continua a cada fitxa."),
    ("2026-11-23", "Jornada del 29N: la participación oficial (avances de las 14 y las 18 h y final) se publica en cuanto la da el Ministerio del Interior, con la participación final estimada (avance × lo que creció la participación desde esa hora en 2016, 2019 y 2023). Qué significaría para los escaños, con los modelos del simulador (CIS, hipótesis clásica y techo de la derecha), solo a partir de las 20 h, cuando acaba la veda (LOREG, artículo 69.7). Corregido: en la hipótesis clásica, Adelante Andalucía contaba en la derecha (era el código de Aliança Catalana).",
     "Jornada del 29N: la participació oficial (avanços de les 14 i les 18 h i final) es publica tan bon punt la dona el Ministeri de l'Interior, amb la participació final estimada (avanç × el que va créixer la participació des d'aquella hora el 2016, el 2019 i el 2023). Què voldria dir per als escons, amb els models del simulador (CIS, hipòtesi clàssica i sostre de la dreta), només a partir de les 20 h, quan s'acaba la veda (LOREG, article 69.7). Corregit: a la hipòtesi clàssica, Adelante Andalucía comptava a la dreta (era el codi d'Aliança Catalana)."),
    ("2026-11-23", "Simulador: opción «techo de la derecha». Hipótesis editorial: PP y Vox no pasan de 12 millones de votos (el máximo de los bloques históricos es 11,3 millones, en 2023). Si un escenario les da más, los que sobran se abstienen igual en cada provincia y el resto de partidos conserva sus votos. Con la participación de 2023 no cambia nada (11,9 millones); con un 75 % u 80 % sí. Es una opción que se activa a mano: la proyección y la previsión no la usan.",
     "Simulador: opció «sostre de la dreta». Hipòtesi editorial: PP i Vox no passen de 12 milions de vots (el màxim dels blocs històrics és d'11,3 milions, el 2023). Si un escenari els en dona més, els que sobren s'abstenen igual a cada província i la resta de partits conserva els seus vots. Amb la participació del 2023 no canvia res (11,9 milions); amb un 75 % o un 80 %, sí. És una opció que s'activa a mà: la projecció i la previsió no la fan servir."),
    ("2026-11-23", "Simulador, escenarios de participación: comprobación en votos. Para cada participación, el voto válido y los votos de PP + Vox y de PSOE + Frente Amplio + Podemos como parte del censo, comparados con las generales de 1996 a 2023 (en parte del censo la derecha ha ido siempre del 28,0 % al 30,4 %; la izquierda estatal, del 24,3 % al 37,1 %). Avisa cuando un escenario no tiene precedentes; no cambia ninguna cifra.",
     "Simulador, escenaris de participació: comprovació en vots. Per a cada participació, el vot vàlid i els vots de PP + Vox i de PSOE + Frente Amplio + Podemos com a part del cens, comparats amb les generals de 1996 a 2023 (en part del cens la dreta ha anat sempre del 28,0 % al 30,4 %; l'esquerra estatal, del 24,3 % al 37,1 %). Avisa quan un escenari no té precedents; no canvia cap xifra."),
    ("2026-11-22", "Perfiles de votantes: una ficha por partido (los doce con muestra en el CIS y Coalición Canaria, solo con el modelo). Para cada grupo de edad, sexo, estudios, trabajo, clase, ingresos, estado civil y municipio, qué problemas citan los votantes que el partido tiene a su alcance y qué propuestas destacan en el grupo (3 puntos o más sobre la media), las propuestas puente (más apoyo entre los que puede ganar que entre los suyos) y los escaños que se juega. Los partidos de una comunidad se comparan con su comunidad. No hay grupos por ideología, religión ni origen (Reglamento (UE) 2024/900, artículo 18). Corregido: en los microdatos, Aliança Catalana se contaba como Adelante Andalucía, y Adelante Andalucía como «otros».",
     "Perfils de votants: una fitxa per partit (els dotze amb mostra al CIS i Coalición Canaria, només amb el model). Per a cada grup d'edat, sexe, estudis, feina, classe, ingressos, estat civil i municipi, quins problemes citen els votants que el partit té a l'abast i quines propostes hi destaquen (3 punts o més sobre la mitjana), les propostes pont (més suport entre els que pot guanyar que entre els seus) i els escons que es juga. Els partits d'una comunitat es comparen amb la seva comunitat. No hi ha grups per ideologia, religió ni origen (Reglament (UE) 2024/900, article 18). Corregit: a les microdades, Aliança Catalana es comptava com a Adelante Andalucía, i Adelante Andalucía com a «altres»."),
    ("2026-11-22", "Previsión (5.000 simulaciones): donde la proyección ya se ha acercado a una encuesta de la comunidad o de la circunscripción con peso w, el error del modelo que se simula allí se multiplica por la raíz de 1 − w: es lo que queda de incertidumbre al promediar dos estimaciones independientes. Los escenarios de participación del simulador y su noche electoral salen de la misma proyección.",
     "Previsió (5.000 simulacions): on la projecció ja s'ha acostat a una enquesta de la comunitat o de la circumscripció amb pes w, l'error del model que s'hi simula es multiplica per l'arrel d'1 − w: és la incertesa que queda en fer la mitjana de dues estimacions independents. Els escenaris de participació del simulador i la seva nit electoral surten de la mateixa projecció."),
    ("2026-11-22", "Encuestas de una comunidad o de una circunscripción, vía Wikipedia: el reparto entre los partidos que preguntan se acerca a su media. Comunidades: Canarias, Comunitat Valenciana, Aragón (CHA y Sumar, sumados en CHA-Frente Amplio Aragón), Cataluña, Galicia, Madrid, Murcia, Navarra y Euskadi. Circunscripciones: las cuatro gallegas, las tres vascas, las tres valencianas, Cádiz, Las Palmas y Santa Cruz de Tenerife, sobre la provincia ya acercada a su comunidad. Peso: el error del modelo (0,50 en una comunidad, 0,57 en una provincia) frente al error de las medias de encuestas (0,59), suponiendo que la mitad es común a todas las casas; se parte por dos cada 30 días desde la encuesta más reciente (hoy, del 14 % de Aragón al 47 % de Canarias). El total de esos partidos y el resto no cambian. Baleares y las demás comunidades: Wikipedia solo da escaños. León, fuera: la encuesta de SyM pone un 10,3 % en la columna de Podemos y no se sabe de qué lista es.",
     "Enquestes d'una comunitat o d'una circumscripció, via Wikipedia: el repartiment entre els partits que pregunten s'acosta a la seva mitjana. Comunitats: Canàries, País Valencià, Aragó (CHA i Sumar, sumats a CHA-Frente Amplio Aragón), Catalunya, Galícia, Madrid, Múrcia, Navarra i Euskadi. Circumscripcions: les quatre gallegues, les tres basques, les tres valencianes, Cadis, Las Palmas i Santa Cruz de Tenerife, sobre la província ja acostada a la seva comunitat. Pes: l'error del model (0,50 en una comunitat, 0,57 en una província) davant de l'error de les mitjanes d'enquestes (0,59), suposant que la meitat és comuna a totes les cases; es parteix per dos cada 30 dies des de l'enquesta més recent (avui, del 14 % de l'Aragó al 47 % de Canàries). El total d'aquests partits i la resta no canvien. Balears i les altres comunitats: Wikipedia només dona escons. Lleó, fora: l'enquesta de SyM posa un 10,3 % a la columna de Podemos i no se sap de quina llista és."),
    ("2026-11-22", "El último escaño, en votos: cuántos votos le faltan al primero que se queda fuera en cada provincia (los demás quietos), el reparto d'Hondt de cada provincia dibujado como una escala de barras y, para cada partido, su último diputado (cuántos votos puede perder antes de perderlo) y el siguiente (cuántos le faltan).",
     "L'últim escó, en vots: quants vots li falten al primer que es queda fora a cada província (els altres quiets), el repartiment d'Hondt de cada província dibuixat com una escala de barres i, per a cada partit, el seu últim diputat (quants vots pot perdre abans de perdre'l) i el següent (quants li'n falten)."),
    ("2026-11-21", "Simulador: escenarios de participación (votante probable del CIS e hipótesis clásica, contrastada con 2016-2023) y constructor de mayorías.",
     "Simulador: escenaris de participació (votant probable del CIS i hipòtesi clàssica, contrastada amb 2016-2023) i constructor de majories."),
    ("2026-11-21", "Guía «Cómo se vota al Congreso» con los números de 2023: votos por escaño en cada provincia, reparto d'Hondt paso a paso y dónde importa el umbral del 3 %.",
     "Guia «Com es vota al Congrés» amb els números del 2023: vots per escó a cada província, repartiment d'Hondt pas a pas i on importa el llindar del 3 %."),
    ("2026-11-21", "Simulador: el mismo voto con otro sistema (una sola circunscripción, Sainte-Laguë, proporcional puro) con el índice de desproporción de Gallagher, y ficha de cada provincia al tocar el mapa.",
     "Simulador: el mateix vot amb un altre sistema (una sola circumscripció, Sainte-Laguë, proporcional pur) amb l'índex de desproporció de Gallagher, i fitxa de cada província en tocar el mapa."),
    ("2026-11-21", "Para medios y docentes: tres gráficos para insertar (media, escaños y probabilidad de mayoría) con licencia CC BY-SA 4.0, y propuestas para usar la web en clase.",
     "Per a mitjans i docents: tres gràfics per inserir (mitjana, escons i probabilitat de majoria) amb llicència CC BY-SA 4.0, i propostes per fer servir la web a classe."),
    ("2026-11-21", "Simulador abierto también para 24 parlamentos de otros países, con el método y el umbral de cada ley (sin tocar nada, da los mismos escaños que la página de cada país).",
     "Simulador obert també per a 24 parlaments d'altres països, amb el mètode i el llindar de cada llei (sense tocar res, dona els mateixos escons que la pàgina de cada país)."),
    ("2026-11-21", "Simulador abierto también para nueve parlamentos autonómicos y con los resultados de 2016 y 2019 como punto de partida (reproducen exactamente los escaños reales). Corregido: el PSOE de Galicia, el País Vasco y Baleares no se emparejaba con su resultado anterior en el reparto por circunscripciones.",
     "Simulador obert també per a nou parlaments autonòmics i amb els resultats del 2016 i el 2019 com a punt de partida (reprodueixen exactament els escons reals). Corregit: el PSOE de Galícia, el País Basc i les Balears no s'aparellava amb el seu resultat anterior al repartiment per circumscripcions."),
    ("2026-11-21", "Quién gobierna el mundo: mapa de los jefes de gobierno por la posición política de su partido según Wikidata, con la parte de la población y del PIB mundial de cada familia.",
     "Qui governa el món: mapa dels caps de govern per la posició política del seu partit segons Wikidata, amb la part de la població i del PIB mundial de cada família."),
    ("2026-11-21", "Simulador electoral abierto: el usuario mueve el voto de cada partido en toda España o por comunidad y ve el reparto provincia por provincia, el mapa y una noche electoral. No es una previsión.",
     "Simulador electoral obert: l'usuari mou el vot de cada partit a tot Espanya o per comunitat i veu el repartiment província per província, el mapa i una nit electoral. No és una previsió."),
    ("2026-11-20", "Voto por colectivos con los microdatos del CIS (voto + simpatía, ponderado): sexo, edad, lugar de nacimiento, estudios, trabajo, profesión, clase, ingresos, religión, ideología, estado civil y tamaño del municipio. Grupos de menos de 100 entrevistas, fuera.",
     "Vot per col·lectius amb les microdades del CIS (vot + simpatia, ponderat): sexe, edat, lloc de naixement, estudis, feina, professió, classe, ingressos, religió, ideologia, estat civil i mida del municipi. Grups de menys de 100 entrevistes, fora."),
    ("2026-11-20", "Termómetro de conversación: cuánto se habla de cada partido en Bluesky y en Wikipedia, al lado de su voto en las encuestas. No entra en la media: en 2023 la atención no predijo el voto.",
     "Termòmetre de conversa: quant es parla de cada partit a Bluesky i a la Viquipèdia, al costat del seu vot a les enquestes. No entra a la mitjana: el 2023 l'atenció no va predir el vot."),
    ("2026-11-19", "Ocho elecciones más: Madrid, Cantabria, Baleares, Canarias, País Vasco y Melilla, y los ayuntamientos de Madrid y Sevilla. En autonómicas y municipales sin ninguna encuesta de los últimos 90 días, la media usa las de los últimos 12 meses y la página lo avisa.",
     "Vuit eleccions més: Madrid, Cantàbria, Balears, Canàries, País Basc i Melilla, i els ajuntaments de Madrid i Sevilla. A les autonòmiques i municipals sense cap enquesta dels últims 90 dies, la mitjana fa servir les dels últims 12 mesos i la pàgina ho avisa."),
    ("2026-11-15", "Previsión con probabilidades también en las autonómicas, las municipales y los parlamentos proporcionales de otros países.",
     "Previsió amb probabilitats també a les autonòmiques, les municipals i els parlaments proporcionals d'altres països."),
    ("2026-10-26", "Fuera las encuestas internas de los partidos.",
     "Fora les enquestes internes dels partits."),
    ("2026-11-01", "Fuera un sondeo interno de Vox publicado por The Objective.",
     "Fora un sondeig intern de Vox publicat per The Objective."),
    ("2026-11-10", "Previsión con probabilidades, datos abiertos, API y valoración de los institutos.",
     "Previsió amb probabilitats, dades obertes, API i valoració dels instituts."),
    ("2026-12-29", "El resultado real que muestra la web pasa a ser el del 29N (recuento provisional del Ministerio del Interior, municipio a municipio, vía votomunicipal.es); el simulador y la guía del sistema electoral siguen con el de 2023.",
     "El resultat real que mostra la web passa a ser el del 29N (recompte provisional del Ministeri de l'Interior, municipi a municipi, via votomunicipal.es); el simulador i la guia del sistema electoral continuen amb el del 2023."),
]


def _local_thousands(stats, lang):
    """Les xifres ja formatades amb punt de milers ("24.284.335"), amb el separador
    de l'idioma: coma en angles, espai fi en frances."""
    sep = i18n.thousands_sep(lang)
    if sep == ".":
        return stats
    return {k: (v.replace(".", sep) if isinstance(v, str) and re.fullmatch(r"\d{1,3}(\.\d{3})+", v) else v)
            for k, v in stats.items()}


def method_page(env, cfg, stats):
    """La metodologia sencera. Es la pagina que fa creible tota la resta."""
    from .. import forecast as fc, pollsters
    from .rating import LABEL
    rating = pollsters.load() or {}
    backtest = [{"label": LABEL.get(e["id"], e["id"]), "id": e["id"], "n": e["backtest"]["n"],
                 "cutoff": e["backtest"]["cutoff"], "current": e["backtest"]["current"]["mae"],
                 "plain": e["backtest"]["plain"]["mae"], "pollster": e["mean_mae"]}
                for e in rating.get("elections", []) if e.get("backtest")]
    sig, sig_n, sig_c = fc.calibrated_sigma()
    model = {"sims": fc.N_SIMS, "sigma": round(sig, 2), "local": fc.LOCAL, "regional": fc.REGIONAL, "cap": fc.CAP,
             "sig_n": sig_n, "sig_c": sig_c, "turnout_sd": fc.TURNOUT_SD,
             "e30": round(sig * 30 ** 0.5, 1), "e7": round(sig * 7 ** 0.5, 1)}
    for lang in i18n.langs_for("method"):
        i18n.CURRENT.set(lang)
        log = [{"date": _fdate(d), "text": es if lang == "es" else ca} for d, es, ca in sorted(METHOD_LOG, key=lambda x: x[0])]
        canonical = i18n.page_url("method", lang)
        html = render_page(
            env, cfg, "method.html.j2", lang, canonical,
            {lg: i18n.page_url("method", lg) for lg in i18n.langs_for("method")},
            i18n.pick(es="Metodología · cómo se calcula la estimación",
                      ca="Metodologia · com es calcula l'estimació",
                      fr="Méthodologie · comment l'estimation est calculée",
                      en="Methodology · how the estimate is calculated",
                      it="Metodologia · come si calcola la stima"),
            i18n.pick(es="Cómo se recogen las encuestas, cómo se pondera la media y cómo se "
                         "proyecta sobre cada municipio. Con el contraste del modelo contra 2023.",
                      ca="Com es recullen les enquestes, com es pondera la mitjana i com es "
                         "projecta sobre cada municipi. Amb el contrast del model contra el 2023.",
                      fr="Comment les sondages sont recueillis, comment la moyenne est pondérée et comment "
                         "elle est projetée sur chaque commune. Avec la vérification du modèle sur 2023.",
                      en="How the polls are collected, how the average is weighted and how it is "
                         "projected onto each municipality. With the model checked against 2023.",
                      it="Come si raccolgono i sondaggi, come si pondera la media e come si "
                         "proietta su ogni comune. Con la verifica del modello sul 2023."),
            stats=_local_thousands(stats, lang), baseline_year=BASELINE_YEAR, backtest=backtest, model=model, log=log,
            es_method=i18n.link("method", "es"),
            fmt=_fmt, fdate=_fdate)
        write(DIST / canonical.strip("/") / "index.html", html)


def map_page(env, cfg):
    held = result_anchor() is not None      # 29N fet i encara sense enquestes noves
    for lang in i18n.langs_for("map"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("map", lang)
        if held:
            desc = (i18n.tr2(lang == "es", "Mapa interactivo con el resultado real de 2023 y el del 29N (oficial en el "
                    "total estatal, estimado por territorio) en cada municipio, provincia y "
                    "comunidad de España, con los escaños oficiales.", "Mapa interactiu amb el resultat real del 2023 i el del 29N (oficial en el "
                    "total estatal, estimat per territori) a cada municipi, província i "
                    "comunitat d'Espanya, amb els escons oficials."))
        else:
            desc = (i18n.tr2(lang == "es", "Mapa interactivo con el resultado real de 2023 y la estimación de voto "
                    "de hoy en cada municipio, provincia y comunidad de España. Pasa el "
                    "cursor para ver el reparto completo.", "Mapa interactiu amb el resultat real del 2023 i l'estimació de vot "
                    "d'avui a cada municipi, província i comunitat d'Espanya. Passa-hi el "
                    "cursor per veure el repartiment sencer."))
        html = render_page(
            env, cfg, "map.html.j2", lang, canonical,
            {lg: i18n.page_url("map", lg) for lg in i18n.langs_for("map")},
            (i18n.tr2(lang == "es", "Mapa electoral interactivo de España: 8.131 municipios", "Mapa electoral interactiu d'Espanya: 8.131 municipis")),
            desc,
            map_heading=(i18n.tr2(lang == "es", "Mapa electoral de España", "Mapa electoral d'Espanya")),
            kind="general", sw=_switcher("map", lang))
        write(DIST / canonical.strip("/") / "index.html", html)


_ANCHOR: dict = {}


def result_anchor():
    """El resultat oficial de les generals quan ja s'han fet i encara no hi ha
    cap enquesta posterior (veda.py, 1/12/2026); si no, None. Llavors la
    portada mostra el resultat i no l'estimacio del model."""
    if "v" not in _ANCHOR:
        general = next((e for e in load_sources()["elections"] if e["id"] == "es-general"), None)
        value = None
        if veda.status(general) == "resultat":
            from .. import db
            n = db.connect().execute("SELECT MAX(n_polls) FROM aggregate WHERE election_id = ? AND scope_code = ''",
                                     (ELECTION,)).fetchone()[0]
            value = veda.result(general) if not n else None
        _ANCHOR["v"] = value
    return _ANCHOR["v"]


def home_page(env, cfg, data, urls, highlights):
    # El simulador de coalicions a escala estatal: les 52 circumscripcions
    # alhora. La portada ES la pagina d'Espanya; no cal inventar-ne una altra.
    sim = simulator_for(data, "national", "ES")
    sim_json = (json.dumps(sim, ensure_ascii=False).replace("<", "\u003c")
                if sim else None)
    # Avis de veda electoral o de sondeigs a peu d'urna (generals, veda.py).
    general = next((e for e in load_sources()["elections"] if e["id"] == "es-general"), None)
    status = veda.status(general)
    notice = {"veda": "notice_veda", "peu_urna_obert": "notice_exit_polls",
              "resultat": "notice_new_polls"}.get(status)
    # Despres del 29N (1/12/2026): sense cap enquesta posterior, la portada
    # mostra el resultat oficial. El model aplicat al resultat estatal no el
    # reprodueix (PSOE 127 i PP 117 contra 116 i 134): no es pot dir estimacio.
    official = result_anchor()
    if official:
        notice = "notice_result"
        seats_off = official.get("seats") or {}
        highlights = sorted(
            ({**parties.meta(p, "ES", ELECTION), "share": float(v), "seats": seats_off.get(p),
              "ideo": parties.ideology(p, "ES")} for p, v in (official.get("shares") or {}).items()
             if float(v) >= 0.5),
            key=lambda h: -h["share"])
    # Despres del 29N amb enquestes de les properes generals (29/12/2026): el
    # resultat del 29N te seccio propia a la portada i l'estimacio que ve
    # darrere ja es la de les properes generals.
    res29 = None
    if status == "resultat" and not official:
        got = veda.result(general) or {}
        seats_r = {p: int(n) for p, n in (got.get("seats") or {}).items()}
        shares_r = {p: float(v) for p, v in (got.get("shares") or {}).items()}
        if shares_r:
            res29 = {"shares": shares_r,
                     "rows": sorted(({**parties.meta(p, "ES", ELECTION), "code": p, "share": v,
                                      "seats": seats_r.get(p), "ideo": parties.ideology(p, "ES")}
                                     for p, v in shares_r.items() if v >= 0.5),
                                    key=lambda h: -h["share"]),
                     "chamber": [{**parties.meta(p, "ES", ELECTION), "code": p, "seats": n}
                                 for p, n in sorted(seats_r.items(), key=lambda x: -x[1]) if n]}
    # Les autonomiques i municipals amb pagina propia (`parent: spain`, 06/11/2026).
    elections = abroad_elections()
    subs = []
    from .. import db
    leaders = leaders_view(db.connect(), "spain")
    # El Congres sencer per a l'hemicicle (cambra.js): tots els partits amb escons,
    # no nomes els deu de la taula.
    congress = [{**parties.meta(p, "ES", ELECTION), "code": p, "seats": n}
                for p, n in db.connect().execute(
                    """SELECT party, seats FROM seat_projection
                       WHERE election_id = ? AND level = 'chamber' AND seats > 0
                       ORDER BY seats DESC""", (ELECTION,))]
    if official:
        congress = [{**parties.meta(p, "ES", ELECTION), "code": p, "seats": n}
                    for p, n in sorted((official.get("seats") or {}).items(), key=lambda x: -x[1]) if n]
    # Majories possibles amb el resultat oficial (2/12/2026): combinacions d'un o
    # dos partits que arriben a 176 i en que no en sobra cap. Nomes aritmetica.
    majorities = None
    if official and congress:
        from itertools import combinations
        seat = {g["code"]: g["seats"] for g in congress}
        meta = {g["code"]: g for g in congress}
        found = []
        for k in (1, 2):
            for combo in combinations(seat, k):
                s = sum(seat[c] for c in combo)
                if s >= 176 and all(s - seat[c] < 176 for c in combo):
                    found.append({"parties": [meta[c] for c in combo], "seats": s})
        found.sort(key=lambda m: (len(m["parties"]), -m["seats"]))
        rest = [g for g in congress if g["code"] not in ("PP", "VOX")]
        majorities = {"list": found, "rest_seats": sum(g["seats"] for g in rest),
                      "rest_n": len(rest), "total": sum(seat.values())}
    # Qui seu a cada escó (15/11/2026): un JSON per idioma que cambra.js carrega
    # per obrir la fitxa de cada diputat, i la mateixa llista en HTML.
    from . import people as peoplelib
    try:
        if official and not data.get("official"):
            # Sense escons oficials per provincia no se sap qui ha sortit.
            raise LookupError("resultat oficial: sense escons per circumscripcio")
        pdata = data
        if res29:
            # Amb la seccio del 29N, la llista de noms es la dels escollits.
            from .build import seats_29n
            s29 = seats_29n()
            if not s29:
                raise LookupError("sense escons oficials del 29N per circumscripcio")
            pdata = {**data, "seats_proj": s29["seats"]}
        people = peoplelib.congress(pdata, urls)
        people_url = peoplelib.write(DIST, people)
    except Exception as exc:                          # noqa: BLE001
        if not official:
            print(f"      avis: fitxes dels diputats no generades ({type(exc).__name__}: {exc})")
        people, people_url = {}, {}
    # Previsio amb probabilitats (pla de ruta, 10/11/2026): 5.000 simulacions.
    # Llavor fixa: la mateixa base dona sempre les mateixes xifres.
    from .. import forecast as forecastlib
    try:
        # Despres de l'eleccio no hi ha previsio: la propera no te data.
        fc = None if status == "resultat" else forecastlib.simulate(
            db.connect(), ELECTION, n=forecastlib.N_SIMS, seed=2911)
    except Exception as exc:                          # noqa: BLE001
        print(f"      avis: previsio no calculada ({exc})")
        fc = None
    if fc:
        meta = {r["code"]: r for r in congress}
        for r in fc["parties"]:
            m = meta.get(r["code"]) or parties.meta(r["code"], "ES", ELECTION)
            r.update({"name": m["name"], "color": m["color"]})
        for b in fc.get("by_turnout") or []:
            for r in b["parties"]:
                m = meta.get(r["code"]) or parties.meta(r["code"], "ES", ELECTION)
                r.update({"name": m["name"], "color": m["color"]})
        peak = max(c for _, c in fc["right_hist"]) or 1
        fc["bars"] = [{"x": x, "h": c / peak, "maj": x >= fc["majority"]} for x, c in fc["right_hist"]]
    if cfg.get("_abroad"):
        conn = db.connect()
        for eid in cfg["_abroad"]:
            if elections[eid].get("parent") == "spain":
                d = abroad_data(conn, eid)
                if d:
                    subs.append(sub_card(d))
        subs.sort(key=lambda c: parties.slug(c["names"]["ca"]))
    try:
        from . import seatgrid
        if official:
            raise LookupError("resultat oficial: el repartiment per provincia seria del model")
        sg = seatgrid.build(sim, lambda p: {**parties.meta(p, "ES", ELECTION),
                                            **({"name": "Sumar"} if p == "SUMAR" else {})},
                            lambda p: parties.position(p, "ES") or 999)
    except Exception as exc:                              # noqa: BLE001
        if not official:
            print(f"     avis: repartiment d'un cop d'ull no generat ({type(exc).__name__}: {exc})")
        sg = None
    # Mapa d'escons per provincia (16/12/2026, site/seatmap.py): els mateixos
    # escons de les caselles, com a punts sobre el mapa de provincies.
    es_map = None
    if sg:
        try:
            from . import seatmap as seatmaplib
            from .sandbox import _province_paths
            paths = _province_paths(ROOT)
            pts = [p for d in paths.values() for ring in seatmaplib._rings(d) for p in ring]
            w, h = max(x for x, _ in pts) + 12, max(y for _, y in pts) + 12
            units = [{"code": t["code"], "name": t["name"], "d": paths.get(t["code"], "")} for t in sg["tiles"]]
            by_unit = {}
            for tile in sg["tiles"]:
                for s in tile["seq"]:
                    by_unit.setdefault(tile["code"], {})
                    by_unit[tile["code"]][s["p"]] = by_unit[tile["code"]].get(s["p"], 0) + 1
            totals = {}
            for got in by_unit.values():
                for p, n in got.items():
                    totals[p] = totals.get(p, 0) + n
            meta = {p: parties.meta(p, "ES", ELECTION) for p in totals}
            order = sorted(totals, key=lambda p: -totals[p])
            built = seatmaplib.build(units, by_unit, meta, order, round(w), round(h))
            if built:
                es_map = {"map": built, "x": {"insets": [], "units": {"ca": "províncies", "es": "provincias"}}}
        except Exception as exc:                          # noqa: BLE001
            print(f"     avis: mapa d'escons per provincia no generat ({type(exc).__name__}: {exc})")
    try:
        from . import trend as trendlib
        trend = trendlib.build(db.connect(), ELECTION, highlights or [], shift=not official)
        if trend:
            trend["data"] = trendlib.interactive(db.connect(), ELECTION, highlights or [], since="2023-07-23",
                                                 election_day=(general or {}).get("election_date"),
                                                 marks=[("2023-07-23", "23J")]
                                                 + ([("2026-11-29", "29N")] if status == "resultat" else []),
                                                 shift=not official)
            trend["shifted"] = not official
    except Exception as exc:                              # noqa: BLE001
        print(f"     avis: grafic d'evolucio no generat ({type(exc).__name__}: {exc})")
        trend = None
    # Jornada del 29N (nit.py): la participacio oficial sempre; els escons que en
    # surten, nomes quan tanquen els col.legis (veda, LOREG art. 69.7).
    from .. import nit as nitlib
    nit_raw = nitlib.load()

    def nit_view(lang):
        if not nit_raw.get("stages"):
            return None
        es = lang == "es"
        c = lambda x: f"{x:.1f}".replace(".", ",")                       # noqa: E731
        lab = {"14h": ("Avance de las 14:00", "Avanç de les 14:00"), "18h": ("Avance de las 18:00", "Avanç de les 18:00"),
               "final": ("Final", "Final")}
        stages = []
        for k in nitlib.STAGES:
            if k in nit_raw["stages"]:
                v, ref = nit_raw["stages"][k]["value"], nitlib.HISTORY["2023"][k]
                stages.append({"label": i18n.pair(lab[k], es), "value_s": c(v), "ref_s": c(ref), "diff": v - ref,
                               "diff_s": ("+" if v >= ref else "−") + c(abs(v - ref))})
        pr = nit_raw.get("projection") or {}
        names = {("cis", False): ("Según quién dice que irá a votar (CIS)", "Segons qui diu que anirà a votar (CIS)"),
                 ("cis", True): ("CIS + techo de la derecha", "CIS + sostre de la dreta"),
                 ("classic", False): ("Clásica: más participación, más izquierda", "Clàssica: més participació, més esquerra"),
                 ("classic", True): ("Clásica + techo de la derecha", "Clàssica + sostre de la dreta")}
        sc = []
        for i, s in enumerate((nit_raw.get("scenarios") or {}).get("mid") or []):
            st = s["seats"]
            lo = ((nit_raw["scenarios"].get("lo") or [None] * 4)[i] or {}).get("right")
            hi = ((nit_raw["scenarios"].get("hi") or [None] * 4)[i] or {}).get("right")
            rng = sorted(x for x in (lo, hi) if x is not None)
            sc.append({"label": i18n.pair(names[(s["model"], s["cap"])], es), "pp": st.get("PP", 0),
                       "psoe": st.get("PSOE", 0), "vox": st.get("VOX", 0), "right": s["right"], "invest": s["invest"],
                       "range": f"{rng[0]}-{rng[-1]}" if rng else "–"})
        upd = nit_raw.get("updated", "")
        if status == "resultat":
            sc = []
        return {"stages": stages, "open": veda.polls_closed(general), "held": status == "resultat",
                "projection": {"mid_s": c(pr["mid"]), "lo_s": c(pr["lo"]), "hi_s": c(pr["hi"])} if pr else None,
                "scenarios": sc, "updated_s": (upd[8:10] + "/" + upd[5:7] + " " + upd[11:16]) if len(upd) >= 16 else ""}

    for lang in i18n.langs_for("spain"):
        i18n.CURRENT.set(lang)
        canonical = i18n.page_url("spain", lang)
        html = render_page(
            env, cfg, "home.html.j2", lang, canonical,
            {lg: i18n.page_url("spain", lg) for lg in i18n.langs_for("spain")},
            _SPAIN_TITLE[lang],
            i18n.t("site_description", lang),
            _breadcrumbs(cfg, lang, (i18n.t("nav_spain", lang), canonical)),
            highlights=highlights, majorities=majorities, simulator=None if official else sim_json, baseline_year=BASELINE_YEAR, trend=trend, seatgrid=sg, es_map=es_map,
            notice=notice, subs=subs, leaders=leaders, congress=congress, forecast=fc, nit=nit_view(lang), res29=res29,
            people_url=people_url.get(lang, ""),
            people=[{**c, "members": (people.get(lang) or {}).get("parties", {}).get(c["code"], [])}
                    for c in ((res29 or {}).get("chamber") or congress)] if people else [],
            fmt=_fmt, fdate=_fdate, regions=[
                {"name": data["names"]["region"].get(c, c), "url": urls[("region", c)][lang]}
                for c in sorted(data["names"]["region"],
                                key=lambda c: data["names"]["region"].get(c, ""))
                if ("region", c) in urls])
        write(DIST / canonical.strip("/") / "index.html", html)
        # L'antiga adreca del mapamundi (/ca/enquestes/) envia a la nova portada.
        old = i18n.tr2(lang == "es", "encuestas", "enquestes")
        write(DIST / lang / old / "index.html", _redirect(f"/{lang}/", cfg))

    # L'arrel envia a l'idioma per defecte. Es una redireccio de client perque un
    # allotjament estatic no pot fer un 301 de servidor. L'adreca es RELATIVA:
    # GitHub Pages pot servir el lloc des d'un subdirectori i una barra inicial
    # el trauria fora del projecte.
    default = cfg["site"]["default_language"]
    base = cfg["site"]["base_url"].rstrip("/")
    write(DIST / "index.html",
          '<!doctype html><html lang="es"><head><meta charset="utf-8">'
          f'<meta http-equiv="refresh" content="0; url=./{default}/">'
          f'<link rel="canonical" href="{base}/{default}/">'
          '<title>Polit Bureau</title>'
          '<meta name="robots" content="noindex,follow"></head>'
          f'<body><p><a href="./{default}/">Polit Bureau</a></p></body></html>')
    return fc


def _redirect(target, cfg):
    """Pagina que envia a una altra adreca (un allotjament estatic no fa 301).
    L'adreca relativa a l'arrel: GitHub Pages pot servir des d'un subdirectori."""
    base = cfg["site"]["base_url"].rstrip("/")
    depth = 2
    rel = "../" * depth + target.lstrip("/")
    return ('<!doctype html><html><head><meta charset="utf-8">'
            f'<meta http-equiv="refresh" content="0; url={rel}">'
            f'<link rel="canonical" href="{base}{target}">'
            '<title>Polit Bureau</title>'
            '<meta name="robots" content="noindex,follow"></head>'
            f'<body><p><a href="{rel}">Polit Bureau</a></p></body></html>')


def sitemaps(cfg, urls):
    """Un sitemap per idioma mes un index. El limit son 50.000 URL per fitxer i
    aqui n'hi ha unes vuit mil per idioma, aixi que cap no es queda a prop."""
    base = cfg["site"]["base_url"].rstrip("/")
    today = dt.date.today().isoformat()
    files = []
    for lang in i18n.LANGS:
        entries = [f"/{lang}/"] + [i18n.page_url(k, lang)
                                   for k in ("spain", "countries", "map", "participation", "senate", "society", "opendata", "pollsters", "history", "conversation", "groups", "profiles", "sandbox", "governs", "media", "guide", "strongholds", "method", "legal", "privacy", "cookies")]
        # Pagines que nomes existeixen quan hi ha dades (l'encert del 29N).
        entries += [i18n.page_url(k, lang) for k in cfg.get("_extra_pages", [])]
        # Pagines que un modul escriu amb la seva adreca (fitxes de partit dels perfils).
        entries += (cfg.get("_extra_urls") or {}).get(lang, [])
        if cfg.get("_abroad"):
            elections = abroad_elections()
            entries += [abroad_url(elections[e], lang) for e in cfg["_abroad"]]
        entries += sorted((cfg.get("_abroad_units") or {}).get(lang, []))
        entries += sorted(u[lang] for u in urls.values() if lang in u)
        body = "\n".join(
            f"  <url><loc>{base}{u}</loc><lastmod>{today}</lastmod>"
            f"<changefreq>daily</changefreq></url>" for u in entries)
        name = f"sitemap-{lang}.xml"
        write(DIST / name,
              '<?xml version="1.0" encoding="UTF-8"?>\n'
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
              f"{body}\n</urlset>\n")
        files.append((name, len(entries)))
    # Frances, angles i italia (25/12/2026): nomes les pagines que s'han generat de
    # debo, perque cada seccio hi arriba quan esta traduida (i18n.ENABLED).
    for lang in i18n.EXTRA:
        entries = sorted(i18n.RENDERED[lang])
        if not entries:
            continue
        body = "\n".join(
            f"  <url><loc>{base}{u}</loc><lastmod>{today}</lastmod>"
            f"<changefreq>daily</changefreq></url>" for u in entries)
        name = f"sitemap-{lang}.xml"
        write(DIST / name,
              '<?xml version="1.0" encoding="UTF-8"?>\n'
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
              f"{body}\n</urlset>\n")
        files.append((name, len(entries)))

    index = "\n".join(f"  <sitemap><loc>{base}/{n}</loc><lastmod>{today}</lastmod></sitemap>"
                      for n, _ in files)
    write(DIST / "sitemap.xml",
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          f"{index}\n</sitemapindex>\n")
    write(DIST / "robots.txt",
          "User-agent: *\nAllow: /\n\n"
          f"Sitemap: {base}/sitemap.xml\n")
    # ads.txt: declara qui pot vendre anuncis en aquest domini. Google el fa
    # servir per verificar el lloc; es un fitxer de text i no carrega res al
    # navegador de ningu.
    client = (cfg.get("publicidad") or {}).get("adsense_client") or ""
    if client:
        write(DIST / "ads.txt",
              f"google.com, {client.removeprefix('ca-')}, DIRECT, f08c47fec0942fa0\n")
    return files


def assets(data, urls):
    """Copia el CSS i el JS i escriu les dades que necessita el mapa interactiu."""
    out = DIST / "assets"
    out.mkdir(parents=True, exist_ok=True)
    for name in ("site.css", "site.js", "map.js", "map.css", "coalition.js", "hemi.js", "seccions.js", "sandbox.js", "perfils.js", "charts.js", "lastseat.js",
                 "world.js", "world.json", "relief.jpg", "flags.webp", "favicon.svg"):
        src = WEB / name
        if src.exists():
            shutil.copy2(src, out / name)

    # GitHub Pages passa el lloc per Jekyll si no hi ha aquest fitxer, i Jekyll
    # s'empassa qualsevol carpeta que comenci amb guio baix.
    (DIST / ".nojekyll").write_text("", encoding="utf-8")

    src_geo = geo.GEO_DIR / "es.json"
    if src_geo.exists():
        shutil.copy2(src_geo, out / "es.json")
        gz = src_geo.with_suffix(".json.gz")
        if gz.exists():
            shutil.copy2(gz, out / "es.json.gz")

    # Index del cercador: nom, adreca i nivell de cada territori. Un sol fitxer
    # per a tot el lloc, que el navegador es guarda a la memoria cau.
    index = []
    for (level, code), langs in urls.items():
        name = data["names"][level].get(code)
        if not name:
            continue
        index.append([name, parties.slug(name), level, code,
                      langs.get("es", ""), langs.get("ca", "")])
    index.sort(key=lambda r: (r[2] != "region", r[2] != "province", r[0]))
    body = json.dumps(index, ensure_ascii=False, separators=(",", ":"))
    (DIST / "assets" / "search.json").write_text(body, encoding="utf-8")
    (DIST / "assets" / "search.json.gz").write_bytes(gzip.compress(body.encode("utf-8"), 6))
    return len(index)


# Enquestes d'altres paisos: Franca i Italia (03/11/2026) i, el mateix dia, la
# resta d'Europa. Nomes la mitjana estatal i les enquestes que hi entren: cap
# mapa ni fitxa de municipi. Les eleccions que es publiquen son les que porten
# `pub` a sources.yaml (adreca i nom del pais en cada idioma).

def abroad_elections():
    """{id: config} de les eleccions estrangeres amb pagina, en l'ordre de sources.yaml.
    Les cambres per als escons orientatius venen de config/chambers.yaml."""
    try:
        chambers = yaml.safe_load((ROOT / "config" / "chambers.yaml").read_text(encoding="utf-8"))
    except OSError:
        chambers = {}
    out = {}
    for e in load_sources()["elections"]:
        if e.get("pub"):
            chamber = e.get("chamber") or (chambers or {}).get(e["id"])
            if chamber and chamber.get("ine"):
                # Ajuntaments (19/11/2026): els regidors surten del padro de l'INE i
                # l'escala de la LOREG (municipals.py), no d'un numero escrit a ma.
                from .. import municipals
                s27 = ((municipals.load().get("munis") or {}).get(chamber["ine"]) or {}).get("s27")
                if s27:
                    chamber = {**chamber, "seats": s27}
            out[e["id"]] = {**e, "chamber": chamber} if chamber else e
    return out


def abroad_url(election, lang):
    pub = election["pub"]
    if lang in i18n.LANGS:
        return f"/es/encuestas-{pub['es']}/" if lang == "es" else f"/ca/enquestes-{pub['ca']}/"
    # Frances, angles i italia (25/12/2026): l'adreca surt del nom traduit.
    return f"/{lang}/{i18n.POLLS_PREFIX[lang]}-{url_slug(i18n.country(election, lang)[0])}/"


def world_url(lang):
    """La porta d'entrada de tot el lloc: el mapamundi (portada des del 05/11/2026)."""
    return f"/{lang}/"


def _spain(conn, lang):
    """Espanya al mapamundi: la mateixa estimacio de la portada, amb enllac al mapa."""
    rows = conn.execute(
        """SELECT party, share FROM aggregate WHERE election_id = ? AND scope_code = ''
           ORDER BY share DESC LIMIT 2""", (ELECTION,)).fetchall()
    if not rows:
        return None
    n = conn.execute("""SELECT COUNT(DISTINCT pollster), MAX(fieldwork_end) FROM poll
                        WHERE election_id = ?""", (ELECTION,)).fetchone()
    first, second = ({**parties.meta(r["party"], "ES", ELECTION), "share": r["share"],
                      "person": None} for r in rows)
    return {"code": "ES", "name": _SPAIN[lang],
            # La pagina d'Espanya encara no es en frances, angles ni italia: la castellana.
            "url": "/" + i18n.link("spain", lang), "presidential": False,
            "first": first, "second": second, "n": None, "last": n[1], "spain": True}


_SPAIN = {"es": "España", "ca": "Espanya", "fr": "Espagne", "en": "Spain", "it": "Spagna"}


def _candidates(conn, election_id):
    """{linia: candidat}: el nom mes preguntat de cada linia als ultims 90 dies
    (el mateix criteri que l'eina local). "A + B" son diversos noms sumats."""
    best = {}
    for r in conn.execute(
            """SELECT r.party, r.label, COUNT(*) n
               FROM poll p JOIN poll_result r ON r.poll_id = p.id
               WHERE p.election_id = ? AND r.label IS NOT NULL AND r.label != ''
                 AND p.fieldwork_end >= date('now', '-90 days')
               GROUP BY r.party, r.label ORDER BY n DESC""", (election_id,)):
        if r["party"] not in best and " + " not in r["label"]:
            best[r["party"]] = r["label"]
    return best


def _short(label):
    """"Social Democrats (Denmark)" -> "Social Democrats": la desambiguacio de
    Wikipedia no fa falta dins de la pagina del mateix pais."""
    return re.sub(r"\s*\([^)]*\)\s*$", "", label or "").strip()


def _average(conn, eid, scope_code, country, names, persons, colors, chamber=None):
    """Mitjana i enquestes en joc d'un ambit (estatal: scope_code "", o una regio).
    None si no hi ha cap enquesta dels ultims 90 dies."""
    from ..build import load_polls
    rows = [r for r in conn.execute(
        """SELECT party, share, lo, hi, n_polls FROM aggregate
           WHERE election_id = ? AND COALESCE(scope_code, '') = ?
           ORDER BY share DESC""", (eid, scope_code))
        if r["share"] is not None and r["share"] >= 0.1
        and not (r["party"].startswith("?") and country in ("FR", "IT"))]
    if not rows:
        return None
    today = dt.date.today()
    every = [p for p in load_polls(conn, eid, scope_code or None)
             if p["fieldwork_end"] and not (p["sample_size"] and p["sample_size"] < 300)]
    used = [p for p in every if (today - dt.date.fromisoformat(p["fieldwork_end"])).days <= 90]
    # Autonomiques i municipals sense cap enquesta dels ultims 90 dies: les dels
    # ultims 12 mesos, com fa build.aggregate_all (la pagina avisa).
    stale = False
    if not used and (abroad_elections().get(eid) or {}).get("group") == "sub":
        from ..model.aggregate import SUB_MAX_AGE_DAYS
        used = [p for p in every
                if (today - dt.date.fromisoformat(p["fieldwork_end"])).days <= SUB_MAX_AGE_DAYS]
        stale = bool(used)
    if not used:
        return None
    # Escons d'Italia: proporcional estatal amb la mitjana, calculat aqui mateix.
    # Aixi la publicacio no ha de fer `build --country IT`, que baixaria cada
    # hora el resultat del 2022 municipi a municipi per a un mapa que la web no te.
    seats, margins, extra, fptp = {}, None, {}, None
    extra_districts, project, stab, sim_project, bt = None, None, None, None, None
    if chamber and chamber.get("system") == "stabilicum" and not scope_code:
        # Italia, llei electoral del 2026: coalicions, premi del 42 % i sostre (systems.py).
        from .. import systems
        stab = {}
        itd = _it_districts_data(chamber)
        now = {r["party"]: r["share"] for r in rows}
        # Vot estimat de cada col.legi (la mitjana sobre el 2022): el del Trentino
        # decideix els seus 7 escons i la resta, el repartiment en col.legis.
        keep = tuple(chamber.get("minority") or ())
        dvotes = _it_district_votes(itd, now, country, keep) if itd else None
        taa_code = itd["cfg"]["taa"]["istat"] if itd else None
        seats = {p: n for p, n in systems.stabilicum(
            now, chamber, stab, (dvotes or {}).get(taa_code)).items() if n}
        if dvotes:
            stab["_dvotes"] = dvotes
        for p in seats:
            # El SVP no surt a les enquestes estatals pero treu escons al Trentino.
            if p not in now and p not in ("ESTERO", "AOSTA"):
                m = parties.meta(p, country, eid)
                extra[p] = (m["name"], m["color"])
        if seats.get("ESTERO"):
            extra["ESTERO"] = ("Circoscrizione Estero", "#BDBDBD")
        if seats.get("AOSTA"):
            extra["AOSTA"] = ("Valle d'Aosta", "#D9D9D9")

        def sim_project(sim, detail=None):
            v = _it_district_votes(itd, sim, country, keep) if itd else None
            return systems.stabilicum(sim, chamber, None, (v or {}).get(taa_code))
        for c in stab.get("coalitions", []):
            c["members"] = [parties.meta(p, country, eid) for p in c["parties"]]
    elif chamber and chamber.get("system") == "bundestag" and not scope_code:
        # Alemanya, llei electoral del 2023: estats federats i circumscripcions (systems.py).
        from .. import systems
        bt = {}
        try:
            seats = systems.bundestag({r["party"]: r["share"] for r in rows}, chamber, bt)
        except (OSError, ValueError, KeyError):
            seats, bt = {}, None
        if seats.get("SSW"):
            extra["SSW"] = ("SSW", "#003C8F")

        def sim_project(sim, detail=None):
            return systems.bundestag(sim, chamber)
    elif chamber and chamber.get("method") == "fptp" and not scope_code:
        # Majoritari uninominal (Regne Unit): circumscripcio per circumscripcio,
        # amb les mitjanes d'Escocia, Gal.les i Londres on n'hi ha (systems.py).
        from .. import systems
        reg = {sc: dict(conn.execute(
            "SELECT party, share FROM aggregate WHERE election_id = ? AND scope_code = ?",
            (eid, sc)).fetchall()) for sc in ("SCT", "WLS", "LDN")}
        got = systems.fptp_gb({r["party"]: r["share"] for r in rows}, reg)
        if got:
            seats, extra, fptp = got
    elif chamber and chamber.get("method") in ("proportional", "dhondt", "sainte_lague", "hare",
                                               "droop"):
        from ..model import seats as seatlib
        shares = {r["party"]: r["share"] for r in rows if r["party"] != "OTHER"}
        method = "dhondt" if chamber["method"] == "proportional" else chamber["method"]
        # Autonomiques amb diverses circumscripcions: provincia a provincia amb el
        # resultat real de l'eleccio anterior (regional.py, 19/11/2026).
        from .. import regional
        project = regional.projector(eid, chamber) if not scope_code else None
        if project:
            detail, dinfo = {}, {}
            seats = {p: n for p, n in project(shares, detail, dinfo).items() if n}
            margins = None
            # Noruega i Islandia: els escons d'anivellament van a part (regional._level).
            lev = detail.pop("__lev", None)
            extra_districts = {"n": project.n_districts, "base": project.base,
                               "source": project.source, "detail": detail,
                               "info": dinfo, "rules": project.rules,
                               "lev": lev, "n_lev": getattr(project, "levelling", 0),
                               "eu": eid.startswith("eu-")}
        else:
            seats = {p: n for p, n in seatlib.apportion(
                shares, chamber["seats"], method, chamber.get("threshold", 0.03),
                chamber.get("first_divisor", 1.0), chamber.get("bonus")).items() if n}
            margins = seatlib.margins(shares, chamber["seats"], method, chamber.get("threshold", 0.03),
                                      chamber.get("first_divisor", 1.0), chamber.get("bonus"))
    avg = []
    for r in rows:
        meta = parties.meta(r["party"], country, eid)
        if r["party"].startswith("?"):
            # Partit fora del cataleg: el nom de la capcalera i el color de Wikipedia.
            # Llevat que sources.yaml en fixi el nom (`display`): "SF N" -> "Sinn Féin".
            fixed = parties._display().get(eid, {}).get(r["party"])
            meta = {**meta, "name": fixed or _short(names.get(r["party"])) or meta["name"],
                    "color": colors.get(r["party"], meta["color"])}
        avg.append({**meta, "person": persons.get(r["party"]), "share": r["share"],
                    "lo": r["lo"], "hi": r["hi"], "n": r["n_polls"],
                    "seats": seats.get(r["party"]),
                    "ideo": parties.ideology(r["party"], country)})
    if margins and seats:
        by = {a["code"]: a for a in avg}

        def _p(code):
            a = by.get(code) or {}
            return {"name": a.get("name", code), "color": a.get("color", "#999")}
        margins = {
            "won": [{**_p(p), "n": n, "divisor": d, "quotient": q} for n, p, d, q in margins["won"]],
            "next": [{**_p(p), "divisor": d, "quotient": q, "need": need}
                     for p, d, q, need in margins["next"]],
            "cutoff": margins["cutoff"],
            "out": [{**_p(p), "share": s, "short": sh} for p, s, sh in margins["out"]]}
    else:
        margins = None
    order = [a["code"] for a in avg if a["code"] != "OTHER"][:6]
    used.sort(key=lambda p: p["fieldwork_end"], reverse=True)
    polls = [{"pollster": p["pollster"], "end": p["fieldwork_end"],
              "sample": p["sample_size"],
              "values": [(p["results"].get(c) or (None,))[0] for c in order]}
             for p in used]
    # Previsio amb probabilitats (pla de ruta, 15/11/2026): el mateix error que
    # a les generals, sobre el repartiment d'aquesta cambra. Llavor fixa.
    fc = None
    if seats and not fptp and not scope_code:
        from .. import forecast as forecastlib
        try:
            fc = forecastlib.simulate_chamber(
                {r["party"]: r["share"] for r in rows}, chamber, n_polls=len(used), seed=2911,
                project=project or sim_project)
        except Exception:                              # noqa: BLE001
            fc = None
        if fc:
            by_code = {a["code"]: a for a in avg}
            for r in fc["parties"]:
                a = by_code.get(r["code"]) or {}
                r.update({"name": a.get("person") or a.get("name", r["code"]),
                          "color": a.get("color", "#999")})
    # Escons de partits que no surten a les enquestes (Irlanda del Nord,
    # independents, el Speaker): van a la cambra i a la taula, sense %.
    seat_extra = [{"code": c, "name": n, "color": col, "seats": seats[c], "person": None}
                  for c, (n, col) in sorted(extra.items(), key=lambda x: -seats[x[0]])]
    if extra_districts:
        # Columnes de la taula per circumscripcio: tots els que hi treuen algun
        # esco (ASG a La Gomera, AHI a El Hierro), no nomes els sis primers.
        extra_districts["cols"] = [a for a in avg if any(
            a["code"] in got for got in list(extra_districts["detail"].values())
            + [extra_districts.get("lev") or {}])]
    return {"avg": avg, "stale": stale,
            "order": [next(a for a in avg if a["code"] == c) for c in order],
            "seat_extra": seat_extra, "seatrows": avg + seat_extra, "fptp": fptp,
            "forecast": fc, "bydist": extra_districts, "stab": stab,
            "bt": _bt_page(bt, avg, chamber) if bt else None,
            "polls": polls, "seats": bool(seats),
            "seat_total": sum(seats.values()) if seats else 0,
            "chamber": chamber if seats else None, "margins": margins,
            "majority": ((chamber.get("total") or chamber["seats"]) // 2 + 1) if seats else 0}


def _bt_page(bt, avg, chamber):
    """Alemanya: el detall de systems.bundestag llest per a la plantilla."""
    try:
        geo = json.loads((WEB / "de" / "laender.json").read_text(encoding="utf-8"))["dep"]
    except (OSError, ValueError, KeyError):
        geo = {}
    meta = {a["code"]: a for a in avg}
    meta["SSW"] = {"code": "SSW", "name": "SSW", "color": "#003C8F"}
    cols = [meta[p] for p in bt["inside"] if p in meta]
    lands = [{"name": (geo.get(l) or {}).get("n", l), "seats": sum(g.values()), "got": g}
             for l, g in sorted(bt["lands"].items(), key=lambda x: -sum(x[1].values()))]
    parties_rows = [{**meta[p], "wins": bt["wins"].get(p, 0), "covered": bt["covered"].get(p, 0),
                     "orphan": bt["wins"].get(p, 0) - bt["covered"].get(p, 0)}
                    for p in sorted(bt["wins"], key=lambda p: -bt["wins"][p]) if p in meta]
    orphan = [{**o, "pname": (meta.get(o["party"]) or {}).get("name", o["party"]),
               "color": (meta.get(o["party"]) or {}).get("color", "#999"),
               "lname": (geo.get(o["land"]) or {}).get("n", o["land"])} for o in bt["orphan"]]
    out = [{**meta[p], "share": meta[p].get("share")} for p in meta
           if p not in bt["inside"] and p != "OTHER" and meta[p].get("share")]
    return {"cols": cols, "lands": lands, "wk": parties_rows, "orphan": orphan, "out": out,
            "n_wk": bt["n_wk"], "threshold": bt["threshold"], "need": bt["need"],
            "by_mandate": [meta[p]["name"] for p in bt["by_mandate"] if p in meta],
            "seats": chamber["seats"]}


def abroad_regions():
    """{eleccio: [regio, ...]} de `regions:` a sources.yaml."""
    return load_sources().get("regions") or {}


def _stab_regions(election, national):
    """Italia (llei del 2026): els escons de la mitjana, regio per regio.

    El vot de cada regio s'estima com al mapa (swing sobre el 2022) i es
    multiplica pels vots valids del 2022; els escons de cada regio son els del
    2022 (`region_seats` a sources.yaml). Sense la Vall d'Aosta (esco propi)."""
    from .. import systems
    from ..model import seats as seatlib
    cfg = election.get("departments") or {}
    ch = election.get("chamber") or {}
    want = ch.get("region_seats") or {}
    if not cfg or not want:
        return None
    try:
        geo = json.loads((WEB / cfg["geo"]).read_text(encoding="utf-8"))
        base = json.loads((WEB / cfg["base"]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    now = {a["code"]: a["share"] for a in national["avg"]}
    meta = {a["code"]: a for a in national["avg"]}
    family = parties.families().get(election["country"]) or {}
    seats = {a["code"]: a["seats"] for a in national["avg"] if a.get("seats")}
    votes = {}
    for code in want:
        b = base["dep"].get(code)
        if not b:
            return None
        proj = seatlib.proportional_swing(b, now, base["national"], family=family)
        proj = {p: s for p, s in proj.items() if p in now and p != "OTHER"}
        tot = sum(proj.values()) or 1
        valid = (base.get("valid") or {}).get(code) or 0
        votes[code] = {p: s / tot * valid for p, s in proj.items()}
    got = systems.by_region(seats, votes, want)
    if not got:
        return None
    cols = [meta[p] for p in now if any(p in g for g in got.values()) and p in meta]
    rows = [{"name": geo["dep"].get(r, {}).get("n", r), "seats": want[r], "got": got[r]}
            for r in sorted(got, key=lambda r: -want[r])]
    return {"cols": cols, "rows": rows, "votes": votes, "geo": geo}


_IT_DISTRICTS: dict = {}


def _it_districts_data(chamber):
    """Contorns, vot del 2022 i escons dels col.legis plurinominals italians
    (`districts` de la cambra a sources.yaml; geo/collegi_it.py). None si no n'hi ha."""
    d = (chamber or {}).get("districts")
    if not d:
        return None
    key = (d["geo"], d["base"], d["config"])
    if key not in _IT_DISTRICTS:
        try:
            _IT_DISTRICTS[key] = {
                "geo": json.loads((WEB / d["geo"]).read_text(encoding="utf-8")),
                "base": json.loads((WEB / d["base"]).read_text(encoding="utf-8")),
                "cfg": yaml.safe_load((ROOT / "config" / d["config"]).read_text(encoding="utf-8"))}
        except (OSError, ValueError):
            _IT_DISTRICTS[key] = None
    return _IT_DISTRICTS[key]


def _it_district_votes(data, now, country, keep=()):
    """{col.legi: {partit: vots}}: la mitjana d'avui projectada sobre el 2022 de
    cada col.legi (el mateix swing que el mapa), per els vots valids del 2022.
    `keep`: partits que es queden encara que les enquestes no els portin (el
    SVP, que nomes es presenta al Tirol del Sud), amb el seu % del 2022."""
    from ..model import seats as seatlib
    family = parties.families().get(country) or {}
    base = data["base"]
    out = {}
    for code, b in base["dep"].items():
        proj = seatlib.proportional_swing(b, now, base["national"], family=family)
        proj = {p: s for p, s in proj.items()
                if (p in now or p in keep) and p != "OTHER" and not p.startswith("?")}
        tot = sum(proj.values()) or 1
        valid = base["valid"].get(code) or 0
        out[code] = {p: s / tot * valid for p, s in proj.items()}
    return out


def _stab_collegi(election, national):
    """Italia (llei del 2026): els escons de la mitjana per circumscripcio i per
    col.legi plurinominal (systems.stab_districts), amb un punt per esco al mapa."""
    from .. import systems
    st = national["stab"]
    dv = st.pop("_dvotes", None)
    data = _it_districts_data(election.get("chamber"))
    if not data or not dv or not st.get("blocks"):
        return None
    cfg, geo = data["cfg"], data["geo"]
    taa_code, aosta_code = cfg["taa"]["istat"], cfg["aosta"]["istat"]
    try:
        res = systems.stab_districts(st, {c: v for c, v in dv.items() if c != taa_code}, cfg)
    except (KeyError, ValueError, ZeroDivisionError):
        return None
    # Amb les files de fora de la mitjana (el SVP), pero sense l'Estero ni la Vall d'Aosta.
    meta = {a["code"]: a for a in (national.get("seatrows") or national["avg"])
            if a["code"] not in ("ESTERO", "AOSTA")}
    order = [a["code"] for a in national.get("order") or national["avg"]]
    order += [p for p in meta if p not in order]
    key = res["key"]

    # Taula: cada circumscripcio i, a sota, els seus col.legis.
    rows, used = [], set()
    for c in cfg["circoscrizioni"]:
        got = {}
        for col in c["collegi"]:
            for p, n in res["collegi"].get(col["istat"], {}).items():
                got[p] = got.get(p, 0) + n
        bonus = res["bonus"].get(c["mid"]) or {}
        total = {p: got.get(p, 0) + bonus.get(p, 0) for p in set(got) | set(bonus)}
        used |= {p for p, n in total.items() if n}
        rows.append({"name": c["name"], "seats": c["seats"],
                     "got": total, "bonus": sum(bonus.values()), "circ": True})
        if len(c["collegi"]) > 1:
            for col in c["collegi"]:
                rows.append({"name": geo["dep"][col["istat"]]["n"], "seats": col[key],
                             "got": res["collegi"].get(col["istat"], {}), "circ": False})
    taa = st.get("taa_seats") or {}
    used |= set(taa)
    rows.append({"name": geo["dep"][taa_code]["n"], "seats": cfg["taa"]["seats"], "got": taa,
                 "circ": True, "approx": True})
    cols = [meta[p] for p in order if p in used and p in meta]
    # Mapa d'escons a l'estil dels mapes de Global Election Simulator (18/12/2026,
    # site/seatmap.py): un grup de punts per col.legi damunt del color de qui hi va
    # primer, i llegenda. Els escons del premi, amb anella al col.legi mes gran.
    from . import seatmap as seatmaplib
    by_unit = {col["istat"]: dict(res["collegi"].get(col["istat"], {}))
               for c in cfg["circoscrizioni"] for col in c["collegi"]}
    by_unit[taa_code] = dict(st.get("taa_seats") or {})
    by_unit[aosta_code] = {"_VDA": 1}
    rings = {}
    for c in cfg["circoscrizioni"]:
        if res["bonus"].get(c["mid"]):
            big = max(c["collegi"], key=lambda col: col[key])["istat"]
            rings[big] = dict(res["bonus"][c["mid"]])
    smeta = {p: {"name": a["name"], "color": a["color"]} for p, a in meta.items()}
    smeta["_VDA"] = {"name": "Valle d'Aosta", "color": "#9E9E9E"}
    # Com a GES: cada col.legi del color de qui hi va primer, mes intens com
    # mes vots treu; els punts de cada grup, d'esquerra a dreta.
    fills = {}
    for code, v in dv.items():
        lead = max(v, key=v.get) if v else None
        if lead in meta:
            share = 100 * v[lead] / (sum(v.values()) or 1)
            # Intensitat 0-1 segons el vot del primer (20 % -> 0, 45 % -> 1): el
            # color es barreja amb blanc, de molt (guanya per poc) a gens.
            k = min(1.0, max(0.0, (share - 20) / 25))
            mix = 0.1 + 0.5 * (1 - k)
            c = meta[lead]["color"].lstrip("#")
            rgb = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
            fills[code] = ("#" + "".join(f"{round(v + (255 - v) * mix):02x}" for v in rgb), 1)
    lr = sorted(order, key=lambda p: (parties.position(p, "IT"), order.index(p)))
    smap = seatmaplib.build([{"code": k, "name": s["n"], "d": s.get("d") or ""} for k, s in geo["dep"].items()],
                            by_unit, smeta, lr + ["_VDA"], geo["w"], geo["h"], rings=rings, scale=1.4,
                            fills=fills, square=True, leaders=True)
    return {"rows": rows, "cols": cols, "map": smap,
            "premium": res["premium"], "prop": cfg["proportional"] if res["premium"] else cfg["total"],
            "bonus": cfg["premium"], "taa": cfg["taa"]["seats"]}


def _stab_senate(election, national):
    """Italia (llei del 2026): el Senat amb la mitjana, regio per regio."""
    from .. import systems
    senate = election.get("senate") or {}
    reg = (national.get("stab") or {}).get("regions") or {}
    if not senate or not reg.get("votes"):
        return None
    shares = {a["code"]: a["share"] for a in national["avg"]}
    meta = {a["code"]: a for a in national["avg"]}
    info = {}
    seats = systems.stabilicum_senate(shares, reg["votes"], election["chamber"], senate, info)
    if not seats:
        return None
    rows = [{**meta[p], "seats": n} for p, n in sorted(seats.items(), key=lambda x: -x[1]) if p in meta]
    extra = [{"code": "ESTERO", "name": "Circoscrizione Estero", "color": "#BDBDBD",
              "seats": seats.get("ESTERO"), "person": None},
             {"code": "AOSTA", "name": "Valle d'Aosta", "color": "#D9D9D9",
              "seats": seats.get("AOSTA"), "person": None}]
    extra = [e for e in extra if e["seats"]]
    geo = reg["geo"]
    cols = [meta[p] for p in shares if p in meta and any(p in g for g in info["regions"].values())]
    regions = [{"name": geo["dep"].get(r, {}).get("n", r), "seats": info["region_seats"][r],
                "got": info["regions"][r]}
               for r in sorted(info["regions"], key=lambda r: -info["region_seats"][r])]
    total = int(senate.get("seats", 200))
    return {"rows": rows + extra, "total": total, "majority": total // 2 + 1,
            "premium": info["premium"], "bonus": info["bonus"], "cap": info["cap"],
            "premium_seats": [{**meta[p], "n": n} for p, n in info["premium_seats"].items() if p in meta],
            "cols": cols, "regions": regions, "abroad": info["abroad"], "aosta": info["aosta"],
            "life": senate.get("life")}


def _with_change(avg, series, days=28):
    """Canvi de cada partit en les ultimes quatre setmanes (25/12/2026, la idea de
    DAWUM): la linia del grafic d'evolucio avui menys la de fa `days` dies. Les
    dues son la mateixa serie suavitzada, aixi que el canvi no depen d'una sola
    enquesta. Es posa a `chg` de cada fila; sense serie, res."""
    if not series or not series.get("dates"):
        return
    dates = [dt.date.fromisoformat(d) for d in series["dates"]]
    want = dates[-1] - dt.timedelta(days=days)
    i0 = min(range(len(dates)), key=lambda i: abs((dates[i] - want).days))
    if abs((dates[i0] - want).days) > 7:
        return
    for r in avg:
        s = (series.get("s") or {}).get(r.get("code"))
        if s and s[-1] is not None and s[i0] is not None:
            r["chg"] = round(s[-1] - s[i0], 1)


def _swing_unit(b, now, before, family):
    """El swing proporcional d'un territori, nomes amb els partits d'avui."""
    from ..model import seats as seatlib
    proj = seatlib.proportional_swing(b, now, before, family=family)
    # Els partits de la base que avui ja no surten a les enquestes (fusionats,
    # rebatejats o desapareguts) es treuen: si no, es quedarien congelats al seu
    # resultat i el seu vot es comptaria dues vegades amb el del seu successor.
    proj = {p: s for p, s in proj.items() if p in now or p == "OTHER"}
    tot = sum(proj.values()) or 1
    return {p: s * 100 / tot for p, s in proj.items()}


def _calibrate(geo, base, now, polled, family, rounds=60):
    """Revisio del 24/12/2026: el swing sol, sumat territori a territori amb els vots
    valids de l'eleccio de base, no tornava la mitjana estatal (a Franca, el RN
    quedava 1,9 punts per sota i Ensemble 2,2 per sobre). Tres causes: els topalls
    del factor (x0,2 a x5) quan un partit s'enfonsa o es multiplica; el bloc
    "altres" del 2022, que es quedava congelat mentre els seus candidats d'avui
    (Dupont-Aignan, Arthaud) ja tenien la seva part; i la normalitzacio de cada
    territori. Ara, despres del swing, es fa un ajust iteratiu (raking): cada
    partit es multiplica pel mateix factor a tot el pais fins que la mitjana
    ponderada dels territoris es la de les enquestes, i cada territori torna a
    sumar 100. La geografia (on es mes fort cadascu) es la del swing.

    Els territoris amb enquestes propies es queden com estan i el seu pes es treu
    de l'objectiu. {} si falten vots valids per ponderar (llavors, swing sol)."""
    valid = base.get("valid") or {}
    if not now or not valid:
        return {}
    projs, fixed, W = {}, {}, 0.0
    for code in geo["dep"]:
        w = valid.get(code)
        if code in polled:
            if not w:
                return {}
            fixed[code] = ({a["code"]: a["share"] for a in polled[code]["avg"]}, w)
            continue
        b = base["dep"].get(code)
        if not b:
            continue
        if not w:
            return {}
        projs[code] = _swing_unit(b, now, base["national"], family)
    if not projs:
        return {}
    total_w = sum(valid.get(c, 0) for c in projs) + sum(w for _, w in fixed.values())
    target = {p: s for p, s in now.items()}
    target.setdefault("OTHER", max(0.0, 100 - sum(target.values())))
    # Una mitjana d'enquestes arrodonides pot sumar una mica mes de 100 (Italia,
    # 101,2): els territoris sempre sumen 100, aixi que l'objectiu tambe.
    s = sum(target.values())
    if s > 100:
        target = {p: t * 100 / s for p, t in target.items()}
    # Objectiu dels territoris que es calculen: el total estatal menys el que ja
    # aporten els que tenen enquestes propies.
    rest_w = sum(valid[c] for c in projs)
    goal = {}
    for p, t in target.items():
        got = sum(sh.get(p, 0) * w for sh, w in fixed.values())
        goal[p] = max(0.0, (t * total_w - got) / rest_w)
    k = {p: 1.0 for p in goal}
    cur = projs
    for _ in range(rounds):
        mean = {p: sum(cur[c].get(p, 0) * valid[c] for c in cur) / rest_w for p in goal}
        if all(abs(mean[p] - goal[p]) < 0.005 for p in goal):
            break
        for p in goal:
            if mean[p] > 0:
                # Topall: un partit que no pot arribar a l'objectiu (no es presentava
                # on avui te vot) no s'infla sense fi als pocs llocs on hi es.
                k[p] = min(max(k[p] * goal[p] / mean[p], 0.25), 4.0)
        cur = {}
        for c, sh in projs.items():
            adj = {p: s * k.get(p, 1.0) for p, s in sh.items()}
            tot = sum(adj.values()) or 1
            cur[c] = {p: s * 100 / tot for p, s in adj.items()}
    return cur


def _departments(election, national, polled=None):
    """Intencio de vot per departament (Franca): la mitjana d'avui projectada
    sobre el resultat de l'eleccio de base amb el swing proporcional, el mateix
    metode que els municipis espanyols. None si l'eleccio no en te."""
    cfg = election.get("departments")
    if not cfg:
        return None
    from ..model import seats as seatlib
    try:
        geo = json.loads((WEB / cfg["geo"]).read_text(encoding="utf-8"))
        base = json.loads((WEB / cfg["base"]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    now = {a["code"]: a["share"] for a in national["avg"]} if national else {}
    meta = {a["code"]: a for a in national["avg"]} if national else {}
    # Belgica: sense mitjana estatal. Cada provincia es projecta amb la mitjana de
    # la seva regio i el resultat regional de l'eleccio de base.
    by_region = base.get("by_region") or {}
    family = parties.families().get(election["country"]) or {}
    deps = []
    polled = polled or {}
    calibrated = {} if by_region else _calibrate(geo, base, now, polled, family)
    for code, shape in sorted(geo["dep"].items()):
        if code in polled:
            # Aquest territori te enquestes propies (Escocia, Gal.les, Baviera...):
            # manen sobre l'estimacio, com a la seccio "Per regions".
            avg = [a for a in polled[code]["avg"] if a["code"] != "OTHER"]
            rows = [{"name": a["person"] or a["name"], "color": a["color"], "share": a["share"]}
                    for a in avg]
            alpha = round(min(1.0, max(0.3, (rows[0]["share"] - 15) / 35)), 2)
            deps.append({"code": code, "name": shape["n"], "d": shape["d"], "rows": rows[:3],
                         "full": [{**r, "base": None} for r in rows],
                         "color": rows[0]["color"], "alpha": alpha, "polled": True})
            continue
        b = base["dep"].get(code)
        if not b:
            # Territori sense resultat a la base (la Vall d'Aosta te un sistema
            # propi): es dibuixa en gris perque el mapa no tingui un forat.
            deps.append({"code": code, "name": shape["n"], "d": shape["d"], "rows": [],
                         "color": None, "alpha": 1})
            continue
        u_now, u_meta, u_before = now, meta, base["national"]
        reg = by_region.get(code)
        if reg:
            if reg not in polled or reg not in (base.get("regions") or {}):
                continue
            u_now = {a["code"]: a["share"] for a in polled[reg]["avg"]}
            u_meta = {a["code"]: a for a in polled[reg]["avg"]}
            u_before = base["regions"][reg]
        if not u_before:
            continue
        proj = calibrated.get(code) or _swing_unit(b, u_now, u_before, family)
        ranked = sorted(((p, s) for p, s in proj.items() if p in u_meta and p != "OTHER"),
                        key=lambda x: -x[1])
        if not ranked:
            continue
        # La fitxa del territori: tots els partits, amb el que va treure cadascun a
        # l'eleccio de base. Si un partit no s'hi presentava, el del seu espai
        # (`via`): Han Dong-hoon porta el vot de Kim Moon-soo del 2025.
        full = []
        for p, s in ranked:
            before, via = b.get(p), False
            if before is None and family.get(p) in b:
                before, via = b[family[p]], True
            full.append({"name": u_meta[p]["person"] or u_meta[p]["name"],
                         "color": u_meta[p]["color"], "share": s, "base": before, "via": via})
        rows = full[:3]
        # Intensitat segons el % del primer: amb el 25 % es veu clar, amb el 50 % ple.
        alpha = round(min(1.0, max(0.3, (rows[0]["share"] - 15) / 35)), 2)
        deps.append({"code": code, "name": shape["n"], "d": shape["d"], "rows": rows,
                     "full": full, "color": rows[0]["color"], "alpha": alpha})
    leaders, taken = {}, set()
    for d in deps:
        if d["rows"]:
            leaders.setdefault(d["rows"][0]["name"], [d["rows"][0]["color"], 0])[1] += 1
            # Adreca de la fitxa, unica dins del pais.
            slug = parties.slug(d["name"]) or d["code"].lower()
            if slug in taken:
                slug = f"{slug}-{d['code'].lower()}"
            taken.add(slug)
            d["slug"] = slug
    return {"w": geo["w"], "h": geo["h"], "deps": deps, "regional": bool(by_region),
            "insets": geo.get("insets") or [],
            "units": {"es": cfg.get("units_es", "departamentos"), "ca": cfg.get("units_ca", "departaments")},
            "base_label": {"es": cfg.get("base_es", "la primera vuelta de 2022"),
                           "ca": cfg.get("base_ca", "la primera volta del 2022")},
            "leaders": sorted(([n, c, k] for n, (c, k) in leaders.items()), key=lambda x: -x[2])}


def _seatmap(election, national):
    """Mapa d'escons per circumscripcio (16/12/2026, site/seatmap.py): un punt per
    esco al centre de cada circumscripcio, com als mapes d'enquestes de Global
    Election Simulator. Nomes on la llei reparteix per circumscripcions i el
    calcul ja es fa una per una; si no, None."""
    if not national or not national.get("seats"):
        return None
    cfg = election.get("departments") or {}
    if not cfg.get("geo"):
        return None
    try:
        geo = json.loads((WEB / cfg["geo"]).read_text(encoding="utf-8"))
        conf = (yaml.safe_load((ROOT / "config" / "seatmap.yaml").read_text(encoding="utf-8"))
                or {}).get(election["id"]) or {}
    except (OSError, ValueError):
        return None
    from . import seatmap
    units = [{"code": c, "name": s["n"], "d": s.get("d") or ""} for c, s in geo["dep"].items()]
    by_name = {u["name"]: u["code"] for u in units}
    by_unit, off, missing = {}, {}, 0

    def add(target, code, got):
        slot = target.setdefault(code, {})
        for p, n in got.items():
            if n:
                slot[p] = slot.get(p, 0) + n

    bd, fptp = national.get("bydist") or {}, national.get("fptp") or {}
    if bd.get("detail"):
        alias, offcfg = conf.get("map") or {}, conf.get("outside") or {}
        for name, got in bd["detail"].items():
            code = alias.get(name) or by_name.get(name) or (name if name in geo["dep"] else None)
            if code:
                add(by_unit, code, got)
            elif name in offcfg:
                add(off, name, got)
            else:
                missing += sum(got.values())
        if bd.get("lev"):
            add(off, "__lev", bd["lev"])
    elif fptp.get("regions") and conf.get("regions"):
        for name, got in fptp["regions"].items():
            code = conf["regions"].get(name)
            if code:
                add(by_unit, code, got)
            else:
                missing += sum(got.values())
    else:
        return None
    placed = sum(sum(v.values()) for v in by_unit.values())
    # Si una part dels escons no te lloc al mapa (Croacia), millor no dibuixar-lo.
    if not placed or missing > 0.02 * (placed + missing):
        return None
    meta = {r["code"]: {"name": r.get("person") or r.get("name") or r["code"], "color": r.get("color", "#9e9e9e")}
            for r in national.get("seatrows") or national["avg"]}
    order = [r["code"] for r in sorted(national["avg"], key=lambda a: -(a.get("share") or 0))]
    labels = {}
    for name in off:
        if name == "__lev":
            labels[name] = {"ca": "Escons d'anivellament", "es": "Escaños de nivelación"}
        else:
            labels[name] = (conf.get("outside") or {}).get(name) or {"ca": name, "es": name}
    # L'ultim esco de cada circumscripcio (26/12/2026): les mateixes dades que la
    # pagina d'Espanya (seatgrid.py, lastseat.js), en punts del vot de cada lloc
    # perque no hi ha vots valids per circumscripcio.
    ls, notes = _district_lastseat(election, national, bd, geo, conf, units, meta)
    fp = None
    if not ls and fptp.get("rows"):
        fp, notes = _fptp_close(election, fptp, conf, geo, meta)
    out = {}
    for lg in i18n.LANGS + i18n.EXTRA:
        sm = seatmap.build(units, by_unit, meta, order, geo["w"], geo["h"],
                           {i18n.tx(dict(labels[k]))[lg]: v for k, v in off.items()},
                           notes={c: n[lg] for c, n in notes.items()})
        if not sm:
            return None
        out[lg] = sm
    out["insets"] = geo.get("insets") or []
    out["units"] = {"es": cfg.get("units_es", "circunscripciones"), "ca": cfg.get("units_ca", "circumscripcions")}
    out["levelling"] = "__lev" in off
    out["ls"] = ls
    out["fp"] = fp
    return out


def _fptp_close(election, fptp, conf, geo, meta):
    """Majoritari uninominal (Regne Unit, 26/12/2026): el que a Espanya es l'ultim
    esco aqui es el marge de cada circumscripcio. Retorna ({rows, close, regions},
    {unitat: {idioma: text de la bafarada}})."""
    country, eid = election.get("country"), election.get("id")

    def pm(k):
        if k in meta:
            return meta[k]
        m = parties.meta(k, country, eid)
        return {"name": m.get("name") or k.lstrip("?"), "color": m.get("color", "#9e9e9e")}
    rows = []
    for r in fptp["rows"]:
        w = pm(r["w"])
        row = {"n": r["n"], "k": url_slug(r["n"]), "g": r["g"], "w": w["name"], "wc": visible(w["color"]),
               "flip": r["w"] != r["w0"], "w0": pm(r["w0"])["name"], "m": r.get("m"), "s": r.get("s")}
        if r.get("r"):
            row.update(r=pm(r["r"])["name"], rc=visible(pm(r["r"])["color"]))
        rows.append(row)
    rows.sort(key=lambda x: parties.slug(x["n"]))
    close = sorted((x for x in rows if x["m"] is not None), key=lambda x: x["m"])
    regions, notes = {}, {}
    for x in rows:
        if x["m"] is None:
            continue
        g = regions.setdefault(x["g"], {"n": 0, "tight": 0, "flip": 0})
        g["n"] += 1
        g["tight"] += x["m"] < 5
        g["flip"] += x["flip"]
    for name, g in regions.items():
        code = (conf.get("regions") or {}).get(name)
        if code:
            notes[code] = {
                "es": f"{g['tight']} escaños a menos de 5 puntos; {g['flip']} cambian de manos.",
                "ca": f"{g['tight']} escons a menys de 5 punts; {g['flip']} canvien de mans.",
                "fr": f"{g['tight']} sièges à moins de 5 points ; {g['flip']} changent de mains.",
                "en": f"{g['tight']} seats within 5 points; {g['flip']} change hands.",
                "it": f"{g['tight']} seggi a meno di 5 punti; {g['flip']} cambiano di mano."}
    return {"rows": rows, "close": close[:8], "n": len(rows),
            "tight": sum(1 for x in close if x["m"] < 5), "flips": sum(1 for x in rows if x["flip"])}, notes


def _district_lastseat(election, national, bd, geo, conf, units, meta):
    """Dades de l'ultim esco per circumscripcio per a lastseat.js i el text de la
    bafarada de cada grup del mapa. Retorna (ls o None, {unitat: {idioma: text}})."""
    info, rules = bd.get("info") or {}, bd.get("rules") or {}
    if not info:
        return None, {}
    from .seatgrid import divisor, district_last
    div = divisor(rules.get("div", "dh"), rules.get("first", 1.0))
    alias = conf.get("map") or {}
    by_name = {u["name"]: u["code"] for u in units}
    code_of = {name: alias.get(name) or by_name.get(name) or (name if name in geo["dep"] else None)
               for name in info}
    per_unit = {}
    for name, code in code_of.items():
        per_unit.setdefault(code, []).append(name)
    country, eid = election.get("country"), election.get("id")

    def pmeta(k):
        if k in meta:
            return meta[k]
        m = parties.meta(k, country, eid)
        return {"name": m.get("name") or k, "color": m.get("color", "#9e9e9e")}
    payload, close, notes = [], [], {}
    for name, inf in info.items():
        code = code_of[name]
        # Si la unitat del mapa te una sola circumscripcio, el nom de la unitat.
        label = (geo["dep"][code]["n"] if code and len(per_unit.get(code, [])) == 1 else name)
        r = district_last(inf["s"], inf["m"], set(inf["ok"]), rules.get("thr"), div)
        payload.append({"c": name, "u": code, "n": label, "m": inf["m"], "k": url_slug(name),
                        "s": {k: round(x, 2) for k, x in inf["s"].items() if x >= 0.1},
                        "ok": inf["ok"]})
        if not r:
            continue
        last, rival, pts = r
        item = {"c": name, "name": label, "pts": round(pts, 2), "hot": pts < 0.5,
                "last": pmeta(last)["name"], "last_c": pmeta(last)["color"],
                "rival": pmeta(rival)["name"], "rival_c": pmeta(rival)["color"]}
        close.append(item)
        if code and len(per_unit.get(code, [])) == 1:
            p = f"{pts:.2f}".replace(".", ",")
            notes[code] = {
                "es": f"Último escaño: {item['last']}. Primero fuera: {item['rival']}, a {p} puntos.",
                "ca": f"Últim escó: {item['last']}. Primer fora: {item['rival']}, a {p} punts.",
                "fr": f"Dernier siège : {item['last']}. Premier exclu : {item['rival']}, à {p} points.",
                "en": f"Last seat: {item['last']}. First out: {item['rival']}, {pts:.2f} points behind.",
                "it": f"Ultimo seggio: {item['last']}. Primo escluso: {item['rival']}, a {p} punti."}
    if not payload:
        return None, {}
    close.sort(key=lambda t: t["pts"])
    codes = {k for p in payload for k in p["s"]}
    nat = {a["code"]: a.get("share") or 0 for a in national.get("avg") or []}
    js = {"thr": rules.get("thr"), "div": rules.get("div", "dh"), "first": rules.get("first", 1.0),
          "p": payload, "nat": nat, "first": close[0]["c"] if close else None,
          "meta": {k: {"n": pmeta(k)["name"], "c": visible(pmeta(k)["color"])} for k in codes}}
    # `first` es el primer divisor a Sainte-Laguë; la circumscripcio que s'obre primer va a `open`.
    js["open"], js["first"] = js.pop("first"), rules.get("first", 1.0)
    ls = {"p": payload, "close": close[:6],
          "js": {"es": {**js, "place": "la circunscripción"}, "ca": {**js, "place": "la circumscripció"},
                 **{lg: {**js, "place": i18n.PYCAT["la circumscripció"][i]} for i, lg in enumerate(i18n.EXTRA)}}}
    return ls, notes


# Valoracio dels lideres (08/11/2026): config/leaders.yaml + ingest/leaders.py.
_LEADER_TITLES = {
    "approval": {"ca": "Aprovació", "es": "Aprobación"},
    "share": {"ca": "Preferit per governar", "es": "Preferido para gobernar"},
    "score": {"ca": "Nota dels líders (de 0 a 10)", "es": "Valoración de los líderes (de 0 a 10)"},
}


def leaders_view(conn, key):
    """Blocs de valoracio dels lideres de la pagina `key` (id d'eleccio o "spain")."""
    from ..ingest import leaders as ld
    try:
        cfg = ld.load_config()
    except FileNotFoundError:
        return []
    out = []
    for entry in cfg.get("leaders") or []:
        if entry.get("election") != key:
            continue
        es_names = ld.names_es(entry)
        for block in entry["blocks"]:
            rows = ld.averages(conn, entry["id"], block["key"])
            if block["metric"] == "approval":
                rows = [r for r in rows if r["net"] is not None]
            else:
                rows = [r for r in rows if r["value"] is not None]
                rows.sort(key=lambda r: -r["value"])
            if not rows:
                continue
            ld.with_trend(conn, entry["id"], block["key"], rows)
            src = conn.execute("SELECT source_url FROM leader_poll WHERE entry = ? AND block = ? "
                               "ORDER BY fieldwork_end DESC LIMIT 1",
                               (entry["id"], block["key"])).fetchone()
            for r in rows:
                r["name"] = {"ca": r["subject"], "es": es_names.get(r["subject"], r["subject"]),
                             **{lg: r["subject"] for lg in i18n.EXTRA}}
            out.append({"key": block["key"], "metric": block["metric"],
                        "title": block.get("title") or _LEADER_TITLES[block["metric"]],
                        "rows": rows, "last": max(r["last"] for r in rows),
                        "head": entry.get("head"), "country": entry["country"],
                        "pollsters": sorted({p for r in rows for p in r["pollsters"]}),
                        "source": src[0] if src else None})
    return out


def abroad_data(conn, eid):
    """Mitjana estatal, regions, escons (si n'hi ha) i enquestes en joc d'una
    eleccio. None si no hi ha res a mostrar: llavors la pagina no s'escriu ni
    s'enllaca."""
    election = abroad_elections()[eid]
    # Un cop passat el dia de la votacio (`date`), les enquestes ja no parlen de
    # cap eleccio futura: la pagina no es publica fins que hi hagi la propera.
    if election.get("date") and dt.date.today() > dt.date.fromisoformat(str(election["date"])):
        return None
    country = election["country"]
    langs = i18n.abroad_langs({**election, "id": eid})
    # Els noms, en tots els idiomes que el tenen traduit (tambe les d'Espanya, que
    # surten a la llista de paisos encara que la pagina sigui nomes en es/ca).
    extra = tuple(lg for lg in i18n.EXTRA if i18n.has_country({**election, "id": eid}, lg))
    names = _candidates(conn, eid)
    persons = dict(names) if election.get("display") == "candidates" else {}
    persons.pop("OTHER", None)
    try:
        colors = dict(conn.execute("SELECT party, color FROM party_style WHERE election_id = ?",
                                   (eid,)).fetchall())
    except Exception:                     # base antiga sense la taula
        colors = {}
    national = (_average(conn, eid, "", country, names, persons, colors, election.get("chamber"))
                if election.get("national", True) else None)
    regions = []
    for reg in abroad_regions().get(eid, []):
        got = _average(conn, eid, str(reg["key"]), country, names, persons, colors)
        if got:
            regions.append({**got, "key": str(reg["key"]), "unit": reg.get("unit"),
                            "name": {"es": reg["name_es"], "ca": reg["name_ca"]},
                            "map": f"{election['pub'].get('map') or country}-{reg['key']}"})
    if not national and not regions:
        return None
    pub = election["pub"]
    base = national or {"avg": [], "order": [], "polls": [], "seats": False, "seat_total": 0}
    regional = (election.get("departments") or {}).get("regional")
    depmap = (_departments(election, national,
                           {str(r.get("unit") or r["key"]): r for r in regions})
              if national or (regional and regions) else None)
    if national and national.get("stab"):
        national["stab"]["regions"] = _stab_regions(election, national)
        national["stab"]["senate"] = _stab_senate(election, national)
        national["stab"]["collegi"] = _stab_collegi(election, national)
    seatmap = _seatmap({**election, "id": eid}, national)
    for g in (depmap or {}).get("deps", []):
        if g.get("slug"):
            g["url"] = {lg: abroad_url(election, lg) + g["slug"] + "/" for lg in langs}
    if depmap:
        # On es mes fort cada partit: els tres territoris on l'estimacio li dona
        # mes vot. L'equivalent dels feus d'Espanya, per als sis primers partits.
        best = {}
        for g in depmap["deps"]:
            for r in g.get("full") or []:
                best.setdefault(r["name"], {"color": r["color"], "top": []})["top"].append(
                    {"name": g["name"], "url": g.get("url"), "share": r["share"]})
        order = [a["person"] or a["name"] for a in (national or {}).get("avg", [])
                 if a["code"] != "OTHER"] or list(best)
        depmap["strongholds"] = [
            {"name": n, "color": best[n]["color"],
             "top": sorted(best[n]["top"], key=lambda x: -x["share"])[:3]}
            for n in order[:6] if n in best and len(best[n]["top"]) >= 3]
    return {**base, "national": bool(national), "regions": regions, "depmap": depmap, "seatmap": seatmap,
            "iso": country,
            "total_polls": conn.execute("SELECT COUNT(*) FROM poll WHERE election_id = ?",
                                        (eid,)).fetchone()[0],
            "presidential": election.get("display") == "candidates",
            "general": election.get("kind") == "general",
            # Eleccions regionals i municipals (`group: sub`, 06/11/2026): la pagina
            # penja del pais (`parent`) i porta el tipus d'eleccio al titol.
            "sub": election.get("group") == "sub",
            "parent": election.get("parent"),
            "kind": sub_kind(election),
            "name": {"es": pub["name_es"], "ca": pub["name_ca"],
                     **{lg: i18n.country(election, lg)[0] for lg in extra}},
            # "del Regne Unit", "dels Països Baixos": quan el nom porta article. En
            # frances, angles i italia, el locatiu: "en France", "in the United Kingdom".
            "of": {"es": pub.get("of_es") or f"de {pub['name_es']}",
                   "ca": pub.get("of_ca") or de(pub["name_ca"]),
                   **{lg: i18n.country(election, lg)[1] for lg in extra}},
            "urls": {lg: abroad_url(election, lg) for lg in langs},
            "leaders": leaders_view(conn, eid),
            # Com es vota on els escons no es poden estimar (chambers.yaml, method: none).
            "sysnote": ((election.get("chamber") or {})
                        if (election.get("chamber") or {}).get("method") == "none" else None),
            # Regla de cada pais per guanyar a la primera volta (systems.py).
            "pres": (_pres(country, national) if election.get("display") == "candidates"
                     and election.get("group") != "sub" else None),
            # Segona volta (duels.py, 06/12/2026): la mitjana de cada duel i el dels
            # dos primers de la primera volta.
            "duels": _duels(conn, eid, election, national, colors),
            # Enquestes que nomes donen el total de cada coalicio (coalpolls.py, 22/12/2026).
            "coalpolls": _coalpolls(conn, eid, election),
            # Avis d'hipotesi de l'eleccio (`notice` a sources.yaml, 06/12/2026).
            "notice": election.get("notice"),
            # Primaries de partit (09/12/2026): una sola votacio, sense "primera volta".
            "primary": election.get("kind") == "primary",
            # Fora de la mitjana: qui ha dit que no es presenta (withdrawn.py).
            "withdrawn": sorted(_withdrawn_names(conn, eid), key=parties.slug),
            # Com va encertar la mitjana a l'ultima eleccio (pla de ruta, 14/11/2026).
            "lasterror": (None if election.get("group") == "sub"
                          else _lasterror(eid, country, national, names, colors)),
            # Parlament actual i cap de govern (09/11/2026, results.py).
            "parliament": (None if election.get("group") == "sub"
                           else _parliament(conn, country)),
            # Qui hi seu avui, escó a escó (26/11/2026, mps_world.py; Wikidata).
            "seated": (None if election.get("group") == "sub"
                       else _seated(country, {"es": pub["name_es"], "ca": pub["name_ca"],
                                              **{lg: i18n.country(election, lg)[0]
                                                 for lg in i18n.EXTRA if i18n.has_country(election, lg)}})),
            # Resultats de les eleccions legislatives des del 2000 (26/11/2026).
            "history": (None if election.get("group") == "sub" or election.get("display") == "candidates"
                        else _history_world(country)),
            "wiki": (f"https://{election.get('lang', 'en')}.wikipedia.org/wiki/"
                     + election["page"].replace(" ", "_"))}


def _withdrawn_names(conn, eid):
    """Noms dels retirats que surten en alguna enquesta recollida (la llista de
    Wikipedia en porta molts que cap enquesta no ha preguntat)."""
    from .. import withdrawn
    out = withdrawn.codes(conn, eid)
    asked = {r[0] for r in conn.execute(
        """SELECT DISTINCT r.party FROM poll_result r JOIN poll p ON p.id = r.poll_id
           WHERE p.election_id = ?""", (eid,))} if out else set()
    return [name for code, name in out.items() if code in asked]


def _coalpolls(conn, eid, election):
    if not election.get("coalition_polls"):
        return None
    from .. import coalpolls
    return coalpolls.view(conn, eid) or None


def _duels(conn, eid, election, national, colors):
    """{"all": [...], "likely": {...} o None} de la segona volta, o None."""
    if not election.get("second_round"):
        return None
    import unicodedata
    from .. import duels
    # Els colors de la taula de primera volta, perque cada candidat es vegi igual a
    # les dues; "OTHER" (Lisnard, sense partit) en gris.
    avg = [a for a in (national or {}).get("avg") or [] if a.get("code") != "OTHER"]
    avg_colors = {a["code"]: a["color"] for a in avg}
    got = duels.averages(conn, eid, colors=avg_colors)
    if not got:
        return None
    # Si el codi del duel no es el de la primera volta ("Zaluzhnyi Independent" i
    # "Zaluzhnyi Ind.", Ucraina), s'aparella pel cognom, el primer mot del nom.
    def key(text):
        w = unicodedata.normalize("NFKD", (text or "").split(" ")[0]).encode("ascii", "ignore")
        return w.decode().lower()
    by_name = {}
    for a in avg:
        by_name.setdefault(key(a.get("name")), a)
    for x in got:
        for side in (x["a"], x["b"]):
            if side["code"] not in avg_colors and key(side["name"]) in by_name:
                hit = by_name[key(side["name"])]
                side["code"], side["color"] = hit["code"], hit["color"]
        # Tots dos del mateix partit (Prabowo i Dedi, Gerindra): el segon en gris.
        if x["a"]["color"] and x["a"]["color"] == x["b"]["color"]:
            x["b"]["color"] = "#9aa0a6"
    return {"all": got, "likely": duels.likely(got, (national or {}).get("avg") or [])}


_SEAT_PALETTE = ["#6D8BA8", "#B9855B", "#8E7CA8", "#5E9E8E", "#A8686D", "#9A9A55", "#5F7F5F", "#A07898"]


def _seated(country, cname):
    """Els diputats d'avui segons Wikidata (config/mps_world.json): files per a
    l'hemicicle, la llista completa i el JSON de fitxes que carrega cambra.js."""
    from .. import mps_world
    c = (mps_world.load().get("countries") or {}).get(country)
    if not c:
        return None
    built = mps_world.load().get("built") or ""
    all_l = i18n.LANGS + i18n.EXTRA
    rows, lists, people = {lg: [] for lg in all_l}, {lg: [] for lg in all_l}, {lg: {} for lg in all_l}
    used = set()
    # Dos elements de Wikidata amb el mateix nom (Noruega: dos "Partit del
    # Progres") son un sol grup a l'hemicicle: s'ajunten al mes gran.
    merged = {}
    for g in c["groups"]:
        k = (g["ca"] or g["qid"] or "").lower()
        if k in merged:
            merged[k]["members"] = sorted(merged[k]["members"] + g["members"], key=lambda r: r["n"])
        else:
            merged[k] = {**g, "members": list(g["members"])}
    for i, g in enumerate(sorted(merged.values(), key=lambda g: -len(g["members"]))):
        key = g["qid"] or "cap"
        color = g["color"] if g["color"] and g["color"].upper() not in used and g["color"].upper() != "#FFFFFF" else None
        color = color or _SEAT_PALETTE[i % len(_SEAT_PALETTE)]
        used.add(color.upper())
        for lg in all_l:
            name = (g.get(lg) or (g.get("ca") if lg in i18n.EXTRA else None)
                    or i18n.tx({"es": "Sin partido en Wikidata", "ca": "Sense partit a Wikidata"})[lg])
            name = name[:1].upper() + name[1:]
            rows[lg].append({"name": name, "code": key, "color": color, "seats": len(g["members"]),
                             "ideo": {"es": {"position": g["position"]}} if g["position"] else None})
            lists[lg].append({"name": name, "short": g.get("short"), "color": color,
                              "members": [{"n": m["n"], "w": m.get("w")} for m in g["members"]]})
            out = []
            for m in g["members"]:
                where = m.get("w") or cname.get(lg) or cname["es"]
                b = dict((m.get("bio") or {}).get(lg) or {})
                b["qid"] = m["qid"]
                out.append({"n": m["n"], "list": name, "w": where, "pv": where, "bio": b,
                            "nt": _SEATED_NOTE[lg].format(i18n.date(dt.date.fromisoformat(built), lg)
                                                          if built else "—")})
            people[lg][key] = out
    return {"rows": rows, "lists": lists, "people": people, "count": c["count"], "seats": c["seats"],
            "majority": c["seats"] // 2 + 1, "built": built, "iso": country}


_SEATED_NOTE = {
    "es": "Diputado o diputada hoy según Wikidata (CC0), consultado el {}. Puede contener errores.",
    "ca": "Diputat o diputada avui segons Wikidata (CC0), consultat el {}. Pot contenir errors.",
    "fr": "Député ou députée aujourd'hui selon Wikidata (CC0), consulté le {}. Peut contenir des erreurs.",
    "en": "Member today according to Wikidata (CC0), checked on {}. May contain errors.",
    "it": "Deputato o deputata oggi secondo Wikidata (CC0), consultato il {}. Può contenere errori.",
}

_HIST_PALETTE = ["#4E79A7", "#F28E2B", "#E15759", "#76B7B2", "#59A14F", "#EDC948", "#B07AA1", "#FF9DA7"]


def _history_world(country):
    """Taula partits x eleccions (config/historic_world.json, `politbureau historic-mon`).
    Els partits s'identifiquen per l'element de Wikidata quan se sap (aixi "The Left"
    i "Die Linke" son una sola fila) i porten el nom en catala o castella."""
    from .. import historic_world
    hw = historic_world.load()
    rows = ((hw.get("countries") or {}).get(country) or [])[-8:]
    if len(rows) < 3:                                  # amb menys no hi ha evolucio
        return None
    known = (hw.get("names") or {}).get(country) or {}
    import unicodedata
    canon: dict = {}

    def key(n):
        # Per element de Wikidata i, si dos elements es diuen igual en catala
        # (Japo: "Komeito" i "Komeitō"), una sola fila.
        meta = known.get(n) or {}
        lab = "".join(c for c in unicodedata.normalize("NFKD", meta.get("ca") or n)
                      if not unicodedata.combining(c)).casefold().strip()
        return canon.setdefault(lab, meta.get("qid") or n)
    best, first_name = {}, {}
    for r in rows:
        for p in r["parties"]:
            k = key(p["name"])
            first_name.setdefault(k, p["name"])
            if p["pct"] is not None:
                best[k] = max(best.get(k, 0), p["pct"])
    keys = [k for k, _v in sorted(best.items(), key=lambda kv: -kv[1])][:10]
    table, used = [], set()
    for i, k in enumerate(keys):
        cells = []
        for r in rows:
            p = next((x for x in r["parties"] if key(x["name"]) == k), None)
            cells.append({"pct": p and p["pct"], "seats": p and p["seats"]})
        en = first_name[k]
        meta = known.get(en) or next((v for v in known.values() if v.get("qid") == k), {})
        label = {lg: (meta.get(lg) or en) for lg in i18n.LANGS + i18n.EXTRA}
        # Color: el del partit a la web si el coneix, el de Wikidata, o la paleta.
        code, ok = parties.resolve(en, country)
        candidates = [parties.meta(code, country)["color"] if (ok and code) else None, meta.get("color")]
        color = next((c for c in candidates if c and c.upper() not in used
                      and c.upper() not in ("#9E9E9E", "#FFFFFF", "#000000", "#DDDDDD")), None)
        if not color:
            color = next((c for c in _HIST_PALETTE if c.upper() not in used), _HIST_PALETTE[i % len(_HIST_PALETTE)])
        used.add(color.upper())
        table.append({"name": label, "short": meta.get("short"), "qid": meta.get("qid"), "cells": cells, "color": color})
    # Grafic: linies del vot dels sis primers
    W, H, n = 640, 200, len(rows)
    ymax = max([c["pct"] for t in table for c in t["cells"] if c["pct"] is not None] + [10]) + 5
    xs = [30 + (i / (n - 1)) * (W - 50) for i in range(n)]
    ys = lambda v: round(H - v / ymax * (H - 10), 1)          # noqa: E731
    lines = []
    for t in table[:6]:
        pts = [(round(xs[i], 1), ys(c["pct"])) for i, c in enumerate(t["cells"]) if c["pct"] is not None]
        lines.append({"color": t["color"], "points": " ".join(f"{x},{y}" for x, y in pts), "dots": pts})
    chart = {"w": W, "h": H, "grid": [(g, ys(g)) for g in range(10, int(ymax) + 1, 10)],
             "x": [(round(x, 1), r["date"][:4]) for x, r in zip(xs, rows)], "lines": lines}
    return {"elections": [{"year": r["date"][:4], "date": r["date"], "title": r["title"], "turnout": r["turnout"],
                           "seats_total": r["seats_total"]} for r in rows],
            "parties": table, "chart": chart}


def _pres(country, national):
    from .. import systems
    return systems.presidential(country, (national or {}).get("avg") or [])


def _lasterror(eid, country, national, names, colors):
    """Error de la mitjana a l'ultima eleccio (config/last_error.json, que fa
    `politbureau error-anterior`). None si no s'ha pogut calcular."""
    from .. import lasterror
    r = (lasterror.load().get("elections") or {}).get(eid)
    if not r or r.get("status") != "ok":
        return None
    by = {a["code"]: a for a in (national or {}).get("avg", [])}
    rows = []
    for x in r["rows"]:
        code = x["party"]
        a = by.get(code)
        if a:
            name, color = a.get("person") or a["name"], a["color"]
        else:
            meta = parties.meta(code, country, eid)
            name, color = meta["name"], meta["color"]
            if code.startswith("?"):
                fixed = parties._display().get(eid, {}).get(code)
                name = (fixed or _short(names.get(code)) or (r.get("labels") or {}).get(code)
                        or name)
                color = colors.get(code) or (r.get("colors") or {}).get(code) or color
        rows.append({**x, "name": name, "color": color})
    return {**r, "rows": rows, "year": r["date"][:4]}


def _parliament(conn, country):
    from .. import results
    try:
        return results.parliament_view(conn, country)
    except Exception:                                  # noqa: BLE001
        return None


def _calendar():
    """data/next_elections.json (`politbureau calendari`), o res si no hi es."""
    path = ROOT / "data" / "next_elections.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _country_names():
    """{codi del globus: {"es", "ca"}}: noms dels paisos de Wikidata (CC0)."""
    path = ROOT / "config" / "country_names.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


_MONTHS = {
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
           "septiembre", "octubre", "noviembre", "diciembre"],
    "ca": ["gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost",
           "setembre", "octubre", "novembre", "desembre"],
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
           "septembre", "octobre", "novembre", "décembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"],
    "it": ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
           "settembre", "ottobre", "novembre", "dicembre"],
}
_EN = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]


def _date_of(text):
    """"24 Aug 2027" -> date; None si nomes hi ha el mes o l'any."""
    parts = (text or "").split()
    if len(parts) != 3 or parts[1][:3].lower() not in _EN:
        return None
    try:
        return dt.date(int(parts[2]), _EN.index(parts[1][:3].lower()) + 1, int(parts[0]))
    except ValueError:
        return None


def _when(text, lang):
    """"24 Aug 2027" -> "24 d'agost del 2027" / "24 de agosto de 2027"."""
    if not text:
        return None
    parts = text.split()
    year = parts[-1]
    if len(parts) == 1:
        return year
    month = _MONTHS[lang][_EN.index(parts[-2][:3].lower())]
    day = parts[0] if len(parts) == 3 else None
    if lang == "es":
        return f"{day} de {month} de {year}" if day else f"{month} de {year}"
    if lang in ("fr", "it"):
        return f"{day} {month} {year}" if day else f"{month} {year}"
    if lang == "en":
        return f"{day} {month} {year}" if day else f"{month} {year}"
    de_m = f"d'{month}" if month[0] in "ao" else f"de {month}"
    return f"{day} {de_m} del {year}" if day else f"{month} del {year}"


def _fmt(v):
    return i18n.num(v, 1)


def _fdate(s):
    return i18n.date(dt.date.fromisoformat(s)) if s else "—"


def de(name):
    """"de França", "d'Itàlia": la preposicio catalana davant del nom del pais."""
    return f"d'{name}" if name[:1].lower() in "aeiouàèéíòóúh" else f"de {name}"


SUB_KINDS = {
    "regional": {"es": "elecciones regionales", "ca": "eleccions regionals"},
    "state": {"es": "elecciones estatales", "ca": "eleccions estatals"},
    "provincial": {"es": "elecciones provinciales", "ca": "eleccions provincials"},
    "autonomic": {"es": "elecciones autonómicas", "ca": "eleccions autonòmiques"},
    "municipal": {"es": "elecciones municipales", "ca": "eleccions municipals"},
    "mayoral": {"es": "elecciones a la alcaldía", "ca": "eleccions a l'alcaldia"},
    "local": {"es": "elecciones locales", "ca": "eleccions locals"},
}


def sub_kind(election):
    """{es, ca}: el tipus d'una eleccio regional o municipal ("eleccions
    regionals"), o None si es estatal. `pub.kind_es`/`kind_ca` el poden precisar
    ("eleccions al Parlament d'Escòcia")."""
    if election.get("group") != "sub":
        return None
    pub = election["pub"]
    base = SUB_KINDS.get(election.get("kind") or "regional", SUB_KINDS["regional"])
    return {"es": pub.get("kind_es") or base["es"], "ca": pub.get("kind_ca") or base["ca"]}


_TITLE_X = {
    # (titol, descripcio) de les pagines d'enquestes d'arreu en els idiomes nous.
    "fr": ("Sondages {of} · {kind}",
           "Moyenne des sondages pour {the} {kind} {of}, {what}, avec tous les sondages retenus."),
    "en": ("Opinion polls {of} · {kind}",
           "Polling average for the next {kind} {of}, {what}, with every poll included."),
    "it": ("Sondaggi {of} · {kind}",
           "Media dei sondaggi per le prossime {kind} {of}, {what}, con tutti i sondaggi inclusi."),
}
_WHAT_X = {"fr": ("candidat par candidat", "parti par parti"),
           "en": ("candidate by candidate", "party by party"),
           "it": ("candidato per candidato", "partito per partito")}


def _titles(data, lang):
    name, of = data["name"][lang], data["of"][lang]
    if lang in i18n.EXTRA:
        if data.get("sub"):
            kind = i18n.tx(dict(data["kind"]))[lang]
        else:
            kind = i18n.PYCAT["eleccions presidencials" if data["presidential"] else
                              "eleccions generals" if data["general"] else
                              "eleccions legislatives"][i18n.EXTRA.index(lang)]
        what = _WHAT_X[lang][0 if data["presidential"] else 1]
        the = "la prochaine" if kind.startswith("élection ") else "les prochaines"
        t, desc = _TITLE_X[lang]
        return t.format(of=of, kind=kind), desc.format(of=of, kind=kind, what=what, the=the)
    if data.get("sub"):
        kind = data["kind"][lang]
        what = ((i18n.tr2(lang == "es", "candidato a candidato", "candidat a candidat"))
                if data["presidential"] else
                (i18n.tr2(lang == "es", "partido a partido", "partit a partit")))
        if lang == "es":
            return (f"Encuestas {of} · {kind}",
                    f"Media de las encuestas de las próximas {kind} {of}, {what}, "
                    "con todos los sondeos que entran.")
        return (f"Enquestes {of} · {kind}",
                f"Mitjana de les enquestes de les properes {kind} {of}, {what}, "
                "amb tots els sondeigs que hi entren.")
    if lang == "es":
        kind = ("elecciones presidenciales" if data["presidential"] else
                "elecciones generales" if data["general"] else "elecciones legislativas")
        what = "candidato a candidato" if data["presidential"] else "partido a partido"
        return (f"Encuestas {of} · {kind}",
                f"Media de las encuestas de las próximas {kind} {of}, {what}, "
                "con todos los sondeos que entran.")
    kind = ("eleccions presidencials" if data["presidential"] else
            "eleccions generals" if data["general"] else "eleccions legislatives")
    what = "candidat a candidat" if data["presidential"] else "partit a partit"
    return (f"Enquestes {of} · {kind}",
            f"Mitjana de les enquestes de les properes {kind} {of}, {what}, "
            "amb tots els sondeigs que hi entren.")


# Resultat de cerca amb dades (01/01/2027): els tres primers i la data de l'ultima
# enquesta, en lloc d'una frase igual per a tots els paisos.
_SNIPPET = {
    "es": ("Media de {n} encuestas: {top}. La más reciente, del {date}. Próximas {kind} {of}.",
           "Con una sola encuesta, del {date}: {top}. Próximas {kind} {of}."),
    "ca": ("Mitjana de {n} enquestes: {top}. La més recent, del {date}. Properes {kind} {of}.",
           "Amb una sola enquesta, del {date}: {top}. Properes {kind} {of}."),
    "fr": ("Moyenne de {n} sondages : {top}. Le plus récent date du {date}. À venir : {kind} {of}.",
           "D'après un seul sondage, du {date} : {top}. À venir : {kind} {of}."),
    "en": ("Average of {n} polls: {top}. Most recent: {date}. Next {kind} {of}.",
           "Based on a single poll, from {date}: {top}. Next {kind} {of}."),
    "it": ("Media di {n} sondaggi: {top}. Il più recente è del {date}. Prossime {kind} {of}.",
           "Con un solo sondaggio, del {date}: {top}. Prossime {kind} {of}."),
}


def _election_year(election):
    """L'any de l'eleccio si la font el dona (la data a sources.yaml o el titol de
    l'article, "2027 French presidential election"); None si diu nomes "next"."""
    found = re.search(r"(?<!\d)20\d\d(?!\d)", str(election.get("date") or "") or election.get("page") or "")
    year = int(found.group()) if found else None
    return year if year and year >= dt.date.today().year else None


def _search_titles(data, lang, year=None):
    """(titol, descripcio) de la pagina d'un pais: els de `_titles` amb l'any i,
    si hi ha mitjana estatal, amb les xifres que surten a la taula."""
    title, desc = _titles(data, lang)
    kind = title.split(" · ", 1)[1]
    if year and str(year) not in title:
        title = f"{title} {year}"
    avg = data["avg"]
    top = [a for a in avg if a["code"] not in ("OTHER", "UND")][:3]
    # Si van primers els indecisos o «altres», els tres noms sols enganyarien:
    # es queda la frase general. Igual si la mitjana porta una hipotesi (`notice`:
    # Tondelier sumada a Mélenchon): al cercador la xifra sortiria sense l'avis.
    if (data["national"] and top and data["polls"] and not data.get("notice")
            and top[0]["share"] >= max(a["share"] for a in avg)):
        # "eleccions al Parlament de Catalunya" ja diu el lloc: no es repeteix.
        place = data["name"]["es"].split()[-1] in ((data.get("kind") or {}).get("es") or "")
        sign = "%" if lang in ("en", "it") else " %"
        n = len(data["polls"])
        desc = _SNIPPET[lang][1 if n == 1 else 0].format(
            n=n, kind=kind, of="" if place else data["of"][lang],
            date=i18n.date(dt.date.fromisoformat(data["polls"][0]["end"]), lang),
            top=", ".join(f"{a['person'] or a['name']} {i18n.num(a['share'], 1, lang)}{sign}" for a in top)).replace(" .", ".")
    return html.escape(title, quote=False), html.escape(desc, quote=True).replace("&#x27;", "'")


def _breadcrumbs(cfg, lang, *trail):
    """Cami de molles per als cercadors (schema.org), el mateix que es veu a dalt
    de la pagina. `trail`: parelles (nom, adreca)."""
    base = cfg["site"]["base_url"].rstrip("/")
    items = [(i18n.t("world", lang), world_url(lang)), *trail]
    return json.dumps({
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [{"@type": "ListItem", "position": i, "name": name, "item": base + url}
                            for i, (name, url) in enumerate(items, 1)],
    }, ensure_ascii=False).replace("</", "<\\/")


_SPAIN_TITLE = {
    "es": "Encuestas de España: elecciones generales y resultados por municipio",
    "ca": "Enquestes d'Espanya: eleccions generals i resultats per municipi",
    "fr": "Sondages en Espagne : élections générales et résultats par commune",
    "en": "Spain opinion polls: general election and results by municipality",
    "it": "Sondaggi in Spagna: elezioni generali e risultati per comune",
}


def _unit_titles(data, g, lang):
    """Titol i descripcio de la fitxa d'un territori estranger."""
    of = data["of"][lang]
    first = g["rows"][0]
    if lang in i18n.EXTRA:
        base = i18n.tx(dict(data["depmap"]["base_label"]))[lang]
        share = i18n.num(first["share"], 1, lang)
        return {
            "fr": (f"{g['name']} : intentions de vote · Sondages {of}",
                   f"Estimation des intentions de vote à {g['name']} pour les prochaines élections {of} : "
                   f"{first['name']} arrive en tête avec {share} %. Comparée avec {base}."),
            "en": (f"{g['name']}: vote estimate · Opinion polls {of}",
                   f"Vote estimate in {g['name']} for the next election {of}: "
                   f"{first['name']} leads with {share}%. Compared with {base}."),
            "it": (f"{g['name']}: stima di voto · Sondaggi {of}",
                   f"Stima di voto a {g['name']} per le prossime elezioni {of}: "
                   f"{first['name']} è in testa con il {share}%. Confrontata con {base}."),
        }[lang]
    if lang == "es":
        return (f"{g['name']}: estimación de voto · Encuestas {of}",
                f"Estimación de voto en {g['name']} para las próximas elecciones {of}: "
                f"{first['name']} va primero con un {_fmt(first['share'])} %. "
                f"Comparada con {data['depmap']['base_label']['es']}.")
    return (f"{g['name']}: estimació de vot · Enquestes {of}",
            f"Estimació de vot a {g['name']} per a les properes eleccions {of}: "
            f"{first['name']} va primer amb un {_fmt(first['share'])} %. "
            f"Comparada amb {data['depmap']['base_label']['ca']}.")


def sub_card(d):
    """El resum d'una eleccio regional o municipal per a les llistes."""
    # Fase 4: des de les pagines en frances, angles i italia, les eleccions que encara
    # no hi tenen pagina enllacen a la castellana; noms i tipus, traduits si es pot.
    tr = lambda x: i18n.tx(dict(x)) if isinstance(x, dict) and "ca" in x else x      # noqa: E731
    return {"kind": tr(d["kind"]), "first": d["avg"][0] if d["avg"] else None,
            "second": d["avg"][1] if len(d["avg"]) > 1 else None,
            "n": len(d["polls"]), "last": d["polls"][0]["end"] if d["polls"] else None,
            "urls": {lg: d["urls"].get(lg) or d["urls"]["es"] for lg in i18n.ALL},
            "names": {lg: tr(d["name"]).get(lg) or d["name"]["es"] for lg in i18n.ALL}}


def link_subs(done):
    """Enllaca cada eleccio regional o municipal amb el seu pais (`parent`): la
    pagina del pais en porta la llista (`subs`) i la de l'eleccio, el cami
    de tornada (`up`). `parent: spain` torna a la pagina d'Espanya."""
    by_id = dict(done)
    for _eid, d in done:
        d.setdefault("subs", [])
    for _eid, d in done:
        if not d["sub"]:
            continue
        parent = d["parent"]
        if parent == "spain":
            d["up"] = {lg: "/" + i18n.link("spain", lg) for lg in i18n.ALL}
            d["up_name"] = dict(_SPAIN)
        elif parent in by_id:
            up = by_id[parent]["urls"]
            d["up"] = {lg: up.get(lg) or up["es"] for lg in i18n.ALL}
            d["up_name"] = by_id[parent]["name"]
            by_id[parent]["subs"].append(sub_card(d))
    for _eid, d in done:
        d["subs"].sort(key=lambda c: parties.slug(c["names"]["ca"]))
    world = world_find(done)
    for _eid, d in done:
        d["find"] = find_index(d, by_id.get(d["parent"]) if d["sub"] else None)
        # Sense territoris propis (Albania): els paisos, no els municipis d'Espanya.
        if d["find"] is None and d.get("parent") != "spain" and (d.get("iso") or "").upper() != "ES":
            d["find"] = world


def world_find(done):
    """Cercador de paisos: Espanya, cada eleccio estatal i les regionals d'arreu."""
    out = {}
    for lang in i18n.LANGS + i18n.EXTRA:
        kind_c = _FIND_KIND["country"][lang]
        items = [[_SPAIN[lang], parties.slug(_SPAIN[lang]), kind_c, "/" + i18n.link("spain", lang)]]
        for _e, d in done:
            if d.get("parent") == "spain" or lang not in d["urls"]:
                continue
            if d["sub"]:
                up = (d.get("up_name") or {}).get(lang) or ""
                items.append([d["name"][lang], parties.slug(d["name"][lang]), up or kind_c, d["urls"][lang]])
            else:
                items.append([d["name"][lang], parties.slug(d["name"][lang]), kind_c, d["urls"][lang]])
        out[lang] = {"ph": _FIND_PH["country"][lang], "items": sorted(items, key=lambda r: r[1])}
    return out


_FIND_KIND = {
    "country": {"es": "País", "ca": "País", "fr": "Pays", "en": "Country", "it": "Paese"},
    "unit": {"es": "Territorio", "ca": "Territori", "fr": "Territoire", "en": "Area", "it": "Territorio"},
    "district": {"es": "Circunscripción", "ca": "Circumscripció", "fr": "Circonscription",
                 "en": "Constituency", "it": "Circoscrizione"},
    "region": {"es": "Región", "ca": "Regió", "fr": "Région", "en": "Region", "it": "Regione"},
}
_FIND_PH = {
    "country": {"es": "Busca un país…", "ca": "Cerca un país…", "fr": "Chercher un pays…",
                "en": "Search for a country…", "it": "Cerca un paese…"},
    "units": {"es": "Busca territorios {}…", "ca": "Cerca territoris {}…", "fr": "Chercher des territoires {}…",
              "en": "Search areas {}…", "it": "Cerca territori {}…"},
}


def find_index(d, parent=None):
    """Cercador de la capcalera (26/12/2026): a la pagina d'un pais busca els
    territoris d'aquell pais (els del mapa, les circumscripcions, les regions amb
    enquestes i les seves eleccions regionals), no els municipis d'Espanya.
    Retorna {idioma: {ph, items: [[nom, clau, tipus, adreca]]}} o None (Espanya)."""
    home = parent or d
    if d.get("parent") == "spain" or (home.get("iso") or "").upper() == "ES":
        return None
    out = {}
    for lg in d["urls"]:
        here = d["urls"][lg]
        items, seen = [], set()

        def add(name, kind, href):
            # Un sol resultat per nom: l'eleccio regional (Hessen) abans que el territori del mapa.
            key = parties.slug(name)
            if name and key not in seen:
                seen.add(key)
                items.append([name, parties.slug(name), kind, href])

        def at(page, anchor):
            url = page["urls"].get(lg) or page["urls"]["es"]
            return anchor if url == here else url + anchor
        if parent:
            add(parent["name"].get(lg) or parent["name"]["es"], _FIND_KIND["country"][lg],
                parent["urls"].get(lg) or parent["urls"]["es"])
        for c in home.get("subs") or []:
            if lg not in c["urls"]:
                continue
            kind = c["kind"] if isinstance(c["kind"], dict) else (SUB_KINDS.get(c["kind"]) or _FIND_KIND["region"])
            add(c["names"][lg], (i18n.tx(dict(kind)).get(lg) or "").capitalize(), c["urls"][lg])
        for page in [home] + ([d] if parent else []):
            for g in (page.get("depmap") or {}).get("deps") or []:
                add(g["name"], _FIND_KIND["unit"][lg],
                    (g["url"].get(lg) or g["url"]["es"]) if g.get("url") else at(page, f"#t-{g['code']}"))
            for r in page.get("regions") or []:
                add(i18n.tx(dict(r["name"]))[lg], _FIND_KIND["region"][lg],
                    at(page, f"#r-{url_slug(r['name']['ca'])}"))
            ls = (page.get("seatmap") or {}).get("ls")
            for p in (ls or {}).get("p") or []:
                add(p["n"], _FIND_KIND["district"][lg], at(page, f"#ls-{url_slug(p['c'])}"))
            fp = (page.get("seatmap") or {}).get("fp")
            for x in (fp or {}).get("rows") or []:
                add(x["n"], _FIND_KIND["district"][lg], at(page, f"#t-{x['k']}"))
        if not items:
            continue
        of = (home.get("of") or {}).get(lg) or (d.get("of") or {}).get(lg) or ""
        ph = _FIND_PH["units"][lg].format(of)
        out[lg] = {"ph": ph, "items": sorted(items, key=lambda r: r[1])}
    return out or None


def abroad_pages(env, cfg, conn):
    """Una pagina per eleccio estrangera i l'index d'Europa. Retorna els id escrits."""
    done = []
    for eid in cfg.get("_abroad") or []:
        data = abroad_data(conn, eid)
        if data:
            done.append((eid, data))
    link_subs(done)
    from . import trend as trendlib
    for eid, data in done:
        try:
            data["trend"] = None if data.get("stale") else trendlib.build(conn, eid, data["avg"])
            if data["trend"]:
                data["trend"]["data"] = trendlib.interactive(
                    conn, eid, data["avg"], election_day=str((abroad_elections().get(eid) or {}).get("election_date") or "") or None)
                _with_change(data["avg"], data["trend"]["data"])
        except Exception as exc:                          # noqa: BLE001
            print(f"     avis: grafic d'evolucio de {eid} no generat ({type(exc).__name__}: {exc})")
            data["trend"] = None
        st = data.get("seated")
        if st:
            for lang in data["urls"]:
                path = DIST / "dades" / f"diputats-{st['iso'].lower()}-{lang}.json"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(json.dumps({"updated": st["built"], "sources": ["Wikidata (CC0)"],
                                             "parties": st["people"][lang]},
                                            ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
            st["url"] = {lg: f"dades/diputats-{st['iso'].lower()}-{lg}.json" for lg in i18n.LANGS + i18n.EXTRA}
        for lang in data["urls"]:
            title, description = _search_titles(data, lang, _election_year(abroad_elections()[eid]))
            canonical = data["urls"][lang]
            trail = [(data["up_name"][lang], data["up"][lang])] if data.get("up") else []
            trail.append((data["name"][lang], canonical))
            html = render_page(env, cfg, "abroad.html.j2", lang, canonical, data["urls"],
                               title, description, _breadcrumbs(cfg, lang, *trail),
                               d=data, fmt=_fmt, fdate=_fdate, de=de)
            write(DIST / canonical.strip("/") / "index.html", html)
            for g in (data["depmap"] or {}).get("deps", []):
                if not g.get("url"):
                    continue
                t, desc = _unit_titles(data, g, lang)
                html = render_page(env, cfg, "abroad_unit.html.j2", lang, g["url"][lang], g["url"],
                                   t, desc, _breadcrumbs(cfg, lang, *trail, (g["name"], g["url"][lang])),
                                   d=data, u=g, fmt=_fmt, fdate=_fdate, de=de)
                write(DIST / g["url"][lang].strip("/") / "index.html", html)
                cfg.setdefault("_abroad_units", {}).setdefault(lang, []).append(g["url"][lang])
    subs = [(eid, d) for eid, d in done if d["sub"]]
    done_all, done = done, [(eid, d) for eid, d in done if not d["sub"]]
    if done:
        elections = abroad_elections()
        w_langs, c_langs = i18n.langs_for("home"), i18n.langs_for("countries")
        for lang in dict.fromkeys(w_langs + c_langs):
            i18n.CURRENT.set(lang)                     # xifres i dates de les dades, en l'idioma
            canonical = world_url(lang)
            nm = lambda x: x.get(lang) or x["es"]      # noqa: E731  (pagina encara sense aquest idioma)
            view, regional = [], []
            # Les regionals i municipals no pinten el globus (el pais el pinta la
            # seva eleccio estatal): van en una taula a part de la llista de paisos.
            subrows = sorted(({**c, "parent_name": nm(d["up_name"]) if d.get("up_name") else "",
                               "name": nm(d["name"]), "url": nm(d["urls"])}
                              for _e, d in subs for c in [sub_card(d)]),
                             key=lambda r: (parties.slug(r["parent_name"]), parties.slug(r["name"])))
            for eid, d in done:
                code = elections[eid]["pub"].get("map") or elections[eid]["country"]
                base = {"code": code, "url": nm(d["urls"]), "presidential": d["presidential"]}
                if d["national"]:
                    view.append({**base, "name": nm(d["name"]), "first": d["avg"][0],
                                 "second": d["avg"][1] if len(d["avg"]) > 1 else None,
                                 "n": len(d["polls"]), "last": d["polls"][0]["end"]})
                for reg in d["regions"]:
                    rname = i18n.tx(dict(reg["name"]))[lang]
                    row = {**base, "code": reg["map"], "url": nm(d["urls"]) + "#regions",
                           "name": f'{nm(d["name"])} · {rname}',
                           "region": rname, "first": reg["avg"][0],
                           "second": reg["avg"][1] if len(reg["avg"]) > 1 else None,
                           "n": len(reg["polls"]), "last": reg["polls"][0]["end"]}
                    regional.append(row)
                    # Belgica no te mitjana estatal: a la taula hi surten les regions.
                    if not d["national"]:
                        view.append(row)
            spain = _spain(conn, lang)
            if spain:
                view.append(spain)
            # El cap de govern de cada pais (`head` a config/leaders.yaml) amb la seva
            # aprovacio, per comparar-los (09/11/2026).
            heads = []
            for name, url, blocks in (
                    [(nm(d["name"]), nm(d["urls"]), d.get("leaders") or [])
                     for _e, d in done]
                    + ([(_SPAIN[lang], spain["url"],
                         leaders_view(conn, "spain"))] if spain else [])):
                for b in blocks:
                    row = next((r for r in b["rows"] if b["metric"] == "approval"
                                and b["head"] and r["subject"] == b["head"]), None)
                    if row:
                        heads.append({"country": name, "url": url + "#lideres",
                                      "who": nm(row["name"]), "yes": row["yes"],
                                      "no": row["no"], "net": row["net"],
                                      "delta": row["delta"], "last": row["last"]})
                        break
            heads.sort(key=lambda h: -h["net"])
            # El que el mapa necessita de cada pais, en JSON dins de la pagina. Si
            # un pais te legislatives i presidencials, el mapa pinta la primera
            # que surt a sources.yaml (les legislatives); la taula les porta totes.
            # Les regions (Escocia, Flandes...) es pinten per sobre del seu pais.
            mapdata = {}
            for r in view + regional:
                mapdata.setdefault(r["code"], {
                    "name": r["name"], "url": r["url"], "color": r["first"]["color"],
                    # Per a les etiquetes i la fitxa del globus: qui va primer (nom
                    # curt i %), el color del segon i quantes enquestes hi entren.
                    "lead": r["first"]["person"] or r["first"]["name"],
                    "pct": _fmt(r["first"]["share"]),
                    "c2": r["second"]["color"] if r["second"] else None,
                    "n": r.get("n"), "pres": bool(r.get("presidential")),
                    "first": f'{r["first"]["person"] or r["first"]["name"]} {_fmt(r["first"]["share"])} %',
                    "second": (f'{r["second"]["person"] or r["second"]["name"]} '
                               f'{_fmt(r["second"]["share"])} %') if r["second"] else ""})
            # La resta de paisos (03/11/2026): els que fan eleccions, amb la data de
            # les properes; els que no, amb el seu nom i prou.
            calendar, upcoming = [], {}
            today = dt.date.today()
            from .. import regims, governs as governslib
            iso_of = {num: c.get("iso") for num, c in
                      (governslib.load().get("countries") or {}).items()}
            for code, info in _calendar().items():
                name = (_country_names().get(code) or {}).get(lang) or info["en"]
                leg, pres = _when(info.get("leg"), lang), _when(info.get("pres"), lang)
                url = (mapdata.get(code) or {}).get("url")
                calendar.append({"name": name, "leg": leg, "pres": pres, "url": url,
                                 "rg": regims.info(iso_of.get(code), lang)})
                # Les properes cites (120 dies) amb dia conegut, per a la franja de
                # sota del globus. Legislatives i presidencials el mateix dia, juntes.
                for kind in ("leg", "pres"):
                    day = _date_of(info.get(kind))
                    if not day or not 0 <= (day - today).days <= 120:
                        continue
                    card = upcoming.setdefault((day, code), {
                        "date": day.isoformat(), "day": day.day, "days": (day - today).days,
                        "month": _MONTHS[lang][day.month - 1], "name": name, "url": None,
                        "kinds": [], "lead": None})
                    card["kinds"].append(kind)
                    # El primer de les enquestes, nomes si son d'aquesta mateixa
                    # eleccio: el president suis l'elegeix el Parlament el 9/12, i
                    # les enquestes de Suissa son de les legislatives.
                    m = mapdata.get(code) or {}
                    if m.get("lead") and m.get("pres") == (kind == "pres"):
                        card["url"] = url
                        card["lead"] = {"name": m["lead"], "pct": m["pct"], "color": m["color"]}
                if code not in mapdata:
                    mapdata[code] = ({"name": name, "nopoll": True, "leg": leg, "pres": pres}
                                     if leg or pres else {"name": name, "noelection": True})
            for code, names in _country_names().items():
                mapdata.setdefault(code, {"name": names.get(lang) or names["es"]})
            # Paisos sense enquestes (26/12/2026): sistema politic, ideologia de qui
            # governa i, si no voten, per que (regims.py).
            for code, m in mapdata.items():
                if not m.get("lead") and iso_of.get(code):
                    rg = regims.info(iso_of[code], lang)
                    if rg:
                        m["rg"] = rg
            calendar.sort(key=lambda r: parties.slug(r["name"]))
            view.sort(key=lambda r: (parties.slug(r["name"]), r["presidential"]))
            ncountries = len({elections[eid]["country"] for eid, _ in done}) + (1 if spain else 0)
            from .. import results as resultslib
            try:
                recent = resultslib.recent_view(conn, load_sources()["elections"])
            except Exception:                          # noqa: BLE001
                recent = []
            # El nom del pais en els idiomes nous: el de country_names.json (Wikidata).
            by_ca = {v.get("ca"): v for v in _country_names().values()}
            for e in recent:
                c = e.get("country") or {}
                for lg in i18n.EXTRA:
                    c.setdefault(lg, (by_ca.get(c.get("ca")) or {}).get(lg) or c.get("es"))
            # Cercador del mapamundi i de la llista: paisos i eleccions regionals (26/12/2026).
            find = world_find(done_all)[lang]
            ctx = dict(
                find=find,
                rows=view, subrows=subrows, heads=heads, fmt=_fmt, fdate=_fdate, recent=recent,
                ncountries=ncountries,
                calendar=calendar,
                upcoming=[upcoming[k] for k in sorted(upcoming)][:10],
                npolls=sum(r["n"] or 0 for r in view),
                nsoon=len({c for _d, c in upcoming}),
                nelections=sum(1 for r in calendar if r["leg"] or r["pres"]),
                mapdata=json.dumps(mapdata, ensure_ascii=False).replace("</", "<\\/"))
            # La llista de paisos, les properes eleccions i el calendari, a part:
            # la portada es nomes el globus (05/11/2026).
            listing = i18n.page_url("countries", lang)
            nc = ncountries
            if lang in c_langs:
                write(DIST / listing.strip("/") / "index.html", render_page(
                    env, cfg, "countries.html.j2", lang, listing,
                    {lg: i18n.page_url("countries", lg) for lg in c_langs},
                    i18n.pick(es="Encuestas de todos los países y calendario electoral",
                              ca="Enquestes de tots els països i calendari electoral",
                              fr="Sondages de tous les pays et calendrier électoral",
                              en="Opinion polls from every country and election calendar",
                              it="Sondaggi di tutti i paesi e calendario elettorale"),
                    i18n.pick(es=f"La media de las encuestas de {nc} países, quién va primero en cada "
                                 "uno y las próximas elecciones de todo el mundo.",
                              ca=f"La mitjana de les enquestes de {nc} països, qui va primer a cadascun "
                                 "i les properes eleccions de tot el món.",
                              fr=f"La moyenne des sondages de {nc} pays, qui arrive en tête dans chacun "
                                 "et les prochaines élections du monde entier.",
                              en=f"The polling average in {nc} countries, who leads in each one "
                                 "and upcoming elections around the world.",
                              it=f"La media dei sondaggi di {nc} paesi, chi è in testa in ciascuno "
                                 "e le prossime elezioni in tutto il mondo."), **ctx))
            if lang not in w_langs:
                continue
            html = render_page(
                env, cfg, "world.html.j2", lang, canonical,
                {lg: world_url(lg) for lg in w_langs},
                cfg['site']['name'] + " · " + i18n.pick(
                    es="Mapa mundial de encuestas electorales", ca="Mapa mundial d'enquestes electorals",
                    fr="Carte mondiale des sondages électoraux", en="World map of election polls",
                    it="Mappa mondiale dei sondaggi elettorali"),
                i18n.pick(es=f"Mapa interactivo con la media de las encuestas de {nc} países: quién "
                             "va primero en cada uno y con qué porcentaje. Pulsa un país para ver todas "
                             "sus encuestas.",
                          ca=f"Mapa interactiu amb la mitjana de les enquestes de {nc} països: qui "
                             "va primer a cadascun i amb quin percentatge. Prem un país per veure'n totes "
                             "les enquestes.",
                          fr=f"Carte interactive avec la moyenne des sondages de {nc} pays : qui arrive "
                             "en tête dans chacun et avec quel pourcentage. Cliquez sur un pays pour voir "
                             "tous ses sondages.",
                          en=f"Interactive map with the polling average in {nc} countries: who leads "
                             "in each one and by how much. Click a country to see all its polls.",
                          it=f"Mappa interattiva con la media dei sondaggi di {nc} paesi: chi è in "
                             "testa in ciascuno e con quale percentuale. Clicca su un paese per vedere "
                             "tutti i suoi sondaggi."),
                bare=True, **ctx)
            write(DIST / canonical.strip("/") / "index.html", html)
    return [eid for eid, _ in done_all]


# Fase 4 (26/12/2026): taules de text en frances, angles i italia.
i18n.fill_constants(globals())

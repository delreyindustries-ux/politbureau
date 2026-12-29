/* Polit Bureau — mapa electoral i repartiment d'escons.
 *
 * El mapa es dibuixa sobre <canvas> i no amb SVG: Espanya te 8.213 municipis i
 * vuit mil nodes al DOM fan que qualsevol desplacament vagi a rastres.
 * Per saber sobre quin territori hi ha el cursor es fa servir un segon canvas
 * ocult on cada poligon es pinta amb un color = el seu index. Llegir un pixel
 * d'aquest canvas dona el territori exacte sense calcular cap interseccio.
 */

const $ = (s) => document.querySelector(s);

/* En castella i catala el separador decimal es la coma. Escriure "32.2%" a una
   web espanyola es un anglicisme que canta molt. */
const num = (x, d = 1) => (x == null ? '—' : x.toFixed(d).replace('.', ','));
const pc = (x, d = 1) => (x == null ? '—' : num(x, d) + '%');
/* Text en l'idioma de la pagina: tr('catala', 'castella'). */
/* Frances, angles i italia (fase 4, 26/12/2026): els textos simples surten de XM
   (clau: el text catala); els que porten variables, dels arguments 3 a 5. */
const XM = {"fr": {"Canvi de": "Évolution de", "punts": "points", "% de regidors, no de vots (llistes obertes)": "% de conseillers, pas de voix (listes ouvertes)", "Canvi entre les dues capes": "Évolution entre les deux couches", "de": "de", "a": "à", "en punts": "en points", "Estimació de vot · Congrés": "Estimation du vote · Congrès", "enq.": "sond.", "sense sèrie": "pas de série", "Mitjana setmanal sense ponderar, dos anys. Cada línia és un partit.": "Moyenne hebdomadaire non pondérée, deux ans. Chaque ligne est un parti.", "Escons per partit": "Sièges par parti", "escons": "sièges", "majoria": "majorité", "Partit": "Parti", "Escons": "Sièges", "% cambra": "% chambre", "Sense cambra": "Pas de chambre", "Estimació d'avui": "Estimation du jour", "Resultat real": "Résultat réel", "Repartiment proporcional estatal amb llindar del 3%.": "Répartition proportionnelle nationale avec un seuil de 3 %.", "Cada estat elegeix un senador: se l'emporta el més votat.": "Chaque État élit un sénateur : le plus voté l'emporte.", "Cens electoral": "Inscrits", "ca-ES": "fr-FR", "Empat en escons": "Égalité en sièges", "marge del primer": "marge du premier", "<option value=\"-1\">Acolorir: partit guanyador</option>": "<option value=\"-1\">Colorier : parti gagnant</option>", "Acolorir: vot a": "Colorier : vote pour", "<div class=\"legtitle\">Territoris guanyats</div>": "<div class=\"legtitle\">Territoires gagnés</div>", "Intensitat: marge sobre el segon": "Intensité : marge sur le deuxième", "Empat en escons al capdavant (franges)": "Égalité en sièges en tête (hachures)", "Vot a": "Vote pour", "Evolució": "Évolution", "Esquerra estatal": "Gauche nationale", "Nacionalistes i regionalistes": "Nationalistes et régionalistes", "Dreta estatal": "Droite nationale", "Llistes locals": "Listes locales"}, "en": {"Canvi de": "Change in", "punts": "points", "% de regidors, no de vots (llistes obertes)": "% of councillors, not of votes (open lists)", "Canvi entre les dues capes": "Change between the two layers", "de": "from", "a": "to", "en punts": "in points", "Estimació de vot · Congrés": "Vote estimate · Congress", "enq.": "polls", "sense sèrie": "no series", "Mitjana setmanal sense ponderar, dos anys. Cada línia és un partit.": "Unweighted weekly average, two years. Each line is a party.", "Escons per partit": "Seats by party", "escons": "seats", "majoria": "majority", "Partit": "Party", "Escons": "Seats", "% cambra": "% of chamber", "Sense cambra": "No chamber", "Estimació d'avui": "Today's estimate", "Resultat real": "Actual result", "Repartiment proporcional estatal amb llindar del 3%.": "Nationwide proportional allocation with a 3% threshold.", "Cada estat elegeix un senador: se l'emporta el més votat.": "Each state elects one senator: the most voted wins.", "Cens electoral": "Electoral roll", "ca-ES": "en-GB", "Empat en escons": "Tie on seats", "marge del primer": "lead of the first", "<option value=\"-1\">Acolorir: partit guanyador</option>": "<option value=\"-1\">Colour: winning party</option>", "Acolorir: vot a": "Colour: vote for", "<div class=\"legtitle\">Territoris guanyats</div>": "<div class=\"legtitle\">Territories won</div>", "Intensitat: marge sobre el segon": "Intensity: lead over second", "Empat en escons al capdavant (franges)": "Tie on seats for first place (stripes)", "Vot a": "Vote for", "Evolució": "Trend", "Esquerra estatal": "Nationwide left", "Nacionalistes i regionalistes": "Nationalists and regionalists", "Dreta estatal": "Nationwide right", "Llistes locals": "Local lists"}, "it": {"Canvi de": "Variazione di", "punts": "punti", "% de regidors, no de vots (llistes obertes)": "% di consiglieri, non di voti (liste aperte)", "Canvi entre les dues capes": "Variazione tra i due livelli", "de": "da", "a": "a", "en punts": "in punti", "Estimació de vot · Congrés": "Stima di voto · Congresso", "enq.": "sond.", "sense sèrie": "nessuna serie", "Mitjana setmanal sense ponderar, dos anys. Cada línia és un partit.": "Media settimanale non ponderata, due anni. Ogni linea è un partito.", "Escons per partit": "Seggi per partito", "escons": "seggi", "majoria": "maggioranza", "Partit": "Partito", "Escons": "Seggi", "% cambra": "% camera", "Sense cambra": "Nessuna camera", "Estimació d'avui": "Stima di oggi", "Resultat real": "Risultato reale", "Repartiment proporcional estatal amb llindar del 3%.": "Ripartizione proporzionale nazionale con soglia del 3 %.", "Cada estat elegeix un senador: se l'emporta el més votat.": "Ogni stato elegge un senatore: lo vince il più votato.", "Cens electoral": "Aventi diritto", "ca-ES": "it-IT", "Empat en escons": "Parità di seggi", "marge del primer": "margine del primo", "<option value=\"-1\">Acolorir: partit guanyador</option>": "<option value=\"-1\">Colora: partito vincente</option>", "Acolorir: vot a": "Colora: voto a", "<div class=\"legtitle\">Territoris guanyats</div>": "<div class=\"legtitle\">Territori vinti</div>", "Intensitat: marge sobre el segon": "Intensità: margine sul secondo", "Empat en escons al capdavant (franges)": "Parità di seggi in testa (strisce)", "Vot a": "Voto a", "Evolució": "Andamento", "Esquerra estatal": "Sinistra nazionale", "Nacionalistes i regionalistes": "Nazionalisti e regionalisti", "Dreta estatal": "Destra nazionale", "Llistes locals": "Liste locali"}};
const tr = (ca, es, fr, en, it) => (LANG === 'ca' ? ca : LANG === 'es' ? es
  : ({ fr, en, it })[LANG] !== undefined ? ({ fr, en, it })[LANG]
  : (XM[LANG] || {})[ca] !== undefined ? XM[LANG][ca] : es);
/* Eleccio ja feta i sense enquestes posteriors: el servidor envia `official`
   i el mapa ensenya el resultat, no l'estimacio (2/12/2026). */
const official = () => (KIND === 'general' && state.election && state.election.official) || null;
const offDay = () => {
  const d = (official() || {}).date || '';
  return d ? `${+d.slice(8, 10)}/${+d.slice(5, 7)}/${d.slice(0, 4)}` : '';
};
const state = {
  election: null, layer: 'projection', level: 'municipality',
  colourBy: -1,                 // -1 = guanyador; si no, index dins state.parties
  topo: null, shapes: [], areas: {}, parties: [], palette: {},
  bounds: null, view: { k: 1, x: 0, y: 0 }, hover: -1, elections: [],
};

// Els noms dels nivells van en l'idioma de la pagina: la mateixa aplicacio
// serveix /es/mapa/ i /ca/mapa/.
const LEVEL_LABELS = {
  es: { municipality: 'Municipios', province: 'Provincias', region: 'Comunidades' },
  ca: { municipality: 'Municipis', province: 'Províncies', region: 'Comunitats' },
  fr: { municipality: 'Communes', province: 'Provinces', region: 'Communautés' },
  en: { municipality: 'Municipalities', province: 'Provinces', region: 'Regions' },
  it: { municipality: 'Comuni', province: 'Province', region: 'Comunità' },
};
/* Tipus d'eleccio (5/12/2026): generals, municipals o autonomiques. Cada un te
   els seus fitxers de dades; les autonomiques no tenen nivell municipal. */
const KIND = (document.querySelector('#mapapp') || { dataset: {} }).dataset.kind || 'general';
const ORDER = KIND === 'autonomic' ? ['province', 'region'] : ['municipality', 'province', 'region'];

/* ------------------------------------------------------------ TopoJSON */

function decodeArc(topo, i) {
  const arc = topo.arcs[i], t = topo.transform;
  const out = [];
  let x = 0, y = 0;
  for (const p of arc) {
    if (t) { x += p[0]; y += p[1]; out.push([x * t.scale[0] + t.translate[0], y * t.scale[1] + t.translate[1]]); }
    else out.push([p[0], p[1]]);
  }
  return out;
}

function ringOf(topo, idxs) {
  const pts = [];
  for (const i of idxs) {
    // Un index negatiu vol dir el mateix arc recorregut al reves.
    let a = i < 0 ? decodeArc(topo, ~i).slice().reverse() : decodeArc(topo, i);
    if (pts.length) a = a.slice(1);          // el primer punt ja hi es
    for (const p of a) pts.push(p);
  }
  return pts;
}

function shapesFromTopo(topo, objectName) {
  const obj = topo.objects[objectName];
  if (!obj) return [];
  return (obj.geometries || []).map((g) => {
    const polys = g.type === 'Polygon' ? [g.arcs] : (g.type === 'MultiPolygon' ? g.arcs : []);
    return {
      id: g.id, name: (g.properties || {}).name || g.id,
      rings: polys.map((poly) => poly.map((r) => ringOf(topo, r))),
    };
  }).filter((s) => s.id && s.rings.length);
}

/* Italia i Franca es serveixen com a GeoJSON pla: les coordenades ja venen
   desplegades i tenen exactament la forma que espera la resta del dibuix. */
function shapesFromGeo(collection) {
  return (collection.features || []).map((f) => {
    const g = f.geometry || {};
    const polys = g.type === 'Polygon' ? [g.coordinates]
      : (g.type === 'MultiPolygon' ? g.coordinates : []);
    const p = f.properties || {};
    return { id: p.id, name: p.name || p.id, rings: polys };
  }).filter((s) => s.id && s.rings.length);
}

/* --------------------------------------------------------- projeccio */

function extent(shapes, wrap) {
  let minLon = 180, maxLon = -180, minLat = 90, maxLat = -90;
  for (const s of shapes) for (const poly of s.rings) for (const ring of poly) for (const p of ring) {
    const lon = wrap && p[0] > 0 ? p[0] - 360 : p[0], lat = p[1];
    if (lon < minLon) minLon = lon; if (lon > maxLon) maxLon = lon;
    if (lat < minLat) minLat = lat; if (lat > maxLat) maxLat = lat;
  }
  return { minLon, maxLon, minLat, maxLat };
}

function project(shapes) {
  // Equirectangular amb el parallel estandard al centre del pais: per a un sol
  // estat es prou fidel i no estira el nord com faria la Mercator.
  let b = extent(shapes, false);

  // Les Aleutianes creuen l'antimeridia: part d'Alaska cau a +179 i la resta del
  // pais a -125, cosa que fa que el rang de longituds sigui de gairebe 360 graus
  // i el mapa surti diminut. Passant les longituds positives a negatives el pais
  // torna a ser continu.
  const wrap = (b.maxLon - b.minLon) > 180;
  if (wrap) b = extent(shapes, true);

  const cos = Math.cos((b.minLat + b.maxLat) / 2 * Math.PI / 180);
  for (const s of shapes) {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    s.flat = s.rings.map((poly) => poly.map((ring) => {
      const a = new Float32Array(ring.length * 2);
      for (let i = 0; i < ring.length; i++) {
        const lon = wrap && ring[i][0] > 0 ? ring[i][0] - 360 : ring[i][0];
        const px = lon * cos, py = -ring[i][1];
        a[i * 2] = px; a[i * 2 + 1] = py;
        if (px < x0) x0 = px; if (px > x1) x1 = px;
        if (py < y0) y0 = py; if (py > y1) y1 = py;
      }
      return a;
    }));
    s.box = [x0, y0, x1, y1];      // per descartar el que queda fora de pantalla
    s.rings = null;                // ja no fa falta: nomes ocuparia memoria
  }
  return { x0: b.minLon * cos, x1: b.maxLon * cos, y0: -b.maxLat, y1: -b.minLat };
}

function fit(bounds, w, h) {
  // Si el canvas encara no te mida (pestanya oculta, pintat inicial), l'escala
  // sortiria negativa i el mapa quedaria del reves per sempre. Val mes no
  // enquadrar i tornar-ho a provar quan el ResizeObserver digui la mida real.
  const pad = 24;
  if (!bounds || w < 2 * pad + 10 || h < 2 * pad + 10) return null;
  const dx = bounds.x1 - bounds.x0, dy = bounds.y1 - bounds.y0;
  if (!(dx > 0) || !(dy > 0)) return null;
  const k = Math.min((w - pad * 2) / dx, (h - pad * 2) / dy);
  return { k, x: (w - (bounds.x1 + bounds.x0) * k) / 2, y: (h - (bounds.y1 + bounds.y0) * k) / 2 };
}

/* ----------------------------------------------------------- dibuix */

const cv = $('#map');
const ctx = cv.getContext('2d');
const pick = document.createElement('canvas');
const pctx = pick.getContext('2d', { willReadFrequently: true });

let fittedAt = null;      // mida del canvas quan es va enquadrar per ultim cop

function resize() {
  const r = cv.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
  if (r.width < 2 || r.height < 2) return;
  cv.width = Math.round(r.width * dpr); cv.height = Math.round(r.height * dpr);
  pick.width = Math.round(r.width); pick.height = Math.round(r.height);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

  // Tornar a enquadrar si el mapa mai no ho ha estat o si la finestra ha canviat
  // de mida de debo. Comprovar nomes que l'escala sigui positiva no n'hi ha
  // prou: si el primer enquadrament es va fer amb el canvas a mig compondre,
  // l'escala es valida pero absurda i el mapa es queda diminut per sempre.
  // Si l'usuari ja ha mogut el mapa, no se li toca.
  const grew = !fittedAt || Math.abs(r.width - fittedAt[0]) > fittedAt[0] * 0.2
                         || Math.abs(r.height - fittedAt[1]) > fittedAt[1] * 0.2;
  if (state.bounds && (!(state.view && state.view.k > 0) || (grew && !state.moved))) {
    const view = fit(state.bounds, r.width, r.height);
    if (view) { state.view = view; fittedAt = [r.width, r.height]; }
  }
  paint();
}

/* Tres vies per assegurar que el canvas acaba amb la mida bona.
   El ResizeObserver sol no n'hi ha prou: en una pestanya de fons el navegador
   suspen els passos de renderitzat i la notificacio del canvi de mida no
   arriba mai, de manera que el mapa es queda dibuixat a la mida que tenia
   quan encara no havia acabat de compondre's -- o sigui, en blanc. */
const sizeWatcher = new ResizeObserver(resize);
sizeWatcher.observe(cv);
addEventListener('load', resize);
document.addEventListener('visibilitychange', () => { if (!document.hidden) resize(); });

function tracePath(c, s, v) {
  c.beginPath();
  for (const poly of s.flat) for (const ring of poly) {
    c.moveTo(ring[0] * v.k + v.x, ring[1] * v.k + v.y);
    for (let i = 1; i < ring.length; i++) c.lineTo(ring[i * 2] * v.k + v.x, ring[i * 2 + 1] * v.k + v.y);
    c.closePath();
  }
}

function rgba(hex, alpha) {
  const n = parseInt((hex || '#888888').slice(1), 16);
  return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${alpha.toFixed(3)})`;
}

/* Capa de canvi (06/12/2026): colourBy >= SWING vol dir «canvi del partit
   colourBy - SWING» entre el resultat real i l'estimacio (o el 29N), en punts.
   Verd on puja, vermell on baixa; la intensitat, fins a 12 punts. */
const SWING = 1000;
function deltaOf(id, i) {
  const row = state.areas[id], o = state.other;
  if (!row || !o || !o.areas[id]) return null;
  const p = state.parties[i];
  const j = p ? o.idx[p.code] : undefined;
  const a = row[2 + i] || 0, b = (j !== undefined ? o.areas[id][2 + j] : 0) || 0;
  return state.layer === 'real' ? b - a : a - b;
}
function swingColour(d) {
  if (d == null) return '#1c202b';
  if (Math.abs(d) < 0.25) return '#2a2f3b';
  return rgba(d > 0 ? '#2e9e5b' : '#d64545', Math.max(0.18, Math.min(1, Math.abs(d) / 12)));
}

function colourOf(row, id) {
  if (!row) return '#1c202b';
  if (state.colourBy >= SWING) return swingColour(deltaOf(id, state.colourBy - SWING));
  if (state.colourBy < 0) {
    // Mode guanyador: el marge sobre el segon gradua la intensitat, perque un
    // municipi guanyat per mig punt no sembli igual de rotund que un de guanyat
    // per trenta.
    const p = state.parties[row[0]];
    return rgba(p ? p.color : '#888', Math.max(0.30, Math.min(1, 0.34 + row[1] / 26)));
  }
  // Mode un sol partit: la intensitat es directament el seu percentatge de vot.
  const share = row[2 + state.colourBy];
  const p = state.parties[state.colourBy];
  if (!share) return '#171a22';
  return rgba(p ? p.color : '#888', Math.max(0.10, Math.min(1, share / 45)));
}

/* Els colors es calculen un cop i es guarden, no a cada fotograma.
   Amb 35.000 comunes, construir dues cadenes "rgba(...)" per forma i per
   repintada costava mes de mig segon; precalculant-les, arrossegar el mapa
   torna a ser fluid. Nomes cal refer-ho quan canvia la capa o el partit. */
/* Empat en escons al capdavant d'una provincia (decisio de l'Alfonso,
   28/10/2026): franges en diagonal amb els colors dels partits empatats, el
   mes votat primer. Nomes en mode guanyador; en mode d'un sol partit el color
   ja diu una altra cosa (el seu percentatge). El patró va en coordenades de
   pantalla, aixi que les franges tenen la mateixa amplada a qualsevol zoom. */
const stripeCache = {};
function stripes(idxs) {
  const key = idxs.join('-');
  if (stripeCache[key]) return stripeCache[key];
  const band = 7, n = idxs.length, size = band * n;
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d');
  // Bandes a 45 graus: amb un periode horitzontal de n*band i un costat de
  // n*band, el patro encaixa amb ell mateix i no es veuen costures.
  for (let k = -2 * size, j = 0; k < 2 * size; k += band, j++) {
    const p = state.parties[idxs[((j % n) + n) % n]];
    g.fillStyle = rgba(p ? p.color : '#888', 0.85);
    g.beginPath();
    g.moveTo(k, 0); g.lineTo(k + band, 0); g.lineTo(k + band - size, size); g.lineTo(k - size, size);
    g.closePath(); g.fill();
  }
  return (stripeCache[key] = ctx.createPattern(c, 'repeat'));
}

function cacheFills() {
  for (const k in stripeCache) delete stripeCache[k];   // els colors poden canviar amb la capa
  const ties = state.ties || {};
  state.fills = state.shapes.map((s) =>
    (state.colourBy < 0 && ties[s.id]) ? stripes(ties[s.id]) : colourOf(state.areas[s.id], s.id));
  state.picks = state.shapes.map((_, i) => `rgb(${i >> 16 & 255},${i >> 8 & 255},${i & 255})`);
}

/* `withPick` a fals mentre s'arrossega el mapa: el canvas d'identificacio
   nomes cal per saber sobre que hi ha el cursor, i mentre l'usuari arrossega
   no s'esta assenyalant res. Pintar-ne un de sol en comptes de dos redueix la
   feina a la meitat, que amb 35.000 comunes franceses es nota molt. */
function paint(withPick = true) {
  const w = cv.clientWidth, h = cv.clientHeight, v = state.view;
  ctx.clearRect(0, 0, w, h);
  if (withPick) pctx.clearRect(0, 0, w, h);
  else state.pickDirty = true;
  if (!(v && v.k > 0)) return;
  if (!state.fills || state.fills.length !== state.shapes.length) cacheFills();
  const thin = state.shapes.length > 2000;
  ctx.lineWidth = thin ? 0.25 : 0.6;
  ctx.strokeStyle = '#0d0f14';

  // Amb 35.000 comunes franceses, dibuixar-ho tot cada fotograma fa el mapa
  // inservible. Dues drecetes que NO canvien el que es veu:
  //  - el que cau fora de la pantalla no es dibuixa;
  //  - el que ocupa menys d'un pixel es pinta com un rectangle d'un pixel, que
  //    es exactament el mateix resultat visual i costa una fraccio del temps.
  const w2 = cv.clientWidth, h2 = cv.clientHeight;
  state.shapes.forEach((s, i) => {
    const b = s.box;
    const bx0 = b[0] * v.k + v.x, by0 = b[1] * v.k + v.y;
    const bx1 = b[2] * v.k + v.x, by1 = b[3] * v.k + v.y;
    if (bx1 < 0 || by1 < 0 || bx0 > w2 || by0 > h2) return;

    const fill = state.fills[i], pickCol = state.picks[i];
    const bw = bx1 - bx0, bh = by1 - by0;
    // Per sota d'uns dos pixels el contorn del poligon ja no es distingeix:
    // dibuixar-lo com un rectangle dona el mateix resultat a la vista i costa
    // una fraccio del temps.
    if (bw < 2 && bh < 2) {
      const side = Math.max(bw, bh, 1.1);
      ctx.fillStyle = fill; ctx.fillRect(bx0, by0, side, side);
      if (withPick) { pctx.fillStyle = pickCol; pctx.fillRect(bx0, by0, side, side); }
      return;
    }
    tracePath(ctx, s, v);
    ctx.fillStyle = fill;
    ctx.fill();
    if (!thin || v.k > 900) ctx.stroke();

    if (withPick) {
      tracePath(pctx, s, v);                     // canvas ocult d'identificacio
      pctx.fillStyle = pickCol;
      pctx.fill();
    }
  });

  if (state.hover >= 0 && state.shapes[state.hover]) {
    tracePath(ctx, state.shapes[state.hover], v);
    ctx.lineWidth = 1.6; ctx.strokeStyle = '#fff'; ctx.stroke();
  }
}

// draw() nomes programa el pintat per al seguent fotograma, de manera que
// arrossegar el mapa no encadeni vuit mil poligons per cada esdeveniment del
// ratoli. La feina de debo es a paint(), que es pot cridar directament.
let queued = false, settle = null;
function draw(interacting = false) {
  if (!queued) {
    queued = true;
    requestAnimationFrame(() => { queued = false; paint(!interacting); });
  }
  if (interacting) {
    // Quan el moviment s'atura, es refa el canvas d'identificacio perque el
    // cursor torni a saber sobre quin territori es.
    clearTimeout(settle);
    settle = setTimeout(() => { if (state.pickDirty) { state.pickDirty = false; paint(true); } }, 120);
  }
}

/* El punt cau dins de la capsa d'aquesta forma? Es la comprovacio que separa
   una lectura bona d'un color barrejat. Amb un pel de marge, perque la capsa
   es calcula en coordenades de pantalla i el pixel esta arrodonit. */
function boxHit(i, x, y) {
  const s = state.shapes[i];
  if (!s) return false;
  const v = state.view, b = s.box, pad = 1.5;
  return x >= b[0] * v.k + v.x - pad && x <= b[2] * v.k + v.x + pad
      && y >= b[1] * v.k + v.y - pad && y <= b[3] * v.k + v.y + pad;
}

/* Quin territori hi ha sota el cursor.
 *
 * El canvas d'identificacio codifica cada forma com un color, pero `fill()`
 * SUAVITZA LES VORES: un pixel de frontera es una barreja dels colors de dos
 * veins, i una barreja descodifica a un index qualsevol. La forma 255 es
 * rgb(0,0,255) i la 256 es rgb(0,1,0); a mig cami surt rgb(0,0,127), que es
 * la forma 127, a l'altra punta del mapa. Aixo feia que clicar a prop d'una
 * frontera obris un municipi que no hi tenia cap relacio.
 *
 * Canvas 2D no deixa desactivar el suavitzat, aixi que es comprova el
 * resultat: l'index nomes val si el punt cau dins de la capsa d'aquella forma.
 * Si el pixel central no passa la prova, es mira el veinat i es tria el pixel
 * valid mes proper, preferint els opacs (els de dins) als semitransparents
 * (els de la vora).
 */
function at(ev) {
  if (state.pickDirty) { state.pickDirty = false; paint(true); }
  const r = cv.getBoundingClientRect();
  const x = Math.round(ev.clientX - r.left), y = Math.round(ev.clientY - r.top);
  if (x < 0 || y < 0 || x >= pick.width || y >= pick.height) return -1;
  if (!(state.view && state.view.k > 0)) return -1;

  const R = 2;
  const x0 = Math.max(0, x - R), y0 = Math.max(0, y - R);
  const w = Math.min(pick.width, x + R + 1) - x0;
  const h = Math.min(pick.height, y + R + 1) - y0;
  if (w <= 0 || h <= 0) return -1;

  const img = pctx.getImageData(x0, y0, w, h).data;
  let best = -1, bestScore = Infinity;
  for (let py = 0; py < h; py++) {
    for (let px = 0; px < w; px++) {
      const o = (py * w + px) * 4;
      const a = img[o + 3];
      if (!a) continue;
      const i = (img[o] << 16) | (img[o + 1] << 8) | img[o + 2];
      if (i >= state.shapes.length || !boxHit(i, x, y)) continue;
      const dx = x0 + px - x, dy = y0 + py - y;
      // Distancia al cursor, i penalitzacio als pixels de vora, que son els
      // que poden portar color barrejat.
      const score = dx * dx + dy * dy + (a === 255 ? 0 : 0.5);
      if (score < bestScore) { bestScore = score; best = i; }
    }
  }
  return best;
}

/* ------------------------------------------------------- interaccio */

let drag = null;
cv.addEventListener('mousedown', (e) => { drag = { x: e.clientX, y: e.clientY, v: { ...state.view }, moved: 0 }; cv.classList.add('dragging'); });
addEventListener('mouseup', () => { cv.classList.remove('dragging'); setTimeout(() => { drag = null; }, 0); });
addEventListener('mousemove', (e) => {
  if (!drag) return;
  drag.moved += Math.abs(e.movementX) + Math.abs(e.movementY);
  if (drag.moved > 4) state.moved = true;
  state.view.x = drag.v.x + (e.clientX - drag.x);
  state.view.y = drag.v.y + (e.clientY - drag.y);
  draw(true);
});
cv.addEventListener('mousemove', (e) => {
  if (drag) return;
  const i = at(e);
  if (i !== state.hover) { state.hover = i; draw(); }
  const tip = $('#tooltip');
  if (i < 0) { tip.hidden = true; return; }
  tip.innerHTML = tooltipHTML(state.shapes[i]);
  tip.hidden = false;
  const r = cv.getBoundingClientRect();
  tip.style.left = Math.min(e.clientX - r.left + 14, r.width - 250) + 'px';
  tip.style.top = Math.min(e.clientY - r.top + 14, r.height - 230) + 'px';
});
cv.addEventListener('mouseleave', () => { $('#tooltip').hidden = true; state.hover = -1; draw(); });
cv.addEventListener('wheel', (e) => {
  e.preventDefault();
  const r = cv.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
  const f = Math.exp(-e.deltaY * 0.0016), v = state.view;
  v.x = mx - (mx - v.x) * f; v.y = my - (my - v.y) * f; v.k *= f;
  state.moved = true;
  draw(true);
}, { passive: false });
cv.addEventListener('click', (e) => {
  if (drag && drag.moved > 4) return;
  const i = at(e);
  if (i < 0) return;
  const url = territoryUrl(state.level, state.shapes[i].id);
  if (url) location.href = ROOT.replace(/\/$/, '') + url;
});
addEventListener('resize', resize);

/* El tooltip mostra la intencio de vot SENCERA del territori, no nomes qui
   guanya: el guanyador sol amaga si va per mig punt o per trenta, i quin partit
   li ve al darrere. */
/* Les coalicions amb nom propi d'una comunitat (Unidad del Pueblo Canario...)
   es diuen aixi nomes dins d'aquella comunitat. */
function nameIn(p, i, id) {
  const reg = state.regional;
  if (!reg || !Object.keys(reg).length) return p.name;
  const prov = state.level === 'province' ? id : String(id).slice(0, 2);
  const r = state.level === 'region' ? id : (state.provRegion || {})[prov];
  return ((reg[r] || {})[i]) || p.name;
}

/* Cens electoral del territori (el de l'eleccio de base, el 2023). */
function censusLine(id) {
  const n = (state.census || {})[id];
  if (!n) return '';
  const label = tr('Cens electoral', 'Censo electoral');
  const year = state.censusYear ? ` ${state.censusYear}` : '';
  return `${label}${year}: ${n.toLocaleString(tr('ca-ES', 'es-ES'))}<br>`;
}

function tooltipHTML(shape) {
  const row = state.areas[shape.id];
  if (!row) return `<b>${shape.name}</b><span style="color:#98a0b5">sense dades</span>`;
  const ranked = state.parties
    .map((p, i) => ({ ...p, name: nameIn(p, i, shape.id), share: row[2 + i] }))
    .filter((p) => p.share > 0.2)
    .sort((a, b) => b.share - a.share)
    .slice(0, 9);
  const max = ranked.length ? ranked[0].share : 1;
  const tie = (state.ties || {})[shape.id];
  const tieLine = tie ? `<div class="tipfoot">${tr('Empat en escons', 'Empate en escaños')}: ${
    tie.map((i) => nameIn(state.parties[i], i, shape.id)).join(' = ')}</div>` : '';
  const sw = state.colourBy >= SWING ? deltaOf(shape.id, state.colourBy - SWING) : null;
  const swLine = sw != null ? `<div class="tipfoot">${tr('Canvi de', 'Cambio de')} ${nameIn(state.parties[state.colourBy - SWING], state.colourBy - SWING, shape.id)}:
    <b>${sw > 0 ? '+' : ''}${num(sw)}</b> ${tr('punts', 'puntos')}</div>` : '';
  return `<b>${shape.name}</b>${tieLine}${swLine}
    <div class="tiprows">${ranked.map((p, i) => `
      <div class="tiprow${i === 0 ? ' first' : ''}">
        <span class="sw" style="background:${p.color}"></span>
        <span class="nm">${p.name}</span>
        <span class="track"><i style="width:${p.share / max * 100}%;background:${p.color}"></i></span>
        <span class="pc">${num(p.share)}</span>
      </div>`).join('')}</div>
    <div class="tipfoot">${(state.open || {})[shape.id] ? tr('% de regidors, no de vots (llistes obertes)', '% de concejales, no de votos (listas abiertas)') + '<br>' : ''}${
      (state.foot || {})[shape.id] ? (state.foot[shape.id][LANG] || state.foot[shape.id].es) + '<br>' : ''}${censusLine(shape.id)}${tr('marge del primer', 'margen del primero')}: ${num(row[1], 2)} ${tr('punts', 'puntos')}</div>`;
}

/* -------------------------------------------------------------- dades */

/* Contra fitxers estatics, no contra una API. Les respostes son les mateixes
   perque s'han generat amb el mateix codi del servidor. */
const ROOT = document.querySelector('#mapapp').dataset.root;
const LANG = document.querySelector('#mapapp').dataset.lang;
const EID = 'es-general';

function api(u) {
  let file;
  if (u === '/api/geoinfo') file = 'data/geoinfo.json';
  else if (u === '/api/elections') file = 'data/elections.json';
  else if (u.startsWith('/geo/')) file = 'assets/es.json';
  else if (u.startsWith('/api/map/')) {
    const p = new URLSearchParams(u.split('?')[1]);
    file = KIND === 'general' ? `data/map-${p.get('level')}-${p.get('layer')}.json`
      : `data/map-${KIND}-${p.get('level')}-${p.get('layer')}.json`;
  } else {
    const name = u.split('/api/')[1].split('/')[0].split('?')[0];
    file = `data/${name}.json`;
  }
  return fetch(ROOT + file).then((r) => r.json());
}

/* Clicar un territori porta a la seva pagina, que es la que Google indexa i la
   que la gent pot enllacar. L'index del cercador ja porta totes les adreces. */
let urlIndex = null;
function territoryUrl(level, code) {
  if (!urlIndex) return null;
  return urlIndex[level + '/' + code] || null;
}
fetch(ROOT + 'assets/search.json').then((r) => r.json()).then((rows) => {
  urlIndex = {};
  for (const r of rows) urlIndex[r[2] + '/' + r[3]] = LANG === 'ca' ? r[5] : r[4];
});

async function boot() {
  [state.geoinfo, state.elections] = await Promise.all([
    api('/api/geoinfo'), api('/api/elections'),
  ]);
  const first = state.elections.find((e) => e.has_map) || state.elections[0];
  if (first) await selectElection(first.id);
}

async function selectElection(id) {
  state.election = state.elections.find((e) => e.id === id);
  const country = state.election.map_country;

  const labels = LEVEL_LABELS[LANG] || LEVEL_LABELS.es;
  const lv = $('#level');
  lv.innerHTML = ORDER
    .map((k, i) => `<button data-level="${k}" class="${i === 0 ? 'on' : ''}">${labels[k]}</button>`).join('');
  lv.querySelectorAll('button').forEach((b) => {
    b.onclick = () => {
      lv.querySelectorAll('button').forEach((x) => x.classList.remove('on'));
      b.classList.add('on'); state.level = b.dataset.level; loadMap();
    };
  });
  state.level = ORDER[0];
  state.colourBy = -1;
  state.view = { k: 0, x: 0, y: 0 };      // reenquadra en canviar de pais

  const off = official();
  $('#freshness').innerHTML = KIND !== 'general' ? ($('#mapapp').dataset.fresh || '') : off
    ? tr(`resultat oficial del ${offDay()}${off.provisional ? ' (provisional)' : ''}<br>encara cap enquesta posterior`,
         `resultado oficial del ${offDay()}${off.provisional ? ' (provisional)' : ''}<br>todavía ninguna encuesta posterior`,
    `résultat officiel du ${offDay()}${off.provisional ? ' (provisoire)' : ''}<br>pas encore de sondage postérieur`,
    `official result of ${offDay()}${off.provisional ? ' (provisional)' : ''}<br>no later polls yet`,
    `risultato ufficiale del ${offDay()}${off.provisional ? ' (provvisorio)' : ''}<br>ancora nessun sondaggio successivo`)
    : tr(`darrer treball de camp: ${state.election.last_fieldwork}<br>${state.election.polls} enquestes · ${state.election.pollsters} cases`,
         `último trabajo de campo: ${state.election.last_fieldwork}<br>${state.election.polls} encuestas · ${state.election.pollsters} institutos`,
    `dernier terrain : ${state.election.last_fieldwork}<br>${state.election.polls} sondages · ${state.election.pollsters} instituts`,
    `latest fieldwork: ${state.election.last_fieldwork}<br>${state.election.polls} polls · ${state.election.pollsters} pollsters`,
    `ultimo lavoro sul campo: ${state.election.last_fieldwork}<br>${state.election.polls} sondaggi · ${state.election.pollsters} istituti`);
  // Les etiquetes de les capes: despres de l'eleccio, «real» es la de base
  // (2023) i la projeccio es el resultat nou repartit per territori.
  const yr = (state.election.baseline || '').match(/\d{4}/);
  const bReal = $('#layer [data-layer="real"]'), bProj = $('#layer [data-layer="projection"]');
  if (bReal && bProj && KIND === 'general') {
    if (!bReal.dataset.orig) { bReal.dataset.orig = bReal.textContent; bProj.dataset.orig = bProj.textContent; }
    bReal.textContent = off && yr ? tr(`Resultat ${yr[0]}`, `Resultado ${yr[0]}`,
    `Résultat ${yr[0]}`,
    `${yr[0]} result`,
    `Risultato ${yr[0]}`) : bReal.dataset.orig;
    bProj.textContent = off ? tr(`${offDay()} per territori`, `${offDay()} por territorio`,
    `${offDay()} par territoire`,
    `${offDay()} by territory`,
    `${offDay()} per territorio`) : bProj.dataset.orig;
  }

  await Promise.all(KIND === 'general'
    ? [loadGeometry(country), loadSummary(id), loadTrend(id), loadSeats(id)]
    : [loadGeometry(country)]);
  await loadMap();
}

const geoCache = {};

async function shapesFor(country, level) {
  const info = (state.geoinfo || {})[country];
  if (!info) return [];
  if (info.format === 'topojson') {
    if (!geoCache[country]) geoCache[country] = await api(`/geo/${country.toLowerCase()}.json`);
    return shapesFromTopo(geoCache[country], info.levels[level]);
  }
  const key = `${country}/${level}`;
  if (!geoCache[key]) geoCache[key] = await api(`/geo/${country.toLowerCase()}/${level}.json`);
  return shapesFromGeo(geoCache[key]);
}

async function loadGeometry(country) {
  $('#loading').hidden = false;
  if (!country) {
    // Netejar-ho tot: si no, en passar dels EUA a Italia la llegenda i el
    // cartell es quedarien mostrant les dades del pais anterior.
    state.shapes = []; state.topo = null; state.areas = {}; state.parties = [];
    state.bounds = null; state.hover = -1;
    $('#legend').innerHTML = ''; $('#mapnote').innerHTML = ''; $('#colourby').innerHTML = '';
    paint();
    $('#loading').textContent = "Aquesta elecció no té mapa territorial: França i Itàlia es segueixen només a escala estatal. El resum, l'evolució i els escons són al panell de la dreta.";
    return;
  }
  state.topo = country;         // ara la geometria es carrega per nivell
}

async function loadMap() {
  if (!state.topo) return;
  const country = state.election.map_country;
  $('#loading').hidden = false;
  $('#loading').textContent = geoCache[`${country}/${state.level}`] || geoCache[country]
    ? 'calculant…'
    : "baixant la geometria… (els mapes municipals d'Itàlia i França pesen molt)";
  state.shapes = await shapesFor(country, state.level);
  state.bounds = project(state.shapes);
  state.moved = false;
  fittedAt = null;
  state.view = fit(state.bounds, cv.clientWidth, cv.clientHeight) || state.view;

  const other = state.layer === 'real' ? 'projection' : 'real';
  const [d, o] = await Promise.all([
    api(`/api/map/${state.election.id}?level=${state.level}&layer=${state.layer}`),
    api(`/api/map/${state.election.id}?level=${state.level}&layer=${other}`).catch(() => null),
  ]);
  state.other = o && o.areas ? { areas: o.areas, idx: Object.fromEntries(o.parties.map((p, i) => [p.code, i])) } : null;
  state.areas = d.areas;
  state.ties = d.ties || {};
  state.parties = d.parties.map((p) => ({ ...p, name: (LANG === 'ca' && p.name_ca) || p.name }));
  state.open = d.open || {};
  state.foot = d.foot || {};
  state.palette = d.palette;
  state.regional = d.regional || {};
  state.census = d.census || {};
  state.censusYear = (String(d.census_of || '').match(/\d{4}/) || [''])[0];
  state.provRegion = d.prov_region || {};
  state.fills = null;                    // colors nous: cal recalcular-los
  if ((state.colourBy >= SWING ? state.colourBy - SWING : state.colourBy) >= state.parties.length) state.colourBy = -1;

  const sel = $('#colourby');
  sel.innerHTML = (tr('<option value="-1">Acolorir: partit guanyador</option>', '<option value="-1">Colorear: partido ganador</option>')) +
    state.parties.map((p, i) => `<option value="${i}">${tr('Acolorir: vot a', 'Colorear: voto a')} ${p.name}</option>`).join('') +
    (state.other ? `<optgroup label="${tr('Canvi entre les dues capes', 'Cambio entre las dos capas')}">` +
      state.parties.map((p, i) => `<option value="${SWING + i}">${tr('Canvi de', 'Cambio de')} ${p.name}</option>`).join('') +
      '</optgroup>' : '');
  sel.value = String(state.colourBy);
  sel.onchange = () => { state.colourBy = +sel.value; cacheFills(); renderLegend(); paint(); };

  renderLegend();
  const noParliament = { XX: `A Itàlia aquest mapa <b>no decideix res</b>: la Camera es
      reparteix per circumscripcions plurinominals i districtes uninominals, no per comuni.
      Serveix per veure on és fort cada partit.` }[country] || '';

  const offn = official();
  // Any del resultat real (29/12/2026): el 29N quan la base ja el porta.
  const by = ((state.election.baseline || '').match(/\d{4}/) || ['2023'])[0];
  const vm = '<a href="https://votomunicipal.es/datos-abiertos/" rel="noopener" target="_blank">votomunicipal.es</a> (CC BY 4.0)';
  $('#mapnote').innerHTML = d.note ? (d.note[LANG] || d.note.es) : (state.layer === 'projection' && offn && offn.local
    ? tr(`<b>Resultat del ${offDay()}, territori per territori.</b> Recompte${offn.provisional ? ' provisional' : ''}
           del Ministeri de l'Interior, municipi per municipi, tal com el republica
           <a href="${offn.local.url}" rel="noopener" target="_blank">votomunicipal.es</a> (CC BY 4.0).`,
         `<b>Resultado del ${offDay()}, territorio a territorio.</b> Recuento${offn.provisional ? ' provisional' : ''}
           del Ministerio del Interior, municipio a municipio, tal como lo republica
           <a href="${offn.local.url}" rel="noopener" target="_blank">votomunicipal.es</a> (CC BY 4.0).`,
    `<b>Résultat du ${offDay()}, territoire par territoire.</b> Dépouillement${offn.provisional ? ' provisoire' : ''} du ministère de l'Intérieur, commune par commune, tel que le republie <a href="${offn.local.url}" rel="noopener" target="_blank">votomunicipal.es</a> (CC BY 4.0).`,
    `<b>${offDay()} result, territory by territory.</b> ${offn.provisional ? 'Provisional count' : 'Count'} from the Ministry of the Interior, municipality by municipality, as republished by <a href="${offn.local.url}" rel="noopener" target="_blank">votomunicipal.es</a> (CC BY 4.0).`,
    `<b>Risultato del ${offDay()}, territorio per territorio.</b> Scrutinio${offn.provisional ? ' provvisorio' : ''} del Ministero dell'Interno, comune per comune, come lo ripubblica <a href="${offn.local.url}" rel="noopener" target="_blank">votomunicipal.es</a> (CC BY 4.0).`)
    : state.layer === 'projection' && offn
    ? tr(`<b>Repartiment estimat del resultat del ${offDay()}.</b> El total estatal és
           l'oficial${offn.provisional ? ' (provisional)' : ''}, però el resultat per territori encara
           no s'ha incorporat: aquest mapa reparteix el canvi estatal respecte del 2023 sobre
           cada territori. És un model, no el recompte.`,
         `<b>Reparto estimado del resultado del ${offDay()}.</b> El total estatal es
           el oficial${offn.provisional ? ' (provisional)' : ''}, pero el resultado por territorio todavía
           no se ha incorporado: este mapa reparte el cambio estatal respecto a 2023 sobre
           cada territorio. Es un modelo, no el recuento.`,
    `<b>Répartition estimée du résultat du ${offDay()}.</b> Le total national est l'officiel${offn.provisional ? ' (provisoire)' : ''}, mais le résultat par territoire n'a pas encore été intégré : cette carte répartit sur chaque territoire l'évolution nationale par rapport à 2023. C'est un modèle, pas le dépouillement.`,
    `<b>Estimated breakdown of the ${offDay()} result.</b> The national total is the official one${offn.provisional ? ' (provisional)' : ''}, but the result by territory has not yet been added: this map spreads the national change since 2023 over each territory. It is a model, not the count.`,
    `<b>Ripartizione stimata del risultato del ${offDay()}.</b> Il totale nazionale è quello ufficiale${offn.provisional ? ' (provvisorio)' : ''}, ma il risultato per territorio non è ancora stato incorporato: questa mappa ripartisce su ogni territorio la variazione nazionale rispetto al 2023. È un modello, non lo scrutinio.`)
    : state.layer === 'projection'
    ? (LANG !== 'ca' && LANG !== 'es'
        ? ({ fr: `<b>Estimation, pas un résultat.</b> Il n'y a pas de sondages municipaux : cette carte part du résultat réel de ${by} et y applique le déplacement de vote que marquent les sondages du jour. C'est un modèle, pas une mesure.`,
             en: `<b>An estimate, not a result.</b> There are no municipal polls: this map starts from the actual ${by} result and applies the vote shift shown by today's polls. It is a model, not a measurement.`,
             it: `<b>Stima, non un risultato.</b> Non ci sono sondaggi comunali: questa mappa parte dal risultato reale del ${by} e vi applica lo spostamento di voto che segnano i sondaggi di oggi. È un modello, non una misura.` })[LANG]
        : LANG === 'ca'
        ? `<b>Estimació, no un resultat.</b> No hi ha enquestes municipals: aquest mapa
           parteix del resultat real del ${by} i hi aplica el desplaçament de vot que
           marquen les enquestes d'avui. És un model, no una mesura.`
        : `<b>Estimación, no un resultado.</b> No hay encuestas municipales: este mapa
           parte del resultado real de ${by} y le aplica el desplazamiento de voto que
           marcan las encuestas de hoy. Es un modelo, no una medición.`)
    : by === '2026'
    ? tr(`<b>Dada real.</b> Resultat de les generals del 29N: recompte provisional del Ministeri de l'Interior, municipi per municipi, tal com el republica ${vm}. ${d.n.toLocaleString('es')} territoris.`,
         `<b>Dato real.</b> Resultado de las generales del 29N: recuento provisional del Ministerio del Interior, municipio a municipio, tal como lo republica ${vm}. ${d.n.toLocaleString('es')} territorios.`,
         `<b>Donnée réelle.</b> Résultat des législatives du 29N : dépouillement provisoire du ministère de l'Intérieur, commune par commune, tel que le republie ${vm}. ${d.n.toLocaleString('fr-FR')} territoires.`,
         `<b>Actual data.</b> Result of the 29N general election: provisional count from the Ministry of the Interior, municipality by municipality, as republished by ${vm}. ${d.n.toLocaleString('en-GB')} territories.`,
         `<b>Dato reale.</b> Risultato delle politiche del 29N: scrutinio provvisorio del Ministero dell'Interno, comune per comune, come lo ripubblica ${vm}. ${d.n.toLocaleString('it-IT')} territori.`)
    : (LANG !== 'ca' && LANG !== 'es'
        ? ({ fr: `<b>Donnée réelle.</b> Dépouillement officiel des législatives de 2023, ministère de l'Intérieur. ${d.n.toLocaleString('fr-FR')} territoires.`,
             en: `<b>Actual data.</b> Official count of the 2023 general election, Ministry of the Interior. ${d.n.toLocaleString('en-GB')} territories.`,
             it: `<b>Dato reale.</b> Scrutinio ufficiale delle politiche del 2023, Ministero dell'Interno. ${d.n.toLocaleString('it-IT')} territori.` })[LANG]
        : LANG === 'ca'
        ? `<b>Dada real.</b> Escrutini oficial de les generals del 2023, Ministeri de
           l'Interior. ${d.n.toLocaleString('es')} territoris.`
        : `<b>Dato real.</b> Escrutinio oficial de las generales de 2023, Ministerio del
           Interior. ${d.n.toLocaleString('es')} territorios.`));

  $('#loading').hidden = true;
  resize();          // el canvas pot no tenir encara la mida definitiva
}

function renderLegend() {
  const leg = $('#legend');
  if (!state.parties.length) { leg.innerHTML = ''; return; }
  if (state.colourBy < 0) {
    const counts = {};
    for (const k in state.areas) {
      const idx = state.areas[k][0];
      if (idx >= 0) counts[idx] = (counts[idx] || 0) + 1;
    }
    leg.innerHTML = (tr('<div class="legtitle">Territoris guanyats</div>', '<div class="legtitle">Territorios ganados</div>')) +
      Object.entries(counts).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([i, n]) => {
        const p = state.parties[i] || { name: '?', color: '#888' };
        return `<div class="row"><span class="sw" style="background:${p.color}"></span>${p.name}<span class="n">${n}</span></div>`;
      }).join('');
    // Intensitat: el marge sobre el segon (el mateix calcul que colourOf).
    leg.innerHTML += `<div class="legtitle" style="margin-top:8px">${tr('Intensitat: marge sobre el segon', 'Intensidad: margen sobre el segundo')}</div>` +
      '<div class="row legscale">' + [2, 8, 16, 26].map((m) => `<span><span class="sw" style="background:${rgba('#9aa3b8', Math.max(0.30, Math.min(1, 0.34 + m / 26)))}"></span>${m}${m === 26 ? '+' : ''}</span>`).join('') +
      `<span class="n">${tr('punts', 'puntos')}</span></div>`;
    const nTies = Object.keys(state.ties || {}).length;
    if (nTies) {
      leg.innerHTML += `<div class="row"><span class="sw tie"></span>${tr('Empat en escons al capdavant (franges)', 'Empate en escaños en cabeza (franjas)')}<span class="n">${nTies}</span></div>`;
    }
  } else if (state.colourBy >= SWING) {
    const p = state.parties[state.colourBy - SWING];
    const bR = $('#layer [data-layer="real"]'), bP = $('#layer [data-layer="projection"]');
    leg.innerHTML = `<div class="legtitle">${tr('Canvi de', 'Cambio de')} ${p.name}</div>
      <div class="fine" style="margin:-2px 0 4px">${tr('de', 'de')} «${bR ? bR.textContent : ''}» ${tr('a', 'a')} «${bP ? bP.textContent : ''}», ${tr('en punts', 'en puntos')}</div>` +
      [12, 6, 2, -2, -6, -12].map((v) => `<div class="row"><span class="sw" style="background:${swingColour(v)}"></span>${v > 0 ? '+' : ''}${v}</div>`).join('');
  } else {
    // En mode d'un sol partit la llegenda ha de ser una escala, no un recompte.
    const p = state.parties[state.colourBy];
    const steps = [5, 15, 25, 35, 45];
    leg.innerHTML = `<div class="legtitle">${tr('Vot a', 'Voto a')} ${p.name}</div>` +
      steps.map((v) => `<div class="row"><span class="sw" style="background:${rgba(p.color, Math.max(0.10, Math.min(1, v / 45)))}"></span>${v}%</div>`).join('');
  }
}

function sidePanel() {
  if ($('#sum-bars')) return;
  $('#side').innerHTML = `
    <div class="pane">
      <h2 id="sum-title">—</h2>
      <div id="sum-bars"></div>
      <div id="tab-seats"></div>
      <h3>${tr('Evolució', 'Evolución')}</h3>
      <div id="trend"></div>
      <p class="fine" id="sum-method"></p>
    </div>`;
}

async function loadSummary(id) {
  sidePanel();
  const d = await api(`/api/summary/${id}`);
  const off = official();
  $('#sum-title').textContent = off
    ? tr(`Resultat del ${offDay()} · Congrés`, `Resultado del ${offDay()} · Congreso`,
    `Résultat du ${offDay()} · Congrès`,
    `${offDay()} result · Congress`,
    `Risultato del ${offDay()} · Congresso`)
    : tr('Estimació de vot · Congrés', 'Estimación de voto · Congreso');
  const max = Math.max(...d.parties.map((p) => p.share), 1);
  // Quantes enquestes sostenen cada xifra. No totes les cases pregunten pels
  // partits petits: Aliança.cat surt a tres enquestes i Podem a quaranta, i una
  // mitjana de tres no mereix la mateixa confiança que una de quaranta.
  const maxPolls = Math.max(...d.parties.map((p) => p.n_polls || 0), 1);
  $('#sum-bars').innerHTML = d.parties.filter((p) => p.share >= 0.4).map((p) => `
    <div class="bar">
      <div class="top">
        <span class="nm" style="color:${p.color}">${p.name}</span>
        ${!off && p.n_polls < maxPolls * 0.5
          ? `<span class="thin" title="${tr(`Només ${p.n_polls} de les ${maxPolls} enquestes recents pregunten per aquest partit`, `Solo ${p.n_polls} de las ${maxPolls} encuestas recientes preguntan por este partido`,
    `Seuls ${p.n_polls} des ${maxPolls} sondages récents posent la question de ce parti`,
    `Only ${p.n_polls} of the ${maxPolls} recent polls ask about this party`,
    `Solo ${p.n_polls} dei ${maxPolls} sondaggi recenti chiedono di questo partito`)}">${p.n_polls} ${tr('enq.', 'enc.')}</span>`
          : ''}
        <span class="pc">${pc(p.share)}</span>
      </div>
      <div class="track">
        <div class="fill" style="width:${p.share / max * 100}%;background:${p.color}"></div>
        <div class="rng" style="left:${p.lo / max * 100}%;width:${(p.hi - p.lo) / max * 100}%"></div>
      </div>
    </div>`).join('');
  $('#sum-method').innerHTML = off
    ? tr(`Percentatge sobre el vot vàlid, del recompte oficial${off.provisional ? ' provisional' : ''} del
         Ministeri de l'Interior. Quan es publiquin enquestes noves, aquí tornarà a sortir la seva mitjana.`,
         `Porcentaje sobre el voto válido, del recuento oficial${off.provisional ? ' provisional' : ''} del
         Ministerio del Interior. Cuando se publiquen encuestas nuevas, aquí volverá a salir su media.`,
    `Pourcentage du vote valide, selon le dépouillement officiel${off.provisional ? ' provisoire' : ''} du ministère de l'Intérieur. Quand de nouveaux sondages seront publiés, leur moyenne reviendra ici.`,
    `Share of the valid vote, from the Ministry of the Interior's${off.provisional ? ' provisional' : ''} official count. When new polls are published, their average will be shown here again.`,
    `Percentuale sul voto valido, dallo scrutinio ufficiale${off.provisional ? ' provvisorio' : ''} del Ministero dell'Interno. Quando si pubblicheranno nuovi sondaggi, qui tornerà la loro media.`)
    : tr(`Mitjana ponderada de les enquestes dels darrers 90 dies. El pes d'una enquesta cau a la
     meitat cada 14 dies i creix amb l'arrel quadrada de la mostra. La banda clara de cada barra
     és la <b>dispersió entre cases enquestadores</b>, no un interval de confiança.
     No s'aplica cap correcció de biaix per casa.
     L'etiqueta «<span class="thin">n enq.</span>» avisa que aquell partit surt en
     poques enquestes: no totes les cases pregunten pels partits petits.`,
    `Media ponderada de las encuestas de los últimos 90 días. El peso de una encuesta cae a la
     mitad cada 14 días y crece con la raíz cuadrada de la muestra. La banda clara de cada barra
     es la <b>dispersión entre institutos</b>, no un intervalo de confianza.
     No se aplica ninguna corrección de sesgo por instituto.
     La etiqueta «<span class="thin">n enc.</span>» avisa de que ese partido sale en
     pocas encuestas: no todos los institutos preguntan por los partidos pequeños.`,
    `Moyenne pondérée des sondages des 90 derniers jours. Le poids d'un sondage diminue de moitié tous les 14 jours et augmente avec la racine carrée de l'échantillon. La bande claire de chaque barre est la <b>dispersion entre instituts</b>, pas un intervalle de confiance. Aucune correction de biais par institut n'est appliquée. L'étiquette «&nbsp;<span class="thin">n sond.</span>&nbsp;» signale que ce parti apparaît dans peu de sondages : tous les instituts ne posent pas la question des petits partis.`,
    `Weighted average of the polls from the last 90 days. A poll's weight halves every 14 days and grows with the square root of the sample. The light band on each bar is the <b>spread between pollsters</b>, not a confidence interval. No house-effect correction is applied. The "<span class="thin">n polls</span>" label warns that the party appears in few polls: not every pollster asks about small parties.`,
    `Media ponderata dei sondaggi degli ultimi 90 giorni. Il peso di un sondaggio si dimezza ogni 14 giorni e cresce con la radice quadrata del campione. La banda chiara di ogni barra è la <b>dispersione tra istituti</b>, non un intervallo di confidenza. Non si applica nessuna correzione delle distorsioni per istituto. L'etichetta «<span class="thin">n sond.</span>» avverte che quel partito compare in pochi sondaggi: non tutti gli istituti chiedono dei partiti piccoli.`);
}

async function loadTrend(id) {
  const d = await api(`/api/trend/${id}`);
  const W = 360, H = 150, P = 22;
  const pts = d.series.flatMap((s) => s.points);
  if (!pts.length) { $('#trend').innerHTML = `<p class="fine">${tr('sense sèrie', 'sin serie')}</p>`; return; }
  const xs = pts.map((p) => +new Date(p[0])), ys = pts.map((p) => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y1 = Math.max(...ys) * 1.1;
  const X = (t) => P + (+new Date(t) - x0) / (x1 - x0 || 1) * (W - P - 6);
  const Y = (v) => H - P - v / y1 * (H - P - 8);
  const paths = d.series.map((s) => {
    const dd = s.points.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join('');
    return `<path d="${dd}" fill="none" stroke="${s.color}" stroke-width="1.6" opacity=".9"/>`;
  }).join('');
  const grid = [0, 10, 20, 30, 40].filter((v) => v <= y1).map((v) =>
    `<line x1="${P}" x2="${W - 6}" y1="${Y(v)}" y2="${Y(v)}" stroke="#2b3040"/>
     <text x="2" y="${Y(v) + 3}" fill="#666f88" font-size="9">${v}</text>`).join('');
  $('#trend').innerHTML = `<svg class="spark" viewBox="0 0 ${W} ${H}">${grid}${paths}</svg>
    <p class="fine">${tr('Mitjana setmanal sense ponderar, dos anys. Cada línia és un partit.',
      'Media semanal sin ponderar, dos años. Cada línea es un partido.')}</p>`;
}

// Hemicicle senzill (20/12/2026; web/hemi.js), amb la barra del 16/12 de reserva.
function seatBar(groups, total, majority) {
  const seats = groups.reduce((a, g) => a + g.seats, 0);
  if (!seats) return '<p class="fine">sense escons</p>';
  if (window.PBHemi) {
    return `<figure class="hemi">${PBHemi.svg(groups.filter((g) => g.seats).map((g) => ({ c: g.color, s: g.seats, n: g.name })),
      total, majority, tr('Escons per partit', 'Escaños por partido'))}</figure>
      <p class="fine">${total} ${tr('escons', 'escaños')}${majority ? ` · ${tr('majoria', 'mayoría')} ${majority}` : ''}</p>`;
  }
  const segs = groups.filter((g) => g.seats).map((g) => `<i style="flex:${g.seats};background:${g.color}"
    title="${g.name}: ${g.seats}"></i>`).join('');
  const maj = majority ? `<span class="maj" style="left:${(100 * majority / total).toFixed(2)}%"></span>` : '';
  return `<div class="seatbar" role="img" aria-label="${tr('Escons per partit', 'Escaños por partido')}">${segs}${maj}</div>
    <p class="fine">${total} ${tr('escons', 'escaños')}${majority ? ` · ${tr('majoria', 'mayoría')} ${majority}` : ''}</p>`;
}

/* Blocs (06/12/2026): esquerra estatal, nacionalistes i regionalistes, dreta
   estatal, amb la ratlla de la majoria. Les mateixes etiquetes que blocs.py. */
const BLOCS = [
  ['left', '#d8443a', 'Esquerra estatal', 'Izquierda estatal'],
  ['nat', '#d9a227', 'Nacionalistes i regionalistes', 'Nacionalistas y regionalistas'],
  ['right', '#2f6fd0', 'Dreta estatal', 'Derecha estatal'],
  ['local', '#8a8f9c', 'Llistes locals', 'Listas locales'],
];
function blocBar(acc, total, majority) {
  if (!acc || !total) return '';
  const segs = BLOCS.filter((b) => acc[b[0]]);
  return `<div class="blocs">
    <div class="blocbar">${segs.map((b) => `<span style="width:${100 * acc[b[0]] / total}%;background:${b[1]}"
      title="${tr(b[2], b[3])}: ${acc[b[0]]}"></span>`).join('')}
      ${majority ? `<i style="left:${100 * majority / total}%"></i>` : ''}</div>
    <ul>${segs.map((b) => `<li><span class="sw" style="background:${b[1]}"></span>${tr(b[2], b[3])}
      <b>${acc[b[0]]}</b></li>`).join('')}</ul>
    <p class="fine">${tr(`Blocs per àmbit, no per ideologia: ERC, EH Bildu o el BNG són d'esquerra, però compten
      amb els nacionalistes i regionalistes.${majority ? ` La ratlla marca la majoria (${majority}).` : ''}`,
      `Bloques por ámbito, no por ideología: ERC, EH Bildu o BNG son de izquierda, pero cuentan con los
      nacionalistas y regionalistas.${majority ? ` La raya marca la mayoría (${majority}).` : ''}`,
    `Blocs par champ d'action, non par idéologie : ERC, EH Bildu ou le BNG sont de gauche, mais comptent avec les nationalistes et régionalistes.${majority ? ` Le trait marque la majorité (${majority}).` : ''}`,
    `Blocs by scope, not by ideology: ERC, EH Bildu and the BNG are left-wing, but count with the nationalists and regionalists.${majority ? ` The line marks the majority (${majority}).` : ''}`,
    `Blocchi per ambito, non per ideologia: ERC, EH Bildu o il BNG sono di sinistra, ma contano con i nazionalisti e regionalisti.${majority ? ` La linea segna la maggioranza (${majority}).` : ''}`)}</p>
  </div>`;
}

function seatTable(groups, majority) {
  return `<table><thead><tr><th>${tr('Partit', 'Partido')}</th><th style="text-align:right">${tr('Escons', 'Escaños')}</th>
    <th style="text-align:right">${tr('% cambra', '% cámara')}</th></tr></thead><tbody>` +
    [...groups].sort((a, b) => b.seats - a.seats).map((g) => `
      <tr><td><span class="sw" style="background:${g.color}"></span>${g.name}</td>
      <td class="num">${g.seats}</td>
      <td class="num">${pc(g.seats / (majority * 2 - 1) * 100)}</td></tr>`).join('') +
    '</tbody></table>';
}

async function loadSeats(id) {
  sidePanel();
  const el = $('#tab-seats');
  const d = await api(`/api/seats/${id}`);
  if (!d.chamber) {
    el.innerHTML = `<h2>${tr('Sense cambra', 'Sin cámara')}</h2><p class="fine">${d.reason}</p>`;
    return;
  }
  const avis = [];
  if (d.approximate) avis.push(`<div class="warn">${tr(`<b>Repartiment aproximat.</b>
     La llei italiana del 2026 té premi de majoria i coalicions, i el càlcul és simplificat.
     El gràfic dona l'ordre de magnitud, no l'escó exacte.`, `<b>Reparto aproximado.</b>
     La ley italiana de 2026 tiene prima de mayoría y coaliciones, y el cálculo es simplificado.
     El gráfico da el orden de magnitud, no el escaño exacto.`,
    `<b>Répartition approximative.</b> La loi italienne de 2026 prévoit une prime de majorité et des coalitions, et le calcul est simplifié. Le graphique donne l'ordre de grandeur, pas le siège exact.`,
    `<b>Approximate allocation.</b> Italy's 2026 law has a majority bonus and coalitions, and the calculation is simplified. The chart gives the order of magnitude, not the exact seat.`,
    `<b>Ripartizione approssimativa.</b> La legge italiana del 2026 ha il premio di maggioranza e le coalizioni, e il calcolo è semplificato. Il grafico dà l'ordine di grandezza, non il seggio esatto.`)}</div>`);
  if (d.partial) avis.push(`<div class="warn">${tr(`<b>Cambra parcial.</b>
     El 2026 se'n renoven ${d.in_play} dels ${d.seats}, i només ${d.allocated} tenen enquestes.
     Els altres escons no es projecten perquè no hi ha dades, no perquè estiguin buits.`, `<b>Cámara parcial.</b>
     En 2026 se renuevan ${d.in_play} de ${d.seats}, y solo ${d.allocated} tienen encuestas.
     Los demás escaños no se proyectan porque no hay datos, no porque estén vacíos.`,
    `<b>Chambre partielle.</b> En 2026, ${d.in_play} des ${d.seats} sièges sont renouvelés, et seuls ${d.allocated} ont des sondages. Les autres sièges ne sont pas projetés faute de données, pas parce qu'ils sont vides.`,
    `<b>Partial chamber.</b> In 2026, ${d.in_play} of the ${d.seats} seats are renewed, and only ${d.allocated} have polls. The other seats are not projected because there is no data, not because they are empty.`,
    `<b>Camera parziale.</b> Nel 2026 se ne rinnovano ${d.in_play} su ${d.seats}, e solo ${d.allocated} hanno sondaggi. Gli altri seggi non si proiettano perché non ci sono dati, non perché siano vuoti.`)}</div>`);
  const off = d.official;

  el.innerHTML = `<h2>${d.chamber}</h2>
    ${avis.join('')}
    <h3>${off
      ? tr(`Resultat oficial del ${offDay()}${off.provisional ? ' (provisional)' : ''}`,
           `Resultado oficial del ${offDay()}${off.provisional ? ' (provisional)' : ''}`,
    `Résultat officiel du ${offDay()}${off.provisional ? ' (provisoire)' : ''}`,
    `Official result of ${offDay()}${off.provisional ? ' (provisional)' : ''}`,
    `Risultato ufficiale del ${offDay()}${off.provisional ? ' (provvisorio)' : ''}`)
      : tr("Estimació d'avui", 'Estimación de hoy')}</h3>
    ${seatBar(d.projection, d.allocated, d.partial ? 0 : d.majority)}
    ${d.blocs ? blocBar(d.blocs.projection, d.allocated, d.majority) : ''}
    ${seatTable(d.projection, d.majority)}
    ${d.real.length ? `<h3>${tr('Resultat real', 'Resultado real')} · ${(String(d.baseline).match(/\d{4}/) || [d.baseline])[0]}</h3>
      ${seatBar(d.real, d.real.reduce((a, g) => a + g.seats, 0), d.majority)}
      ${seatTable(d.real, d.majority)}` : ''}
    <p class="fine" style="margin-top:14px">${off
      ? tr(`Escons del recompte oficial del Ministeri de l'Interior. El model d'escons torna
         quan hi hagi enquestes posteriors a l'elecció.`, `Escaños del recuento oficial del Ministerio
         del Interior. El modelo de escaños vuelve cuando haya encuestas posteriores a la elección.`,
    `Sièges du dépouillement officiel du ministère de l'Intérieur. Le modèle de sièges reviendra quand il y aura des sondages postérieurs à l'élection.`,
    `Seats from the Ministry of the Interior's official count. The seat model returns once there are polls after the election.`,
    `Seggi dello scrutinio ufficiale del Ministero dell'Interno. Il modello dei seggi torna quando ci saranno sondaggi successivi all'elezione.`)
      : d.method === 'dhondt_province'
      ? tr(`Llei d'Hondt aplicada a cadascuna de les 52 circumscripcions amb la seva magnitud real
         i el llindar del 3%. Aplicat als vots reals de ${d.baseline}, aquest mateix càlcul
         reprodueix 348 dels 350 escons.`, `Ley d'Hondt aplicada a cada una de las 52 circunscripciones
         con su magnitud real y el umbral del 3%. Aplicado a los votos reales de ${d.baseline}, este
         mismo cálculo reproduce 348 de los 350 escaños.`,
    `Loi d'Hondt appliquée à chacune des 52 circonscriptions avec sa magnitude réelle et le seuil de 3 %. Appliqué aux votes réels de ${d.baseline}, ce même calcul reproduit 348 des 350 sièges.`,
    `D'Hondt rule applied to each of the 52 constituencies with its actual size and the 3% threshold. Applied to the actual votes of ${d.baseline}, the same calculation reproduces 348 of the 350 seats.`,
    `Legge d'Hondt applicata a ciascuna delle 52 circoscrizioni con la sua ampiezza reale e la soglia del 3 %. Applicato ai voti reali del ${d.baseline}, questo stesso calcolo riproduce 348 dei 350 seggi.`)
      : d.method === 'proportional'
      ? tr('Repartiment proporcional estatal amb llindar del 3%.', 'Reparto proporcional estatal con umbral del 3%.')
      : tr("Cada estat elegeix un senador: se l'emporta el més votat.", 'Cada estado elige un senador: se lo lleva el más votado.')}</p>`;
  if (window.PBChamber) window.PBChamber.scan(el);
}

/* ---------------------------------------------------------- controls */

$('#layer').querySelectorAll('button').forEach((b) => {
  b.onclick = () => {
    $('#layer').querySelectorAll('button').forEach((x) => x.classList.remove('on'));
    b.classList.add('on'); state.layer = b.dataset.layer; loadMap();
  };
});


resize();
boot();

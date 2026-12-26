/* L'ultim esco, facil d'entendre (22/11/2026: "millora el repartiment de l'ultim
   esco perque sigui molt mes facil d'entendre i dona l'ultim diputat de cada
   partit que es queda fora i per quant, molt mes grafic i visual").

   PBLast.compute(percentatges, escons, vots_valids, opcions) fa la llei
   d'Hondt (o qualsevol metode de divisors) i, per a cada partit:
     - next: el seu proxim diputat, el primer que es queda fora: quants vots
       li falten si els altres no es mouen (vots nous, de l'abstencio), i a qui
       li prendria;
     - lose: l'ultim diputat que te: quants vots pot perdre abans de perdre'l,
       i qui se l'enduria.
   Si el partit no arriba al llindar (3 % a les generals) tambe hi compta.

   PBLast.ladder(...) dibuixa el repartiment d'una circumscripcio com una
   escala de barres (cada barra, vots / 1, 2, 3...: els N mes grans s'enduen
   els escons) i PBLast.parties(...) el grafic de tots els partits: a
   l'esquerra, el que pot perdre el seu ultim diputat; a la dreta, el que li
   falta per al seguent. Ho fan servir la pagina d'Espanya
   (templates/_seatgrid.html.j2) i el simulador (sandbox.js). */
(function () {
  "use strict";
  var LANG = (document.documentElement.lang || "ca").slice(0, 2);
  var ES = LANG === "es";
  // Text en l'idioma de la pagina (26/12/2026: tambe frances, angles i italia).
  function X5(es, ca, fr, en, it) { return ES ? es : LANG === "fr" ? fr : LANG === "en" ? en : LANG === "it" ? it : ca; }

  function th(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, LANG === "en" ? "," : LANG === "fr" ? "\u202f" : "."); }
  function f2(x) { return (Math.round(x * 100) / 100).toFixed(2).replace(".", LANG === "en" ? "." : ","); }
  function ord(n) {
    if (ES) return n + ".º";
    if (LANG === "fr") return n + (n === 1 ? "er" : "e");
    if (LANG === "it") return n + "º";
    if (LANG === "en") { var t = n % 100; return n + (t > 10 && t < 14 ? "th" : n % 10 === 1 ? "st" : n % 10 === 2 ? "nd" : n % 10 === 3 ? "rd" : "th"); }
    return n + (n === 1 ? "r" : n === 2 ? "n" : n === 3 ? "r" : n === 4 ? "t" : "è");
  }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;"); }
  // Textos que depenen de la llei (26/12/2026, mapes d'escons d'arreu): el llindar,
  // com es diu la circumscripcio i els divisors. Per defecte, els del Congres.
  var CFG = { thr: 3, place: X5("la provincia", "la província", "la province", "the province", "la provincia"), divs: "1, 2, 3…" };
  function thrS() { return LANG === "en" ? String(CFG.thr) + "%" : String(CFG.thr).replace(".", ",") + " %"; }

  function compute(sh, m, V, o) {
    o = o || {};
    var div = o.div || function (n) { return n + 1; };
    var thr = o.thr === undefined ? 3 : o.thr;           // null: llindar no provincial, no es calcula
    var ok = o.ok || function (k, x) { return thr === null || x >= thr; };
    var total = V || 100, unit = total / 100, v = {}, run = [], k;
    for (k in sh) {
      if (!(sh[k] > 0)) continue;
      v[k] = sh[k] * unit;
      if (ok(k, sh[k])) run.push(k);
    }
    var Q = [];
    run.forEach(function (x) {
      for (var i = 0; i < m; i++) Q.push({ k: x, i: i, d: div(i), q: v[x] / div(i) });
    });
    Q.sort(function (a, b) { return b.q - a.q || v[b.k] - v[a.k]; });
    var seq = Q.slice(0, m), won = {};
    seq.forEach(function (x) { won[x.k] = (won[x.k] || 0) + 1; });
    var round = V ? function (x) { return Math.max(1, Math.ceil(x + 1e-9)); } : function (x) { return Math.max(0.01, x); };
    var parties = Object.keys(v).filter(function (x) { return won[x] || sh[x] >= (o.min === undefined ? 0.5 : o.min); }).map(function (x) {
      var s = won[x] || 0, inRun = run.indexOf(x) >= 0;
      var others = Q.filter(function (y) { return y.k !== x; });
      var r = { k: x, s: s, pct: sh[x], v: v[x], run: inRun };
      // Per arribar al llindar sumant vots: (v + a) >= thr% de (total + a)
      var needT = (!inRun && thr) ? (thr / 100 * total - v[x]) / (1 - thr / 100) : 0;
      if (!inRun && !thr) {
        // llindar que no es provincial (simulador): no se sap que li falta
      } else if (m - s >= 1 && others.length >= m - s) {
        var T = others[m - s - 1];
        var need = T.q * div(s) - v[x];
        r.next = { need: round(Math.max(need, needT)), from: T.k, n: s + 1, thr: needT > need, q: v[x] / div(s), target: T.q, d: div(s) };
      } else if (!inRun && thr) {
        r.next = { need: round(needT), from: null, n: s + 1, thr: true, q: v[x] / div(s), target: v[x] / div(s), d: div(s) };
      }
      if (s > 0) {
        var U = others[m - s];
        var lose = U ? v[x] - U.q * div(s - 1) : Infinity;
        var loseT = thr ? (v[x] - thr / 100 * total) / (1 - thr / 100) : Infinity;
        var L = Math.min(lose, loseT);
        if (isFinite(L)) r.lose = { need: round(Math.max(0, L)), to: U ? U.k : null, n: s, thr: loseT < lose };
      }
      return r;
    });
    var last = seq[seq.length - 1] || null;
    var out = parties.filter(function (p) { return p.next && (!last || p.k !== last.k); })
      .sort(function (a, b) { return a.next.need - b.next.need; })[0] || null;
    return { seq: seq, won: won, v: v, parties: parties, last: last, first: out, votes: !!V, m: m, unit: unit };
  }

  function tie(R, x) { return x / R.unit < 0.02; }
  function amount(R, x) {
    if (tie(R, x)) return X5("empate", "empat", "égalité", "tie", "pareggio");
    return R.votes ? th(x) : f2(x) + " pt";
  }
  function votesWord(R, x) {
    if (tie(R, x)) return R.votes ? X5("≈0 votos (empate)", "≈0 vots (empat)", "≈0 voix (égalité)", "≈0 votes (tie)", "≈0 voti (pareggio)") : X5("empate", "empat", "égalité", "tie", "pareggio");
    if (!R.votes) return f2(x) + X5(" puntos", " punts", " points", " points", " punti");
    return th(x) + (x === 1 ? X5(" voto", " vot", " voix", " vote", " voto") : X5(" votos", " vots", " voix", " votes", " voti"));
  }

  /* Escala d'una circumscripcio. o: {name, color, place, all} */
  function ladder(el, R, o) {
    if (!el) return;
    var m = R.seq.length;
    if (!m) { el.innerHTML = ""; return; }
    var name = o.name, color = o.color;
    var showAll = o.all || m <= 10;
    var outs = R.parties.filter(function (p) { return p.next; })
      .sort(function (a, b) { return a.next.need - b.next.need; }).slice(0, 4);
    var shown = [];
    R.seq.forEach(function (x, i) { if (showAll || i < 2 || i >= m - 5) shown.push(x); });
    var max = Math.max.apply(null, shown.map(function (x) { return x.q; }).concat(outs.map(function (p) { return Math.max(p.next.q, p.next.target); })));
    var cut = R.last.q;
    var W = function (q) { return (Math.max(0, q) / max * 100).toFixed(2); };
    var line = '<s class="ls-line" style="left:' + W(cut) + '%"></s>';
    var h = "";
    var L = R.last, F = R.first;
    // Frase resum
    h += '<p class="ls-sum">' + X5("Último escaño (el ", "Últim escó (el ", "Dernier siège (le ", "Last seat (the ", "Ultimo seggio (il ") + ord(m) + '): <b class="ls-who"><i style="background:' + color(L.k) + '"></i>' + esc(name(L.k)) + "</b>.";
    if (F) {
      h += " " + X5("Primero que se queda fuera: ", "Primer que es queda fora: ", "Premier exclu : ", "First one out: ", "Primo escluso: ") + '<b class="ls-who"><i style="background:' + color(F.k) + '"></i>' + esc(name(F.k)) + "</b>, " +
        X5("le faltan ", "li falten ", "il lui manque ", "it needs ", "gli mancano ") + "<b>" + votesWord(R, F.next.need) + "</b>" +
        (F.next.thr ? X5(" (para llegar al " + thrS() + ")", " (per arribar al " + thrS() + ")", " (pour atteindre " + thrS() + ")", " (to reach " + thrS() + ")", " (per arrivare al " + thrS() + ")")
                    : X5(" para quitárselo", " per prendre-l'hi", " pour le lui prendre", " to take it", " per strapparglielo")) + ".";
    }
    h += "</p>";
    h += '<div class="ls">';
    R.seq.forEach(function (x, i) {
      if (!showAll && i === 2) {
        h += '<div class="ls-gap">… ' + (m - 7) + X5(" escaños más", " escons més", " sièges de plus", " more seats", " seggi in più") +
          ' <button type="button" class="ls-all">' + X5("verlos todos", "veure'ls tots", "tout voir", "show all", "vederli tutti") + "</button></div>";
      }
      if (!(showAll || i < 2 || i >= m - 5)) return;
      var isLast = i === m - 1;
      h += '<div class="ls-r in' + (isLast ? " last" : "") + '"><div class="ls-t"><span class="ls-n">' + (i + 1) + '</span><span class="ls-p"><i style="background:' + color(x.k) + '"></i>' +
        esc(name(x.k)) + " <small>" + ord(x.i + 1) + "</small></span>" +
        (isLast ? '<span class="ls-tag">' + X5("último escaño", "últim escó", "dernier siège", "last seat", "ultimo seggio") + "</span>" : "") +
        '<span class="ls-v">' + (R.votes ? th(R.v[x.k]) + " ÷ " + x.d + " = " : "") + "<b>" + amount(R, x.q) + "</b></span></div>" +
        '<div class="ls-b"><b style="width:' + W(x.q) + "%;background:" + color(x.k) + '"></b>' + line + "</div></div>";
    });
    h += '<div class="ls-cut"><span>' + X5("Aquí se acaban los " + m + " escaños", "Aquí s'acaben els " + m + " escons", "Ici s'arrêtent les " + m + " sièges", "This is where the " + m + " seats end", "Qui finiscono i " + m + " seggi") + "</span></div>";
    outs.forEach(function (p) {
      var n = p.next, gapL = W(n.q), gapW = (Math.max(0, n.target - n.q) / max * 100).toFixed(2);
      h += '<div class="ls-r out"><div class="ls-t"><span class="ls-n">–</span><span class="ls-p"><i style="background:' + color(p.k) + '"></i>' +
        esc(name(p.k)) + " <small>" + ord(n.n) + "</small></span>" +
        '<span class="ls-v">' + (tie(R, n.need) ? "<b>" + amount(R, n.need) + "</b>" : X5("le faltan ", "li falten ", "il lui manque ", "it needs ", "gli mancano ") + "<b>" + amount(R, n.need) + "</b>") +
        (n.thr ? ' <small>(' + thrS() + ")</small>" : "") + "</span></div>" +
        '<div class="ls-b"><b style="width:' + gapL + "%;background:" + color(p.k) + '"></b><u style="left:' + gapL + "%;width:" + gapW + "%;border-color:" + color(p.k) + '"></u>' + line + "</div></div>";
    });
    h += "</div>";
    h += '<p class="ls-how">' + X5(
      "Cómo se reparte: los votos de cada partido se dividen entre " + CFG.divs + " y los " + m + " resultados más grandes se llevan los escaños. Cada barra es uno; la raya vertical marca el del último escaño. La parte rayada es lo que le falta a cada partido para pasarla" + (R.votes ? " (en votos hay que multiplicarla por el divisor)" : "") + ".",
      "Com es reparteix: els vots de cada partit es divideixen entre " + CFG.divs + " i els " + m + " resultats més grans s'enduen els escons. Cada barra n'és un; la ratlla vertical marca el de l'últim escó. La part ratllada és el que li falta a cada partit per passar-la" + (R.votes ? " (en vots, cal multiplicar-la pel divisor)" : "") + ".",
      "Comment c'est réparti : les voix de chaque parti sont divisées par " + CFG.divs + " et les " + m + " plus grands résultats remportent les sièges. Chaque barre en est un ; le trait vertical marque celui du dernier siège. La partie hachurée est ce qui manque à chaque parti pour le dépasser" + (R.votes ? " (en voix, il faut la multiplier par le diviseur)" : "") + ".",
      "How it is allocated: each party's votes are divided by " + CFG.divs + " and the " + m + " largest results take the seats. Each bar is one; the vertical line marks the last seat. The hatched part is what each party is short of passing it" + (R.votes ? " (in votes, multiply it by the divisor)" : "") + ".",
      "Come si ripartisce: i voti di ogni partito si dividono per " + CFG.divs + " e i " + m + " risultati più grandi si prendono i seggi. Ogni barra è uno; la linea verticale segna quello dell'ultimo seggio. La parte tratteggiata è ciò che manca a ogni partito per superarla" + (R.votes ? " (in voti va moltiplicata per il divisore)" : "") + ".") +
      (R.votes ? X5(" Votos aproximados.", " Vots aproximats.", " Voix approximatives.", " Approximate votes.", " Voti approssimativi.") : "") + "</p>";
    el.innerHTML = h;
    var b = el.querySelector(".ls-all");
    if (b) b.addEventListener("click", function () { o.all = true; ladder(el, R, o); });
  }

  /* Grafic de partits. list: [{c, n (nom), a (abreviatura), R}]. o: {name, color, nat, go(c)} */
  function parties(el, list, o) {
    if (!el) return;
    var agg = {};
    list.forEach(function (it) {
      it.R.parties.forEach(function (p) {
        var g = agg[p.k] || (agg[p.k] = { k: p.k, seats: 0, nexts: [], loses: [] });
        g.seats += p.s;
        if (p.next) g.nexts.push({ it: it, x: p.next });
        if (p.lose) g.loses.push({ it: it, x: p.lose });
      });
    });
    var rows = Object.keys(agg).map(function (k) { return agg[k]; }).filter(function (g) {
      return g.seats > 0 || ((o.nat || {})[g.k] || 0) >= 1;
    });
    rows.forEach(function (g) {
      g.nexts.sort(function (a, b) { return a.x.need - b.x.need; });
      g.loses.sort(function (a, b) { return a.x.need - b.x.need; });
    });
    rows = rows.filter(function (g) { return g.nexts.length || g.loses.length; });
    rows.sort(function (a, b) { return b.seats - a.seats || ((o.nat || {})[b.k] || 0) - ((o.nat || {})[a.k] || 0); });
    if (!rows.length) { el.innerHTML = ""; return; }
    var vals = [];
    rows.forEach(function (g) {
      if (g.nexts[0]) vals.push(g.nexts[0].x.need);
      if (g.loses[0]) vals.push(g.loses[0].x.need);
    });
    var cap = Math.max.apply(null, vals) || 1;
    var S = function (x) { return (Math.sqrt(Math.min(x, cap) / cap) * 68 + 2).toFixed(1); };
    var votes = list[0] && list[0].R.votes;
    var name = o.name, color = o.color;
    var go = function (it, txt) {
      return o.go ? '<button type="button" class="lp-go" data-c="' + esc(it.c) + '">' + esc(txt) + "</button>" : esc(txt);
    };
    var h = '<div class="lp-head"><span></span><span class="lp-hl">← ' + X5("su último diputado: lo que puede perder", "el seu últim diputat: el que pot perdre", "son dernier député : ce qu'il peut perdre", "its last seat: what it can lose", "il suo ultimo deputato: quanto può perdere") +
      '</span><span class="lp-hr">' + X5("su próximo diputado: lo que le falta", "el seu pròxim diputat: el que li falta", "son prochain député : ce qui lui manque", "its next seat: what it needs", "il suo prossimo deputato: quanto gli manca") + " →</span></div>";
    rows.forEach(function (g) {
      var N = g.nexts[0], Lo = g.loses[0];
      h += '<div class="lp-r"><div class="lp-p"><i style="background:' + color(g.k) + '"></i><span>' + esc(name(g.k)) + "</span><b>" + g.seats + "</b></div>";
      h += '<div class="lp-l">' + (Lo ? '<em>' + go(Lo.it, Lo.it.a) + " " + (tie(list[0].R, Lo.x.need) ? "" : "−") + amount(list[0].R, Lo.x.need) + '</em><b style="width:' + S(Lo.x.need) + "%;background:" + color(g.k) + '"></b>' : '<em class="lp-none">–</em>') + "</div>";
      h += '<div class="lp-rt">' + (N ? '<b style="width:' + S(N.x.need) + "%;background:" + color(g.k) + '"></b><em>' + go(N.it, N.it.a) + " " + (tie(list[0].R, N.x.need) ? "" : "+") + amount(list[0].R, N.x.need) + "</em>" : '<em class="lp-none">–</em>') + "</div>";
      // Frase
      var t = [];
      var R0 = list[0].R, here = function (z) {
        return " <small>(" + X5("el " + ord(z.x.n) + " de " + CFG.place, "el " + ord(z.x.n) + " de " + CFG.place,
          "le " + ord(z.x.n) + " de " + CFG.place, "the " + ord(z.x.n) + " in " + CFG.place,
          "il " + ord(z.x.n) + " del" + CFG.place.slice(1)) + ")</small>"; };
      var vl = Lo ? votesWord(list[0].R, Lo.x.need) : "", vn = N ? votesWord(list[0].R, N.x.need) : "";
      if (Lo) t.push(X5("<b>Su " + ord(g.seats) + " diputado</b>, en ", "<b>El seu " + ord(g.seats) + " diputat</b>, a ",
                        "<b>Son " + ord(g.seats) + " député</b>, en ", "<b>Its " + ord(g.seats) + " seat</b>, in ",
                        "<b>Il suo " + ord(g.seats) + " deputato</b>, in ") + go(Lo.it, Lo.it.n) + here(Lo) + ": " +
        (Lo.x.thr ? X5("si pierde " + vl + " baja del " + thrS() + " y se queda sin nada", "si en perd " + vl + " baixa del " + thrS() + " i es queda sense res",
                       "s'il perd " + vl + ", il passe sous " + thrS() + " et n'a plus rien", "if it loses " + vl + " it falls below " + thrS() + " and gets nothing",
                       "se perde " + vl + " scende sotto il " + thrS() + " e resta senza nulla")
          : X5("lo pierde con " + vl + " menos", "el perd amb " + vl + " menys", "il le perd avec " + vl + " de moins", "it loses it with " + vl + " fewer", "lo perde con " + vl + " in meno") +
            (Lo.x.to ? X5(" (se lo lleva ", " (se l'enduria ", " (il irait à ", " (it would go to ", " (andrebbe a ") + esc(name(Lo.x.to)) + ")" : "")) + ".");
      if (N) t.push(X5("<b>El " + ord(g.seats + 1) + "</b>, en ", "<b>El " + ord(g.seats + 1) + "</b>, a ",
                       "<b>Le " + ord(g.seats + 1) + "</b>, en ", "<b>The " + ord(g.seats + 1) + "</b>, in ",
                       "<b>Il " + ord(g.seats + 1) + "</b>, in ") + go(N.it, N.it.n) + here(N) + ": " +
        X5("le faltan ", "li falten ", "il lui manque ", "it needs ", "gli mancano ") + vn +
        (N.x.thr ? X5(" (tiene que llegar al " + thrS() + ")", " (ha d'arribar al " + thrS() + ")", " (il doit atteindre " + thrS() + ")", " (it must reach " + thrS() + ")", " (deve arrivare al " + thrS() + ")")
                 : (N.x.from ? X5(" (se lo quitaría a ", " (l'hi prendria a ", " (il le prendrait à ", " (it would take it from ", " (lo toglierebbe a ") + esc(name(N.x.from)) + ")" : "")) + "." +
        (g.nexts.length > 1 ? " " + X5("Después: ", "Després: ", "Ensuite : ", "Then: ", "Poi: ") + g.nexts.slice(1, 3).map(function (z) { return go(z.it, z.it.n) + " " + amount(list[0].R, z.x.need); }).join(", ") + "." : ""));
      h += '<div class="lp-d">' + t.join(" ") + "</div></div>";
    });
    h += '<p class="ls-how">' + X5(
      "Cada partido por separado y sin que los demás se muevan: votos que tendría que sumar (de la abstención, por ejemplo) para ganar un diputado más, y votos que puede perder antes de perder el último que tiene. Barras en escala de raíz cuadrada.",
      "Cada partit per separat i sense que els altres es moguin: vots que hauria de sumar (de l'abstenció, per exemple) per guanyar un diputat més, i vots que pot perdre abans de perdre l'últim que té. Barres en escala d'arrel quadrada.",
      "Chaque parti séparément et sans que les autres bougent : ce qu'il devrait gagner (sur l'abstention, par exemple) pour obtenir un député de plus, et ce qu'il peut perdre avant de perdre le dernier qu'il a. Barres en échelle de racine carrée.",
      "Each party on its own, with the others unchanged: what it would have to gain (from abstainers, for example) to win one more seat, and what it can lose before losing the last one it has. Bars on a square-root scale.",
      "Ogni partito da solo e senza che gli altri si muovano: quanto dovrebbe guadagnare (dall'astensione, per esempio) per ottenere un deputato in più, e quanto può perdere prima di perdere l'ultimo che ha. Barre in scala di radice quadrata.") +
      (votes ? X5(" Votos aproximados.", " Vots aproximats.", " Voix approximatives.", " Approximate votes.", " Voti approssimativi.") : "") + "</p>";
    el.innerHTML = h;
    if (o.go) el.querySelectorAll(".lp-go").forEach(function (b) {
      b.addEventListener("click", function () { o.go(b.getAttribute("data-c")); });
    });
  }

  window.PBLast = { compute: compute, ladder: ladder, parties: parties, ord: ord, th: th };

  /* Pagina d'Espanya: dades a <script id="ls-data">. */
  function initPage() {
    var node = document.getElementById("ls-data");
    if (!node) return;
    var D = JSON.parse(node.textContent);
    var name = function (k) { return (D.meta[k] || {}).n || k; };
    var color = function (k) { return (D.meta[k] || {}).c || "#888"; };
    // Mapes d'escons d'arreu (26/12/2026): Sainte-Laguë, llindar de tot el territori
    // (D.thr = null i D.p[i].ok, els que entren) i el nom de la circumscripcio.
    var f1 = typeof D.first === "number" ? D.first : 1;
    var div = D.div === "sl" ? function (n) { return n === 0 ? f1 : 2 * n + 1; } : null;
    if (D.thr !== undefined && D.thr !== null) CFG.thr = D.thr;
    if (D.place) CFG.place = D.place;
    if (D.div === "sl") CFG.divs = String(f1).replace(".", ",") + ", 3, 5…";
    var list = D.p.map(function (p) {
      var o = { thr: D.thr };
      if (div) o.div = div;
      if (p.ok) o.ok = function (k) { return p.ok.indexOf(k) >= 0; };
      return { c: p.c, u: p.u, n: p.n, a: p.a || p.n, R: compute(p.s, p.m, p.v, o) };
    });
    var byC = {};
    list.forEach(function (it) { byC[it.c] = it; });
    var panel = document.getElementById("ls-panel");
    var grid = document.querySelector(".sg[data-ls]");
    // El mapa de punts i el desplegable de circumscripcions (26/12/2026).
    var smap = document.querySelector("figure.seatmap[data-ls]");
    var sel = document.querySelector("select.ls-pick");
    if (sel) {
      list.slice().sort(function (a, b) { return a.n.localeCompare(b.n); }).forEach(function (it) {
        var op = document.createElement("option"); op.value = it.c; op.textContent = it.n; sel.appendChild(op);
      });
      sel.addEventListener("change", function () { pick(sel.value, false); });
    }
    function pick(c, scroll) {
      var it = byC[c];
      if (!it || !panel) return;
      panel.hidden = false;
      panel.querySelector(".ls-title").textContent = it.n + " · " + it.R.m + " " + (it.R.m === 1 ? X5("escaño", "escó", "siège", "seat", "seggio") : X5("escaños", "escons", "sièges", "seats", "seggi"));
      ladder(panel.querySelector(".ls-body"), it.R, { name: name, color: color });
      if (grid) grid.querySelectorAll(".sg-t").forEach(function (t) { t.classList.toggle("on", t.getAttribute("data-c") === c); });
      if (sel) sel.value = c;
      if (smap) smap.querySelectorAll(".smg[data-u]").forEach(function (g) { g.classList.toggle("on", g.getAttribute("data-u") === (it.u || it.c)); });
      if (scroll) panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
    if (grid) {
      grid.addEventListener("click", function (e) {
        var t = e.target.closest(".sg-t[data-c]");
        if (t) pick(t.getAttribute("data-c"), true);
      });
      grid.addEventListener("keydown", function (e) {
        var t = e.target.closest(".sg-t[data-c]");
        if (t && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); pick(t.getAttribute("data-c"), true); }
      });
    }
    if (smap) {
      var byU = {};
      list.forEach(function (it) { var u = it.u || it.c; if (!byU[u]) byU[u] = it.c; });
      smap.querySelectorAll(".smg[data-u]").forEach(function (g) {
        var c = byU[g.getAttribute("data-u")];
        if (!c) return;
        g.setAttribute("tabindex", "0"); g.setAttribute("role", "button");
        g.addEventListener("click", function () { pick(c, true); });
        g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(c, true); } });
      });
    }
    document.querySelectorAll(".sg-close [data-c]").forEach(function (b) {
      b.addEventListener("click", function () { pick(b.getAttribute("data-c"), true); });
    });
    parties(document.getElementById("lp-chart"), list, { name: name, color: color, nat: D.nat, go: function (c) { pick(c, true); } });
    // Des del cercador de la capcalera: #ls-<circumscripcio> (26/12/2026).
    function fromHash() {
      var h = decodeURIComponent(location.hash.slice(1));
      if (h.indexOf("ls-") !== 0) return false;
      var k = h.slice(3), hit = null;
      D.p.forEach(function (p) { if (p.k === k) hit = p.c; });
      if (hit) pick(hit, true);
      return !!hit;
    }
    window.addEventListener("hashchange", fromHash);
    if (!fromHash() && (D.open || (D.first && typeof D.first === "string"))) pick(D.open || D.first, false);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initPage);
  else initPage();
})();

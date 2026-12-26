/* Hemicicle senzill i calculadora de majories (20/12/2026).
 *
 * 1. Les figures <figure class="hemi"> ja arriben dibuixades del servidor
 *    (site/render.py: hemicycle, hemi_svg). Aqui nomes s'hi afegeix la
 *    calculadora: clicant partits (o un bloc sencer) se sumen escons i es diu si
 *    arriben a la majoria; la resta de punts s'apaguen.
 * 2. PBHemi.svg() dibuixa el mateix semicercle al navegador per a les pagines
 *    que calculen els escons en directe (simulador i mapa). La disposicio ha de
 *    ser la mateixa que render.hemi_layout: si canvia alla, canvia aqui.
 *
 * Idea presa de globalelectionsimulator.com; el codi es propi.
 */
(function () {
  "use strict";

  function layout(n) {
    if (n <= 0) return { pts: [], dot: 0 };
    var rows = Math.max(1, Math.round(Math.sqrt(0.273 * n) + 0.5));
    var inner = rows > 1 ? 0.4 : 1.0, radii = [], i, j;
    for (i = 0; i < rows; i++) radii.push(rows > 1 ? inner + (1 - inner) * i / (rows - 1) : 1.0);
    var tot = radii.reduce(function (a, b) { return a + b; }, 0);
    var raw = radii.map(function (r) { return n * r / tot; });
    var counts = raw.map(Math.floor);
    var left = n - counts.reduce(function (a, b) { return a + b; }, 0);
    raw.map(function (x, k) { return [x - counts[k], k]; })
      .sort(function (a, b) { return b[0] - a[0]; })
      .slice(0, left).forEach(function (p) { counts[p[1]]++; });
    var seats = [];
    radii.forEach(function (r, k) {
      var c = counts[k];
      for (j = 0; j < c; j++) seats.push([c > 1 ? Math.PI * (1 - j / (c - 1)) : Math.PI / 2, r]);
    });
    seats.sort(function (a, b) {
      var d = Math.round(b[0] * 1e9) - Math.round(a[0] * 1e9);
      return d || a[1] - b[1];
    });
    var arc = Infinity;
    radii.forEach(function (r, k) { if (counts[k]) arc = Math.min(arc, Math.PI * r / Math.max(counts[k] - 1, 1)); });
    var gap = rows > 1 ? (1 - inner) / (rows - 1) : arc;
    return {
      pts: seats.map(function (s) { return [100 * s[1] * Math.cos(s[0]), -100 * s[1] * Math.sin(s[0])]; }),
      dot: 100 * 0.44 * Math.min(arc, gap)
    };
  }

  /* groups: [{c: color, s: seats, n: name, dim: bool}], ja en ordre esquerra-dreta. */
  function svg(groups, total, majority, label) {
    var seated = groups.reduce(function (a, g) { return a + (g.s || 0); }, 0);
    var n = Math.max(seated, total || 0);
    if (!n) return "";
    var L = layout(n), pad = L.dot + 2, i = 0, out = "";
    var all = groups.concat(n > seated ? [{ c: "#c9c6bf", s: n - seated }] : []);
    all.forEach(function (g) {
      for (var k = 0; k < (g.s || 0); k++) {
        var p = L.pts[i++];
        out += '<circle cx="' + p[0].toFixed(2) + '" cy="' + p[1].toFixed(2) + '" r="' + L.dot.toFixed(2) +
          '" fill="' + g.c + '"' + (g.dim ? ' class="off"' : "") + (g.n ? "><title>" + esc(g.n) + ": " + g.s + "</title></circle>" : "/>");
      }
    });
    var mid = majority ? '<line class="hm" x1="0" y1="' + (-100 - pad) + '" x2="0" y2="-34"/>' : "";
    var txt = majority ? '<text class="hn" x="0" y="-8" text-anchor="middle">' + majority + "</text>" : "";
    return '<svg class="hemisvg" viewBox="' + [-100 - pad, -100 - pad, 200 + 2 * pad, 100 + 2 * pad].join(" ") +
      '" role="img" aria-label="' + esc(label || "") + '">' + mid + "<g>" + out + "</g>" + txt + "</svg>";
  }

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
  }

  /* ------------------------------------------------------- calculadora */
  function mount(fig) {
    var maj = +fig.getAttribute("data-maj") || 0;
    var sum = fig.querySelector(".hsum");
    var es = sum && sum.getAttribute("data-es");
    var base = sum ? sum.textContent : "";
    var parts = [].slice.call(fig.querySelectorAll(".hleg button[data-g]:not([disabled])"));
    var blocs = [].slice.call(fig.querySelectorAll(".hblocs button"));
    var dots = [].slice.call(fig.querySelectorAll(".hemisvg circle"));
    var num = fig.querySelector(".hn");
    var sel = {};

    function update() {
      var any = false, s = 0;
      parts.forEach(function (b) {
        var on = !!sel[b.getAttribute("data-g")];
        b.setAttribute("aria-pressed", on ? "true" : "false");
        if (on) { any = true; s += +b.getAttribute("data-s"); }
      });
      blocs.forEach(function (b) {
        var id = b.getAttribute("data-b");
        var mine = parts.filter(function (p) { return p.getAttribute("data-b") === id; });
        var full = mine.length && mine.every(function (p) { return sel[p.getAttribute("data-g")]; }) &&
          parts.every(function (p) { return p.getAttribute("data-b") === id || !sel[p.getAttribute("data-g")]; });
        b.setAttribute("aria-pressed", full ? "true" : "false");
      });
      dots.forEach(function (d) { d.classList.toggle("off", any && !sel[d.getAttribute("data-g")]); });
      fig.classList.toggle("picking", any);
      if (num) num.textContent = any ? s : (maj || "");
      if (num) num.classList.toggle("ok", any && maj && s >= maj);
      if (!sum) return;
      if (!any) { sum.textContent = base; return; }
      // Cinc idiomes (26/12/2026): l'idioma de la pagina; `data-es` es el de sempre.
      var lg = es ? "es" : (document.documentElement.lang || "ca").slice(0, 2);
      var T = {
        es: ["Seleccionados: " + s + " escaños", ". Tienen mayoría (" + maj + ").", ". Les faltan " + (maj - s) + " para la mayoría (" + maj + ").", " Vuelve a clicar para quitar."],
        ca: ["Seleccionats: " + s + " escons", ". Tenen majoria (" + maj + ").", ". Els en falten " + (maj - s) + " per a la majoria (" + maj + ").", " Torna a clicar per treure'n."],
        fr: ["Sélectionnés : " + s + " sièges", ". Ils ont la majorité (" + maj + ").", ". Il leur manque " + (maj - s) + " sièges pour la majorité (" + maj + ").", " Cliquez à nouveau pour retirer."],
        en: ["Selected: " + s + " seats", ". They have a majority (" + maj + ").", ". They are " + (maj - s) + " short of a majority (" + maj + ").", " Click again to remove."],
        it: ["Selezionati: " + s + " seggi", ". Hanno la maggioranza (" + maj + ").", ". Mancano loro " + (maj - s) + " seggi per la maggioranza (" + maj + ").", " Clicca di nuovo per togliere."]
      }[lg] || null;
      if (!T) T = ["Seleccionats: " + s + " escons", ". Tenen majoria (" + maj + ").", ". Els en falten " + (maj - s) + " per a la majoria (" + maj + ").", " Torna a clicar per treure'n."];
      var msg = T[0];
      if (maj) msg += s >= maj ? T[1] : T[2];
      sum.textContent = msg + T[3];
    }

    parts.forEach(function (b) {
      b.addEventListener("click", function () {
        var g = b.getAttribute("data-g");
        sel[g] = !sel[g];
        update();
      });
    });
    blocs.forEach(function (b) {
      b.addEventListener("click", function () {
        var was = b.getAttribute("aria-pressed") === "true";
        sel = {};
        if (!was) parts.forEach(function (p) {
          if (p.getAttribute("data-b") === b.getAttribute("data-b")) sel[p.getAttribute("data-g")] = true;
        });
        update();
      });
    });
    fig.classList.add("live");
  }

  window.PBHemi = { layout: layout, svg: svg };
  function init() { [].forEach.call(document.querySelectorAll("figure.hemi"), mount); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();

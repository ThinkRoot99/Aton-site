// Limba: cine are româna în browser și intră pe prima pagină în engleză e trimis o dată la cea în română.
// Alegerea făcută cu legătura de limbă din antet se ține minte și are întâietate.
(function () {
  var cheie = "aton-limba";
  document.querySelectorAll("a.limba").forEach(function (a) {
    a.addEventListener("click", function () {
      try { localStorage.setItem(cheie, a.getAttribute("hreflang")); } catch (e) {}
    });
  });
  if (!document.documentElement.hasAttribute("data-acasa-en")) return;
  if (location.search.indexOf("lang=en") >= 0) {
    try { localStorage.setItem(cheie, "en"); } catch (e) {}
    return;
  }
  var ales = null;
  try { ales = localStorage.getItem(cheie); } catch (e) {}
  if (ales) { if (ales === "ro") location.replace("lang/ro/"); return; }
  var limbi = navigator.languages || [navigator.language || ""];
  if (limbi.length && /^ro\b/i.test(limbi[0])) location.replace("lang/ro/");
})();

// Prima pagină: o fereastră Aton mică, cu căutarea ca în aplicație. Diacriticele și literele mari nu contează,
// toate cuvintele trebuie să apară, în orice ordine; întâi notițele fixate, apoi cele cu cuvintele în titlu.
(function () {
  var demo = document.getElementById("demo");
  if (!demo) return;
  var input = demo.querySelector("input"), lista = demo.querySelector(".note"), text = demo.querySelector(".text");
  var iesire = document.getElementById("gasite");
  var randuri = [].slice.call(lista.querySelectorAll("li[data-id]"));
  var gol = lista.querySelector(".gol");
  var litera = function (c) { var f = c.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase(); return f.length === 1 ? f : c.toLowerCase().charAt(0) || c; };
  // același număr de litere ca textul, ca pozițiile găsite să fie și în textul original
  var pliaza = function (s) { return Array.from(s).map(litera).join(""); };
  var esc = function (s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var cuvinte = function () { return pliaza(input.value).split(/\s+/).filter(Boolean); };

  var note = randuri.map(function (li, i) {
    var md = li.querySelector("template").innerHTML.replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").trim();
    var linii = md.split("\n");
    var titlu = linii[0].replace(/^#+\s*/, "");
    var corp = linii.slice(1).join(" ").replace(/[#*`>~_]|\[[ x]\]|^\s*-\s|\s-\s/g, " ").replace(/\s+/g, " ").trim();
    return { li: li, i: i, md: md, titlu: titlu, corp: corp, fixata: li.hasAttribute("data-fixata"), b: li.querySelector("b"), small: li.querySelector("small"), buton: li.querySelector("button") };
  });

  // unde apar cuvintele: perechi [început, sfârșit] în text
  var potriviri = function (s, q) {
    var f = pliaza(s), out = [];
    q.forEach(function (w) {
      var from = 0, k;
      while ((k = f.indexOf(w, from)) >= 0) {
        var a = Array.from(f.slice(0, k)).length;
        out.push([a, a + Array.from(w).length]);
        from = k + w.length;
      }
    });
    return out;
  };
  var cuSemne = function (s, q) {
    var ch = Array.from(s), m = new Array(ch.length).fill(false);
    potriviri(s, q).forEach(function (p) { for (var j = p[0]; j < p[1]; j++) m[j] = true; });
    var out = "", deschis = false;
    ch.forEach(function (c, j) {
      if (m[j] && !deschis) { out += "<mark>"; deschis = true; }
      if (!m[j] && deschis) { out += "</mark>"; deschis = false; }
      out += esc(c);
    });
    return out + (deschis ? "</mark>" : "");
  };

  // Markdown-ul ușor din Aton: semnele rămân, doar mai stinse
  var randeaza = function (md, q) {
    var ch = Array.from(md), cls = ch.map(function () { return []; }), poz = 0;
    var pune = function (a, b, c) { for (var j = a; j < b; j++) cls[j].push(c); };
    md.split("\n").forEach(function (linie, nr) {
      var L = Array.from(linie), n = L.length, s = poz;
      var h = linie.match(/^(#{1,6})\s/);
      if (nr === 0) { pune(s, s + n, "t"); if (h) pune(s, s + h[1].length, "sm"); }
      else if (h) { pune(s, s + h[1].length, "sm"); pune(s + h[1].length, s + n, "h"); }
      else if (/^>\s?/.test(linie)) pune(s, s + n, "q");
      else { var l = linie.match(/^(\s*)([-*+]|\d+[.)])\s/); if (l) pune(s + l[1].length, s + l[1].length + l[2].length, "li"); }
      var t = linie, re = [[/\*\*([^*]+)\*\*/g, 2, "bo"], [/~~([^~]+)~~/g, 2, "st"], [/(^|[^*])\*([^*]+)\*(?!\*)/g, 1, "it"], [/`([^`]+)`/g, 1, "c"]];
      re.forEach(function (r) {
        var m; r[0].lastIndex = 0;
        while ((m = r[0].exec(t))) {
          var pre = r[2] === "it" ? m[1].length : 0;
          var a = s + Array.from(t.slice(0, m.index + pre)).length, len = Array.from(m[0]).length - pre;
          if (r[2] === "c") { pune(a, a + len, "c"); }
          else { pune(a, a + r[1], "sm"); pune(a + r[1], a + len - r[1], r[2]); pune(a + len - r[1], a + len, "sm"); }
        }
      });
      var u = /https?:\/\/[^\s)]+/g, m;
      while ((m = u.exec(t))) { var a = s + Array.from(t.slice(0, m.index)).length; pune(a, a + Array.from(m[0]).length, "a"); }
      poz += n + 1;
    });
    var mk = new Array(ch.length).fill(false);
    if (q.length) potriviri(md, q).forEach(function (p) { for (var j = p[0]; j < p[1]; j++) mk[j] = true; });
    var out = "", cur = null;
    ch.forEach(function (c, j) {
      var k = cls[j].join(" ") + (mk[j] ? "|m" : "");
      if (k !== cur) {
        if (cur !== null) out += (cur.indexOf("|m") >= 0 ? "</mark>" : "") + "</span>";
        out += '<span class="' + k.replace("|m", "") + '">' + (mk[j] ? "<mark>" : "");
        cur = k;
      }
      out += esc(c);
    });
    if (cur !== null) out += (cur.indexOf("|m") >= 0 ? "</mark>" : "") + "</span>";
    return out;
  };

  var activa = null;
  var deschide = function (n, laCuvant) {
    activa = n;
    note.forEach(function (x) { x.buton.setAttribute("aria-current", x === n ? "true" : "false"); });
    text.innerHTML = randeaza(n.md, cuvinte());
    var m = text.querySelector("mark");
    text.scrollTop = laCuvant && m && m.offsetTop > text.clientHeight - 50 ? m.offsetTop - 60 : 0;
  };

  var arata = function () {
    var q = cuvinte(), vizibile = [];
    note.forEach(function (n) {
      var tot = pliaza(n.titlu + " " + n.corp), ok = q.every(function (w) { return tot.indexOf(w) >= 0; });
      n.li.hidden = !ok;
      n.b.innerHTML = (n.fixata ? '<span class="pin" aria-hidden="true">●</span>' : "") + cuSemne(n.titlu, q);
      var bucata = n.corp;
      if (q.length) {
        var f = pliaza(n.corp), k = -1;
        q.forEach(function (w) { var x = f.indexOf(w); if (x >= 0 && (k < 0 || x < k)) k = x; });
        if (k > 20) { var st = n.corp.lastIndexOf(" ", k - 12); bucata = "…" + n.corp.slice(st + 1); }
      }
      n.small.innerHTML = cuSemne(bucata.slice(0, 90), q);
      if (ok) {
        var inTitlu = q.length && q.every(function (w) { return pliaza(n.titlu).indexOf(w) >= 0; });
        vizibile.push({ n: n, cheie: (n.fixata ? 0 : 2) + (inTitlu ? 0 : 1), i: n.i });
      }
    });
    vizibile.sort(function (a, b) { return a.cheie - b.cheie || a.i - b.i; });
    vizibile.forEach(function (v) { lista.appendChild(v.n.li); });
    lista.appendChild(gol);
    gol.hidden = vizibile.length > 0;
    if (iesire) {
      var t = q.length ? (vizibile.length === 1 ? iesire.getAttribute("data-unu") : iesire.getAttribute("data-mai").replace("{n}", vizibile.length)) : iesire.getAttribute("data-toate").replace("{n}", note.length);
      iesire.textContent = vizibile.length || !q.length ? t : iesire.getAttribute("data-zero");
    }
    if (vizibile.length) deschide(q.length ? vizibile[0].n : (activa && !activa.li.hidden ? activa : vizibile[0].n), q.length > 0);
    else text.innerHTML = "";
  };

  note.forEach(function (n) {
    n.buton.addEventListener("click", function () { deschide(n, cuvinte().length > 0); });
    n.buton.addEventListener("keydown", function (e) {
      var viz = note.filter(function (x) { return !x.li.hidden; }).sort(function (a, b) { return a.li.compareDocumentPosition(b.li) & 2 ? 1 : -1; });
      var k = viz.indexOf(n);
      if (e.key === "ArrowDown" && k < viz.length - 1) { e.preventDefault(); viz[k + 1].buton.focus(); deschide(viz[k + 1], false); }
      if (e.key === "ArrowUp") { e.preventDefault(); if (k > 0) { viz[k - 1].buton.focus(); deschide(viz[k - 1], false); } else input.focus(); }
      if (e.key === "Escape") { e.preventDefault(); input.focus(); }
    });
  });
  input.addEventListener("input", arata);
  input.addEventListener("keydown", function (e) {
    var prima = note.filter(function (x) { return !x.li.hidden; }).sort(function (a, b) { return a.li.compareDocumentPosition(b.li) & 2 ? 1 : -1; })[0];
    if ((e.key === "ArrowDown" || e.key === "Enter") && prima) { e.preventDefault(); prima.buton.focus(); deschide(prima, true); }
    if (e.key === "Escape" && input.value) { e.preventDefault(); input.value = ""; arata(); }
  });
  document.querySelectorAll(".demo-sub button").forEach(function (b) {
    b.addEventListener("click", function () { atins = true; input.value = b.textContent; arata(); input.focus(); });
  });

  // la început, un cuvânt fără diacritice se scrie singur, până când atingi fereastra
  var atins = false, prima = demo.getAttribute("data-cauta") || "";
  ["focusin", "pointerdown"].forEach(function (ev) { demo.addEventListener(ev, function () { atins = true; }); });
  arata();
  var scrie = function (k) {
    if (atins) return;
    input.value = prima.slice(0, k);
    arata();
    if (k < prima.length) setTimeout(function () { scrie(k + 1); }, 110);
  };
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches && prima) {
    var io = new IntersectionObserver(function (es) {
      if (es[0].isIntersecting) { io.disconnect(); setTimeout(function () { scrie(1); }, 900); }
    });
    io.observe(demo);
  }
})();

// Comanda de instalare se poate copia; butonul apare doar unde merge copierea.
document.querySelectorAll(".copiaza").forEach(function (b) {
  if (!navigator.clipboard) return;
  b.hidden = false;
  var text = b.textContent;
  b.addEventListener("click", function () {
    navigator.clipboard.writeText(b.getAttribute("data-cmd")).then(function () {
      b.textContent = b.getAttribute("data-copiat");
      setTimeout(function () { b.textContent = text; }, 1800);
    }, function () {});
  });
});

// Secțiunile apar pe rând la derulare; nimic din toate astea la „mișcare redusă”.
(function () {
  if (!document.querySelector(".acasa") || matchMedia("(prefers-reduced-motion: reduce)").matches || !("IntersectionObserver" in window)) return;
  document.documentElement.classList.add("js");
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("vazut"); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  document.querySelectorAll(".apare").forEach(function (x) { io.observe(x); });
})();

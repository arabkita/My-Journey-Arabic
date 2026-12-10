"use strict";
// Tanpa library eksternal. Semua teks dimasukkan lewat textContent (bukan innerHTML)
// sehingga tidak ada jalur XSS dari data.
(function () {
  var D = window.ARSIP || { vocab: [], quiz: [] };
  function el(tag, text, cls) {
    var n = document.createElement(tag);
    if (text != null) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  }

  // --- Tema (kategori) ---
  function catOf(v) { return v.cat || "Lainnya"; }
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function themes() {
    var seen = {}, list = [];
    D.vocab.forEach(function (v) { var c = catOf(v); if (!seen[c]) { seen[c] = 1; list.push(c); } });
    return list;
  }

  // --- Kamus tematik: dikelompokkan per tema, ada pencarian dan tombol tema ---
  var groups = document.getElementById("vocab-groups");
  if (groups) {
    var q = document.getElementById("q");
    var chips = document.getElementById("chips");
    var active = "";
    var draw = function () {
      var term = q ? q.value.trim().toLowerCase() : "";
      groups.textContent = "";
      var total = 0;
      themes().forEach(function (c) {
        if (active && active !== c) return;
        var items = D.vocab.filter(function (v) {
          return catOf(v) === c && (!term || v.ar.indexOf(term) >= 0 || v.id.toLowerCase().indexOf(term) >= 0);
        });
        if (!items.length) return;
        total += items.length;
        groups.appendChild(el("h2", cap(c) + " (" + items.length + ")"));
        var tbl = el("table"), tb = el("tbody");
        items.forEach(function (v) {
          var tr = el("tr");
          tr.appendChild(el("td", v.ar, "ar"));
          tr.appendChild(el("td", v.id));
          tb.appendChild(tr);
        });
        tbl.appendChild(tb);
        groups.appendChild(tbl);
      });
      if (!total) groups.appendChild(el("p", "Tidak ada kata yang cocok.", "note"));
    };
    var drawChips = function () {
      if (!chips) return;
      chips.textContent = "";
      [""].concat(themes()).forEach(function (c) {
        var b = el("button", c ? cap(c) : "Semua", "ghost");
        b.setAttribute("aria-pressed", String(active === c));
        b.addEventListener("click", function () { active = c; drawChips(); draw(); });
        chips.appendChild(b);
      });
    };
    if (q) q.addEventListener("input", draw);
    drawChips();
    draw();
  }

  // --- Flashcard (bisa dipilih per tema) ---
  var flash = document.getElementById("flash");
  if (flash && D.vocab.length) {
    var sel = document.getElementById("flash-cat");
    var deck = D.vocab.slice(), i = 0, shown = false;
    var render = function () {
      if (!deck.length) { flash.textContent = "Tidak ada kata."; flash.className = "card"; return; }
      var v = deck[i];
      flash.textContent = shown ? v.id : v.ar;
      flash.className = shown ? "card" : "card ar";
      document.getElementById("flash-count").textContent = (i + 1) + " / " + deck.length;
    };
    var build = function () {
      var c = sel ? sel.value : "";
      deck = D.vocab.filter(function (v) { return !c || catOf(v) === c; });
      i = 0; shown = false; render();
    };
    if (sel) {
      sel.appendChild(el("option", "Semua tema")).value = "";
      themes().forEach(function (c) { var o = el("option", cap(c)); o.value = c; sel.appendChild(o); });
      sel.addEventListener("change", build);
    }
    var step = function (d) { if (!deck.length) return; i = (i + d + deck.length) % deck.length; shown = false; render(); };
    flash.addEventListener("click", function () { shown = !shown; render(); });
    flash.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); shown = !shown; render(); }
    });
    document.getElementById("next").addEventListener("click", function () { step(1); });
    document.getElementById("prev").addEventListener("click", function () { step(-1); });
    document.getElementById("shuffle").addEventListener("click", function () {
      for (var k = deck.length - 1; k > 0; k--) {
        var r = Math.floor(Math.random() * (k + 1)), tmp = deck[k]; deck[k] = deck[r]; deck[r] = tmp;
      }
      i = 0; shown = false; render();
    });
    build();
  }

  // --- Kuis ---
  var box = document.getElementById("quiz");
  if (box && D.quiz.length) {
    var qsel = document.getElementById("quiz-cat");
    var QS = D.quiz, n = 0, score = 0;
    if (qsel) {
      var qt = [], seenq = {};
      D.quiz.forEach(function (x) { var c = x.t || "Umum"; if (!seenq[c]) { seenq[c] = 1; qt.push(c); } });
      var all = el("option", "Semua tema"); all.value = ""; qsel.appendChild(all);
      qt.forEach(function (c) { var o = el("option", c); o.value = c; qsel.appendChild(o); });
      qsel.addEventListener("change", function () {
        QS = D.quiz.filter(function (x) { return !qsel.value || (x.t || "Umum") === qsel.value; });
        n = 0; score = 0; show();
      });
    }
    var show = function () {
      box.textContent = "";
      if (n >= QS.length) {
        box.appendChild(el("p", "Selesai! Skor Anda: " + score + " dari " + QS.length, "note"));
        var again = el("button", "Ulangi");
        again.addEventListener("click", function () { n = 0; score = 0; show(); });
        box.appendChild(again);
        return;
      }
      var item = QS[n];
      box.appendChild(el("p", "Soal " + (n + 1) + " dari " + QS.length, "small"));
      box.appendChild(el("p", item.q));
      var fb = el("p", "", "note");
      fb.hidden = true;
      item.o.forEach(function (text, idx) {
        var b = el("button", text, "opt ghost");
        b.addEventListener("click", function () {
          if (!fb.hidden) return;
          var ok = idx === item.a;
          if (ok) score++;
          b.className = "opt " + (ok ? "ok" : "bad");
          fb.textContent = (ok ? "Benar. " : "Kurang tepat. ") + item.e;
          fb.hidden = false;
          var nx = el("button", "Lanjut");
          nx.addEventListener("click", function () { n++; show(); });
          box.appendChild(nx);
        });
        box.appendChild(b);
      });
      box.appendChild(fb);
    };
    show();
  }
})();

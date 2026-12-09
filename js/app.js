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

  // --- Tabel kosakata + filter ---
  var body = document.getElementById("vocab-body");
  var q = document.getElementById("q");
  if (body) {
    var draw = function () {
      var term = q ? q.value.trim().toLowerCase() : "";
      body.textContent = "";
      D.vocab.forEach(function (v) {
        if (term && v.ar.indexOf(term) < 0 && v.id.toLowerCase().indexOf(term) < 0 && v.cat.indexOf(term) < 0) return;
        var tr = el("tr");
        tr.appendChild(el("td", v.ar, "ar"));
        tr.appendChild(el("td", v.id));
        tr.appendChild(el("td", v.cat));
        body.appendChild(tr);
      });
    };
    if (q) q.addEventListener("input", draw);
    draw();
  }

  // --- Flashcard ---
  var flash = document.getElementById("flash");
  if (flash && D.vocab.length) {
    var i = 0, shown = false;
    var render = function () {
      var v = D.vocab[i];
      flash.textContent = shown ? v.id : v.ar;
      flash.className = shown ? "card" : "card ar";
      document.getElementById("flash-count").textContent = (i + 1) + " / " + D.vocab.length;
    };
    flash.addEventListener("click", function () { shown = !shown; render(); });
    flash.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); shown = !shown; render(); }
    });
    document.getElementById("next").addEventListener("click", function () { i = (i + 1) % D.vocab.length; shown = false; render(); });
    document.getElementById("prev").addEventListener("click", function () { i = (i - 1 + D.vocab.length) % D.vocab.length; shown = false; render(); });
    document.getElementById("shuffle").addEventListener("click", function () {
      for (var k = D.vocab.length - 1; k > 0; k--) {
        var r = Math.floor(Math.random() * (k + 1)), t = D.vocab[k]; D.vocab[k] = D.vocab[r]; D.vocab[r] = t;
      }
      i = 0; shown = false; render();
    });
    render();
  }

  // --- Kuis ---
  var box = document.getElementById("quiz");
  if (box && D.quiz.length) {
    var n = 0, score = 0;
    var show = function () {
      box.textContent = "";
      if (n >= D.quiz.length) {
        box.appendChild(el("p", "Selesai! Skor Anda: " + score + " dari " + D.quiz.length, "note"));
        var again = el("button", "Ulangi");
        again.addEventListener("click", function () { n = 0; score = 0; show(); });
        box.appendChild(again);
        return;
      }
      var item = D.quiz[n];
      box.appendChild(el("p", "Soal " + (n + 1) + " dari " + D.quiz.length, "small"));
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

#!/usr/bin/env python3
"""Membangun halaman otomatis dari folder `catatan/` (file .txt) dan `pdf/` (file .pdf).

Jalankan dari folder situs:   python3 -I tools/bangun.py
Hanya memakai pustaka standar Python. Semua teks di-escape, jadi isi catatan
tidak bisa menyisipkan skrip ke halaman.
"""
import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
CATATAN = ROOT / "catatan"
PDF = ROOT / "pdf"

NAV = [("nahwu.html", "Nahwu"), ("sharaf.html", "Sharaf"), ("kosakata.html", "Kosakata"),
       ("metode.html", "Metode"), ("madzhab.html", "5 Madzhab"), ("sumber.html", "Sumber"),
       ("latihan.html", "Latihan"), ("catatan.html", "Catatan"),
       ("perpustakaan.html", "Perpustakaan"), ("keamanan.html", "Keamanan")]

PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' data:; style-src 'self'; script-src 'self'; connect-src 'none'; font-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>{title} | Arsip Bahasa Arab</title>
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<header class="site"><a class="brand" href="index.html">Arsip Bahasa Arab</a>
<nav></nav></header>
<main>
{body}
</main>
<footer>Arsip Bahasa Arab</footer>
</body>
</html>
"""

AR_RUN = re.compile(r"[؀-ۿݐ-ݿ]+(?:[  ]+[؀-ۿݐ-ݿ]+)*")
AR_CH = re.compile(r"[؀-ۿݐ-ݿ]")


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return AR_RUN.sub(lambda m: '<span class="ar">' + m.group(0) + "</span>", s)


def mostly_arabic(line):
    letters = [c for c in line if c.isalpha()]
    return bool(letters) and sum(1 for c in letters if AR_CH.match(c)) / len(letters) > 0.6


def convert(text):
    out, para, items = [], [], []

    def flush():
        if para:
            out.append("<p>" + " ".join(inline(x) for x in para) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join("<li>" + inline(x) + "</li>" for x in items) + "</ul>")
            items.clear()

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            flush()
        elif line.startswith("### "):
            flush(); out.append("<h3>" + inline(line[4:]) + "</h3>")
        elif line.startswith("## "):
            flush(); out.append("<h2>" + inline(line[3:]) + "</h2>")
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:])
        elif line.startswith("> "):
            flush(); out.append('<div class="note">' + inline(line[2:]) + "</div>")
        elif mostly_arabic(line):
            flush(); out.append('<p class="ar">' + html.escape(line) + "</p>")
        else:
            if items:
                flush()
            para.append(line)
    flush()
    return "\n".join(out)


def slug(s, used):
    base = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "catatan"
    name, n = base, 2
    while name in used:
        name = f"{base}-{n}"; n += 1
    used.add(name)
    return name


def size(n):
    return f"{n / 1024:.0f} KB" if n < 1024 * 1024 else f"{n / 1024 / 1024:.1f} MB"


def build_notes():
    for old in ROOT.glob("c-*.html"):
        old.unlink()
    CATATAN.mkdir(exist_ok=True)
    used, rows = set(), []
    for f in sorted(CATATAN.glob("*.txt")):
        lines = f.read_text(encoding="utf-8").splitlines()
        if not lines:
            continue
        title = lines[0].strip().lstrip("# ").strip() or f.stem
        body = "<h1>" + inline(title) + "</h1>\n" + convert("\n".join(lines[1:]))
        body += '\n<p><a href="catatan.html">&larr; Semua catatan</a></p>'
        name = "c-" + slug(f.stem, used) + ".html"
        (ROOT / name).write_text(PAGE.format(title=html.escape(title), body=body), encoding="utf-8")
        rows.append(f'<li><a href="{name}">{html.escape(title)}</a></li>')
    listing = "<ul>" + "".join(rows) + "</ul>" if rows else "<p>Belum ada catatan. Taruh file .txt di folder <code>catatan/</code>.</p>"
    body = "<h1>Catatan</h1>\n" + listing
    (ROOT / "catatan.html").write_text(PAGE.format(title="Catatan", body=body), encoding="utf-8")
    return len(rows)


def build_library():
    PDF.mkdir(exist_ok=True)
    rows = []
    for f in sorted(PDF.glob("*.pdf")):
        data = f.read_bytes()
        if not data.startswith(b"%PDF"):
            print(f"LEWATI (bukan PDF asli): {f.name}")
            continue
        digest = hashlib.sha256(data).hexdigest()
        rows.append(
            f'<tr><td><a href="pdf/{quote(f.name)}">{html.escape(f.name)}</a></td>'
            f"<td>{size(len(data))}</td><td><code>{digest}</code></td></tr>")
    table = ("<table><tr><th>Berkas</th><th>Ukuran</th><th>SHA-256</th></tr>" + "".join(rows) + "</table>"
             if rows else "<p>Belum ada PDF. Taruh file .pdf di folder <code>pdf/</code>.</p>")
    body = ("<h1>Perpustakaan PDF</h1>\n"
            "<p>Hanya berkas yang saya buat atau periksa sendiri. Cocokkan SHA-256 setelah mengunduh "
            "(<code>sha256sum nama.pdf</code>); bila berbeda, jangan dibuka.</p>\n" + table)
    (ROOT / "perpustakaan.html").write_text(PAGE.format(title="Perpustakaan", body=body), encoding="utf-8")
    return len(rows)


def build_data():
    """Membuat js/data.js dari data/kosakata.txt dan data/kuis.txt."""
    D = ROOT / "data"
    D.mkdir(exist_ok=True)
    vocab, quiz = [], []
    f = D / "kosakata.txt"
    if f.exists():
        for no, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [x.strip() for x in line.split(" = ", 2)]
            if len(parts) < 2 or not parts[0] or not parts[1]:
                print(f"LEWATI kosakata baris {no} (format: arab = arti = kategori): {line[:40]}")
                continue
            vocab.append({"ar": parts[0], "id": parts[1], "cat": parts[2] if len(parts) > 2 else ""})
    f = D / "kuis.txt"
    if f.exists():
        text = f.read_text(encoding="utf-8").replace("\r\n", "\n")
        for block in re.split(r"\n\s*\n", text):
            lines = [x.strip() for x in block.splitlines() if x.strip() and not x.strip().startswith("#")]
            if not lines:
                continue
            q, opts, ans, exp = lines[0], [], -1, ""
            for x in lines[1:]:
                if x.startswith("+ "):
                    ans = len(opts); opts.append(x[2:].strip())
                elif x.startswith("- "):
                    opts.append(x[2:].strip())
                elif x.startswith("= "):
                    exp = x[2:].strip()
            if len(opts) < 2 or ans < 0 or sum(1 for x in lines[1:] if x.startswith("+ ")) != 1:
                print(f"LEWATI soal (butuh >=2 pilihan dan tepat satu '+ '): {q[:50]}")
                continue
            quiz.append({"q": q, "o": opts, "a": ans, "e": exp})
    js = ("// FILE OTOMATIS dari data/kosakata.txt dan data/kuis.txt. Jangan diedit langsung.\n"
          "window.ARSIP = " + json.dumps({"vocab": vocab, "quiz": quiz}, ensure_ascii=False, indent=1) + ";\n")
    (ROOT / "js" / "data.js").write_text(js, encoding="utf-8")
    return len(vocab), len(quiz)


def build_nav():
    for p in sorted(ROOT.glob("*.html")):
        cur = "catatan.html" if p.name.startswith("c-") else p.name
        links = "".join(
            f'<a href="{h}"' + (' aria-current="page"' if h == cur else "") + f">{t}</a>" for h, t in NAV)
        text = p.read_text(encoding="utf-8")
        new = re.sub(r"<nav>.*?</nav>", lambda m: "<nav>" + links + "</nav>", text, flags=re.S)
        if new != text:
            p.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    n = build_notes()
    m = build_library()
    v, k = build_data()
    build_nav()
    print(f"Selesai: {n} catatan, {m} PDF, {v} kosakata, {k} soal kuis. Menu diperbarui.")
    print("Langkah berikut: python3 -I tools/cek_keamanan.py")

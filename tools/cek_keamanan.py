#!/usr/bin/env python3
"""Pemindai sederhana untuk situs statis. Hanya memakai pustaka standar.

Jalankan dari folder situs:  python3 -I tools/cek_keamanan.py
Gagal (kode keluar 1) bila ada hal mencurigakan. Jalankan sebelum setiap publikasi.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_EXT = {".html", ".css", ".js", ".md", ".txt", ".pdf", ".png", ".jpg", ".jpeg", ".svg", ".webp", ".json", ".py", ".yml", ""}
problems = []


def bad(path, msg):
    problems.append(f"{path.relative_to(ROOT)}: {msg}")


for p in sorted(ROOT.rglob("*")):
    if not p.is_file() or ".git" in p.parts:
        continue
    if p.suffix.lower() not in ALLOWED_EXT and p.name not in {"_headers", "LICENSE"}:
        bad(p, "jenis berkas tidak dikenal (exe/zip/dll/apk? hapus bila bukan buatan Anda)")
    if p.suffix.lower() == ".svg":
        t = p.read_text(errors="ignore").lower()
        if "<script" in t or "onload=" in t:
            bad(p, "SVG berisi skrip")
    if p.suffix.lower() == ".html":
        t = p.read_text(encoding="utf-8", errors="ignore")
        low = t.lower()
        if "content-security-policy" not in low:
            bad(p, "tidak ada CSP")
        for m in re.finditer(r"<script\b[^>]*>", low):
            tag = m.group(0)
            if "src=" not in tag:
                bad(p, "skrip inline ditemukan (CSP akan memblokirnya)")
            elif re.search(r'src=["\']?(https?:)?//', tag):
                bad(p, "skrip dari domain luar: " + tag)
        if re.search(r"<style\b|\sstyle\s*=", low):
            bad(p, "gaya inline (style) ditemukan; pindahkan ke css/style.css")
        if re.search(r"<(iframe|object|embed|form)\b", low):
            bad(p, "iframe/object/embed/form tidak diizinkan")
        if re.search(r"\son[a-z]+\s*=", low):
            bad(p, "atribut event inline (onclick dll)")
        if re.search(r'<link[^>]+href=["\']?(https?:)?//', low) and "rel=\"stylesheet\"" in low:
            bad(p, "stylesheet dari domain luar")
        for m in re.finditer(r"<a\b[^>]*href=[\"'](https?://[^\"']+)[\"'][^>]*>", t, re.I):
            if "noopener" not in m.group(0).lower():
                bad(p, "tautan luar tanpa rel=noopener: " + m.group(1))
            if m.group(1).lower().startswith("http://"):
                bad(p, "tautan http (bukan https): " + m.group(1))
        if "javascript:" in low:
            bad(p, "tautan javascript:")
    if p.suffix.lower() == ".js":
        t = p.read_text(encoding="utf-8", errors="ignore")
        for pat in (r"\beval\s*\(", r"new\s+Function\s*\(", r"document\.write", r"\.innerHTML\s*=", r"atob\s*\(", r"fromCharCode", r"https?://"):
            if re.search(pat, t):
                bad(p, f"pola berisiko di JS: {pat}")

if problems:
    print("DITEMUKAN MASALAH:")
    print("\n".join(" - " + x for x in problems))
    sys.exit(1)
print("OK: tidak ada pola berisiko yang terdeteksi.")

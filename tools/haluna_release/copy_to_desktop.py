#!/usr/bin/env python3
"""
Copy the freshly built game and its documentation to the Windows desktop.

  Desktop/Pokemon Legenden Haluna.gba        <- pokeemerald.gba (run `make` first)
  Desktop/Pokemon Legenden Haluna Doku/      <- docs/haluna_* (story and preview images),
                                                every .md also as .pdf (printed by headless Chrome)

Usage:  python3 tools/haluna_release/copy_to_desktop.py [--desktop PATH]
The desktop is found under /mnt/c/Users/*/OneDrive/Desktop or /mnt/c/Users/*/Desktop (WSL).
"""
import glob
import html
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NAME = "Pokemon Legenden Haluna"


def find_desktop():
    if "--desktop" in sys.argv:
        return sys.argv[sys.argv.index("--desktop") + 1]
    for pattern in ("/mnt/c/Users/*/OneDrive/Desktop", "/mnt/c/Users/*/OneDrive/Schreibtisch", "/mnt/c/Users/*/Desktop"):
        for path in sorted(glob.glob(pattern)):
            if not any(s in path for s in ("/Public/", "/Default", "/All Users/")):
                return path
    raise SystemExit("no desktop found, pass --desktop PATH")


CHROME = ["/mnt/c/Program Files/Google/Chrome/Application/chrome.exe",
          "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"]
CSS = """body{font-family:'Segoe UI',Arial,sans-serif;font-size:11pt;line-height:1.45;color:#222;margin:0 8mm}
h1{color:#1d4f7a;border-bottom:3px solid #f2b632;padding-bottom:4px}h2{color:#1d4f7a;margin-top:1.4em}
table{border-collapse:collapse;width:100%;margin:.6em 0}th,td{border:1px solid #bbb;padding:5px 7px;vertical-align:top}
th{background:#1d4f7a;color:#fff;text-align:left}tr:nth-child(even) td{background:#f3f6fa}
code{background:#eef1f4;padding:1px 4px;border-radius:3px;font-size:10pt}"""


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(?<![*\w])\*([^*]+)\*(?!\*)", r"<i>\1</i>", t)


def md_to_html(md, title):
    """Small Markdown subset: headings, nested bullet lists, tables, bold/italic/code, paragraphs."""
    out, para, lists = [], [], []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    def close_lists(depth=0):
        while len(lists) > depth:
            out.append("</li></ul>")
            lists.pop()

    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^(\s*)[-*] (.*)", line)
        if re.match(r"^#{1,6} ", line):
            flush(); close_lists()
            n = len(line) - len(line.lstrip("#"))
            out.append(f"<h{n}>{inline(line[n:].strip())}</h{n}>")
        elif m:
            flush()
            depth = len(m.group(1)) // 2 + 1
            if depth > len(lists):
                while depth > len(lists):
                    out.append("<ul><li>")
                    lists.append(1)
            else:
                close_lists(depth)
                out.append("</li><li>")
            out.append(inline(m.group(2)))
        elif line.startswith("|"):
            flush(); close_lists()
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append("<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr>")
            for r in rows[2:]:
                out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            out.append("</table>")
            continue
        elif not line.strip():
            flush(); close_lists()
        else:
            close_lists()
            para.append(line.strip())
        i += 1
    flush(); close_lists()
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body>{''.join(out)}</body></html>")


def to_win(path):
    return subprocess.run(["wslpath", "-w", path], capture_output=True, text=True).stdout.strip()


def md_to_pdf(md_path, pdf_path):
    chrome = next((c for c in CHROME if os.path.exists(c)), None)
    if not chrome:
        print("  (no Chrome/Edge found, PDF skipped)")
        return False
    html_path = pdf_path[:-4] + ".tmp.html"
    title = os.path.splitext(os.path.basename(md_path))[0]
    open(html_path, "w", encoding="utf-8").write(md_to_html(open(md_path, encoding="utf-8").read(), title))
    try:
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--print-to-pdf=" + to_win(pdf_path), to_win(html_path)],
                       capture_output=True, timeout=120)
    finally:
        os.remove(html_path)
    return os.path.exists(pdf_path)


def main():
    rom = os.path.join(ROOT, "pokeemerald.gba")
    if not os.path.exists(rom):
        raise SystemExit("pokeemerald.gba missing - run make first")
    desktop = find_desktop()
    shutil.copy2(rom, os.path.join(desktop, NAME + ".gba"))
    print(f"{NAME}.gba  ({os.path.getsize(rom) // 1024} KB)")

    doc_dir = os.path.join(desktop, NAME + " Doku")
    os.makedirs(doc_dir, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(ROOT, "docs", "haluna_*"))):
        shutil.copy2(path, doc_dir)
        print(f"{NAME} Doku/{os.path.basename(path)}")
        if path.endswith(".md"):
            pdf = os.path.join(doc_dir, os.path.basename(path)[:-3] + ".pdf")
            if os.path.exists(pdf):
                os.remove(pdf)
            if md_to_pdf(path, pdf):
                print(f"{NAME} Doku/{os.path.basename(pdf)}  ({os.path.getsize(pdf) // 1024} KB)")
    print("->", desktop)


if __name__ == "__main__":
    main()

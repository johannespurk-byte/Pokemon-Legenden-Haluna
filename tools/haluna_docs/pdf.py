#!/usr/bin/env python3
"""Makes a PDF with pictures from the Haluna documentation.

    python3 tools/haluna_docs/pdf.py [docs/haluna_story.md ...]      writes the .pdf next to the .md

The Markdown is turned into one HTML page (headings, lists, tables, pictures, bold, code), which a Chromium
browser prints: chromium / google-chrome under Linux, or Edge / Chrome of Windows when run in WSL.
"""
import base64
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WINDOWS = ["/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
           "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"]
CSS = """
@page { size: A4; margin: 18mm 16mm; @bottom-center { content: counter(page); font: 9pt 'Segoe UI', sans-serif; color: #5b7a86; } }
@page :first { margin: 0; @bottom-center { content: ''; } }
* { box-sizing: border-box; }
body { font: 10.2pt/1.5 'Segoe UI', 'Noto Sans', sans-serif; color: #1d2b33; margin: 0; }
.cover { height: 296mm; background: #0f3f5e; color: #fff; text-align: center; padding: 44mm 18mm 0; break-after: page; print-color-adjust: exact; }
.cover img { width: 100%; image-rendering: pixelated; border: 2mm solid #fff; border-radius: 3mm; }
.cover h1 { font-size: 30pt; line-height: 1.2; margin: 14mm 0 4mm; }
.cover p { font-size: 13pt; color: #bfe9ea; margin: 0; }
.toc { break-after: page; columns: 2; column-gap: 10mm; }
.toc h2 { column-span: all; margin-top: 0; }
.toc a { color: #1d2b33; text-decoration: none; display: block; padding: 0.6mm 0; break-inside: avoid; }
.toc a.l2 { font-weight: 700; color: #0f5f78; margin-top: 2.2mm; break-after: avoid; }
.toc a.l3 { padding-left: 5mm; color: #54707c; font-size: 9.2pt; }
h2 { break-before: page; font-size: 21pt; line-height: 1.25; color: #fff; background: #0f5f78; border-left: 3mm solid #ff8a70;
     border-radius: 1.5mm; padding: 5mm 6mm; margin: 0 0 3mm; break-after: avoid; print-color-adjust: exact; }
h2 + p { font-size: 11pt; color: #54707c; margin-bottom: 6mm; }
h3 { font-size: 16pt; line-height: 1.25; color: #0f5f78; border-bottom: 0.6mm solid #ff8a70; padding-bottom: 1mm; margin: 9mm 0 3mm; break-after: avoid; }
h4 { font-size: 12.5pt; color: #0f5f78; margin: 6mm 0 2mm; break-after: avoid; }
p { margin: 2mm 0; } ul { margin: 1.5mm 0; padding-left: 5.5mm; } li { margin: 0.7mm 0; }
figure { margin: 4mm auto; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; max-height: 165mm; border-radius: 1.5mm; }
figcaption { font-size: 8.8pt; color: #54707c; margin-top: 1mm; }
table { border-collapse: collapse; width: 100%; margin: 3mm 0; font-size: 9pt; line-height: 1.38; print-color-adjust: exact; }
thead { display: table-header-group; } tr { break-inside: avoid; }
th { background: #0f5f78; color: #fff; text-align: left; padding: 1.4mm 2mm; }
td { padding: 1.2mm 2mm; vertical-align: top; border-bottom: 0.2mm solid #cfdfe2; overflow-wrap: break-word; }
tbody tr:nth-child(even) { background: #f0f7f7; }
code { font: 8.6pt Consolas, 'DejaVu Sans Mono', monospace; background: #eaf2f3; border-radius: 0.8mm; padding: 0 0.8mm; overflow-wrap: anywhere; }
"""


def picture(folder, name):
    with open(os.path.join(folder, name), "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f"data:image/{os.path.splitext(name)[1][1:].replace('jpg', 'jpeg')};base64,{data}"


def inline(text):
    parts = re.split(r"(`[^`]*`)", text)
    for i, part in enumerate(parts):
        if i % 2:
            parts[i] = f"<code>{html.escape(part[1:-1])}</code>"
        else:
            parts[i] = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", html.escape(part, quote=False))
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", "".join(parts))


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def convert(md, folder):
    """The first picture before the first section becomes the cover."""
    out, toc, title, cover = [], [], "", ""
    stack = []           # indents of the open lists
    para = []

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()

    def close(indent=-1):
        while stack and stack[-1] > indent:
            out.append("</li></ul>")
            stack.pop()

    lines = md.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        text = line.strip()
        indent = len(line) - len(line.lstrip())
        pic = re.fullmatch(r"!\[(.*?)\]\((.*?)\)", text)
        head = re.match(r"(#+) (.*)", line)
        if not text:
            flush()
        elif pic:
            flush()
            if not indent:
                close()
            if not toc and not cover:
                cover = f'<img src="{picture(folder, pic[2])}">'
            else:
                out.append(f'<figure><img src="{picture(folder, pic[2])}"><figcaption>{inline(pic[1])}</figcaption></figure>')
        elif head:
            flush()
            close()
            level = len(head[1])
            if level == 1:
                title = head[2]
            else:
                toc.append((level, head[2]))
                out.append(f'<h{level} id="s{len(toc)}">{inline(head[2])}</h{level}>')
        elif text.startswith("|"):
            flush()
            close()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[2:])
                       + "</tbody></table>")
            continue
        elif text.startswith("- "):
            flush()
            if not stack or indent > stack[-1]:
                out.append("<ul>")
                stack.append(indent)
            else:
                close(indent)
                out.append("</li>")
            out.append("<li>")
            para.append(text[2:])
        else:
            if not indent:
                close()
            para.append(text)
        i += 1
    flush()
    close()
    body = re.sub(r"<li><p>(.*?)</p>", r"<li>\1", "".join(out), flags=re.S)
    # contents: the parts (##) and their sections (###); the subsections (####) only in the text
    index = "".join(f'<a class="l{level}" href="#s{n + 1}">{inline(t)}</a>' for n, (level, t) in enumerate(toc) if level <= 3)
    return (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
            f'<style>{CSS}</style></head><body><div class="cover">{cover}<h1>{inline(title)}</h1><p>Dokumentation zum Spiel</p></div>'
            f'<div class="toc"><h2>Inhalt</h2>{index}</div>{body}</body></html>')


def run(*args, cwd="/"):
    return subprocess.run(args, capture_output=True, text=True, errors="replace", check=True, cwd=cwd).stdout.strip()


def print_pdf(page, pdf):
    exe = next((shutil.which(n) for n in ("chromium", "chromium-browser", "google-chrome") if shutil.which(n)), None)
    base = None
    if not exe:          # the browsers of Windows cannot use the Linux folders
        exe = next((p for p in WINDOWS if os.path.exists(p)), None)
        if not exe:
            sys.exit("no Chromium browser found (chromium, google-chrome, or Edge / Chrome under Windows)")
        base = run("wslpath", run("/mnt/c/Windows/System32/cmd.exe", "/c", "echo %TEMP%", cwd="/mnt/c").splitlines()[-1])
    with tempfile.TemporaryDirectory(dir=base, ignore_cleanup_errors=True) as tmp:
        with open(os.path.join(tmp, "page.html"), "w", encoding="utf-8") as f:
            f.write(page)
        folder = run("wslpath", "-m", tmp) if base else tmp
        subprocess.run([exe, "--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={folder}/profile",
                        "--no-pdf-header-footer", f"--print-to-pdf={folder}/page.pdf", f"file:///{folder.lstrip('/')}/page.html"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
        shutil.copyfile(os.path.join(tmp, "page.pdf"), pdf)


def main():
    for md in sys.argv[1:] or [os.path.join(ROOT, "docs", "haluna_story.md")]:
        with open(md, encoding="utf-8") as f:
            page = convert(f.read(), os.path.dirname(os.path.abspath(md)))
        pdf = os.path.splitext(md)[0] + ".pdf"
        print_pdf(page, pdf)
        print(f"{os.path.relpath(pdf)}: {os.path.getsize(pdf) // 1024} KB")


if __name__ == "__main__":
    main()

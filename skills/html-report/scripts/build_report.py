"""Build one standalone file: build_report.py body.html out.html

Expands <script type="application/json" class="diagram"> into SVG and embeds CSS, font, icons, switch script.
Look, on the first lines of the body: <meta name="skin" content="google|apple|ink|none">. A <style> in the body is applied last, so it can
restyle any skin or, with "none", carry a whole look of its own. <meta name="nav" content="numbered|plain|none">: menu and section numbers,
menu only, neither. A page that needs none of this can be plain hand-written HTML; check_report.py works on any page.

Diagram JSON: {"nodes":[{"id","col","row","title","sub","icon","kind"}],"edges":[["a","b","label","kind"]],
"groups":[{"title","ids":[...]}],"alt":"one sentence"}. kind: focus | soft | ghost. sub may hold one \\n.
"""
import html, json, os, re, sys
from pathlib import Path

A = Path(__file__).resolve().parent.parent / "assets"
ICONS = json.loads((A / "icons.json").read_text())
NW, NH, GX, GY, TOP = 200, 92, 64, 34, 30


def diagram(m):
    d = json.loads(m[1])
    N = {n["id"]: n for n in d["nodes"]}
    if len({(n["col"], n["row"]) for n in N.values()}) != len(N):
        sys.exit("diagram: two nodes share one cell")
    cols, rows = max(n["col"] for n in N.values()) + 1, max(n["row"] for n in N.values()) + 1
    top = TOP if d.get("groups") else 6
    W, H = cols * NW + (cols - 1) * GX + 24, int(rows * NH + (rows - 1) * GY + top + 16)
    X = lambda n: 12 + n["col"] * (NW + GX)
    Y = lambda n: top + n["row"] * (NH + GY)
    esc = lambda s: html.escape(str(s))
    o = [f'<svg class="dg" viewBox="0 0 {W} {H}" style="--w:{W}px;max-width:{W * 1.12:.0f}px;margin:auto" role="img" aria-label="{esc(d.get("alt", ""))}">'
         '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#8593a5"/></marker>'
         '<marker id="arf" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" style="fill:var(--accent)"/></marker></defs>']
    for g in d.get("groups", []):
        q = [N[i] for i in g["ids"]]
        x0, x1, y0, y1 = min(map(X, q)) - 10, max(map(X, q)) + NW + 10, min(map(Y, q)) - 26, max(map(Y, q)) + NH + 10
        o.append(f'<rect class="gr" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="14"/><text class="grt" x="{x0 + 12}" y="{y0 + 18}">{esc(g["title"])}</text>')
    labels = []
    for e in d["edges"]:
        a, b, lab, kind = N[e[0]], N[e[1]], (e + ["", ""])[2], (e + ["", ""])[3]
        if a["col"] == b["col"]:
            s = 1 if b["row"] > a["row"] else -1
            if abs(a["row"] - b["row"]) != 1:
                sys.exit(f"diagram: edge {e[:2]} crosses another row")
            x, y1, y2 = X(a) + NW / 2, Y(a) + (NH if s > 0 else 0), Y(b) + (0 if s > 0 else NH)
            path, lx, ly = f"M{x} {y1}V{y2 - 2 * s}", x, (y1 + y2) / 2
        elif b["col"] > a["col"]:
            y1, y2 = Y(a) + NH / 2, Y(b) + NH / 2
            if any(n["row"] == a["row"] and a["col"] < n["col"] < b["col"] for n in N.values()):
                sys.exit(f"diagram: edge {e[:2]} passes through a node; move one of them")
            mx = X(b) - GX / 2
            path = f"M{X(a) + NW} {y1}H{X(b) - 2}" if y1 == y2 else f"M{X(a) + NW} {y1}H{mx}V{y2}H{X(b) - 2}"
            lx, ly = (X(a) + NW + X(b)) / 2, y1 - 9
        else:
            sys.exit(f"diagram: edge {e[:2]} goes backwards; reorder the columns")
        f = " focus" if kind == "focus" else " ghost" if kind == "ghost" else ""
        o.append(f'<path class="e{f}" d="{path}" marker-end="url(#{"arf" if kind == "focus" else "ar"})"/>')
        if lab:
            if len(lab) * 7.4 > (GX - 6 if a["col"] != b["col"] and b["col"] - a["col"] == 1 else 160):
                sys.exit(f"diagram: edge label too long: {lab}")
            labels.append(f'<text x="{lx}" y="{ly}" text-anchor="middle">{esc(lab)}</text>')
    for n in N.values():
        x, y, k = X(n), Y(n), n.get("kind", "")
        lines = str(n.get("sub", "")).split("\n") if n.get("sub") else []
        tx = 50 if n.get("icon") else 14
        if len(n["title"]) * 8.3 > NW - tx - 4 or len(lines) > 2 or any(len(s) * 6.9 > NW - 24 for s in lines):
            sys.exit(f"diagram: text too long in node {n['id']!r}: title <= {int((NW - tx - 4) / 8.3)} chars, sub <= 2 lines of {int((NW - 24) / 6.9)}")
        ty = y + (32 if len(lines) == 2 else 38 if lines else NH / 2 + 5)
        o.append(f'<g class="{k}"><rect class="nd" x="{x}" y="{y}" width="{NW}" height="{NH}" rx="12"/>')
        if n.get("icon"):
            o.append(f'<g class="nic" transform="translate({x + 14} {ty - 19}) scale(1.08)">{ICONS[n["icon"]]}</g>')
        o.append(f'<text class="t" x="{x + tx}" y="{ty}">{esc(n["title"])}</text>')
        o += [f'<text x="{x + 14}" y="{ty + 23 + 18 * i}">{esc(s)}</text>' for i, s in enumerate(lines)]
        o.append("</g>")
    return f'<div class="scroll"><div class="wide">{"".join(o + labels)}</svg></div></div>'


src, out = Path(sys.argv[1]), Path(sys.argv[2])
body = re.sub(r"<!--.*?-->", "", src.read_text(encoding="utf-8"), flags=re.S)
if re.search(r'<section[^>]*class="[^"]*\btab\b', body):
    sys.exit('page-level tabs are not allowed: use <section class="part" id="..."> with an h2, one continuous page')
title = re.search(r"<title>(.*?)</title>", body, re.S)
if not title:
    sys.exit("body needs a <title>")
SKINS = {"google": "Google", "apple": "Apple", "ink": "Navy", "none": "Riêng"}
skin = re.search(r'<meta name="skin" content="(\w+)">', body)
skin = os.environ.get("REPORT_SKIN") or (skin[1] if skin else "")
if skin not in SKINS:
    sys.exit(f"choose the look for this page: <meta name=\"skin\" content=\"{'|'.join(SKINS)}\">, got {skin!r}")
mode = re.search(r'<meta name="nav" content="(\w+)">', body)
mode = mode[1] if mode else "numbered"
extra = "".join(re.findall(r"<style>(.*?)</style>", body, re.S))
body = re.sub(r'<title>.*?</title>|<style>.*?</style>|<meta name="(?:theme|skin|nav)"[^>]*>', "", body, flags=re.S)
body = re.sub(r'<script type="application/json" class="diagram">(.*?)</script>', diagram, body, flags=re.S)


parts = re.findall(r'<section class="part" id="([\w-]+)" data-nav="([^"]+)">', body)
nav = "".join(f'<a href="#{i}">{t}</a>' for i, t in parts)
for n, (i, t) in enumerate(parts[1:] if mode == "numbered" else [], 1):  # numbered label above each section heading; the first section has none
    body = body.replace(f'<section class="part" id="{i}" data-nav="{t}">', f'<section class="part" id="{i}" data-nav="{t}"><p class="secno">{n}. {t}</p>')
if len(parts) > 2 and mode != "none":
    body = f'<nav class="toc" aria-label="Các phần"><div class="wrap">{nav}</div></nav>' + body


def icon(m):
    if m[1] not in ICONS:
        sys.exit(f"unknown icon {m[1]}; have {', '.join(ICONS)}")
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICONS[m[1]]}</svg>'


body = re.sub(r"\{icon:(\w+)\}", icon, body)
css = (A / "fonts.css").read_text() + (A / "report.css").read_text() + (A / "skins.css").read_text() + extra
stop = lambda c, m, o: f'<stop offset="{o}" style="stop-color:color-mix(in srgb,var({c}) {m})"/>'
grad = lambda i, c: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">{stop(c, "65%,#fff", 0)}{stop(c, "100%,#fff", ".6")}{stop(c, "88%,#000", 1)}</linearGradient>'
body = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{grad("ga", "--c1")}{grad("gb", "--artb")}{grad("gg", "--artg")}{grad("gf", "--accent")}</defs></svg>' + body
if os.environ.get("REPORT_PICKER"):  # style chooser for the user to compare; never in a delivered report
    body += '<div id="picker">' + "".join(f'<button type="button" data-k="{k}" aria-pressed="{str(k == skin).lower()}">{v}</button>' for k, v in SKINS.items()) + "</div><script>document.querySelectorAll('#picker button').forEach(b=>b.onclick=()=>{document.body.dataset.skin=b.dataset.k;document.querySelectorAll('#picker button').forEach(x=>x.setAttribute('aria-pressed',x===b))})</script>"
out.write_text(
    '<!doctype html><html lang="vi"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1">'
    f'<title>{title[1]}</title><style>{css}</style></head><body data-skin="{skin}">{body}'
    f"<script>{(A / 'report.js').read_text()}</script></body></html>",
    encoding="utf-8",
)
print(out, out.stat().st_size, "bytes, skin", skin)

"""Build the static site into site/ from site_src/ and docs/GUIDE.md.

    .venv/bin/python -m tools.build_site

Every page is wrapped in the same drawing-sheet shell: header, sheet frame, title
block. Pages are Markdown (tables, tables of contents) or HTML fragments. The guide
page is rendered from docs/GUIDE.md, so the site cannot drift from the repository
guide. GitHub Pages serves site/ as-is; run this before pushing a change to either
source.
"""

from __future__ import annotations

import datetime as dt
import html
import re
import string
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
SRC = ROOT / "site_src"
GUIDE = ROOT / "docs" / "GUIDE.md"

BASE = "https://t-crypt.github.io/replicator"
REPO = "https://github.com/T-Crypt/replicator"
OG = "https://raw.githubusercontent.com/T-Crypt/replicator/main/assets/social-preview.png"

PAGES = [
    dict(slug="index", title="A 3D workshop for real machines", nav="Overview", sheet="1", drawing="General arrangement",
         desc="Describe a machine in a sentence. Replicator builds it as an exact solid, measures it, "
              "takes it apart, prints it and exports it to CAD.", src="index.html", toc=False, wide=True),
    dict(slug="usage", title="Usage", nav="Usage", sheet="2", drawing="Usage notes",
         desc="Install Replicator, learn the modes and keys, print a build, export it, and drive it "
              "from the command line or an agent.", src="usage.md", toc=True),
    dict(slug="guide", title="Guide", nav="Guide", sheet="3", drawing="Workshop guide",
         desc="The Replicator guide: how a build is made, every operation, models, agents, printing "
              "and the BuildProgram format.", src=GUIDE, toc=True),
    dict(slug="troubleshooting", title="Troubleshooting", nav="Troubleshooting", sheet="4", drawing="Fault finding",
         desc="What each Replicator problem means and how to fix it: models, imports, printing, "
              "the viewport, Blender and the command line.", src="troubleshooting.md", toc=True),
    dict(slug="reference", title="Reference", nav="Reference", sheet="5", drawing="Data sheets",
         desc="The operation catalogue, material presets, import formats, MCP tools and the "
              "BuildProgram schema.", src="reference.md", toc=True),
]

NAV = [("index", "Overview"), ("usage", "Usage"), ("guide", "Guide"),
       ("troubleshooting", "Troubleshooting"), ("reference", "Reference")]

SHELL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title · Replicator</title>
<meta name="description" content="$desc">
<link rel="canonical" href="$canonical">
<meta name="theme-color" content="#060a10">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Replicator">
<meta property="og:title" content="$title · Replicator">
<meta property="og:description" content="$desc">
<meta property="og:url" content="$canonical">
<meta property="og:image" content="$og">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="sheet">
  <span class="corner tl"></span><span class="corner tr"></span><span class="corner bl"></span><span class="corner br"></span>
  <header class="head">
    <a class="brand" href="index.html" aria-label="Replicator home">
      <svg viewBox="0 0 24 24" fill="none" stroke="#2fc3ff" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M12 2a10 10 0 0 1 0 20"/><path d="M12 6a6 6 0 0 0 0 12" stroke="#74dbff" opacity=".65"/></svg>
      REPLICATOR <span class="rev">v$version</span>
    </a>
    <button class="menubtn" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">
$nav
      <a class="gh" href="$repo"><svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></svg> GitHub</a>
    </nav>
  </header>
  <main id="main">
$body
  </main>
  <footer class="tb-wrap">
    <div class="tb-top">
      <div class="tb-brand">
        <svg viewBox="0 0 24 24" fill="none" stroke="#2fc3ff" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M12 2a10 10 0 0 1 0 20"/><path d="M12 6a6 6 0 0 0 0 12" stroke="#74dbff" opacity=".65"/></svg>
        T-CRYPT / REPLICATOR
      </div>
      <div class="tb-links">
        <a href="$repo">Source</a>
        <a href="$repo/releases">Releases</a>
        <a href="https://pypi.org/project/replicator-workshop/">PyPI</a>
        <a href="$repo/issues">Issues</a>
        <a href="$repo/blob/main/LICENSE">MIT licence</a>
      </div>
    </div>
    <dl class="tb">
      <div><dt>Project</dt><dd class="strong">Replicator</dd></div>
      <div><dt>Drawing</dt><dd>$drawing</dd></div>
      <div><dt>Dwg no.</dt><dd>$dwg</dd></div>
      <div><dt>Rev</dt><dd>$version</dd></div>
      <div><dt>Scale</dt><dd>1:1</dd></div>
      <div><dt>Sheet</dt><dd>$sheet_label</dd></div>
    </dl>
  </footer>
</div>
<script src="js/app.js" defer></script>
</body>
</html>
"""

MD_EXT = ["tables", "fenced_code", "toc", "attr_list", "md_in_html", "sane_lists"]


def version() -> str:
    text = (ROOT / "pyproject.toml").read_text()
    m = re.search(r'^version\s*=\s*"([^"]+)"', text, re.M)
    return m.group(1) if m else "0.0.0"


def slugify(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "section"


def ensure_ids(body: str) -> str:
    """Give every h2/h3 an id so the table of contents can link to it."""
    seen = set(re.findall(r'id="([^"]+)"', body))

    def add(m: re.Match) -> str:
        tag, attrs, text = m.group(1), m.group(2), m.group(3)
        if 'id="' in attrs:
            return m.group(0)
        base = slugify(text)
        slug, n = base, 2
        while slug in seen:
            slug = f"{base}-{n}"
            n += 1
        seen.add(slug)
        return f'<h{tag}{attrs} id="{slug}">{text}</h{tag}>'

    return re.sub(r"<h([23])([^>]*)>(.*?)</h\1>", add, body, flags=re.S)


def toc(body: str) -> str:
    items = []
    for m in re.finditer(r"<h([23])[^>]*id=\"([^\"]+)\"[^>]*>(.*?)</h\1>", body, flags=re.S):
        level, ident, text = int(m.group(1)), m.group(2), re.sub(r"<[^>]+>", "", m.group(3))
        cls = ' class="sub"' if level == 3 else ""
        items.append(f'<li><a href="#{ident}"{cls}>{html.escape(html.unescape(text)).strip()}</a></li>')
    if not items:
        return ""
    return ('<aside class="toc" aria-label="On this page"><p class="t">On this page</p>'
            f'<ul>{"".join(items)}</ul></aside>')


def render(src: Path) -> str:
    if src.suffix == ".md":
        body = markdown.markdown(src.read_text(), extensions=MD_EXT)
    else:
        body = src.read_text()
    return ensure_ids(body)


def nav_html(active: str) -> str:
    out = []
    for slug, label in NAV:
        cur = ' aria-current="page"' if slug == active else ""
        href = "index.html" if slug == "index" else f"{slug}.html"
        out.append(f'      <a href="{href}"{cur}>{label}</a>')
    return "\n".join(out)


def main() -> int:
    v = version()
    today = dt.date.today().isoformat()
    tpl = string.Template(SHELL)
    written = []
    for page in PAGES:
        src = SRC / page["src"] if isinstance(page["src"], str) else page["src"]
        if not src.exists():
            print(f"missing source: {src}", file=sys.stderr)
            return 1
        body = render(src)
        if page["toc"]:
            aside = toc(body)
            inner = f'<div class="doc">{aside}<article class="prose">{body}</article></div>'
        elif page.get("wide"):
            inner = body
        else:
            inner = f'<div class="doc-no-toc"><article class="prose">{body}</article></div>'
        doc = tpl.substitute(
            title=html.escape(page["title"]),
            desc=html.escape(page["desc"]),
            canonical=f"{BASE}/" + ("" if page["slug"] == "index" else page["slug"] + ".html"),
            og=OG, repo=REPO, version=v, nav=nav_html(page["nav"]), body=inner,
            drawing=html.escape(page["drawing"]), sheet=page["sheet"],
            dwg=page.get("dwg", f"R-0{page['sheet']}"), sheet_label=f"{page['sheet']} of 5",
        )
        out = SITE / ("index.html" if page["slug"] == "index" else page["slug"] + ".html")
        out.write_text(doc)
        written.append(out.name)

    # 404 keeps the shell but no page claim.
    notfound = SRC / "404.md"
    if notfound.exists():
        body = render(notfound)
        doc = tpl.substitute(
            title="Sheet not found", desc="This page does not exist.",
            canonical=f"{BASE}/404.html", og=OG, repo=REPO, version=v,
            nav=nav_html(""), body=f'<div class="doc-no-toc"><article class="prose">{body}</article></div>',
            drawing="Sheet not found", sheet="", dwg="R-404", sheet_label="N/A",
        )
        (SITE / "404.html").write_text(doc)
        written.append("404.html")

    print(f"built {len(written)} pages into {SITE}: {', '.join(written)} (v{v}, {today})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

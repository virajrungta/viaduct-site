#!/usr/bin/env python3
"""Build the Viaduct site: index.html and docs/*.html.

    python3 build.py [path/to/viaduct-plugin-repo]   (default: ../pcb-plugin)

The docs pages are generated from the plugin repo's docs/*.md so the site never
drifts from the repo. Needs the `markdown` package (pip install markdown)."""

import datetime
import html
import json
import os
import re
import shutil
import sys
import urllib.request

import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "public")          # the deployed site (see deploy.sh)
ASSETS = ["site.css", "logo.svg", "favicon.svg", "apple-touch-icon.png", "img", "video", "js"]
PLUGIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "pcb-plugin"))
if os.path.isdir(os.path.join(PLUGIN, "plugin", ".claude-plugin")):   # V2.12+: the plugin lives in plugin/
    PLUGIN = os.path.join(PLUGIN, "plugin")
REPO = "https://github.com/virajrungta/viaduct"
VERSION = json.load(open(os.path.join(PLUGIN, ".claude-plugin", "plugin.json")))["version"]
STAR = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z"/></svg>'

DOCS = [  # (file, title, group)
    ("getting-started", "Getting started", "Start here"),
    ("how-it-works", "How it works", "Start here"),
    ("cli", "CLI reference", "Reference"),
    ("troubleshooting", "Troubleshooting", "Reference"),
]


def icon(name, cls="icon"):
    svg = open(os.path.join(HERE, "img", "icons", name + ".svg")).read()
    d = re.search(r'<path d="([^"]+)"', svg).group(1)
    return '<svg class="%s" viewBox="0 0 24 24" aria-hidden="true"><path d="%s"/></svg>' % (cls, d)


CSS_V = __import__("hashlib").sha1(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "site.css"), "rb").read()).hexdigest()[:8]
SCENES = {"day": "transit_01_train_day", "sunset": "station_dusk", "night": "bg_night_01"}


def head(title, desc, root, body_class="solid"):
    # Day, sunset or night (as on QuantTrain): the visitor's clock picks the scene unless they chose one.
    preload = ""
    if False:
        preload = ('var l=document.createElement("link");l.rel="preload";l.as="image";'
                   'l.href="%simg/bg/"+%s[p]+".webp";document.head.appendChild(l);' % (root, json.dumps(SCENES)))
    return """<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:image" content="https://viaduct-pcb.github.io/img/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="%sfavicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="%sapple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Geist+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="%ssite.css?v=%s">
<script>(function(d){var p;try{p=localStorage.getItem("viaduct-scene")}catch(e){}
if(["day","sunset","night"].indexOf(p)<0){var t=new Date(),h=t.getHours()+t.getMinutes()/60;p=h>=6&&h<16.5?"day":h>=16.5&&h<19?"sunset":"night"}
d.setAttribute("data-phase",p);%s})(document.documentElement)</script>
</head>
<body class="%s">
<a class="skip" href="#main">Skip to content</a>
""" % (html.escape(title), html.escape(desc), html.escape(title), html.escape(desc), root, root, root, CSS_V, preload, body_class)


def latest_release():
    for line in open(os.path.join(PLUGIN, "RELEASES.md")):
        m = re.match(r"\| \[V([\d.]+)\]\(([^)]+)\) \| ([\d-]+) \| (.+?) \|$", line.strip())
        if m:
            return m.group(1), re.sub(r"`([^`]+)`", r"\1", m.group(4))
    return VERSION, ""


def topbar(root, active):
    links = [("How it works", root + "index.html#how", "how"),
             ("Examples", root + "index.html#examples", "examples"),
             ("Docs", root + "docs/getting-started.html", "docs"),
             ("Changelog", root + "index.html#changelog", "changelog"),
             ("Usage", root + "usage.html", "usage")]
    nav = "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if k and k == active else "", t)
                  for t, h, k in links)
    ver, what = latest_release()
    return """<div class="announce">Viaduct V%(ver)s is out: %(what)s. <a class="arr" href="%(root)sindex.html#changelog">See the changelog</a></div>
<header class="nav"><div class="container">
<a class="brand" href="%(root)sindex.html" aria-label="Viaduct, home"><img src="%(root)slogo.svg" alt="" width="24" height="24"><b>Viaduct</b></a>
<nav class="links" aria-label="Main">%(nav)s</nav>
<div class="nav-end">
<a class="btn sm ghost arr gh" href="%(repo)s">%(gh)sGitHub</a>
<a class="btn sm arr" href="%(root)sindex.html#install"><span class="claude-chip">%(claude)s</span>Install</a>
<details class="menu"><summary aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></summary><nav class="menu-panel" aria-label="Menu">%(nav)s<a href="%(root)sindex.html#install">Install</a><a href="%(repo)s">GitHub</a></nav></details>
</div>
</div></header>
""" % {"root": root, "nav": nav, "repo": REPO, "ver": html.escape(ver), "what": html.escape(what.rstrip(".")), "gh": icon("github"), "claude": icon("claude")}


def footer(root):
    return """<div class="notes"><div class="container">
<p>Background scenes are from impulse-link and The Outlander on itch.io, the same scenes as QuantTrain. Board renders, the schematic and the terminal output are real Viaduct output from the plugin's test boards.</p>
<p>Viaduct is an independent project, not made by Anthropic or KiCad. Check every board before you order it.</p>
</div></div>
<footer><div class="container">
<div class="cols">
<div><a class="brand" href="%(root)sindex.html" aria-label="Viaduct"><img src="%(root)slogo.svg" alt="" width="24" height="24"><b>Viaduct</b></a>
<p style="margin-top:14px;max-width:22rem">PCB design for Claude Code. Open source under the MIT license.</p></div>
<div><h4>Viaduct</h4><ul><li><a href="%(root)sindex.html#how">How it works</a></li><li><a href="%(root)sindex.html#examples">Examples</a></li><li><a href="%(root)sindex.html#install">Install</a></li><li><a href="%(root)susage.html">Usage</a></li></ul></div>
<div><h4>Docs</h4><ul><li><a href="%(root)sdocs/getting-started.html">Getting started</a></li><li><a href="%(root)sdocs/how-it-works.html">How it works</a></li><li><a href="%(root)sdocs/cli.html">CLI reference</a></li><li><a href="%(root)sdocs/troubleshooting.html">Troubleshooting</a></li></ul></div>
<div><h4>Project</h4><ul><li><a href="%(repo)s">GitHub</a></li><li><a href="%(repo)s/releases">Releases</a></li><li><a href="%(repo)s/issues">Report an issue</a></li></ul></div>
</div>
<p style="margin-top:36px">&copy; <span data-year>2026</span> Viaduct. MIT license.</p>
</div></footer>
<script src="%(root)sjs/kit.js?v=%(jsv)s"></script>
""" % {"root": root, "repo": REPO, "jsv": JS_V}


JS_V = __import__("hashlib").sha1(open(os.path.join(HERE, "js", "kit.js"), "rb").read()).hexdigest()[:8]

SCRIPT = r"""<script>
(function () {
  var root = document.documentElement;
  /* copy buttons */
  document.querySelectorAll(".copy button").forEach(function (b) {
    b.addEventListener("click", function () {
      var el = document.getElementById(b.dataset.for);
      function done() { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy"; }, 1400); }
      function sel() { var r = document.createRange(); r.selectNodeContents(el); var s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = "Selected"; }
      try { navigator.clipboard.writeText(el.textContent).then(done, sel); } catch (e) { sel(); }
    });
  });
  /* install box: macOS / Windows tabs, preset from the visitor's system */
  var osTabs = document.querySelectorAll(".os-box .tabs button");
  function setOS(os) {
    osTabs.forEach(function (t) { t.setAttribute("aria-selected", t.dataset.os === os ? "true" : "false"); });
    document.querySelectorAll(".os-pane").forEach(function (p) { p.hidden = p.dataset.os !== os; });
  }
  osTabs.forEach(function (t) { t.addEventListener("click", function () { setOS(t.dataset.os); }); });
  if (osTabs.length && /Windows/i.test(navigator.userAgent)) setOS("win");
  /* scenes: day, sunset or night (as on QuantTrain) */
  var SCENES = {
    home: { day: "transit_01_train_day", sunset: "station_dusk", night: "bg_night_01" },
    band: { day: "transit_08_ropeway_day", sunset: "japanese_background_3", night: "bg_night_10" }
  };
  var imgs = [].slice.call(document.querySelectorAll("img[data-scene]"));
  imgs.forEach(function (img) { img.addEventListener("load", function () { img.classList.remove("swap"); }); });
  function paint(img) {
    var set = SCENES[img.dataset.scene]; if (!set) return;
    var src = (img.dataset.root || "") + "img/bg/" + set[root.dataset.phase] + ".webp";
    if (img.getAttribute("src") === src) return;
    if (!img.getAttribute("src")) { img.src = src; return; }
    img.classList.add("swap"); setTimeout(function () { img.src = src; }, 220);
  }
  var buttons = document.querySelectorAll("button[data-phase]");
  function setPhase(p, save) {
    root.dataset.phase = p;
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.phase === p ? "true" : "false"); });
    if (save) try { localStorage.setItem("viaduct-scene", p); } catch (e) {}
    imgs.forEach(paint);
  }
  buttons.forEach(function (b) { b.addEventListener("click", function () { setPhase(b.dataset.phase, true); }); });
  setPhase(["day", "sunset", "night"].indexOf(root.dataset.phase) < 0 ? "day" : root.dataset.phase);
})();
</script>
</body>
</html>
"""


def releases(n):
    rows = []
    for line in open(os.path.join(PLUGIN, "RELEASES.md")):
        m = re.match(r"\| \[V([\d.]+)\]\(([^)]+)\) \| ([\d-]+) \| (.+?) \|$", line.strip())
        if m:
            rows.append(m.groups())
    out = []
    for ver, url, date, what in rows[:n]:
        what = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(what, quote=False))
        out.append('<div class="row tight"><h3 class="h3"><a href="%s">V%s</a></h3><p class="meta">%s<span class="date">%s</span></p></div>' % (url, ver, what, date))
    return "\n".join(out)


def build_index():
    src = open(os.path.join(HERE, "index.src.html")).read()
    page = (head("Viaduct: PCB design for Claude Code",
                 "Describe a circuit board in plain English. Viaduct, a Claude Code plugin, designs it in KiCad and hands you Gerbers, BOM and pick-and-place files ready to order.", "", "has-scene")
            + topbar("", "") + src + footer("") + SCRIPT)
    for k, v in numbers().items():
        page = page.replace(k, v)
    page = (page.replace("{{apple}}", icon("apple")).replace("{{windows}}", icon("windows")).replace("{{claude}}", icon("claude")).replace("{{github}}", icon("github"))
            .replace("{{kicad}}", icon("kicad")).replace("{{releases}}", releases(4))
            .replace("{{star}}", STAR).replace("{{repo}}", REPO).replace("{{version}}", VERSION))
    open(os.path.join(OUT, "index.html"), "w").write(page)


LIVE = "https://viaduct-pcb.github.io/"


def _published(page, label):
    """A number the deployed site already shows, e.g. "170+" before "people have added Viaduct".
    Used only when this machine has no stats.json, so a build anywhere still shows the real count."""
    try:
        text = urllib.request.urlopen(LIVE + page, timeout=10).read().decode("utf-8", "replace")
        m = re.search(r"<dt[^>]*>([^<]+)</dt>\s*<dd>" + re.escape(label), text)
        return m.group(1).strip() if m else None
    except Exception:
        return None


def numbers():
    """The site's numbers. People and new-this-week come from ~/Developer/viaduct-stats/stats.py
    (it writes stats.json here, locally; only rounded summaries are published). Without stats.json,
    they are read from the deployed site, so they never show as blank."""
    people, week = None, None
    try:
        d = json.load(open(os.path.join(HERE, "stats.json")))
        mid = d["estimate"]["mid"]
        people = "%d+" % (mid // 10 * 10) if mid >= 20 else str(mid)
        floor, share = d["assumptions"]["bot_floor"], d["assumptions"]["repeat"][1]
        week = str(sum(int(round(max(0, x["users"] - floor) * share)) for x in d["days"][-7:]))
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        pass
    people = people or _published("", "people have added Viaduct") or "–"
    week = week or _published("usage.html", "new in the last 7 days") or "–"
    try:
        stars = str(json.load(urllib.request.urlopen("https://api.github.com/repos/virajrungta/viaduct", timeout=10))["stargazers_count"])
    except Exception:
        stars = "–"
    nrel = sum(1 for line in open(os.path.join(PLUGIN, "RELEASES.md")) if line.startswith("| [V"))
    nblocks = len([k for k in json.load(open(os.path.join(PLUGIN, "data", "blocks.json"))) if not k.startswith("_")])
    return {"{{people}}": people, "{{week}}": week, "{{stars}}": stars, "{{nreleases}}": str(nrel), "{{nblocks}}": str(nblocks)}


def _gh(path):
    try:
        return json.load(urllib.request.urlopen("https://api.github.com/repos/virajrungta/viaduct" + path, timeout=10))
    except Exception:
        return None


def build_usage():
    """The Usage tab. Numbers are baked in at build time from the local stats.json that
    ~/Developer/viaduct-stats/stats.py writes; only these summaries are published.
    Repo counters and releases come from the public GitHub API."""
    try:
        d = json.load(open(os.path.join(HERE, "stats.json")))
    except (OSError, ValueError):
        return
    floor, share = d["assumptions"]["bot_floor"], d["assumptions"]["repeat"][1]
    days = [[x["date"], int(round(max(0, x["users"] - floor) * share))] for x in d["days"]]
    self_dl = d.get("self_downloads", {})
    engine = sum(max(0, n - self_dl.get(t, 0)) for t, n in d["engine_downloads"].items())
    updated = datetime.datetime.fromisoformat(d["updated"]).astimezone().strftime("%B %-d, %Y")

    repo = _gh("") or {}
    rels = []
    for r in (_gh("/releases?per_page=6") or []):
        when = datetime.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00")).strftime("%b %-d")
        rels.append('<li><span class="gh-tag">%s</span>%s<span class="gh-when">%s</span></li>' % (
            html.escape(r["tag_name"]), ' <span class="gh-latest">Latest</span>' if not rels else "", when))
    vals = dict(numbers())
    vals.update({"{{u_people}}": vals["{{people}}"], "{{u_week}}": str(sum(n for _, n in days[-7:])),
                 "{{u_engine}}": str(engine), "{{u_updated}}": updated, "{{u_days}}": json.dumps(days),
                 "{{u_forks}}": str(repo.get("forks_count", "–")),
                 "{{u_watchers}}": str(repo.get("subscribers_count", "–")),
                 "{{u_releases}}": "\n".join(rels), "{{u_since}}": days[0][0] if days else "",
                 "{{github}}": icon("github"), "{{claude}}": icon("claude"), "{{star}}": STAR, "{{repo}}": REPO, "{{version}}": VERSION})
    src = open(os.path.join(HERE, "usage.src.html")).read()
    for k, v in vals.items():
        src = src.replace(k, v)
    page = (head("Viaduct usage", "How many people use Viaduct, the PCB design plugin for Claude Code.", "")
            + topbar("", "usage") + src + footer("") + SCRIPT)
    open(os.path.join(OUT, "usage.html"), "w").write(page)


def _fix_links(text):
    def repl(m):
        label, target = m.group(1), m.group(2)
        if re.match(r"[a-z]+:", target) or target.startswith("#"):
            return m.group(0)
        path, _, frag = target.partition("#")
        frag = ("#" + frag) if frag else ""
        base = os.path.basename(path)
        if path.endswith(".md") and base[:-3] in [d[0] for d in DOCS]:
            return "[%s](%s.html%s)" % (label, base[:-3], frag)
        if path.startswith("images/"):
            return "[%s](../img/docs/%s)" % (label, os.path.basename(path))
        clean = os.path.normpath(os.path.join("docs", path)).replace(os.sep, "/")
        kind = "tree" if not os.path.splitext(clean)[1] else "blob"
        return "[%s](%s/%s/main/%s%s)" % (label, REPO, kind, clean, frag)
    return re.sub(r"(?<!\!)\[([^\]]+)\]\(([^)\s]+)\)", repl, text)


def build_docs():
    out_dir = os.path.join(OUT, "docs")
    os.makedirs(out_dir, exist_ok=True)
    img_dir = os.path.join(OUT, "img", "docs")
    os.makedirs(img_dir, exist_ok=True)
    src_imgs = os.path.join(PLUGIN, "docs", "images")
    for f in os.listdir(src_imgs) if os.path.isdir(src_imgs) else []:
        shutil.copy(os.path.join(src_imgs, f), img_dir)
    for i, (name, title, _) in enumerate(DOCS):
        text = open(os.path.join(PLUGIN, "docs", name + ".md")).read()
        text = _fix_links(text)
        text = re.sub(r"!\[([^\]]*)\]\(images/([^)]+)\)", r"![\1](../img/docs/\2)", text)
        text = re.sub(r'src="images/', 'src="../img/docs/', text)
        md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"],
                               extension_configs={"toc": {"toc_depth": "2-3"}})
        body = md.convert(text)
        body = re.sub(r"<h1[^>]*>.*?</h1>", "", body, count=1, flags=re.S)
        toc_items = "".join('<li><a href="#%s">%s</a></li>' % (t["id"], t["name"])
                            for t in (md.toc_tokens[0]["children"] if md.toc_tokens and md.toc_tokens[0]["level"] == 1
                                      else md.toc_tokens) if t["level"] == 2)
        nav, group = [], None
        for n, t, g in DOCS:
            if g != group:
                if group is not None:
                    nav.append("</ul>")
                nav.append("<h4>%s</h4><ul>" % g)
                group = g
            nav.append('<li><a href="%s.html"%s>%s</a></li>' % (n, ' aria-current="page"' if n == name else "", t))
        nav.append("</ul>")
        prev_ = DOCS[i - 1] if i > 0 else None
        next_ = DOCS[i + 1] if i + 1 < len(DOCS) else None
        pager = '<nav class="pager" aria-label="Pages">%s%s</nav>' % (
            ('<a href="%s.html"><small>Previous</small><span>%s</span></a>' % prev_[:2]) if prev_ else "<span></span>",
            ('<a class="next" href="%s.html"><small>Next</small><span>%s</span></a>' % next_[:2]) if next_ else "")
        page = (head("%s · Viaduct docs" % title, "%s: Viaduct, PCB design for Claude Code." % title, "../")
                + topbar("../", "docs")
                + '<main id="main" class="rails"><div class="container docs">'
                + '<aside class="docs-nav" aria-label="Docs">%s</aside>' % "".join(nav)
                + '<article class="prose"><div class="crumb">Docs / %s</div><h1>%s</h1>%s%s</article>' % (
                    html.escape(DOCS[i][2]), html.escape(title), body, pager)
                + ('<aside class="toc"><h4>On this page</h4><ul>%s</ul></aside>' % toc_items if toc_items else "<aside></aside>")
                + "</div></main>" + footer("../") + SCRIPT)
        page = page.replace("/viaduct:", "/viaduct:")
        open(os.path.join(out_dir, name + ".html"), "w").write(page)


def copy_assets():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    for a in ASSETS:
        src = os.path.join(HERE, a)
        (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, os.path.join(OUT, a))
    open(os.path.join(OUT, ".nojekyll"), "w").close()


if __name__ == "__main__":
    copy_assets()
    build_index()
    build_usage()
    build_docs()
    print("built public/ (index + %d docs pages) from %s" % (len(DOCS), PLUGIN))

"""Builds the static portfolio site in /portfolio-site (served at dev.anowebstudio.com) from the content below (shared header, footer and metadata).

    python tools/build_portfolio.py

Plain HTML output, no runtime dependencies. Every number here was checked against the project's own data or
reports (see tools/VERIFICATION.md) and should be re-checked before it is changed. Charts are drawn here from
tools/data/*.json, which hold the projects' own evaluation output; logos come from Simple Icons (CC0).
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "portfolio-site"
DATA = Path(__file__).resolve().parent / "data"
SITE = "https://dev.anowebstudio.com"
BUSINESS = "https://anowebstudio.com/"
NAME = "Anotida Hondonga"
EMAIL = "hondonga05@gmail.com"
GITHUB = "https://github.com/AnoHondz"
LINKEDIN = "https://www.linkedin.com/in/anotida-hondonga-517666302/"
RESUME = "/Anotida-Hondonga-Resume.pdf"

LOGOS = json.loads((Path(__file__).resolve().parent / "logos" / "logos.json").read_text(encoding="utf-8"))
EVAL = json.loads((DATA / "scorpred_eval.json").read_text(encoding="utf-8"))
SHOTS = json.loads((DATA / "shotfeat.json").read_text(encoding="utf-8"))


def attr(v) -> str:
    """JSON value as an HTML attribute value (quoted)."""
    return '"' + html.escape(json.dumps(v, ensure_ascii=False, separators=(",", ":")), quote=True) + '"'


# ------------------------------------------------------------------ icons (inline SVG, stroke = currentColor)
def ic(name: str) -> str:
    p = {
        "github": '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
        "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
        "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
        "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
        "expand": '<path d="M15 3h6v6"/><path d="M9 21H3v-6"/><path d="M21 3l-7 7"/><path d="M3 21l7-7"/>',
        "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
        "arrow": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
        "down": '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
        "back": '<path d="M19 12H5"/><path d="m12 19-7-7 7-7"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
        "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
        "cap": '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
        "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 0 20M12 2a15.3 15.3 0 0 0 0 20"/>',
        "ext": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
        "play": '<path d="M7 4v16l13-8z"/>',
        "pause": '<path d="M8 4v16M16 4v16"/>',
    }[name]
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{p}</svg>')


ARROW_SVG = ic("arrow")

# Product identities: the Ano Desktop orb and the Web Studio logo are the originals; ScorPred's mark and the
# Content Studio facial mesh were made for this portfolio (the mesh is branding, not face recognition).
PMARK = {"scorpred": ("scorpred.svg", "ScorPred"), "ano-web-studio": ("web-studio.webp", "Ano Web Studio"),
         "content-studio": (None, "Ano Content Studio"), "ano-desktop": ("ano-orb.svg", "Ano Desktop")}


def pmark(slug: str, size: int = 40, cls: str = "") -> str:
    f, _ = PMARK[slug]
    if f is None:  # Content Studio: static particle mesh drawn by face-mesh.js (branding, not face recognition)
        return (f'<canvas class="pmark pm-face{" " + cls if cls else ""}" data-face-mesh width="{size}" height="{size}" '
                f'aria-hidden="true" title="Ano Content Studio mark: particle mesh"></canvas>')
    return f'<img class="pmark{" " + cls if cls else ""}" src="/assets/brand/{f}" alt="" width="{size}" height="{size}" decoding="async">'


def logo(slug: str | None, mono: str = "") -> str:
    if slug and slug in LOGOS:
        return f'<svg viewBox="0 0 24 24" role="img" aria-hidden="true"><path d="{LOGOS[slug]["d"]}"/></svg>'
    return f'<span class="mono-mark" aria-hidden="true">{mono}</span>'


def brand_vars(slug: str | None) -> str:
    """--brand for light theme; very dark brand colors get a light fallback in dark theme."""
    if not slug or slug not in LOGOS:
        return ""
    hx = LOGOS[slug]["hex"]
    r, g, b = (int(hx[i:i + 2], 16) for i in (0, 2, 4))
    dark = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 < 0.25
    light = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 > 0.85
    v = f"--brand:#{hx};"
    if dark:
        v += "--brand-dark:#e8e9ec;"
    if light:  # near-white brand colors are invisible on a light card
        v = "--brand:#3a3d44;" + f"--brand-dark:#{hx};"
    return v


# ------------------------------------------------------------------ layout
def page(*, path: str, title: str, description: str, body: str, jsonld: dict, nav: str = "", og_image: str = "/assets/img/og.jpg") -> str:
    url = f"{SITE}{path}"
    navlinks = [("/#projects", "Projects"), ("/#skills", "Skills"), ("/#about", "About"),
                ("/#contact", "Contact")]
    nav_html = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if t == nav else ""}>{t}</a></li>' for h, t in navlinks)
    is_home = path == "/"
    study_styles = "" if is_home else '<link rel="stylesheet" href="/assets/portfolio.css?v=1221">'
    home_styles = '\n<link rel="stylesheet" href="/assets/home-portrait.css?v=1225"><link rel="stylesheet" href="/assets/signature-home.css?v=1225c">' if is_home else '\n<link rel="stylesheet" href="/assets/study-rebuild.css?v=1225">'
    home_scripts = '\n<script src="/assets/vendor/gsap-3.13.0.min.js" defer></script>' + ('<script src="/assets/home-portrait.js?v=1225f" defer></script>' if is_home else '<script src="/assets/study-motion.js?v=1225" defer></script>')
    return f"""<!doctype html>
<html lang="en" class="no-js" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="author" content="{NAME}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/assets/img/ano-webstudio.ico?v=1225g" type="image/x-icon">
<meta property="og:type" content="{'profile' if path == '/' else 'article'}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#faf9f5">
<meta name="color-scheme" content="light">
<link rel="preload" as="font" type="font/woff2" href="/assets/inter.woff2" crossorigin>
{study_styles}
<link rel="stylesheet" href="/assets/profile.css?v=1220">{home_styles}
<link rel="stylesheet" href="/assets/midnight-palette.css?v=1225h">
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body class="{'profile' if is_home else 'study'}">
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="/"><span class="dot" aria-hidden="true"><img class="brand-logo" src="/assets/img/ano-webstudio.png?v=1225g" width="32" height="32" alt=""></span>{NAME}</a>
    <button type="button" class="menu" aria-controls="navigation" aria-expanded="false"><span>Menu</span><span aria-hidden="true"></span></button>
    <nav id="navigation" aria-label="Portfolio"><ul class="nav">{nav_html}</ul></nav>
    <a class="btn" href="{RESUME}" download aria-label="Download résumé (PDF)"><span>Résumé</span>{ic("download")}</a>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <span>© <span id="yr">2026</span> {NAME}</span>
    <span><a href="{GITHUB}" rel="me">GitHub</a> · <a href="{LINKEDIN}" rel="me">LinkedIn</a> · <a href="mailto:{EMAIL}">Email</a> · <a href="https://www.instagram.com/ano.hondz/" rel="me">Instagram</a> · <a href="{BUSINESS}">Ano Web Studio</a></span>
  </div>
</footer>
<script src="/assets/portfolio.js?v=1220"></script>
<script src="/assets/face-mesh.js"></script>{home_scripts}
</body>
</html>
"""


PERSON = {
    "@type": "Person", "name": NAME, "url": f"{SITE}/", "email": f"mailto:{EMAIL}",
    "jobTitle": "Software Engineer & Applied AI Developer", "image": f"{SITE}/assets/img/ano-portrait.webp?v=1225",
    "sameAs": [GITHUB, LINKEDIN, "https://www.instagram.com/ano.hondz/"],
    "affiliation": {"@type": "CollegeOrUniversity", "name": "Strayer University"},
    "description": "B.S. Information Technology student, software development concentration; expected March 2027.",
    "knowsAbout": ["Python", "TypeScript", "React", "FastAPI", "Flask", "SQL", "Machine learning", "AI agents", "Computer vision"],
}


def img(src: str, alt: str, w: int, h: int, cls: str = "", eager: bool = False) -> str:
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="/assets/img/{src}" alt="{alt}" width="{w}" height="{h}" {load} decoding="async"{f" class={cls!r}" if cls else ""}>'


def fig(src: str, alt: str, w: int, h: int, caption: str) -> str:
    return f'<figure class="reveal"><div class="frame">{img(src, alt, w, h)}</div><figcaption>{caption}</figcaption></figure>'


def arch(label: str, rows: list[list[tuple]], note: str = "Select a stage to see what it does") -> str:
    """rows: list of rows; each row a list of (key, title, detail, tech, gate?)"""
    out = [f'<div class="arch reveal" role="group" aria-label="{label}"><div class="arch-label"><span>{label}</span><span>{note}</span></div>']
    for i, row in enumerate(rows):
        out.append(f'<div class="flow{" flow-2" if i else ""}">')
        for j, n in enumerate(row):
            k, t, d, tech = n[:4]
            gate = len(n) > 4 and n[4]
            if j:
                out.append(f'<span class="arrow" aria-hidden="true">{ARROW_SVG}</span>')
            out.append(f'<button type="button" class="node{" gate" if gate else ""}" aria-pressed="false" '
                       f'data-detail="{html.escape(d)}" data-tech="{html.escape("|".join(tech))}"><span class="k">{k}</span><span class="t">{t}</span></button>')
        out.append("</div>")
    out.append('<div class="detail" aria-live="polite"></div></div>')
    return "".join(out)


def tags(items: list[str]) -> str:
    return '<ul class="tags">' + "".join(f"<li>{t}</li>" for t in items) + "</ul>"


def ul(items: list[str]) -> str:
    return '<ul class="list">' + "".join(f"<li>{t}</li>" for t in items) + "</ul>"


def stack(pairs: list[tuple[str, str]]) -> str:
    return '<div class="stack">' + "".join(f"<div><span>{a}</span><b>{b}</b></div>" for a, b in pairs) + "</div>"


def results(items: list[tuple[str, str]]) -> str:
    return '<div class="results">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in items) + "</div>"


def seg(labels: list[str], name: str) -> str:
    return (f'<div class="seg" role="group" aria-label="{name}">'
            + "".join(f'<button type="button" data-state="{i}" aria-pressed="{"true" if i == 0 else "false"}">{t}</button>'
                      for i, t in enumerate(labels)) + "</div>")


def pct(v: float, d: int = 1) -> str:
    return f"{v * 100:.{d}f}%"


def sgn(v: float, d: int = 1) -> str:
    s = f"{abs(v) * 100:.{d}f}"
    return ("+" if v > 0 else "−" if v < 0 else "") + s


# ================================================================== SCORPRED charts (from tools/data/scorpred_eval.json)
def chart_table(headers, rows):
    """Keep the same chart states legible on narrow screens and for screen readers."""
    head = "".join(f'<th scope="col">{h}</th>' for h in headers)
    return f'<table class="chart-readings"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def chart_value(values):
    return f'<span data-tx={attr(values)}>{values[0]}</span>'


def league_chart() -> str:
    lg = dict(EVAL["leagues"])
    readings = []
    rows = [(n, lg[n]) for n in sorted(lg)] + [("All leagues", {"n": sum(v["n"] for v in lg.values()), **EVAL["market"]})]
    W, rowh, L, R, T = 640, 40, 130, 150, 10
    H = T + rowh * len(rows) + 34
    doms = [(0.90, 1.06), (0.44, 0.60)]
    X = lambda v, s: L + (v - doms[s][0]) / (doms[s][1] - doms[s][0]) * (W - L - R)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Model versus bookmaker by league">']
    for i in range(5):
        x = L + i / 4 * (W - L - R)
        out.append(f'<line class="grid" x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{H - 30}"/>')
        labels = [f"{doms[s][0] + i * 0.04:.2f}" if s == 0 else f"{(doms[s][0] + i * 0.04) * 100:.0f}%" for s in (0, 1)]
        out.append(f'<text class="lbl" x="{x:.1f}" y="{H - 12}" text-anchor="middle" data-tx={attr(labels)}>{labels[0]}</text>')
    for i, (name, v) in enumerate(rows):
        y = T + i * rowh + rowh / 2
        mv = [v["model"]["log_loss"], v["model"]["accuracy"]]
        kv = [v["market"]["log_loss"], v["market"]["accuracy"]]
        mx = [f"{X(mv[s], s):.1f}" for s in (0, 1)]
        kx = [f"{X(kv[s], s):.1f}" for s in (0, 1)]
        x1 = [min(a, b, key=float) for a, b in zip(mx, kx)]
        x2 = [max(a, b, key=float) for a, b in zip(mx, kx)]
        bold = ' style="font-weight:600"' if i == len(rows) - 1 else ""
        out.append(f'<text class="lbl" x="{L - 12}" y="{y + 4:.1f}" text-anchor="end"{bold}>{name} <tspan opacity=".7">{v["n"]:,}</tspan></text>')
        out.append(f'<line class="ci" x1="{x1[0]}" x2="{x2[0]}" y1="{y:.1f}" y2="{y:.1f}" data-tw={attr({"x1": x1, "x2": x2})} style="stroke:var(--line-2);stroke-width:3"/>')
        out.append(f'<circle class="dot" cx="{kx[0]}" cy="{y:.1f}" r="6" data-tw={attr({"cx": kx})} style="stroke:var(--ink-4);fill:var(--ink-4)"/>')
        out.append(f'<circle class="dot" cx="{mx[0]}" cy="{y:.1f}" r="6" data-tw={attr({"cx": mx})} style="fill:var(--accent)"/>')
        txt = [f"{mv[0]:.3f} vs {kv[0]:.3f}", f"{pct(mv[1])} vs {pct(kv[1])}"]
        model = chart_value([f"{mv[0]:.3f}", pct(mv[1])])
        market = chart_value([f"{kv[0]:.3f}", pct(kv[1])])
        readings.append(f'<tr><th scope="row">{name}<small>{v["n"]:,} matches</small></th><td>{model}</td><td>{market}</td></tr>')
        out.append(f'<text class="val" x="{W - R + 14}" y="{y + 4:.1f}" data-tx={attr(txt)}>{txt[0]}</text>')
    out.append("</svg>")
    return "".join(out) + chart_table(["League", "Model", "Market"], readings)


def roi_chart() -> str:
    readings = []
    srcs = ["average_early", "average_closing", "pinnacle_closing"]
    strat = [("model_top_pick", "Model’s top pick"), ("market_favourite", "Market favorite"), ("value_edge_over_0pct", "Est. edge > 0%"),
             ("value_edge_over_5pct", "Est. edge > 5%"), ("value_edge_over_10pct", "Est. edge > 10%")]
    W, rowh, L, R, T = 640, 46, 125, 184, 10
    H = T + rowh * len(strat) + 34
    lo, hi = -0.32, 0.14
    X = lambda v: L + (v - lo) / (hi - lo) * (W - L - R)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Flat-stake return on the test set, with 95% intervals">']
    for v in (-0.3, -0.2, -0.1, 0.0, 0.1):
        out.append(f'<line class="{"zero" if v == 0 else "grid"}" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{T}" y2="{H - 30}"/>')
        out.append(f'<text class="lbl" x="{X(v):.1f}" y="{H - 12}" text-anchor="middle">{sgn(v, 0)}%</text>')
    for i, (key, label) in enumerate(strat):
        y = T + i * rowh + rowh / 2
        d = [EVAL["betting"][s][key] for s in srcs]
        counts = [f"{e['bets']:,} bets" for e in d]
        out.append(f'<text class="lbl" x="{L - 12}" y="{y - 3:.1f}" text-anchor="end">{label}</text>')
        out.append(f'<text class="lbl" x="{L - 12}" y="{y + 12:.1f}" text-anchor="end" data-tx={attr(counts)}>{counts[0]}</text>')
        x1 = [f"{X(max(lo, e['ci'][0])):.1f}" for e in d]
        x2 = [f"{X(min(hi, e['ci'][1])):.1f}" for e in d]
        out.append(f'<line class="ci" x1="{x1[0]}" x2="{x2[0]}" y1="{y:.1f}" y2="{y:.1f}" data-tw={attr({"x1": x1, "x2": x2})}/>')
        cx = [f"{X(e['roi']):.1f}" for e in d]
        cls = ["dot roi " + ("neg" if e["ci"][1] < 0 else "pos" if e["ci"][0] > 0 else "mid") for e in d]
        out.append(f'<circle class="{cls[0]}" cx="{cx[0]}" cy="{y:.1f}" r="6" data-tw={attr({"cx": cx})} data-cls={attr(cls)}/>')
        def endpoint(x):
            return sgn(x, 3 if 0 < abs(x) < .0005 else 1) + "%"
        returns = [f"{sgn(e['roi'])}%" for e in d]
        intervals = [f"{endpoint(e['ci'][0])} to {endpoint(e['ci'][1])}" for e in d]
        readings.append(f'<tr><th scope="row">{label}<small>{chart_value(counts)}</small></th><td>{chart_value(returns)}</td><td>{chart_value(intervals)}</td></tr>')
        txt = [f"{r}  [{ci}]" for r, ci in zip(returns, intervals)]
        out.append(f'<text class="val" x="{W - R + 14}" y="{y + 4:.1f}" data-tx={attr(txt)}>{txt[0]}</text>')
    out.append("</svg>")
    return "".join(out) + chart_table(["Selection", "Return", "95% interval"], readings)


def timeline() -> str:
    w = EVAL["windows"]
    tot = sum(w[k]["count"] for k in ("train", "calibration", "test"))
    parts = [("tr", "Train", w["train"]), ("ca", "Calibrate", w["calibration"]), ("te", "Test", w["test"])]
    bars = "".join(f'<div class="{c}" style="flex:{v["count"] / tot:.3f}"><b>{t}</b><span>{v["count"]:,} matches</span>'
                   f'<small>{v["start"]} to {v["end"]}</small></div>' for c, t, v in parts)
    dates = "".join(f'<li><b>{t}</b> {v["start"]} to {v["end"]}</li>' for _, t, v in parts)
    return (f'<div class="chart reveal"><div class="chart-head"><div><h3>How I split {tot:,} matches by date</h3>'
            '<p>I trained the model on the earliest matches and calibrated its probabilities on the next group. I kept the final group untouched until evaluation.</p></div></div>'
            f'<div class="timeline">{bars}</div><ul class="split-dates">{dates}</ul></div>')


def chart_block(title: str, desc: str, svg: str, states: list[str] | None, tips: list[str], foot: str = "") -> str:
    head = f'<div><h3>{title}</h3><p>{desc}</p></div>' + (seg(states, title) if states else "")
    return (f'<div class="chart reveal" data-chart><div class="chart-head">{head}</div>{svg}'
            f'<p class="chart-tip" aria-live="polite" data-tx={attr(tips)}>{tips[0]}</p>{foot}</div>')


def scorpred_charts() -> str:
    g = EVAL["market"]["gap"]
    lea = chart_block("How ScorPred compared with the market",
                      "I compared the same 1,518 matches across five leagues. I converted average bookmaker odds to probabilities and removed the bookmaker margin.",
                      league_chart(), ["Log loss", "Accuracy"],
                      [f"<b>Lower log loss is better.</b> This score penalizes confident mistakes. ScorPred scored 1.003 against the market’s 0.973. The mean gap was {g['mean']:.3f} with a 95% interval of {g['95ci'][0]:.3f} to {g['95ci'][1]:.3f}.",
                       "<b>Accuracy counts correct picks.</b> ScorPred called 52.0% of matches correctly against 54.2% for the market. The two tied in the Bundesliga."],
                      '<div class="chart-foot"><span><i></i>ScorPred</span><span class="k"><i></i>Market</span></div>')
    roi = chart_block("Simulated returns at different odds",
                      "I simulated a one-unit bet on each pick. The last three rows show what happened when I required a higher predicted return. I resampled the results to estimate each 95% interval.",
                      roi_chart(), ["Early average", "Closing average", "Pinnacle close"],
                      ["<b>Early prices.</b> The top pick returned −3.9% over 1,518 matches. Raising the estimated edge threshold to 10% left 829 bets and a −19.6% return.",
                       "<b>Closing prices.</b> The model’s top pick returned −2.9%. All three filtered strategies had 95% intervals entirely below zero.",
                       "<b>Pinnacle covered 912 matches.</b> The top pick returned +2.6%, but the interval ran from −4.3% to +10.4%. That range leaves both a loss and a gain plausible."],
                      '<div class="chart-foot"><span><i style="background:var(--bad)"></i>Interval below zero</span><span><i style="background:var(--ink-4)"></i>Interval includes zero</span></div>')
    return lea + roi


# Film Room perception run on licensed footage (tools/data/filmroom_demo.json, see VERIFICATION.md)
FR = json.loads((DATA / "filmroom_demo.json").read_text(encoding="utf-8"))


def fr_timeline_svg() -> str:
    tl, n = FR["timeline"], len(FR["timeline"])
    top = max(p for p, _ in tl) or 1
    pts = " ".join(f"{i / (n - 1) * 1000:.1f},{30 - p / top * 26:.1f}" for i, (p, _) in enumerate(tl))
    band, start = [], 0
    for i in range(1, n + 1):
        if i == n or tl[i][1] != tl[start][1]:
            st = tl[start][1]
            if st != "U":
                op = "1" if st == "D" else ".45"
                band.append(f'<rect x="{start / n * 1000:.1f}" y="34" width="{max((i - start) / n * 1000, 1):.1f}" height="8" rx="2" fill="#f08c20" opacity="{op}"/>')
            start = i
    return (f'<svg viewBox="0 0 1000 44" preserveAspectRatio="none" aria-hidden="true">'
            f'<rect x="0" y="34" width="1000" height="8" rx="2" fill="var(--line)"/>{"".join(band)}'
            f'<polyline points="0,30 {pts} 1000,30" fill="none" stroke="var(--accent)" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>')


def frv(name: str, label: str, poster: str | None = None, extra: str = "") -> str:
    ps = f' poster="/assets/media/{poster}"' if poster else ""
    return (f'<video muted loop playsinline preload="none"{ps} aria-label="{label}"{extra}>'
            f'<source src="/assets/media/{name}" type="video/mp4"></video>')


def filmroom_player() -> str:
    c, t, v = FR["counts"], FR["timing"], FR["video"]
    st = c["ball_states"]
    seen = st.get("DETECTED", 0) + st.get("INTERPOLATED", 0)
    metrics = [
        ("Frames analyzed", f'{t["detect_frames"]}', f'{v["duration_s"]:.1f} s at {v["fps"]:g} fps, 1080p'),
        ("Person tracks", f'{c["tracks"]}', f'{c["tracks_10s_plus"]} lasted at least 10 s'),
        ("Frames with a ball position", f'{seen / v["frames"]:.0%}', f'{st.get("DETECTED", 0)} detected, {st.get("INTERPOLATED", 0)} interpolated, {st.get("UNKNOWN", 0)} unknown'),
        ("Detector speed", f'{t["model_fps"]:.1f} fps', "YOLO11s at 1280 px on a laptop CPU (FP32)"),
    ]
    dl = "".join(f"<div><dt>{a}</dt><dd>{b}<small>{s_}</small></dd></div>" for a, b, s_ in metrics)
    play = ('<svg class="i-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg>'
            '<svg class="i-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>')
    return f"""<div class="fr reveal" data-fr>
  <div class="fr-head"><div><h3>Compare the original clip, tracking overlay and vertical crop</h3>
    <p>Press play or drag the timeline to compare all three views at the same instant.
    YOLO11s draws a box around each person it detects. ByteTrack assigns a number to each track.
    Box colors show estimated jersey groups. Follow the orange trail to see the ball’s path.
    A solid dot marks a detection. A ring marks a position estimated between detections.</p></div></div>
  <div class="fr-stage">
    <figure>{frv("fr-raw.mp4", "Outdoor pickup basketball game at night", "fr-raw-poster.jpg")}<figcaption><b>1 · Original</b> 16:9 footage</figcaption></figure>
    <figure>{frv("fr-cv.mp4", "Film Room overlay with track IDs, jersey groups and the ball path", "fr-cv-poster.jpg")}<figcaption><b>2 · Film Room</b> Tracks and ball path</figcaption></figure>
    <figure class="fr-phone">{frv("fr-reframe.mp4", "Content Studio 9:16 crop of the same play", "fr-reframe-poster.jpg")}<figcaption><b>3 · Content Studio</b> 9:16 crop</figcaption></figure>
  </div>
  <div class="fr-controls">
    <button class="fr-btn" type="button" data-fr-play aria-pressed="false" aria-label="Play">{play}</button>
    <div class="fr-track">{fr_timeline_svg()}<input type="range" min="0" max="1000" value="0" step="1" data-fr-range aria-label="Seek all three videos"><span class="fr-focus"></span></div>
    <span class="fr-time" data-fr-time>0:00 / 0:{round(v["duration_s"]):02d}</span>
    <button class="fr-btn" type="button" data-fr-speed aria-label="Playback speed">1×</button>
  </div>
  <ul class="fr-legend">
    <li><i style="background:#3b82f6"></i>Jersey group A</li><li><i style="background:#22c55e"></i>Jersey group B</li>
    <li><i style="background:#facc15"></i>Model’s referee label</li><li><i style="background:#aab2b8"></i>Unassigned</li>
    <li><i style="background:#f08c20"></i>Orange band · detected ball (bright) or interpolated position (faint)</li><li><i style="background:var(--accent)"></i>Line · people tracked per frame</li>
  </ul>
  <dl class="fr-metrics">{dl}</dl>
  <p class="source">I marked the play as live and disabled the hardwood court filter for this outdoor game.
  The tracker therefore includes people on the benches. One person can receive several track IDs.
  The ball percentage measures frame coverage. The table below reports accuracy on separate, labeled NBA footage.
  <a href="https://www.pexels.com/video/19570050/" rel="noopener">Pexels video 19570050</a> is used under the Pexels licence.</p>
</div>"""


BENCH = [  # Film Room Phase 1 results, measured on hand-labeled NBA frames (docs/phase_1_results.md in the private repo)
    ("Player detection F1", "0.69", "0.82", ""),
    ("Ball recall when visible (precision 1.00)", "0.48", "0.76", ""),
    ("Share of labeled players assigned to the correct team", "", "0.91", ""),
    ("Player recall (target ≥ 0.85 on each clip)", "", "0.57–0.89", "miss"),
    ("Camera cut detection F1 by clip (target ≥ 0.95)", "0.53 / 0.55", "0.53 / 0.55", "miss"),
]


def bench_table() -> str:
    rows = "".join(f'<tr><td>{a}</td><td class="n">{b or "—"}</td><td class="n{" miss" if m else ""}">{c_}</td></tr>' for a, b, c_, m in BENCH)
    return (f'<div class="chart reveal"><div class="chart-head"><div><h3>Film Room accuracy on two NBA clips</h3>'
            f'<p>I labeled 243 player appearances across 27 frames and held back a subset for testing. '
            f'Film Room met three of six Phase 1 targets. Player detection improved, but recall fell short on one clip '
            f'and camera cut detection stayed below target.</p></div></div>'
            f'<table class="bench"><thead><tr><th scope="col">Selected measures</th><th scope="col">Baseline</th><th scope="col">Final</th></tr></thead><tbody>{rows}</tbody></table>'
            f'<p class="source">Recall measures how many labeled instances the model found. Precision measures how many detections were correct. '
            f'F1 is their harmonic mean. Higher scores are better, up to 1.00. A dash indicates an unreported baseline. '
            f'I lack publication rights for the NBA footage, so the demo uses a separate licensed clip.</p></div>')


def desk_video() -> str:
    return ('<video class="desk-vid" controls muted playsinline preload="none" poster="/assets/img/desk-flow-poster.webp" '
            'width="360" height="540" aria-label="Muted 7-second screen recording: Ano is asked to fix a stopped service, shows the command and asks permission, then reports the result after Run fix">'
            '<source src="/assets/media/desk-flow.mp4" type="video/mp4"></video>')


def cv_showcase() -> str:
    """Hero for Content Studio: real pipeline output, original | processed side by side, then the 9:16 crop lifts out
    of the processed frame into the final vertical render. Positions are driven by portfolio.js ([data-cvs])."""
    r = FR["content_studio_reframe"]
    tx = html.escape(json.dumps({"w": r["windows_s"], "tx": r["tx"]}), quote=True)
    def v(name: str, label: str, poster: str) -> str:
        return (f'<video muted loop playsinline preload="metadata" poster="/assets/media/{poster}" aria-label="{label}">'
                f'<source src="/assets/media/{name}" type="video/mp4"></video>')
    play = ('<svg class="i-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg>'
            '<svg class="i-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>')
    return f"""<div class="cvs" data-cvs data-tx="{tx}">
  <div class="cvs-stage">
    <p class="cvs-title t0" aria-hidden="true"><b>01</b>Detection &amp; tracking<span>YOLO11s detects people. ByteTrack links them across frames.</span></p>
    <p class="cvs-title t1" aria-hidden="true"><b>02</b>Reframe<span>The cyan outline shows what fits in the 9:16 crop.</span></p>
    <figure class="cvs-pane" data-p="raw">{v("fr-raw.mp4", "Original pickup basketball footage at night", "fr-raw-poster.jpg")}<figcaption><b>Original</b><span>16:9 source</span></figcaption></figure>
    <figure class="cvs-pane" data-p="cv">{v("fr-cv.mp4", "Film Room tracking overlay with numbered boxes and the ball path", "fr-cv-poster.jpg")}<span class="cvs-crop" aria-hidden="true"></span><figcaption><b>Film Room</b><span>Track IDs and ball path</span></figcaption></figure>
    <figure class="cvs-pane cvs-vert" data-p="vert">{v("fr-reframe.mp4", "Content Studio’s vertical crop of the same play", "fr-reframe-poster.jpg")}<figcaption><b>Content Studio</b><span>9:16 crop</span></figcaption></figure>
  </div>
  <div class="cvs-bar">
    <button class="fr-btn" type="button" data-cvs-play aria-pressed="false" aria-label="Play">{play}</button>
    <ol class="cvs-steps"><li><button type="button" data-step="0">Detect &amp; track</button></li><li><button type="button" data-step="1">Reframe to 9:16</button></li></ol>
    <span class="cvs-time" data-cvs-time>0:00</span>
  </div>
  <p class="source">Select a step to jump to its start. Film Room numbers each track and traces the ball in orange.
  Content Studio uses people and motion to position the cyan crop every 3 seconds on this
  <a href="https://www.pexels.com/video/19570050/" rel="noopener">Pexels-licensed clip</a>.
  The accuracy results below come from separate, hand-labeled NBA footage.</p>
</div>"""


# ================================================================== WEB STUDIO funnel
FUNNEL = [
    ("Businesses found", "Public data and licenses", 11207, False),
    ("Sites audited", "19,976 findings across 19 checks", 11137, False),
    ("Qualified leads", "Met the screening criteria", 5157, False),
    ("Demo sites", "441 versions in total", 216, False),
    ("AI reviews", "Includes repeat reviews of 182 demos", 314, True),
    ("Approval decisions", "293 reviews requested changes", 21, True),
]


def funnel() -> str:
    top = math.log10(FUNNEL[0][2])
    rows = "".join(
        f'<div class="frow{" gate" if g else ""}"><span class="lbl">{n}<small>{s}</small></span>'
        f'<span class="track"><span class="fill" style="--w:{math.log10(v) / top * 100:.1f}%;--d:{i * 0.12:.2f}s"></span></span>'
        f'<span class="val" data-count="{v}">{v:,}</span></div>'
        for i, (n, s, v, g) in enumerate(FUNNEL))
    return ('<div class="funnel reveal" data-funnel role="group" aria-label="Website audit and review counts">'
            f'<div class="arch-label"><span>From discovery to review</span><span>December 8, 2026</span></div>{rows}'
            '<p class="reading-note">The first four rows count distinct businesses at each step. The final two count review decisions, so one site can appear more than once. The bars use a logarithmic scale to keep smaller counts visible.</p></div>')


# ================================================================== WEB STUDIO demo gallery
DEMOS = json.loads((DATA / "demos.json").read_text(encoding="utf-8"))


def gallery() -> str:
    cards = []
    for i, d in enumerate(DEMOS):
        sw = "".join(f'<i style="background:{c}" title="{c}"></i>' for k, c in d["colors"].items() if k in ("bg", "ink", "accent", "accent2"))
        dimg = f'<img class="pan" src="/assets/img/demos/{d["slug"]}-d.webp" alt="" width="{d["d"][0]}" height="{d["d"][1]}" loading="lazy" decoding="async">'
        mimg = f'<img class="pan" src="/assets/img/demos/{d["slug"]}-m.webp" alt="" width="{d["m"][0]}" height="{d["m"][1]}" loading="lazy" decoding="async">'
        cards.append(
            f'<article class="demo reveal">'
            f'<button type="button" class="demo-open" data-demo="{i}" aria-label="Open the full-page preview of the {html.escape(d["name"])} website demo">'
            f'<span class="demo-stage"><span class="browser"><span class="bar"><i></i><i></i><i></i><span>{d["name"]} · website demo</span></span>'
            f'<span class="screen" data-pan>{dimg}</span></span>'
            f'<span class="phone"><span class="screen" data-pan>{mimg}</span></span></span>'
            f'<span class="demo-hint">{ic("expand")}View full page</span></button>'
            f'<div class="demo-meta"><p class="kicker">{d["category"]} · {d["theme"]} theme</p><h3>{d["name"]}</h3><p>{d["approach"]}</p>'
            f'<ul class="demo-facts"><li><b>Typefaces</b>{d["display"]} + {d["body"]}</li><li><b>Palette</b><span class="sw">{sw}</span></li>'
            + (f'<li><b>Detail</b>{d["touch"]}</li>' if d["touch"] and d["touch"] != "none" else "") + '</ul></div></article>')
    data = [{"name": d["name"], "category": d["category"], "d": f'/assets/img/demos/{d["slug"]}-d.webp',
             "m": f'/assets/img/demos/{d["slug"]}-m.webp', "dw": d["d"], "mw": d["m"]} for d in DEMOS]
    return ('<div class="demo-gallery">'
            '<div class="gallery-head reveal"><h3>Six redesign concepts</h3>'
            '<p>I created these unsolicited demos for local businesses. Each passed the automated design review. '
            'Open a concept to compare the complete desktop and phone layouts.</p></div>'
            + "".join(cards) +
            '<dialog class="demo-box" aria-labeledby="demo-box-title"><div class="demo-box-head">'
            '<div><p class="kicker" data-box-cat></p><h3 id="demo-box-title" data-box-name></h3><p class="demo-box-note">Independent design concept</p></div>'
            '<div class="seg" role="group" aria-label="Preview size"><button type="button" data-view="d" aria-pressed="true">Desktop</button><button type="button" data-view="m" aria-pressed="false">Phone</button></div>'
            f'<button type="button" class="icon-btn" data-box-close aria-label="Close preview">{ic("x")}</button></div>'
            '<div class="demo-box-body" tabindex="0"><img data-box-img alt=""></div></dialog>'
            f'<script type="application/json" id="demo-data">{json.dumps(data, separators=(",", ":"))}</script></div>')


# ================================================================== DESKTOP routing simulator
ROUTES = [
    ("open notepad", ["Built-in command", "Built-in handler", "Checks permission and records the action", "Free"], [1, 0, 1, 0]),
    ("suggest a name for my cat", ["Conversation", "Small local Qwen model (Ollama)", "No tool access required", "No API charge"], [1, 1, 0, 0]),
    ("the Example service keeps failing, fix it", ["Tool task", "Local model with task-specific tools", "Asks first: \"Run fix\" or cancel", "No API charge"], [1, 1, 1, 0]),
    ("what's on my screen?", ["Image", "Local vision model", "Runs locally", "No API charge"], [1, 1, 0, 0]),
    ("paid: draft a cover letter", ["Paid model requested", "Claude or OpenAI, chosen in settings", "Per-call, task, daily and total limits", "Usage recorded in the spending ledger"], [1, 1, 1, 1]),
]


def router() -> str:
    qs = "".join(f'<button type="button" class="small-btn" data-route={attr({"v": v, "on": on})} aria-pressed="{"true" if i == 0 else "false"}">“{q}”</button>'
                 for i, (q, v, on) in enumerate(ROUTES))
    hops = "".join(f'<div class="hop{" gate" if k == 2 else ""}"><span>{t}</span><b>–</b></div>'
                   for k, t in enumerate(["Request type", "How it runs", "Permission or limit", "API cost"]))
    return (f'<div class="router reveal" data-router><div class="arch-label"><span>Trace a request</span><span>Select an example to see its route</span></div>'
            f'<div class="q">{qs}</div><div class="route" aria-live="polite">{hops}</div>'
            f'<p class="why">These examples simulate the routing decision. Selecting one runs no commands and makes no API calls. The app uses a paid model only when you choose it in the menu or type <code>paid:</code>.</p></div>')


# ================================================================== case study page
SECTIONS = [("overview", "Overview"), ("problem", "Problem"), ("objectives", "Objectives"), ("solution", "Solution"),
            ("stack", "Technology"), ("architecture", "Architecture"), ("screens", "Screens"), ("challenges", "Challenges"),
            ("testing", "Testing"), ("results", "Results"), ("limits", "Limitations"), ("lessons", "Lessons"),
            ("next", "Next steps"), ("repo", "Repository")]


def case_study(p: dict, prev: dict, nxt: dict) -> str:
    toc = "".join(f'<li><a href="#{k}">{p["titles"].get(k, t)}</a></li>' for k, t in SECTIONS)
    secs = "".join(f'<section id="{k}" aria-labelledby="h-{k}"><div class="chapter-heading"><span class="chapter-number" aria-hidden="true">{i+1:02d} /</span><h2 id="h-{k}">{p["titles"].get(k, t)}</h2></div>{p[k]}</section>'
                   for i, (k, t) in enumerate(SECTIONS))
    facts = "".join(f"<div><span>{a}</span><b>{b}</b></div>" for a, b in p["facts"])
    body = f"""
<div class="cs-hero"><div class="wrap">
  <div class="cs-hero-grid{" is-wide" if p.get("wide_visual") else ""}">
    <div class="study-lead">
      <a class="crumb" href="/#projects">{ic("back")}<span>All projects</span></a>
      <span class="cs-brand">{pmark(p["slug"], 60)}<span class="eyebrow">{p["eyebrow"]}</span></span>
      <h1 style="view-transition-name:t-{p['slug']}">{p["name"]}</h1>
      <p class="lede">{p["lede"]}</p>
      {tags(p["tags"])}
    </div>
    {"" if p.get("wide_visual") else f'<div class="cs-visual" data-tilt>{p["visual"]}</div>'}
  </div>
  {f'<div class="cs-show">{p["visual"]}</div>' if p.get("wide_visual") else ""}
  <div class="facts-row">{facts}</div>
</div></div>
<div class="wrap cs-layout">
  <nav class="toc" aria-label="On this page"><p class="toc-label">IN THIS CASE STUDY</p><ol>{toc}</ol></nav>
  <article class="cs-body">{secs}
    <div class="next">
      <a href="/{prev["slug"]}/"><span>← Previous</span><b>{pmark(prev["slug"], 28)}{prev["name"]}</b></a>
      <a href="/{nxt["slug"]}/"><span>Next →</span><b>{pmark(nxt["slug"], 28)}{nxt["name"]}</b></a>
    </div>
  </article>
</div>{p.get("extra", "")}"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CreativeWork", "name": p["name"], "headline": p["lede"], "url": f"{SITE}/{p['slug']}/",
         "author": {"@type": "Person", "name": NAME, "url": f"{SITE}/"}, "keywords": ", ".join(p["tags"]),
         "inLanguage": "en", **({"codeRepository": p["repo_url"]} if p.get("repo_url") else {})},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Portfolio", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": p["name"], "item": f"{SITE}/{p['slug']}/"}]}]}
    return page(path=f"/{p['slug']}/", title=f"{p['name']} · Case study · {NAME}", description=p["desc"],
                body=body, jsonld=ld, nav="Projects")


def rig(inner: str) -> str:
    return f'<div class="rig">{inner}</div>'


def frame(src: str, alt: str, w: int, h: int, eager: bool = True) -> str:
    return f'<div class="shot-frame">{img(src, alt, w, h, eager=eager)}</div>'


# ================================================================== PROJECTS
SCORPRED = {
    "slug": "scorpred", "name": "ScorPred", "eyebrow": "Case study 01 · Sports analytics",
    "lede": "I built a dashboard for soccer, NBA and NFL games, then tested my soccer model against bookmakers. On 1,518 matches, it called 52.0% of outcomes correctly. The market called 54.2%.",
    "desc": "I built ScorPred with Flask and React and tested its soccer forecasts against bookmaker odds on 1,518 matches held out of training.",
    "tags": ["Python", "Flask", "SQLAlchemy", "scikit-learn", "React 19", "TypeScript", "Tailwind", "Playwright", "pytest"],
    "facts": [("Role", "Sole engineer"), ("Type", "Independent project"), ("Stack", "Flask API · React SPA"), ("Repository", "Private on GitHub")],
    "visual": rig(frame("pm-chart.webp", "PropMadness player view: last 20 games against tonight's points line", 1390, 715)),
    "titles": {"results": "Results and validation"},
    "overview": "<p>ScorPred shows the evidence behind each <strong>BET, CONSIDER or SKIP</strong> label. I use weighted rules for those labels and a separate model for soccer probabilities. The dashboard identifies the source of each number.</p><p>If a data feed fails, the game stays on screen as <strong>SKIP</strong> with no probability. At kickoff, I lock the pick so anyone reviewing the record can see what the app said before the result was known.</p>",
    "problem": "<p>If a model gives a team a 60% chance of winning, how often do teams with that forecast actually win? I wanted to answer that question and see whether my estimates improved on the probabilities implied by bookmaker odds.</p>",
    "objectives": ul(["Keep each match date in a single training, calibration or test period.",
                      "Check how often predicted outcomes occur at each confidence level.",
                      "Compare forecasts with closing odds and with always picking the most common result.",
                      "Keep a record of every pregame pick, including games with incomplete data."]),
    "solution": "<p>I built a Flask API that serves schedules, analysis and pick history to a React 19 and TypeScript dashboard. I combined data from football-data, ESPN and nflverse to calculate team form, rest and home and away performance.</p><p>For soccer, I trained a <strong>60-feature Random Forest</strong>. I used a later set of games to adjust its probabilities with sigmoid calibration, then tested it on the most recent matches. A weekly workflow retrains and tests the model before release.</p><p>For <strong>PropMadness</strong>, the NBA player view, I indexed ESPN box scores locally. Fans can check a scoring threshold against 20 recent games, compare hit rates over 5, 10, 15 or 30 games and the season, and see how minutes, rest and venue vary. The view ranks all 30 teams by what they allow at that position per 36 minutes and pairs each alternative line with its price and probability. The cached data saves a fresh API request on each lookup.</p>",
    "stack": stack([("Backend", "Python, Flask, SQLAlchemy, REST JSON APIs"), ("Machine learning", "scikit-learn Random Forest, sigmoid calibration, pandas"),
                    ("Frontend", "React 19, TypeScript, Vite, Tailwind CSS"), ("Data", "football-data.co.uk, ESPN, nflverse"),
                    ("Security", "Authenticated mutations, CSRF protection, rate limits"), ("Quality", "pytest (1,100+ test functions inventoried), Playwright end-to-end specs")]),
    "architecture": arch("ScorPred data and model pipeline", [[
        ("01", "Ingest", "I fetch schedules, results, standings and team form. Each client retries failed requests, sets a timeout and reports missing data.", ["football-data", "ESPN", "nflverse", "requests"]),
        ("02", "Feature store", "I calculate recent form, rest, venue and team strength. I fit preprocessing steps on the training matches alone.", ["pandas", "SQLAlchemy", "SQLite"]),
        ("03", "Model", "I train the Random Forest on 4,540 matches and adjust its probability estimates on the next 1,528.", ["scikit-learn", "Calibration"]),
        ("04", "Validate", "I score the final 1,518 matches for accuracy, Brier score and log loss, then compare each forecast with bookmaker odds.", ["Backtesting", "Brier"], True),
        ("05", "Serve", "Flask returns game labels, supporting evidence and score ranges. I save each pick in one transaction and lock it at kickoff.", ["Flask", "REST", "CSRF"]),
        ("06", "Dashboard", "Users can filter by league and date, share a link to an analysis and review the record of pregame picks.", ["React", "TypeScript", "Tailwind"]),
    ]]) + timeline(),
    "screens": fig("pm-chart.webp", "Victor Wembanyama's last 20 games against a 30.5-point line and Memphis's defensive ranks against forwards", 1390, 715, "On the December 8, 2026 board, green bars mark games where Wembanyama scored at least 31 points. Red bars mark games below the line.")
               + fig("pm-lines.webp", "PropMadness odds, probability, recent results, matchup and arguments for each side", 1390, 1230, "Compare the sportsbook price with ScorPred's estimate, then check the last 10 games and the case for each side.")
               + '<div class="gallery wide-narrow">' + fig("pm-gamelog.webp", "PropMadness game log, season splits and head-to-head history", 1390, 980, "The game log puts recent meetings with this opponent alongside season splits.")
               + fig("pm-phone.webp", "PropMadness player view on a phone", 520, 1037, "Player analysis on mobile.") + "</div>",
    "challenges": ul(["<strong>Future data leaked into early tests.</strong> I rebuilt the rolling statistics using earlier games only and kept matches on the same date together. Accuracy fell once I fixed the leak.",
                      "<strong>The model missed draws.</strong> It assigned draws some probability but never ranked a draw first in the test period.",
                      "<strong>NBA estimates echoed the odds.</strong> My audit found that the original percentages ranked outcomes as well as sportsbook prices and had slightly lower accuracy. I built a second projection using only projected minutes, production per minute and an opponent adjustment. I fit a negative binomial distribution for each stat using earlier games to estimate the range of outcomes."]),
    "testing": "<p>On December 8, 2026, I counted <strong>1,120 pytest test functions</strong> in my working copy. This is a source inventory, not a passing-test count. I isolate the database and history, block live requests and disable background jobs during tests. <strong>11 Playwright specs</strong> cover navigation, layout, readiness and the prediction lifecycle. An earlier snapshot contained 907 pytest functions and the same number of browser specs.</p>",
    "results": f"<p>I tested the model on matches from {EVAL['windows']['test']['start']} through {EVAL['windows']['test']['end']}. The model report dates to October 16, 2026 and the market comparison to October 22.</p>"
               + results([(pct(EVAL["calibrated"]["accuracy"], 2), f"of 1,518 outcomes correct, compared with {pct(EVAL['baseline'], 2)} for the most common result"),
                          (f"{EVAL['calibrated']['brier_score']:.4f}", "Brier score, the mean squared probability error across home wins, draws and away wins. Lower is better.")])
               + "<p>The market assigned better probabilities in all five leagues, even in the Bundesliga, where both approaches predicted the same number of results correctly.</p>"
               + scorpred_charts()
               + '<div class="callout warn"><b>The simulation showed no reliable betting advantage.</b> A one-unit stake on each top pick at average early odds returned −3.9%. The 95% interval ranged from −9.2% to +1.4%, including both losses and gains.</div>',
    "limits": ul(["These historical results cover the soccer model alone. The dashboard rules and live performance need separate evaluation.",
                      "NFL scenarios are experimental and lack validated probabilities.",
                      "I have yet to show that the new NBA projection beats closing odds."]),
    "lessons": ul(["The baseline made the model look strong. Comparing it with the market changed my conclusion.",
                      "I now check each outcome separately. Overall accuracy hid the fact that the model never chose a draw.",
                      "A visible SKIP tells users when a feed failed and keeps gaps in the record easy to spot."]),
    "next": ul(["Retest on the current season, moving the training cutoff forward after each round.",
                      "Compare draw forecasts with a Poisson model that estimates each team's goal count.",
                      "Publish a notebook that reproduces the evaluation."]),
    "repo": "<p>I maintain ScorPred in a private GitHub repository. I can demonstrate the architecture and test results on request.</p>",
}

AWS = {
    "slug": "ano-web-studio", "name": "Ano Web Studio", "eyebrow": "Case study 02 · AI business automation",
    "lede": "I built a system that audits local business websites, creates redesigns and checks each sales pitch against the original site before an email goes out.",
    "desc": "I built Ano Web Studio with FastAPI and React. It audited 11,137 websites and generated 216 demo sites, with browser tests and AI review before outreach.",
    "tags": ["Python", "FastAPI", "SQLite", "React", "TypeScript", "Playwright", "Claude API", "Jinja2", "pytest"],
    "facts": [("Role", "Founder & sole engineer"), ("Type", "Production business tool"), ("Stack", "FastAPI · React · SQLite"), ("Repository", "Private")],
    "visual": rig(frame("aws-pipeline.webp", "Sales conversations and an email draft in Ano Web Studio using sample businesses", 1600, 1000)),
    "titles": {"screens": "Dashboard and demos", "results": "Production counts", "challenges": "Design decisions"},
    "overview": "<p>I run a web design studio. Before contacting a business, I want to show its owner a specific problem on the current site and a working example of how I would fix it.</p><p>I built a dashboard where I can follow a business from its first audit through design, review and replies. The system has generated <strong>216 distinct demo sites</strong>. Prospects receive a private link that expires.</p>",
    "problem": "<p>Researching a business and building a responsive demo by hand took hours. Automating the work introduced a more serious problem. Some early emails described issues I couldn't reproduce on the live website. I needed a way to check each claim before it reached an owner.</p>",
    "objectives": ul(["Match records from licensed public sources so the same business appears once.",
                      "Keep evidence for each finding and respect each site's crawling rules.",
                      "Use the business's own details to guide the design.",
                      "Require review before outreach and enforce limits on publishing, spending and email."]),
    "solution": "<p>I split the work into Python jobs. The auditor records what it found, the designer plans a page and Jinja2 renders the design. Playwright checks the result at phone and desktop sizes.</p><p>I replaced my manual review with a separate AI reviewer. It compares the demo with screenshots of the original site and flags claims it can't verify. Only confirmed findings can appear in an email. The sending code checks approval again just before delivery.</p><p>I use the React dashboard to inspect decisions and intervene at any stage. The backend checks permissions before publishing or sending and reserves budget before each paid API call.</p>",
    "stack": stack([("Backend", "Python 3.12, FastAPI, Pydantic, job queue and scheduler"), ("Database", "SQLite with write-ahead logging, 60+ tables and migrations"),
                    ("Frontend", "React, TypeScript, Vite, Tailwind CSS"), ("AI", "Claude API for design and review, labeled AI images"),
                    ("Sites", "Jinja2, responsive HTML and CSS"), ("Testing", "Playwright and pytest"),
                    ("Data", "Overture Maps and Virginia occupational license records"), ("Delivery", "SMTP email and private previews through Cloudflare Tunnel")]),
    "architecture": arch("How a business moves from discovery to outreach", [[
        ("01", "Discover", "I divide the region into map cells and match businesses from Overture Maps with state licensing records to remove duplicates.", ["Overture Maps", "Virginia DPOR"]),
        ("02", "Audit", "The crawler follows robots.txt and checks 19 rules, including HTTPS, mobile layout settings and tap-to-call links. It saves evidence with each finding.", ["PoliteFetcher", "19 rules"]),
        ("03", "Qualify", "The system ranks businesses by the problems it found and whether it can reach the owner.", ["Scoring", "Ranking"]),
        ("04", "Generate", "A model reads the existing site and proposes type, colors and layout. Jinja2 turns that plan and the business details into a responsive page.", ["Jinja2", "Claude"]),
    ], [
        ("05", "Browser tests", "Playwright opens each demo at two widths to catch broken links, missing images and content that spills off the screen.", ["Playwright", "Screenshots"]),
        ("06", "AI review", "The reviewer checks the audit claims and design against the original site. It can approve the demo or return specific fixes for an automatic rebuild.", ["Claude Sonnet", "Vision"], True),
        ("07", "Outreach", "The email writer uses confirmed findings and adds a private preview link. The sender checks approval and the daily limit.", ["SMTP", "Private links", "Daily cap"]),
        ("08", "Replies", "The system sorts incoming replies, drafts a response and alerts me on my phone.", ["Inbox", "Notifications"]),
    ]]) + funnel(),
    "screens": fig("aws-pipeline.webp", "Sales dashboard with conversation stages and a draft email", 1600, 1000, "I can read the draft alongside the conversation and its current stage. Both dashboard views use fictional businesses on .example domains to keep customer records private.")
               + fig("aws-leads.webp", "Lead list showing website audit scores and business status", 1600, 1000, "I use the findings behind each score to decide which businesses deserve a closer look.")
               + gallery(),
    "challenges": ul(["<strong>Design variety.</strong> Category templates made unrelated businesses look alike. I moved visual decisions into the design step. Copper Hall RVA's former bank building inspired copper tones and arch frames, while The Dive Shop uses deep blues and bubbles.",
                      "<strong>Review and delivery.</strong> I separated approval from sending so the email code can block a failed demo even if an earlier step drafted a message.",
                      "<strong>Limited memory.</strong> Audits and builds share one laptop. I made the queue account for available memory and added a watchdog to restart services in order."]),
    "testing": "<p>I use local test websites so the suite can run offline. I counted <strong>518 pytest test functions</strong> covering permissions, approval checks, budgets, email wording, allowed hosts, both review outcomes and site rendering. Each generated demo also goes through Playwright before AI review.</p>",
    "results": results([("11,207", "businesses found across 71 cities and 13 categories"), ("11,137", "businesses audited across 11,603 audit runs"),
                        ("19,976", "findings with evidence across 19 rules"), ("5,157", "businesses the scoring system marked as qualified"),
                        ("216", "distinct demos across 441 versions"), ("191", "automatic rebuilds recorded after review")])
               + '<p class="source">I checked these counts against the production database on December 8, 2026.</p>'
               + '<div class="callout ok"><b>Only 11 of 182 reviewed demos passed on the first try.</b> Across 314 reviews, the model issued 21 approvals and 293 requests for changes. A demo can go through several reviews. The reviews cost $3.18 in total, about one cent each.</div>',
    "limits": ul(["The data covers the Richmond, Virginia region. A qualified lead meets my scoring criteria. The owner may have no interest in buying a website.",
                  "The reviewer can miss defects or misread a screenshot. I exclude findings it marks as uncertain from outreach.",
                  "These counts measure work completed. I don't yet have enough conversion data to judge the effect on sales."]),
    "lessons": ul(["Saving the evidence behind an audit made it possible to trace a bad email claim back to its source.",
                   "I can change how the model judges a design while keeping rendering, spending limits and send approval in code."]),
    "next": ul(["Compare reply rates across design choices and use the results to guide future demos.",
                "Extend discovery beyond Richmond.",
                "Make the reviewer available to other site generators."]),
    "repo": "<p>I keep the repository private because it contains customer records and business logic. I can walk through the code and architecture in an interview.</p>",
}

CONTENT = {
    "slug": "content-studio", "name": "Ano Content Studio", "eyebrow": "Case study 03 · Video intelligence",
    "lede": "I built a local video editor that finds moments in long recordings and reframes them for phones. Basketball footage led me to build Film Room, a second tool that follows players and the ball.",
    "desc": "I built Ano Content Studio for local transcription, vertical framing and captioned video, then measured Film Room's player and ball detection on hand-labeled basketball footage.",
    "tags": ["Python", "YOLO11", "ByteTrack", "PyTorch", "OpenCV", "faster-whisper", "Ollama", "Qwen-VL", "FFmpeg", "pytest"],
    "facts": [("Role", "Sole engineer"), ("Type", "Independent project"), ("Runs on", "Laptop CPU · RTX 2060 for Film Room"), ("Repository", "Private")],
    "visual": cv_showcase(),
    "wide_visual": True,
    "titles": {"screens": "Computer vision on real footage"},
    "overview": "<p>Give Content Studio a video URL and a time range. It transcribes the dialogue, ranks possible highlights and renders vertical clips with captions and cuts timed to music. I run the entire process locally without paid APIs.</p><p>I split <strong>Film Room</strong> into its own project to study basketball possessions. It follows players, groups them by jersey color, tracks the ball and reads the scoreboard. It can draw arrows, spotlights and shaded areas over a play for review.</p>",
    "problem": "<p>A vertical crop can keep the ball in view and still cut out the player receiving a pass. I needed a way to decide when to follow one person and when to keep the entire court in frame.</p>",
    "objectives": ul(["Find candidate highlights from a transcript with word-level timestamps.",
                      "Choose a 9:16 crop for each shot and preserve the full view when the action spreads out.",
                      "Flag broken renders and keep clips with unclear publication rights in draft."]),
    "solution": "<p>I split the Python command-line tool into workers for speech, ranking, framing, music and rendering. A local Qwen model ranks transcript excerpts. If Ollama goes offline, I rank them by how much speech they contain.</p><p>For basketball, I classify a shot as <strong>wide</strong> when hardwood covers more than 28% of the frame and nobody is close to the camera. I skip those shots on the first pass. If I need one, I fit the full 16:9 picture over a blurred vertical background.</p><p><strong>Film Room</strong> caches each processing stage so I can rerun tracking without repeating detection. After identifying camera cuts, I use YOLO11s to find players, ByteTrack to follow them and k-means to group jersey colors. I combine orange color cues with RF-DETR-S detections to follow the ball.</p><p>I label each ball position as <em>detected</em> when observed, <em>interpolated</em> when estimated between observations or <em>unknown</em> when evidence runs out. A local Qwen vision model reads the scoreboard and clock. For yes/no checks, I ask the question both ways and accept only consistent answers.</p>",
    "stack": stack([("Language", "Python 3.12"), ("Speech", "faster-whisper (local)"), ("Language model", "Qwen via Ollama (local)"),
                    ("Vision", "OpenCV Haar cascades, HOG people detector, frame differencing"), ("Audio", "NumPy spectral-flux onsets, autocorrelation tempo"),
                    ("Detection & tracking", "YOLO11s (Ultralytics), ByteTrack (supervision), RF-DETR-S ball assist, PyTorch"),
                    ("Vision-language", "qwen3-vl:2b via Ollama (local)"), ("Media", "FFmpeg, PyAV, yt-dlp, ffprobe"), ("Quality", "pytest, 677 offline tests (Film Room)")]),
    "architecture": arch("Content Studio processing pipeline", [[
        ("01", "Source", "I download just the requested section and record the source permission as own, campaign, allowed or unknown.", ["yt-dlp", "Permissions"]),
        ("02", "Transcribe", "On my laptop CPU, faster-whisper takes about 7 to 8 minutes to timestamp 8 minutes of audio.", ["faster-whisper"]),
        ("03", "Find moments", "Qwen ranks candidate moments from the transcript. Speech density provides a fallback when the model is unavailable.", ["Ollama", "Qwen", "Fallback"]),
        ("04", "Shot analysis", "I sample two frames per shot at 640 × 360 and measure floor coverage, team colors and motion. I center the crop on the largest face, then the tallest person, then the center of motion, using the median of the samples.", ["OpenCV", "Haar", "HOG"]),
        ("05", "Render", "I estimate the beat from changes in the audio spectrum. FFmpeg aligns cuts to the beat and adds a title and word-by-word captions.", ["FFmpeg", "Beat tracking"]),
        ("06", "Quality check", "I check dimensions, codec, sound level, black frames and duration. A failed check blocks the render from passing review.", ["ffprobe", "blackdetect", "volumedetect"], True),
    ]]),
    "screens": filmroom_player() + bench_table()
               + '<p class="source">I used a licensed Pexels clip for the public demo and separate NBA footage for the benchmark. I keep annotated plays, narrated drafts and captioned highlights from the broadcasts private because I lack publication rights.</p>',
    "challenges": ul(["<strong>The ball disappears behind players.</strong> I accept a new detection only if the ball could have traveled that far since its last known position.",
                      "<strong>The sideline is ambiguous.</strong> Filtering out spectators also removed players at the edge of the court. Widening the boundary admitted more coaches than players, so I kept the stricter rule and recorded the misses.",
                      "<strong>The laptop limits throughput.</strong> I analyze small copies of frames and transcribe only the selected section. When Windows blocked a new speech library installation, I isolated transcription in a worker using an approved environment."]),
    "testing": "<p>Content Studio saves a quality report beside each render and leaves publication to a person. It has no unit tests yet.</p><p>For Film Room, I labeled 243 player examples across 27 NBA frames and held back a subset for evaluation. I also ran offline tests for storage, job transitions, detection, events and review. <strong>677 tests passed and one was skipped.</strong></p>",
    "results": ul([f"<strong>Framing.</strong> Content Studio flagged {sum(r['wide'] for v in SHOTS.values() for r in v)} of {sum(len(v) for v in SHOTS.values())} shots across two broadcasts as wide. This count shows how often the rule applied. Crop quality still needs human review.",
                   "<strong>Player detection.</strong> Film Room improved F1 from 0.69 to 0.82. F1 balances how many detections were correct with how many labeled players the system found.",
                   "<strong>Ball detection.</strong> The share of visible balls found rose from 48% to 76%. Every reported detection was correct on this small benchmark.",
                   "<strong>Speed.</strong> YOLO11s and ByteTrack processed 24.4 frames per second at 1080p on an RTX 2060. This measures detection and tracking alone."]),
    "limits": ul(["Content Studio can lose faces at sharp angles. I have no audience data to validate the model's highlight rankings.",
                      "Film Room met three of six targets. Player precision, player recall and camera-cut F1 fell short. It cannot yet map positions to court coordinates or identify individual players by name.",
                      "The automated analyst drafted a breakdown for 2 of 10 possessions in one evaluation and none in an unseen game."]),
    "lessons": ul(["A wider court boundary recovered a few players at the cost of more false detections. I need to measure both effects whenever I change the filter.",
                      "A missing ball position is useful information. It tells a reviewer where the tracker lost the play.",
                      "Recording permission at import lets me keep unlicensed footage out of public examples."]),
    "next": ul(["Add unit tests for crop selection and render checks.",
                      "Test whether Film Room's player tracks improve framing over the current face and person detectors.",
                      "Use court landmarks to map player positions onto a diagram."]),
    "repo": "<p>I keep both repositories private and can walk through the code on request.</p>",
}

DESKTOP = {
    "slug": "ano-desktop", "name": "Ano Desktop", "eyebrow": "Case study 04 · Desktop AI assistant",
    "lede": "I built a Windows assistant that runs everyday chat locally, asks before running a proposed fix and lets me stop a task while the model is still thinking.",
    "desc": "I built Ano Desktop in Python and QML with local Ollama models, persistent memory, tool permissions and spending limits for optional OpenAI and Claude calls.",
    "tags": ["Python", "PySide6", "QML", "Ollama", "OpenAI API", "Claude API", "SQLite", "pytest"],
    "facts": [("Role", "Sole engineer"), ("Type", "Independent project"), ("Platform", "Windows desktop"), ("Repository", "Private")],
    "visual": '<div class="rig"><div class="pair">' + img("desk-chat.webp", "Scripted chat about a calendar entry and a stopped Windows service", 380, 560, eager=True)
              + img("desk-fix.webp", "Ano Desktop asking for approval to run a proposed service restart", 680, 800, eager=True) + "</div></div>",
    "titles": {"screens": "A restart request", "challenges": "Design decisions", "results": "What I use today"},
    "overview": "<p>I use Ano Desktop on my Windows laptop. It can answer questions, remember context between sessions, open apps, read files, browse and draft documents. Ollama runs ordinary conversations locally.</p><p>The service restart below shows the decision I wanted to keep in my hands. I can read the proposed command and decide whether to run it. Afterward, the assistant reports what the tool could verify.</p>",
    "problem": "<p>A local model can take minutes to answer on my laptop. If I press Stop while it works, a late reply might still contain a request to change something on my computer. I needed cancellation to reach the code that runs tools.</p>",
    "objectives": ul(["Keep everyday chat local and avoid per-message API fees.",
                      "Check permissions before tools act and keep a record of what happened.",
                      "Recall relevant facts across sessions.",
                      "Require an explicit choice and a spending limit for paid models."]),
    "solution": "<p>I built the interface in PySide6 and QML. Behind it, a router sends simple commands directly to Python handlers. It selects a small Qwen model for chat, a local model for tool use and a vision model for screenshots.</p><p>I keep prompts short by including only relevant tools and saved context. The model can request another tool through <code>find_tool</code>. The application checks permissions before execution and discards late tool requests after I stop a task.</p><p>I can choose a paid provider in settings or type <code>paid:</code> before a request. The app enforces limits per call, per task, per day and overall. A local ledger records spending, and Windows Credential Manager stores the API keys.</p>",
    "stack": stack([("Interface", "PySide6 and 8 QML files"), ("Local models", "Ollama, Qwen and a vision model"), ("Paid models", "OpenAI and Claude APIs, by request"),
                    ("Storage", "SQLite and local memory"), ("Controls", "Windows Credential Manager, tool permissions and spending ledger"), ("Testing", "pytest and offscreen UI tests")]),
    "architecture": arch("How Ano Desktop handles a request", [[
        ("01", "Desktop UI", "Stop and Pause interrupt the wait for a model. The app discards any tool calls that arrive late.", ["PySide6", "QML"]),
        ("02", "Routing", "A built-in command runs directly. Other requests go to the local model best suited to chat, tools or screenshots.", ["Python", "Ollama"]),
        ("03", "Memory", "The app looks up relevant saved facts and adds recent conversation context to the request.", ["SQLite", "Recall"]),
        ("04", "Tools", "The app checks permission for the selected action and records what the tool did.", ["Tool registry", "Permissions"], True),
        ("05", "Paid models", "If I choose a paid provider, the app checks all four spending limits and logs the cost.", ["OpenAI", "Claude", "Budget"]),
    ]]) + router(),
    "screens": '<div class="desk-stage reveal" data-tilt><div class="rig">'
               + '<figure class="d1">' + img("desk-chat.webp", "Sample chat proposing a restart for a stopped service", 380, 560) + "<figcaption>1 · Review the proposed fix</figcaption></figure>"
               + '<figure class="d2">' + desk_video() + "<figcaption>2 · Check the command and choose Run fix</figcaption></figure>"
               + '<figure class="d3">' + img("desk-result.webp", "The test runner reports the Example service as running", 380, 560) + "<figcaption>3 · Read the test result</figcaption></figure>"
               + "</div></div>"
               + '<p class="source">I recorded the real QML interface and approval dialog offscreen with empty temporary memory. I scripted the messages and used a test runner to return the running status. No live model or service restart was involved.</p>'
               + fig("desk-settings.webp", "Settings showing local, Claude and OpenAI providers, model choices and prices", 1100, 894,
                     "I can compare prices before choosing a paid provider. The masked key is a test value."),
    "challenges": ul(["<strong>Slow responses.</strong> I give each model call a time limit. Direct commands skip the model entirely, and smaller prompts reduce the work for my laptop's CPU.",
                      "<strong>Uncertain outcomes.</strong> I restrict system changes to items the assistant manages. If a tool can't verify the result, the assistant says so.",
                      "<strong>Unexpected costs.</strong> I removed automatic fallback to paid models. A slow local response can't trigger an API charge on its own."]),
    "testing": "<p>I counted <strong>1,777 pytest test functions</strong> in the source. They cover request routing, tool permissions, spending limits, memory, cancellation and interface behavior. The scripted walkthrough illustrates the approval flow. Measuring how often a live model picks the right tool is still on my list.</p>",
    "results": '<p>These are the features I use on my own machine and the additions I have planned.</p><ul class="status-list">'
               + "".join(f'<li><span class="pill done">Done</span><span>{t}</span></li>' for t in [
                   "Windows app with optional launch at sign-in", "Local chat, tool use and screenshot analysis through Ollama",
                   "Tool selection and permission checks for each task", "Local memory across sessions",
                   "Optional OpenAI and Claude calls with spending caps", "API key storage in Windows Credential Manager"])
               + "".join(f'<li><span class="pill plan">Planned</span><span>{t}</span></li>' for t in [
                   "GPU support for faster local responses", "A plugin interface for third-party tools"]) + "</ul>",
    "limits": ul(["On a CPU alone, complex requests can take minutes. Hardware also limits which models I can run.",
                  "I use the app on Windows and haven't packaged it for other users yet."]),
    "lessons": ul(["For a command Python already understands, the fastest route is to skip the model.",
                   "I learned to distinguish what I authorized from what a tool could confirm. Approving a restart alone tells me nothing about whether the service came back online."]),
    "next": ul(["Build a set of tasks with known correct tool choices to measure accuracy.", "Compare response times on CPU and GPU.", "Create a signed installer and a first-run setup for Windows."]),
    "repo": "<p>I keep the repository private because it includes personal data and integrations. I can demonstrate the routing and permission checks on request.</p>",
}

PROJECTS = [SCORPRED, AWS, CONTENT, DESKTOP]

# ================================================================== SKILLS (where each was actually used)
P_NAMES = {"scorpred": "ScorPred", "ano-web-studio": "Ano Web Studio", "content-studio": "Content Studio", "ano-desktop": "Ano Desktop",
           "portfolio": "This portfolio", "coursework": "University coursework", "learning": "Currently learning"}
ALL4 = ["scorpred", "ano-web-studio", "content-studio", "ano-desktop"]
SKILLS = [
    ("Languages", [("Python", "python", "", "projects", ALL4), ("TypeScript", "typescript", "", "projects", ["scorpred", "ano-web-studio"]),
                   ("JavaScript", "javascript", "", "projects", ["ano-web-studio", "portfolio"]), ("SQL", None, "SQL", "projects", ["scorpred", "ano-web-studio", "ano-desktop"]),
                   ("HTML & CSS", "html5", "", "projects", ["ano-web-studio", "portfolio"]), ("Java", None, "J", "coursework", ["coursework"])]),
    ("Backend & data", [("FastAPI", "fastapi", "", "projects", ["ano-web-studio"]), ("Flask", "flask", "", "projects", ["scorpred"]),
                        ("SQLAlchemy", "sqlalchemy", "", "projects", ["scorpred"]), ("SQLite", "sqlite", "", "projects", ["scorpred", "ano-web-studio", "ano-desktop"]),
                        ("pandas", "pandas", "", "projects", ["scorpred"]), ("NumPy", "numpy", "", "projects", ["content-studio", "scorpred"]),
                        ("PostgreSQL", "postgresql", "", "coursework", ["coursework"]), ("MySQL", "mysql", "", "coursework", ["coursework"]),
                        ("MongoDB", "mongodb", "", "learning", ["learning"])]),
    ("Frontend & UI", [("React", "react", "", "projects", ["scorpred", "ano-web-studio"]), ("Vite", "vite", "", "projects", ["scorpred", "ano-web-studio"]),
                       ("Tailwind CSS", "tailwindcss", "", "projects", ["scorpred", "ano-web-studio"]), ("Jinja", "jinja", "", "projects", ["ano-web-studio"]),
                       ("Qt · PySide6 / QML", "qt", "", "projects", ["ano-desktop"]), ("Next.js", "nextdotjs", "", "coursework", ["coursework"])]),
    ("AI & machine learning", [("Claude API", "claude", "", "projects", ["ano-web-studio", "ano-desktop"]), ("OpenAI API", "openai", "", "projects", ["ano-desktop"]),
                               ("Ollama · local LLMs", "ollama", "", "projects", ["content-studio", "ano-desktop"]), ("scikit-learn", "scikitlearn", "", "projects", ["scorpred"]),
                               ("OpenCV", "opencv", "", "projects", ["content-studio"]), ("faster-whisper", None, "FW", "projects", ["content-studio"])]),
    ("Testing & tooling", [("pytest", "pytest", "", "projects", ["scorpred", "ano-web-studio", "ano-desktop"]), ("Playwright", None, "PW", "projects", ["scorpred", "ano-web-studio", "portfolio"]),
                           ("Git", "git", "", "projects", ALL4), ("GitHub", "github", "", "projects", ALL4), ("FFmpeg", "ffmpeg", "", "projects", ["content-studio"])]),
]


def skills_html() -> str:
    groups = []
    for title, items in SKILLS:
        btns = "".join(
            f'<button type="button" class="skill" data-level="{lvl}" data-projects="{" ".join(ps)}" aria-pressed="false" aria-controls="skill-panel" aria-label="{html.escape(name)} ({lvl})" style="{brand_vars(slug)}">'
            f'{logo(slug, mono)}<span>{name}</span><i class="lvl" aria-hidden="true"></i></button>'
            for name, slug, mono, lvl, ps in items)
        groups.append(f'<div class="sgroup reveal"><h3>{title}</h3><div class="sgrid">{btns}</div></div>')
    filt = (f'<div class="seg" role="group" aria-label="Show skills used in">'
            + "".join(f'<button type="button" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}</button>'
                      for k, t in [("all", "All")] + [(s, P_NAMES[s]) for s in ALL4]) + "</div>")
    names = json.dumps(P_NAMES)
    return (f'<div class="skill-bar">{filt}<span class="legend" style="margin:0"><span><i></i>Used in projects</span>'
            f'<span class="c"><i></i>Coursework</span><span class="l"><i></i>Learning</span></span></div>'
            f'<div class="skill-groups" data-skills data-names={attr(json.loads(names))}>{"".join(groups)}</div>'
            f'<div class="skill-panel" id="skill-panel" aria-live="polite"><span class="hint">Select a skill for project links.</span></div>')


CERTS = [  # (title, issuer, date, logo slug, verification URL or None). URLs checked 2026-12-08 from the owner's LinkedIn; Google link there is broken, Udemy not listed.
    ("Building AI Agents with MongoDB", "MongoDB", "November 2026", "mongodb", "https://www.credly.com/badges/25d0b6ff-bffe-4183-be6e-115e23138824"),
    ("Claude Academy: Claude Code 101", "Anthropic", "November 2026", "anthropic", "https://academy.claude.com/verify/994fd79e9e37e29d3a4c167683860779"),
    ("Introduction to Generative AI", "Google Cloud Skills Boost", "November 2026", "googlecloud", None),
    ("Complete 2026 Python Bootcamp", "Udemy", "", "udemy", None),
]


def creds_html() -> str:
    out = []
    for t, iss, date, slug, url in CERTS:
        tail = (f'<a class="verify" href="{url}" rel="noopener">Verify credential {ic("ext")}</a>' if url else '<span class="done">Completed</span>')
        out.append(f'<div class="cred reveal" style="{brand_vars(slug)}"><span class="logo">{logo(slug)}</span>'
                   f'<div><h3>{t}</h3><p>{iss}{" · " + date if date else ""}</p></div>{tail}</div>')
    return "".join(out)


# ================================================================== HOME
def tile_visual(slug: str) -> str:
    if slug == "scorpred":
        return img("pm-card.webp", "ScorPred points chart for Victor Wembanyama across 20 games", 1079, 592, eager=True)
    if slug == "ano-web-studio":
        return img("aws-leads.webp", "Website audit dashboard with sample lead data", 1600, 1000)
    if slug == "content-studio":
        return '<img src="/assets/media/fr-cv-poster.jpg" loading="lazy" alt="Players tracked on a basketball court" width="960" height="540">'
    return (img("desk-chat.webp", "Ano Desktop answering a calendar question", 380, 560)
            + img("desk-fix.webp", "Confirmation before running a fix", 680, 800))


SUMMARIES = {
    "scorpred": "I built a sports forecasting dashboard with Flask and React. On 1,518 soccer matches held out of training, my model predicted 52.0% of results correctly, compared with 54.2% for bookmaker favorites.",
    "ano-web-studio": "I automated website audits and used the findings to generate redesigns for local businesses. The system audited 11,137 sites and produced 216 demos for human review.",
    "content-studio": "My video editor follows the action when cropping footage for phones. In a separate tracking tool, Film Room, I raised the player detection F1 score from 0.69 to 0.82 on 27 hand-labeled NBA frames.",
    "ano-desktop": "I built a Windows assistant that runs locally by default. Before it applies a fix, it shows me the command and waits for approval. I inventoried 1,777 pytest test functions covering permissions, memory, spending limits and task cancellation.",
}


def project_entry(p: dict) -> str:
    slug = p["slug"]
    category = p["eyebrow"].split("·")[1].strip()
    return f"""<article class="project {slug}">
  <a class="study-link" href="/{slug}/" aria-labeledby="project-{slug} action-{slug}">
    <div class="project-art">{tile_visual(slug)}</div>
    <div class="project-copy">
      <div class="project-type">{pmark(slug, 26)}<span>{category}</span></div>
      <h3 id="project-{slug}">{p['name']}</h3>
      <p>{SUMMARIES[slug]}</p>
      {tags(p['tags'][:5])}
      <span class="read-link" id="action-{slug}">Read case study {ARROW_SVG}</span>
    </div>
  </a>
</article>"""


def home() -> str:
    entries = [project_entry(project) for project in PROJECTS]
    film = f"""<details class="film-study">
    <summary>{ic('play')}Compare the original clip with Film Room tracking</summary>
    <figure class="film">
      <div class="film-bar">
        <span>Film Room</span>
        <div class="modes" role="group" aria-label="Video view">
          <button type="button" aria-pressed="false" data-view="raw">Original</button>
          <button type="button" aria-pressed="true" data-view="cv">Tracking</button>
        </div>
      </div>
      <video aria-label="Basketball footage with player IDs and ball tracking" controls playsinline muted preload="none" src="/assets/media/fr-cv.mp4" poster="/assets/media/fr-cv-poster.jpg"></video>
      <figcaption><span>Demo footage. Numbers mark tracks, so one player can have several IDs.</span><a href="/content-studio/">How tracking works {ARROW_SVG}</a></figcaption>
    </figure>
  </details>"""
    samples = SHOTS["shotfeat_src7"]
    indices = [0, next(i for i,r in enumerate(samples) if not r["wide"] and abs(r["tx"]-.5) > .17), next(i for i,r in enumerate(samples) if r["wide"])]
    def frame_case(i):
        r = samples[i]
        return f'<button type="button" class="frame-case" data-frame-case="{i+1}" data-tx="{r["tx"]}" data-floor="{r["floor"]}" data-person="{r["person"]}" data-wide="{str(r["wide"]).lower()}" aria-pressed="{str(i == indices[0]).lower()}">Shot {i+1:03d} <span>{"Wide" if r["wide"] else "Crop candidate"}</span></button>'
    frame_cases = "".join(frame_case(i) for i in indices)
    body = f"""
<section class="signature-hero" aria-labelledby="name">
  <div class="wrap identity signature-layout">
    <div class="hero-copy">
      <div class="identity-note">
        <div class="portrait-mini"><img src="/assets/img/ano-portrait.webp?v=1225" alt="Portrait of Anotida Hondonga in a black suit" width="911" height="1417" fetchpriority="high" decoding="async" class="portrait"></div>
        <div><p class="identity-index">ANOTIDA / ENGINEERING</p><p class="identity-detail">Virginia, US <span>·</span> B.S. IT, March 2027 expected</p></div>
      </div>
      <div class="nameplate">
        <h1 id="name">Anotida <em>Hondonga.</em></h1>
        <p class="role">Software Engineer <span>&amp;</span> Applied AI Developer</p>
      </div>
      <p class="bio">I build systems that turn raw data into decisions. My work spans computer vision, sports analytics and software that automates real-world workflows.</p>
      <div class="availability">Open to engineering roles after graduation</div>
      <div class="hero-actions">
        <a class="hero-main" href="#projects">Explore my work {ic("arrow")}</a>
        <a class="hero-secondary" href="{RESUME}" download>Download r&eacute;sum&eacute; {ic("download")}</a>
      </div>
      <div class="social">
      <a href="{GITHUB}" rel="me">{ic("github")}GitHub</a>
      <a href="{LINKEDIN}" rel="me">{ic("linkedin")}LinkedIn</a>
      <a href="mailto:{EMAIL}">{ic("mail")}Email</a>
      </div>
    </div>
    <div class="hero-visual evidence-deck" aria-label="Featured engineering projects">
      <article class="signal-card">
        <div class="signal-bar"><span><i></i> FILM ROOM / EVIDENCE VIEW</span><div class="signal-mode-switch" role="group" aria-label="Compare source and project outputs"><button type="button" data-evidence-mode="raw" aria-pressed="false">Original</button><button type="button" data-evidence-mode="tracked" aria-pressed="true">Tracked</button><button type="button" data-evidence-mode="vertical" aria-pressed="false">Vertical</button></div></div>
        <a href="/content-studio/" class="signal-image" aria-label="Explore the Film Room and Content Studio case study">
          <img class="evidence-frame" src="/assets/media/fr-cv-poster.jpg" alt="Film Room output with detected basketball players and track IDs" width="960" height="540" fetchpriority="high" decoding="async">
          <span class="signal-corner" data-evidence-label aria-hidden="true">PEXELS / TRACKED OUTPUT</span>
        </a>
        <p class="signal-status" data-evidence-status role="status"></p>
        <div class="signal-caption">
          <div><p class="signal-kicker">SEPARATE NBA PILOT / PLAYER F1</p><strong>0.69 <span>→</span> 0.82</strong><p>27 frames, 243 player labels (dev + held-out pooled). F1 balances precision and recall.</p></div>
          <a href="/content-studio/" aria-label="Read Film Room case study" class="signal-link">{ic("arrow")}</a>
        </div>
      </article>
      <div class="signal-subs">
        <a href="/scorpred/" class="signal-sub"><span>02 / SCORPRED</span><b>1,518</b><small>Held-out soccer matches</small>{ic("arrow")}</a>
        <a href="/ano-web-studio/" class="signal-sub"><span>03 / WEB STUDIO</span><b>11,137</b><small>Websites audited</small>{ic("arrow")}</a>
      </div>
      <details class="signal-preview">
        <summary>{ic("play")}Watch the workflow <span>9 SEC / SILENT</span></summary>
        <video controls muted playsinline preload="none" width="960" height="540" poster="/assets/media/fr-cv-poster.jpg" src="/assets/media/signature-workflow-preview.mp4?v=1225e" aria-label="Nine-second original, tracked and vertical reframing comparison"></video>
        <p>Same licensed Pexels sample, original input, actual Film Room tracking and Content Studio reframe. Silent comparison edited with FFmpeg; no new footage or simulated tracking.</p>
      </details>
      <p class="signal-foot">Pexels demo output; no accuracy claimed for this clip. Separate pilot metrics, Dec. 2026.</p>
    </div>
  </div>
</section>
<div class="wrap folio">
  <div class="journal">
    <section id="projects" aria-labelledby="h-proj">
      <div class="section-intro"><p class="eyebrow">01 / SELECTED PROJECTS</p><h2 id="h-proj" class="project-heading">Built, tested, shipped.</h2><p>Explore the architecture, tradeoffs and measured results behind my work.</p></div>
      <div class="project-grid">
      {entries[0]}
      {entries[1]}
      {entries[2]}
      {entries[3]}
      </div>
      {film}
    </section>

    <section id="achievements" aria-labeledby="h-ach">
      <h2 id="h-ach">Project metrics</h2>
      <p class="note">I checked these counts against the Ano Web Studio database and project test suites on December 8, 2026.</p>
      <dl class="figures">
        <div><dt>11,207</dt><dd>Businesses found across 71 cities</dd></div>
        <div><dt>11,137</dt><dd>Websites audited against 19 rules</dd></div>
        <div><dt>216</dt><dd>Distinct demo sites with 441 versions in total</dd></div>
        <div><dt>4,000+</dt><dd>Test functions inventoried and Film Room tests run, combined</dd></div>
      </dl>
      <p class="note">Of the businesses Ano Web Studio found, 5,157 met my lead criteria. The system ran 314 AI design reviews across 182 demos and rebuilt sites automatically 191 times.</p>
    </section>

    <section id="engineering" aria-labelledby="h-engineering">
      <div class="section-intro"><p class="eyebrow">02 / INTERACTIVE ENGINEERING NOTE</p><h2 id="h-engineering">How the frame follows the play.</h2><p>Inspect three recorded shot-feature entries from Content Studio. The diagram shows crop geometry, not a reconstructed player position or actual match frame.</p></div>
      <div class="pipeline frame-lab">
        <div class="pipeline-visual">
          <div class="pipeline-fallback frame-schematic">
            <svg viewBox="0 0 640 360" role="img" aria-label="Landscape source and vertical crop geometry">
              <rect x="1" y="1" width="638" height="358" rx="2" fill="#101d37" stroke="#7899e0"/>
              <g stroke="#5876b4" fill="none" opacity=".7"><path d="M320 1v358"/><circle cx="320" cy="180" r="54"/><rect x="1" y="105" width="112" height="150"/><rect x="527" y="105" width="112" height="150"/><path d="M113 125a56 56 0 0 1 0 110M527 125a56 56 0 0 0 0 110"/></g>
              <rect class="frame-crop" x="222" y="2" width="202.5" height="356" fill="#85aaff" fill-opacity=".14" stroke="#a0c1ff" stroke-width="3"/>
              <path class="frame-axis" d="M323.2 16V344" stroke="#ff9b9c" stroke-dasharray="4 5" stroke-width="2"/>
              <text x="16" y="25" fill="#d7e6ff" font-size="12" font-family="monospace">16:9 SOURCE / GEOMETRY</text>
              <text x="16" y="339" fill="#d7e6ff" font-size="12" font-family="monospace">ILLUSTRATIVE COURT</text>
            </svg>
          </div>
          <div class="pipeline-webgl" data-pipeline-stage hidden aria-hidden="true"></div>
        </div>
        <div class="pipeline-copy">
          <p class="frame-label">RECORDED SHOT FEATURES</p>
          <div class="frame-cases" role="group" aria-label="Select a recorded shot feature">{frame_cases}</div>
          <dl class="frame-readout">
            <div><dt>Target center</dt><dd data-frame-center>50.5%</dd></div><div><dt>Hardwood area</dt><dd data-frame-floor>11.1%</dd></div>
            <div><dt>Framing decision</dt><dd data-frame-decision>Vertical crop</dd></div>
          </dl>
          <button type="button" class="pipeline-toggle" data-load-pipeline>Explore geometry in 3D {ic("arrow")}</button>
          <p class="pipeline-status" data-pipeline-status role="status"></p>
          <p class="pipeline-credit">Recorded scalar features, original schematic; no player coordinates implied. <a href="/content-studio/#architecture">Read case study</a>.</p>
        </div>
      </div>
    </section>
    <section id="skills" aria-labelledby="h-skills">
      <h2 id="h-skills">Technical skills</h2>
      <p class="note">Filter by project or select a technology to see where I used it.</p>
      {skills_html()}
    </section>

    <section id="credentials" aria-labeledby="h-cred">
      <h2 id="h-cred">Courses &amp; credentials</h2>
      <div class="creds">{creds_html()}</div>
      <p class="note">I’m currently studying cloud fundamentals with AWS and Azure.</p>
    </section>

    <section id="about" aria-labeledby="h-about">
      <h2 id="h-about">About me</h2>
      <div class="prose">
        <p>I study Information Technology at Strayer University. Running Ano Web Studio taught me how much work happens before a customer sees a website. I built tools to find businesses, audit their sites and turn those findings into design previews.</p>
        <p>As a soccer midfielder, I’m interested in the decisions that happen before a shot. ScorPred lets me test predictions against match data. Film Room lets me study movement on video.</p>
        <p>I’m looking for a software engineering role where I can build reliable backend services and test how well AI features work for real users.</p>
      </div>
      <dl class="background">
        <div><dt>Education</dt><dd>B.S. Information Technology, Strayer University<br>Expected March 2027</dd></div>
        <div><dt>Focus</dt><dd>Backend systems, automation and applied AI</dd></div>
        <div><dt>Location</dt><dd>United States. Open to remote work, hybrid roles or relocation.</dd></div>
      </dl>
    </section>

    <section id="contact" aria-labeledby="h-contact">
      <h2 id="h-contact">Get in touch</h2>
      <p>I’m open to software engineering and AI engineering roles, internships, research collaborations and graduate programs. Email is the fastest way to reach me.</p>
      <a class="email" href="mailto:{EMAIL}">{EMAIL} {ic("arrow")}</a>
      <div class="resources">
        <a href="{LINKEDIN}" rel="me">LinkedIn {ic("ext")}</a>
        <a href="{GITHUB}" rel="me">GitHub {ic("ext")}</a>
        <a href="{BUSINESS}">Ano Web Studio {ic("ext")}</a>
        <a href="{RESUME}" download>Résumé (PDF) {ic("download")}</a>
      </div>
    </section>
  </div>
</div>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {**PERSON},
        {"@type": "ProfilePage", "url": f"{SITE}/", "name": f"{NAME}, Portfolio", "mainEntity": {"@type": "Person", "name": NAME}},
        *[{"@type": "CreativeWork", "name": p["name"], "url": f"{SITE}/{p['slug']}/", "description": p["desc"],
           "author": {"@type": "Person", "name": NAME}} for p in PROJECTS]]}
    return page(path="/", title=f"{NAME} · Software Engineer & Applied AI Developer",
                description="Portfolio of Anotida Hondonga: software engineering and AI systems projects with real architecture, testing and measured results.",
                body=body.replace("aria-labeledby", "aria-labelledby"), jsonld=ld)


def main() -> None:
    (OUT / "index.html").write_text(home(), encoding="utf-8")
    for i, p in enumerate(PROJECTS):
        d = OUT / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(case_study(p, PROJECTS[i - 1], PROJECTS[(i + 1) % len(PROJECTS)]), encoding="utf-8")
    print("built", 1 + len(PROJECTS), "pages")


if __name__ == "__main__":
    main()

"""Builds the static portfolio site in /portfolio-site (served at portfolio.anowebstudio.com) from the content below (shared header, footer and metadata).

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
SITE = "https://portfolio.anowebstudio.com"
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
    if f is None:  # Content Studio: animated particle mesh drawn by face-mesh.js (branding, not face recognition)
        return (f'<canvas class="pmark pm-face{" " + cls if cls else ""}" data-face-mesh width="{size}" height="{size}" '
                f'aria-hidden="true" title="Ano Content Studio mark: an animated mesh, not face recognition"></canvas>')
    return f'<img class="pmark{" " + cls if cls else ""}" src="/assets/brand/{f}" alt="" width="{size}" height="{size}" decoding="async">'


def logo(slug: str | None, mono: str = "") -> str:
    if slug and slug in LOGOS:
        return f'<svg viewBox="0 0 24 24" role="img" aria-hidden="true"><path d="{LOGOS[slug]["d"]}"/></svg>'
    return f'<span class="mono-mark" aria-hidden="true">{mono}</span>'


def brand_vars(slug: str | None) -> str:
    """--brand for light theme; very dark brand colours get a light fallback in dark theme."""
    if not slug or slug not in LOGOS:
        return ""
    hx = LOGOS[slug]["hex"]
    r, g, b = (int(hx[i:i + 2], 16) for i in (0, 2, 4))
    dark = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 < 0.25
    light = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 > 0.85
    v = f"--brand:#{hx};"
    if dark:
        v += "--brand-dark:#e8e9ec;"
    if light:  # near-white brand colours are invisible on a light card
        v = "--brand:#3a3d44;" + f"--brand-dark:#{hx};"
    return v


# ------------------------------------------------------------------ layout
def page(*, path: str, title: str, description: str, body: str, jsonld: dict, nav: str = "", og_image: str = "/assets/img/og.jpg") -> str:
    url = f"{SITE}{path}"
    navlinks = [("/#projects", "Projects"), ("/#skills", "Skills"), ("/#about", "About"),
                ("/#contact", "Contact")]
    nav_html = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if t == nav else ""}>{t}</a></li>' for h, t in navlinks)
    return f"""<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="author" content="{NAME}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="{'profile' if path == '/' else 'article'}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f6f6f3">
<meta name="color-scheme" content="light dark">
<script src="/assets/theme.js"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600&family=Instrument+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/portfolio.css">
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="/"><span class="dot" aria-hidden="true">AH</span>{NAME}</a>
    <nav aria-label="Portfolio"><ul class="nav">{nav_html}</ul></nav>
    <a class="btn" href="{RESUME}" download>{ic("download")}<span>Résumé</span></a>
    <button class="icon-btn" type="button" data-theme-toggle aria-label="Switch to dark theme"><span class="theme-moon">{ic("moon")}</span><span class="theme-sun">{ic("sun")}</span></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <span>© <span id="yr">2026</span> {NAME}</span>
    <span><a href="{GITHUB}" rel="me">GitHub</a> · <a href="{LINKEDIN}" rel="me">LinkedIn</a> · <a href="mailto:{EMAIL}">Email</a> · <a href="{BUSINESS}">Ano Web Studio</a></span>
  </div>
</footer>
<script src="/assets/portfolio.js"></script>
<script src="/assets/face-mesh.js"></script>
</body>
</html>
"""


PERSON = {
    "@type": "Person", "name": NAME, "url": f"{SITE}/", "email": f"mailto:{EMAIL}",
    "jobTitle": "Software Engineer & AI Systems Developer", "image": f"{SITE}/assets/img/headshot.webp",
    "sameAs": [GITHUB, LINKEDIN],
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "Strayer University"},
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
                       f'data-detail="{d}" data-tech="{"|".join(tech)}"><span class="k">{k}</span><span class="t">{t}</span></button>')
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
def reliability_chart(mini: bool = False) -> str:
    W, H = (300, 190) if mini else (640, 380)
    L, R, T, B = (6, 6, 6, 6) if mini else (52, 18, 14, 44)
    lo, hi = 0.30, 0.80
    X = lambda v: L + (v - lo) / (hi - lo) * (W - L - R)
    Y = lambda v: H - B - (v - lo) / (hi - lo) * (H - T - B)
    states = ["calibrated", "raw"] if not mini else ["calibrated"]
    buckets = [EVAL[s]["confidence_buckets"] for s in states]
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Reliability diagram: predicted confidence against observed accuracy on the 1,518-match test set">']
    for i in range(6):
        v = lo + i * 0.1
        out.append(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        if not mini:
            out.append(f'<text class="lbl" x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{v * 100:.0f}%</text>')
            out.append(f'<text class="lbl" x="{X(v):.1f}" y="{H - B + 18}" text-anchor="middle">{v * 100:.0f}%</text>')
    if not mini:
        out.append(f'<text class="lbl" x="{(L + W - R) / 2:.0f}" y="{H - 6}" text-anchor="middle">Predicted confidence (top pick)</text>')
        out.append(f'<text class="lbl" transform="translate(12 {(T + H - B) / 2:.0f}) rotate(-90)" text-anchor="middle">Observed accuracy</text>')
    out.append(f'<line class="ideal" x1="{X(lo):.1f}" y1="{Y(lo):.1f}" x2="{X(hi):.1f}" y2="{Y(hi):.1f}"/>')
    pts = [" ".join(f"{X(b['confidence']):.1f},{Y(b['accuracy']):.1f}" for b in bs) for bs in buckets]
    out.append(f'<polyline class="line" points="{pts[0]}" data-tw={attr({"points": pts})}/>')
    for k in range(len(buckets[0])):
        cx = [f"{X(bs[k]['confidence']):.1f}" for bs in buckets]
        cy = [f"{Y(bs[k]['accuracy']):.1f}" for bs in buckets]
        r = [f"{(2.5 if mini else 4) + math.sqrt(bs[k]['count']) / (6 if mini else 3.2):.1f}" for bs in buckets]
        t = [f"{bs[k]['count']} matches · predicted {pct(bs[k]['confidence'])} · won {pct(bs[k]['accuracy'])}" for bs in buckets]
        out.append(f'<circle class="dot" cx="{cx[0]}" cy="{cy[0]}" r="{r[0]}" data-tw={attr({"cx": cx, "cy": cy, "r": r})} data-tip={attr(t)}><title>{t[0]}</title></circle>')
    out.append("</svg>")
    return "".join(out)


def league_chart() -> str:
    lg = dict(EVAL["leagues"])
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
        out.append(f'<text class="val" x="{W - R + 14}" y="{y + 4:.1f}" data-tx={attr(txt)}>{txt[0]}</text>')
    out.append("</svg>")
    return "".join(out)


def roi_chart() -> str:
    srcs = ["average_early", "average_closing", "pinnacle_closing"]
    strat = [("model_top_pick", "Model's top pick"), ("market_favourite", "Bookmaker favourite"), ("value_edge_over_0pct", "Value bets, edge > 0%"),
             ("value_edge_over_5pct", "Value bets, edge > 5%"), ("value_edge_over_10pct", "Value bets, edge > 10%")]
    W, rowh, L, R, T = 640, 42, 170, 150, 10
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
        out.append(f'<text class="lbl" x="{L - 12}" y="{y + 4:.1f}" text-anchor="end">{label}</text>')
        x1 = [f"{X(max(lo, e['ci'][0])):.1f}" for e in d]
        x2 = [f"{X(min(hi, e['ci'][1])):.1f}" for e in d]
        out.append(f'<line class="ci" x1="{x1[0]}" x2="{x2[0]}" y1="{y:.1f}" y2="{y:.1f}" data-tw={attr({"x1": x1, "x2": x2})}/>')
        cx = [f"{X(e['roi']):.1f}" for e in d]
        cls = ["dot roi " + ("neg" if e["ci"][1] < 0 else "pos" if e["ci"][0] > 0 else "mid") for e in d]
        out.append(f'<circle class="{cls[0]}" cx="{cx[0]}" cy="{y:.1f}" r="6" data-tw={attr({"cx": cx})} data-cls={attr(cls)}/>')
        txt = [f"{sgn(e['roi'])}%  [{sgn(e['ci'][0])}, {sgn(e['ci'][1])}]" for e in d]
        out.append(f'<text class="val" x="{W - R + 14}" y="{y + 4:.1f}" data-tx={attr(txt)}>{txt[0]}</text>')
    out.append("</svg>")
    return "".join(out)


def timeline() -> str:
    w = EVAL["windows"]
    tot = sum(w[k]["count"] for k in ("train", "calibration", "test"))
    parts = [("tr", "Train", w["train"]), ("ca", "Calibrate", w["calibration"]), ("te", "Test (held out)", w["test"])]
    bars = "".join(f'<div class="{c}" style="flex:{v["count"] / tot:.3f}"><b>{t}</b><span>{v["count"]:,} matches</span></div>' for c, t, v in parts)
    return (f'<div class="chart reveal"><div class="chart-head"><div><h3>Chronological validation</h3>'
            f'<p>Each window only ever sees the past. Preprocessing is fitted on the training window, the sigmoid calibrator on the next, and every number below comes from the last.</p></div></div>'
            f'<div class="timeline" role="img" aria-label="Train {w["train"]["count"]} matches, calibrate {w["calibration"]["count"]}, test {w["test"]["count"]}">{bars}</div>'
            f'<div class="timeline-cap"><span>{w["train"]["start"]}</span><span>{w["calibration"]["start"]}</span><span>{w["test"]["start"]}</span><span>{w["test"]["end"]}</span></div></div>')


def chart_block(title: str, desc: str, svg: str, states: list[str] | None, tips: list[str], foot: str = "") -> str:
    head = f'<div><h3>{title}</h3><p>{desc}</p></div>' + (seg(states, title) if states else "")
    return (f'<div class="chart reveal" data-chart><div class="chart-head">{head}</div>{svg}'
            f'<p class="chart-tip" aria-live="polite" data-tx={attr(tips)}>{tips[0]}</p>{foot}</div>')


def scorpred_charts() -> str:
    c, r = EVAL["calibrated"], EVAL["raw"]
    rel = chart_block("Calibration: does 60% mean 60%?",
                      "Test-set matches grouped by the model's confidence in its top pick. Points on the dashed line are perfectly calibrated; bubble size is the number of matches.",
                      reliability_chart(), ["Calibrated", "Raw forest"],
                      [f"<b>Calibrated:</b> expected calibration error {c['ece']:.4f}, accuracy {pct(c['accuracy'])}, Brier {c['brier_score']:.4f}.",
                       f"<b>Raw Random Forest:</b> ECE {r['ece']:.4f}, accuracy {pct(r['accuracy'])}. Its low-confidence picks won far less often than it claimed."],
                      '<div class="chart-foot"><span><i></i>Model</span><span class="d"><i></i>Perfect calibration</span></div>')
    g = EVAL["market"]["gap"]
    lea = chart_block("Model vs bookmakers, league by league",
                      "Same 1,518 test matches. The bookmaker's probabilities are the average market price with its margin removed.",
                      league_chart(), ["Log loss", "Accuracy"],
                      [f"<b>Log loss, lower is better.</b> The market wins in every league; overall gap {g['mean']:.3f} (95% interval {g['95ci'][0]:.3f} to {g['95ci'][1]:.3f}).",
                       "<b>Accuracy, higher is better.</b> The model ties the market in the Bundesliga and trails it everywhere else."],
                      '<div class="chart-foot"><span><i></i>ScorPred model</span><span class="k"><i></i>Bookmaker</span></div>')
    roi = chart_block("Would it have made money?",
                      "Flat one-unit stakes on every test match, at three different price sources. Dots are the return; lines are bootstrap 95% intervals.",
                      roi_chart(), ["Average early odds", "Average closing", "Pinnacle closing"],
                      ["<b>1,518 bets each.</b> No strategy is reliably profitable; betting where the model disagrees with the market loses most.",
                       "<b>Closing prices.</b> Still no edge, and \"value\" bets still lose significantly.",
                       "<b>Pinnacle, 912 matches with prices.</b> The top pick shows +2.6%, but the interval spans −4.3% to +10.4%: not evidence of an edge."],
                      '<div class="chart-foot"><span><i style="background:var(--bad)"></i>Interval entirely below zero</span><span><i style="background:var(--ink-4)"></i>Interval includes zero</span></div>')
    return rel + lea + roi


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
        ("Frames analysed", f'{t["detect_frames"]}', f'{v["duration_s"]:.1f} s at {v["fps"]:g} fps, 1080p'),
        ("Player tracks", f'{c["tracks"]}', f'{c["tracks_10s_plus"]} followed for 10 s or more'),
        ("Ball located", f'{seen / v["frames"]:.0%}', f'{st.get("DETECTED", 0)} detected + {st.get("INTERPOLATED", 0)} interpolated frames'),
        ("Detector speed", f'{t["model_fps"]:.1f} fps', "YOLO11s, 1280 px, laptop CPU (fp32)"),
    ]
    dl = "".join(f"<div><dt>{a}</dt><dd>{b}<small>{s_}</small></dd></div>" for a, b, s_ in metrics)
    play = ('<svg class="i-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg>'
            '<svg class="i-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>')
    return f"""<div class="fr reveal" data-fr>
  <div class="fr-head"><div><h3>Same clip, three outputs, one timeline</h3>
    <p>The Film Room's perception stages, run on a licensed pickup-game clip. Boxes are YOLO11s person detections followed by ByteTrack;
    the number is the track ID, the color is the jersey-color group the pipeline assigned. The orange dot and trail are the ball track
    (filled = detected, ring = interpolated). On the right, Content Studio's 9:16 reframe of the same footage.</p></div></div>
  <div class="fr-stage">
    <figure>{frv("fr-raw.mp4", "Source clip: outdoor night pickup basketball game", "fr-raw-poster.jpg")}<figcaption><b>1 · Source</b> 16:9, as filmed</figcaption></figure>
    <figure>{frv("fr-cv.mp4", "Perception output: player boxes with track IDs, jersey-color groups and the ball trajectory", "fr-cv-poster.jpg")}<figcaption><b>2 · Perception</b> detection, tracking, ball</figcaption></figure>
    <figure class="fr-phone">{frv("fr-reframe.mp4", "Content Studio 9:16 reframe of the same clip", "fr-reframe-poster.jpg")}<figcaption><b>3 · Reframed</b> 9:16 crop</figcaption></figure>
  </div>
  <div class="fr-controls">
    <button class="fr-btn" type="button" data-fr-play aria-pressed="false" aria-label="Play">{play}</button>
    <div class="fr-track">{fr_timeline_svg()}<input type="range" min="0" max="1000" value="0" step="1" data-fr-range aria-label="Seek all three videos"><span class="fr-focus"></span></div>
    <span class="fr-time" data-fr-time>0:00 / 0:{round(v["duration_s"]):02d}</span>
    <button class="fr-btn" type="button" data-fr-speed aria-label="Playback speed">1×</button>
  </div>
  <ul class="fr-legend">
    <li><i style="background:#3b82f6"></i>Jersey group A</li><li><i style="background:#22c55e"></i>Jersey group B</li>
    <li><i style="background:#facc15"></i>Group labelled referee</li><li><i style="background:#aab2b8"></i>Not grouped</li>
    <li><i style="background:#f08c20"></i>Ball: band shows frames where it was found</li><li><i style="background:var(--accent)"></i>Line: players tracked per frame</li>
  </ul>
  <dl class="fr-metrics">{dl}</dl>
  <p class="source">Footage: <a href="https://www.pexels.com/video/19570050/" rel="noopener">Pexels video 19570050</a>, used under the Pexels licence.
  The pipeline ran unchanged except for two settings for a non-NBA court: the shot was marked "live" by hand and the hardwood court gate was off,
  which is why people on the benches are tracked too.
  This clip has no hand labels, so the numbers above are counts, not accuracy. Accuracy is in the table below.</p>
</div>"""


BENCH = [  # Film Room Phase 1 results, measured on hand-labelled NBA frames (docs/phase_1_results.md in the private repo)
    ("Player detection F1, 27 frames / 243 players", "0.69", "0.82", ""),
    ("Ball recall on frames where it is visible (precision 1.00)", "0.48", "0.76", ""),
    ("Team grouping accuracy, labelled players", "", "0.91", ""),
    ("Player recall ≥ 0.85 on both clips", "", "0.57 – 0.89", "miss"),
    ("Camera-cut F1 ≥ 0.95", "0.53 / 0.55", "unchanged", "miss"),
]


def bench_table() -> str:
    rows = "".join(f'<tr><td>{a}</td><td class="n">{b or "–"}</td><td class="n{" miss" if m else ""}">{c_}</td></tr>' for a, b, c_, m in BENCH)
    return (f'<div class="chart reveal"><div class="chart-head"><div><h3>How accurate it is: Film Room Phase 1 benchmark</h3>'
            f'<p>Measured against frames I labelled by hand from two NBA clips, with a held-out set. Three of six engineering targets '
            f'were not met, and the write-up says so. The footage itself is broadcast video, not licensed for publication, so it is not shown here.</p></div></div>'
            f'<table class="bench"><thead><tr><th>Measure</th><th>Baseline</th><th>Final</th></tr></thead><tbody>{rows}</tbody></table></div>')


def desk_video() -> str:
    return ('<video class="desk-vid" muted loop playsinline preload="none" data-loop poster="/assets/img/desk-flow-poster.webp" '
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
    <p class="cvs-title t0" aria-hidden="true"><b>01</b>Detection &amp; tracking<span>YOLO11s finds the players, ByteTrack keeps their IDs</span></p>
    <p class="cvs-title t1" aria-hidden="true"><b>02</b>Reframe<span>the 9:16 crop lifts out into the final vertical render</span></p>
    <figure class="cvs-pane" data-p="raw">{v("fr-raw.mp4", "Original footage: night pickup basketball game", "fr-raw-poster.jpg")}<figcaption><b>Original</b><span>16:9 source</span></figcaption></figure>
    <figure class="cvs-pane" data-p="cv">{v("fr-cv.mp4", "Processed footage: YOLO11s player boxes with ByteTrack IDs and the ball trajectory", "fr-cv-poster.jpg")}<span class="cvs-crop" aria-hidden="true"></span><figcaption><b>Processed</b><span>YOLO11s · ByteTrack · ball track</span></figcaption></figure>
    <figure class="cvs-pane cvs-vert" data-p="vert">{v("fr-reframe.mp4", "Final vertical render: Content Studio's 9:16 crop of the same clip", "fr-reframe-poster.jpg")}<figcaption><b>Final render</b><span>9:16</span></figcaption></figure>
  </div>
  <div class="cvs-bar">
    <button class="fr-btn" type="button" data-cvs-play aria-pressed="false" aria-label="Play">{play}</button>
    <ol class="cvs-steps"><li><button type="button" data-step="0">Detect &amp; track</button></li><li><button type="button" data-step="1">Reframe to 9:16</button></li></ol>
    <span class="cvs-time" data-cvs-time>0:00</span>
  </div>
  <p class="source">Real pipeline output on a <a href="https://www.pexels.com/video/19570050/" rel="noopener">Pexels-licensed clip</a>, not NBA footage.
  Boxes are YOLO11s detections with ByteTrack IDs; the orange trail is the ball where it was found; the cyan frame is the crop
  Content Studio chose for each 3-second window. These are detections, not accuracy: measured accuracy is in the benchmark below.</p>
</div>"""


def cs_tile_visual() -> str:
    def v(name: str, label: str, poster: str) -> str:
        return (f'<video muted loop playsinline preload="none" data-loop poster="/assets/media/{poster}" aria-label="{label}">'
                f'<source src="/assets/media/{name}" type="video/mp4"></video>')
    return ('<div class="visual v-cs2"><div class="cs2-frame">' + v("fr-cv.mp4", "Player detection and tracking on a licensed basketball clip", "fr-cv-poster.jpg")
            + '</div><div class="cs2-phone">' + v("fr-reframe.mp4", "The same clip reframed to 9:16", "fr-reframe-poster.jpg") + '</div></div>')


# ================================================================== WEB STUDIO funnel
FUNNEL = [("Discovered", "open data + licence records", 11207, False), ("Audited", "19 rules, 19,976 findings", 11137, False),
          ("Qualified", "scored opportunity", 5157, False), ("Demo sites", "unique businesses, 441 versions", 216, False),
          ("AI reviews", "182 demos, incl. re-reviews after rebuilds", 314, True), ("Approved", "the rest went back with notes", 21, True)]


def funnel() -> str:
    top = math.log10(FUNNEL[0][2])
    rows = "".join(
        f'<div class="frow{" gate" if g else ""}"><span class="lbl">{n}<small>{s}</small></span>'
        f'<span class="track"><span class="fill" style="--w:{math.log10(v) / top * 100:.1f}%;--d:{i * 0.12:.2f}s"></span></span>'
        f'<span class="val" data-count="{v}">{v:,}</span></div>'
        for i, (n, s, v, g) in enumerate(FUNNEL))
    return (f'<div class="funnel reveal" data-funnel role="group" aria-label="Pipeline throughput">'
            f'<div class="arch-label"><span>Pipeline throughput, production database</span><span>log scale · counted 2026-12-08</span></div>{rows}</div>')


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
            f'<ul class="demo-facts"><li><b>Type</b>{d["display"]} + {d["body"]}</li><li><b>Palette</b><span class="sw">{sw}</span></li>'
            + (f'<li><b>Signature</b>{d["touch"]}</li>' if d["touch"] and d["touch"] != "none" else "") + '</ul></div></article>')
    data = [{"name": d["name"], "category": d["category"], "d": f'/assets/img/demos/{d["slug"]}-d.webp',
             "m": f'/assets/img/demos/{d["slug"]}-m.webp', "dw": d["d"], "mw": d["m"]} for d in DEMOS]
    return ('<div class="demo-gallery">'
            '<div class="gallery-head reveal"><h3>Generated website demos</h3>'
            '<p>Six of the demos the system built and the AI reviewer approved, captured fresh at desktop and phone sizes. '
            '<strong>These are unsolicited concepts made for real local businesses, not commissioned client work.</strong> '
            'Hover or tap to scroll through each page; open one to see the whole site.</p></div>'
            + "".join(cards) +
            '<dialog class="demo-box" aria-labelledby="demo-box-title"><div class="demo-box-head">'
            '<div><p class="kicker" data-box-cat></p><h3 id="demo-box-title" data-box-name></h3><p class="demo-box-note">Website demo, not client work</p></div>'
            '<div class="seg" role="group" aria-label="Preview size"><button type="button" data-view="d" aria-pressed="true">Desktop</button><button type="button" data-view="m" aria-pressed="false">Phone</button></div>'
            f'<button type="button" class="icon-btn" data-box-close aria-label="Close preview">{ic("x")}</button></div>'
            '<div class="demo-box-body" tabindex="0"><img data-box-img alt=""></div></dialog>'
            f'<script type="application/json" id="demo-data">{json.dumps(data, separators=(",", ":"))}</script></div>')


# ================================================================== DESKTOP routing simulator
ROUTES = [
    ("open notepad", ["Built-in command", "Direct handler, no model", "Permission check + receipt", "Free"], [1, 0, 1, 0]),
    ("suggest a name for my cat", ["Conversation", "Small local Qwen model (Ollama)", "None needed", "Free, on this device"], [1, 1, 0, 0]),
    ("the Example service keeps failing, fix it", ["Tool task", "Local agent model + only the relevant tools", "Asks first: \"Run fix\" or cancel", "Free, on this device"], [1, 1, 1, 0]),
    ("what's on my screen?", ["Image", "Local vision model", "Runs locally", "Free, on this device"], [1, 1, 0, 0]),
    ("paid: draft a cover letter", ["Paid route (explicit prefix)", "Claude or OpenAI, chosen in settings", "Per-call, task, daily and total limits", "Logged in the spending ledger"], [1, 1, 1, 1]),
]


def router() -> str:
    qs = "".join(f'<button type="button" class="small-btn" data-route={attr({"v": v, "on": on})} aria-pressed="{"true" if i == 0 else "false"}">“{q}”</button>'
                 for i, (q, v, on) in enumerate(ROUTES))
    hops = "".join(f'<div class="hop{" gate" if k == 2 else ""}"><span>{t}</span><b>–</b></div>'
                   for k, t in enumerate(["Router decision", "Runs on", "Guardrail", "Cost"]))
    return (f'<div class="router reveal" data-router><div class="arch-label"><span>Try a request</span><span>How the implemented router handles it</span></div>'
            f'<div class="q">{qs}</div><div class="route" aria-live="polite">{hops}</div>'
            f'<p class="why">Ordinary requests never touch a paid model. Paid use needs the <code>paid:</code> prefix or a menu setting.</p></div>')


# ================================================================== case study page
SECTIONS = [("overview", "Overview"), ("problem", "Problem"), ("objectives", "Objectives"), ("solution", "Solution"),
            ("stack", "Technology"), ("architecture", "Architecture"), ("screens", "Screens"), ("challenges", "Challenges"),
            ("testing", "Testing"), ("results", "Results"), ("limits", "Limitations"), ("lessons", "Lessons"),
            ("next", "Next steps"), ("repo", "Repository")]


def case_study(p: dict, prev: dict, nxt: dict) -> str:
    toc = "".join(f'<li><a href="#{k}">{p["titles"].get(k, t)}</a></li>' for k, t in SECTIONS)
    secs = "".join(f'<section id="{k}" aria-labelledby="h-{k}"><h2 id="h-{k}">{p["titles"].get(k, t)}</h2>{p[k]}</section>'
                   for k, t in SECTIONS)
    facts = "".join(f"<div><span>{a}</span><b>{b}</b></div>" for a, b in p["facts"])
    body = f"""
<div class="cs-hero"><div class="wrap">
  <div class="cs-hero-grid{" is-wide" if p.get("wide_visual") else ""}">
    <div>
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
  <nav class="toc" aria-label="On this page"><ol>{toc}</ol></nav>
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
    "lede": "A soccer, NBA and NFL analysis platform with a React dashboard, a Flask API and a calibrated machine-learning pipeline, built to report what the model can and cannot do.",
    "desc": "ScorPred: sports analytics platform with a calibrated Random Forest, chronological validation, market comparison and 1,100+ automated tests.",
    "tags": ["Python", "Flask", "SQLAlchemy", "scikit-learn", "React 19", "TypeScript", "Tailwind", "Playwright", "pytest"],
    "facts": [("Role", "Sole engineer"), ("Type", "Independent project"), ("Stack", "Flask API · React SPA"), ("Repository", "Public on GitHub")],
    "repo_url": "https://github.com/AnoHondz/scorpred",
    "visual": rig(frame("pm-chart.webp", "PropMadness player view: last 20 games against tonight's points line", 1390, 715)),
    "titles": {"results": "Results and validation"},
    "overview": "<p>ScorPred collects schedules, results and team form for soccer, the NBA and the NFL, turns them into features, and shows each game as <strong>BET, CONSIDER or SKIP</strong> with the evidence behind it. A separate soccer machine-learning pipeline trains, calibrates and evaluates a probability model on strictly chronological data.</p><p>The project's rule is that the app never invents a number: when source data is missing, the game stays visible as SKIP with no probability, and picks are frozen at kickoff so results can't be rewritten afterwards.</p>",
    "problem": "<p>Most sports \"prediction\" tools show confident percentages with no evidence of calibration, mix training and test data, and quietly re-grade picks after the fact. I wanted to find out what a carefully validated model can actually achieve against real bookmaker prices, and build a product that is honest about the answer.</p>",
    "objectives": ul(["Ingest public sports data reliably, with explicit provider errors, timeouts and retries.",
                      "Train and evaluate on separate chronological windows so no future information leaks into training.",
                      "Calibrate probabilities and measure them with Brier score, log loss and expected calibration error.",
                      "Compare the model with closing bookmaker odds instead of only with a naive baseline.",
                      "Record predictions atomically and lock them at kickoff, so the track record can be audited."]),
    "solution": "<p>A Flask API serves slates, analysis and history to a React 19 + TypeScript single-page app. Data clients for football-data, ESPN and nflverse feed a feature store; the soccer model is a <strong>60-feature Random Forest with sigmoid calibration</strong>, trained on one window, calibrated on the next and tested on the last, with dates kept together and preprocessing fitted on training data only.</p><p>Dashboard recommendations come from a weighted rule engine; the calibrated model is exposed through a separate inference layer, and the app labels which one produced each number. A weekly release workflow retrains and tests the production model before publishing it.</p><p><strong>PropMadness</strong> is ScorPred's NBA player-props workspace. For every player line on the night's board it shows the last 20 games against the line, hit rates over 5/10/15/30 games and the season, what tonight's opponent allows to that position (per 36 minutes, ranked of 30), minutes trends, home/away and rest splits, and every alternative line with its price and ScorPred's probability. It is built from a cached index of ESPN box scores, so the analysis loads without extra API calls.</p>",
    "stack": stack([("Backend", "Python, Flask, SQLAlchemy, REST JSON APIs"), ("Machine learning", "scikit-learn Random Forest, sigmoid calibration, pandas"),
                    ("Frontend", "React 19, TypeScript, Vite, Tailwind CSS"), ("Data", "football-data.co.uk, ESPN, nflverse"),
                    ("Security", "Authenticated mutations, CSRF protection, rate limits"), ("Quality", "pytest (1,100+ tests), Playwright end-to-end specs")]),
    "architecture": arch("ScorPred data and model pipeline", [[
        ("01", "Ingest", "Public provider clients fetch schedules, results, standings and team form with explicit errors, request timeouts and retries. Unavailable data is reported, never filled in.", ["football-data", "ESPN", "nflverse", "requests"]),
        ("02", "Feature store", "Historical matches become rolling form, rest, home/away and strength features. Preprocessing is fitted on the training window only.", ["pandas", "SQLAlchemy", "SQLite"]),
        ("03", "Model", "A 60-feature Random Forest trained on 4,540 matches, then calibrated with a sigmoid on a later window of 1,528 matches.", ["scikit-learn", "Calibration"]),
        ("04", "Validate", "Chronological holdout of 1,518 matches: accuracy, Brier score, expected calibration error and log loss, then a match-by-match comparison with bookmaker prices.", ["Backtesting", "Brier", "ECE"], True),
        ("05", "Serve", "Flask API returns slates with BET / CONSIDER / SKIP, evidence and score ranges. Picks are written atomically and frozen at kickoff.", ["Flask", "REST", "CSRF"]),
        ("06", "Dashboard", "React app with league and date filters, shareable analysis URLs and a track-record view that only counts picks recorded before kickoff.", ["React", "TypeScript", "Tailwind"]),
    ]]) + timeline(),
    "screens": fig("pm-chart.webp", "PropMadness player view: Victor Wembanyama's last 20 games against a 30.5-point line, with Memphis's defence ranks against forwards", 1390, 715, "PropMadness player view on the 8 December 2026 board: last 20 games against the line (green cleared, red missed) and how the opponent defends the position.")
               + fig("pm-lines.webp", "PropMadness line breakdown with odds, ScorPred probability, last-10 chart, hit rates, matchup and the case for and against", 1390, 1230, "Line breakdown: the book's price next to ScorPred's probability, recent form, hit rates, matchup, and a written case for and against the bet.")
               + '<div class="gallery wide-narrow">' + fig("pm-gamelog.webp", "PropMadness game log, season splits and head-to-head history", 1390, 980, "Game log, season splits and every recent meeting with tonight's opponent.")
               + fig("pm-phone.webp", "PropMadness player view on a phone", 520, 1037, "The same analysis on a phone.") + "</div>",
    "challenges": ul(["<strong>Leakage.</strong> Early experiments mixed future matches into rolling features. Fixing the windows and grouping by date lowered accuracy but made the numbers real.",
                      "<strong>Draws.</strong> The calibrated model never picked a draw as its top class in the test window. That is reported as a limitation rather than hidden by threshold tricks.",
                      "<strong>Unreliable providers.</strong> Public sports APIs change and rate-limit. Each client now raises explicit errors with timeouts and retries, and the UI shows missing data as missing.",
                      "<strong>A probability that just echoed the market.</strong> An audit of the player-prop numbers found ScorPred's percentage mostly tracked the sportsbook's own price (same AUC, slightly lower accuracy), so it couldn't spot a mispriced line. I added an independent projection that never sees a price: projected minutes × per-minute rate × opponent factor, with a negative-binomial spread fitted per stat on earlier games and computed only from games before each date, so it can be backtested honestly.",
                      "<strong>Audit trail.</strong> Locked, atomic writes were needed so a recorded prediction can't be edited after kickoff."]),
    "testing": "<p>The backend suite has <strong>1,100+ pytest tests</strong> that isolate their database and history, block live network requests and disable background jobs. The frontend has <strong>11 Playwright end-to-end specs</strong> covering navigation, prediction layout, the prediction lifecycle and readiness states, run against a Vite dev server.</p>",
    "results": f"<p>Evaluation generated on 2026-10-16 from a historical dataset ending {EVAL['windows']['test']['end']}. The charts are drawn from the model report's own numbers.</p>"
               + results([(pct(EVAL["calibrated"]["accuracy"]), f"test accuracy on 1,518 matches, vs {pct(EVAL['baseline'])} always picking the most common result"),
                          (f"{EVAL['calibrated']['ece']:.4f}", "expected calibration error after sigmoid calibration (raw forest 0.0322)"),
                          (f"{EVAL['calibrated']['brier_score']:.4f}", "Brier score, 3-class average")])
               + scorpred_charts()
               + '<div class="callout warn"><b>No betting edge is established.</b> The model beats a naive baseline and is well calibrated, but its probabilities are worse than the market\'s in every league, and flat stakes on its picks lost money at average prices. Betting only where it disagrees with the market lost the most, which says its disagreements are mostly wrong.</div>',
    "limits": ul(["Results are historical holdout numbers, not live returns or current-season validation.",
                  "Dashboard recommendations use the weighted rule engine; the model's offline accuracy doesn't automatically apply to them.",
                  "NFL coverage is experimental scenario modelling with no validated probabilities.",
                  "Draw prediction remains weak.",
                  "PropMadness's price-blind projection is new; it is not yet shown to beat the closing line, and the app presents it as analysis, not a recommendation to bet."]),
    "lessons": ul(["Comparing against the market, not just a baseline, is the honest test for a sports model.",
                   "Calibration metrics (Brier, ECE) tell you more about a probability model than accuracy does.",
                   "Designing the UI to show missing data as missing is a product decision as much as an engineering one."]),
    "next": ul(["Walk-forward evaluation on the current season as data accumulates.",
                "Better draw modelling, for example ordinal or Poisson-based score models.",
                "Publish a reproducible evaluation notebook alongside the release workflow."]),
    "repo": '<p>The source is public: <a href="https://github.com/AnoHondz/scorpred">github.com/AnoHondz/scorpred</a>. The newest development happens in a private monorepo, so the public repository may lag behind the version described here.</p>',
}

AWS = {
    "slug": "ano-web-studio", "name": "Ano Web Studio", "eyebrow": "Case study 02 · AI business automation",
    "lede": "A multi-agent platform that finds local businesses, audits their websites, designs a custom demo site for each one, has an AI reviewer check it, and handles the outreach.",
    "desc": "Ano Web Studio: Python/FastAPI and React automation platform that discovered 11,200+ businesses, audited 11,100+ websites and generated 200+ demo sites, gated by an AI reviewer.",
    "tags": ["Python", "FastAPI", "SQLite", "React", "TypeScript", "Playwright", "Claude API", "Jinja2", "pytest"],
    "facts": [("Role", "Founder & sole engineer"), ("Type", "Production business tool"), ("Stack", "FastAPI · React · SQLite"), ("Repository", "Private")],
    "visual": rig(frame("aws-pipeline.webp", "Ano Web Studio dashboard: sales pipeline view", 1600, 1000)),
    "titles": {},
    "overview": "<p>Ano Web Studio is the operating system for my web design studio. It discovers small businesses from open data, checks their websites against 19 rules, scores which ones would benefit most, generates a unique responsive demo site for each, and sends a personal email with a private preview link.</p><p>The latest version removed my manual review step: an <strong>AI reviewer agent</strong> now inspects every demo against the business's real website and either approves it for outreach or sends it back to the designer with notes, and the demo is rebuilt automatically.</p>",
    "problem": "<p>Finding businesses that need a website, judging whether their current site has real problems, and building a convincing demo for each one takes hours per lead by hand. Templates make the demos generic, and generic demos don't win clients. I needed a system that does the research and design work at scale without fabricating anything or emailing people it shouldn't.</p>",
    "objectives": ul(["Discover businesses from open, licensed data sources and deduplicate them.",
                      "Audit websites politely (robots.txt honoured) with evidence for every finding.",
                      "Generate a different design for every business instead of category templates.",
                      "Quality-check every demo automatically before anyone sees it.",
                      "Keep every side effect (emails, publishing, spending) behind a permission gate and a budget."]),
    "solution": "<p>A Python service runs a job queue of specialised agents: a lead finder, a website auditor, an opportunity analyst, a website builder with an art-director step, a browser-based QA checker, the AI reviewer and a sales agent. Every side-effecting action goes through a <strong>permission gate</strong>; every paid API call is charged to a budget before it is made.</p><p>A FastAPI backend serves a React + TypeScript dashboard where I can watch each stage, see the reviewer's decisions and step in at any point. Demo sites are shared through private, expiring links behind an access gateway rather than public hosting.</p>",
    "stack": stack([("Backend", "Python 3.12, FastAPI, Pydantic, job queue and scheduler"), ("Database", "SQLite (WAL), 60+ tables, migrations"),
                    ("Frontend", "React, TypeScript, Vite, Tailwind CSS"), ("AI", "Claude API for review and design direction; labelled AI images"),
                    ("Sites", "Jinja2 site engine, responsive HTML/CSS"), ("Quality", "Playwright browser QA, 500+ pytest tests"),
                    ("Data", "Overture Maps, Virginia DPOR licence records"), ("Delivery", "SMTP email, Cloudflare Tunnel private previews")]),
    "architecture": arch("Ano Web Studio agent pipeline", [[
        ("01", "Discover", "The lead finder scans map cells for businesses in open data (Overture Maps) and state licence records, then deduplicates and links sources.", ["Overture Maps", "DPOR", "Geo cells"]),
        ("02", "Audit", "The website auditor fetches each site politely (robots.txt honoured) and checks 19 rules: mobile viewport, HTTPS, tap-to-call, contact options and more. Every finding keeps its evidence.", ["PoliteFetcher", "19 rules"]),
        ("03", "Qualify", "The opportunity analyst scores problems and reachability, and picks the leads where a new site would help most.", ["Scoring", "Ranking"]),
        ("04", "Generate", "A brand reader and an art director plan a unique design per business; the site engine renders a responsive demo with their real details.", ["Jinja2", "Claude", "Art direction"]),
    ], [
        ("05", "Browser QA", "Playwright opens each demo at desktop and phone sizes and checks for broken links, overflow, missing images and layout problems.", ["Playwright", "Screenshots"]),
        ("06", "AI reviewer", "Compares the demo with the business's real website screenshots: are the audit findings true, does the demo fit the business, is anything broken? It approves, or sends notes back for one automatic rebuild.", ["Claude Sonnet", "Vision"], True),
        ("07", "Outreach", "Only approved demos reach the sales agent, which writes a grounded email (only verified findings), attaches a private preview link and sends within daily limits.", ["SMTP", "Private links", "Daily cap"]),
        ("08", "Replies", "Incoming replies are classified, a draft answer is written, and the owner is notified on their phone.", ["Inbox", "Notifications"]),
    ]]) + funnel(),
    "screens": fig("aws-pipeline.webp", "Ano Web Studio dashboard: sales pipeline with each conversation, its stage and the drafted email", 1600, 1000, "Sales pipeline: every conversation, its stage and the grounded email draft. This is the real dashboard running on demo data (placeholder businesses on .example domains), so no customer records appear.")
               + fig("aws-leads.webp", "Ano Web Studio dashboard: lead list with audit scores and status", 1600, 1000, "Lead view: audit score, findings and where each business is in the pipeline (demo data).")
               + gallery(),
    "challenges": ul(["<strong>Never fabricate.</strong> Early drafts quoted audit findings that weren't true on the live site. The reviewer now verifies each finding against a screenshot, and the sales agent only quotes confirmed ones.",
                      "<strong>Unique designs at low cost.</strong> Template output looked generic. A brand-reading step and an art-director model now plan each site, while deterministic code does the rendering.",
                      "<strong>Safe automation.</strong> Removing the human review step meant building guardrails first: a permission gate on every side effect, budget checks before paid calls, daily send limits and a send-time check that blocks any business whose demo failed review.",
                      "<strong>Running on a laptop.</strong> Long builds and audits had to share a laptop. A memory-aware job queue, a watchdog and restart ordering keep the server responsive."]),
    "testing": "<p><strong>500+ pytest tests</strong> run against local fixture websites with no network access: permission gates, approval binding, budget limits, email wording, the host guard, the reviewer's approve and fix paths, and site rendering for every engine. Every generated demo also passes automated Playwright QA at two screen sizes before the reviewer sees it.</p>",
    "results": results([("11,207", "businesses discovered across 71 cities and 13 categories"), ("11,137", "websites audited, 19,976 evidence-backed findings"),
                        ("5,157", "leads qualified by the scoring model"), ("216", "unique demo websites generated (441 versions)"),
                        ("314", "AI reviews; 293 sent back with fixes"), ("191", "demos rebuilt automatically after review")])
               + '<p class="source">Counted from the production database on 2026-12-08.</p>'
               + '<div class="callout ok"><b>The reviewer is strict on purpose.</b> Of 314 reviews across 182 demos, 21 were approvals, and only 11 demos passed on their first review. Everything else went back with specific notes. That catches problems before an email is sent, at about one cent per review.</div>',
    "limits": ul(["Discovery so far covers one metro area (the Richmond, Virginia region); the system itself isn't tied to a location.",
                  "Website audits check technical and usability signals, not business outcomes.",
                  "The reviewer is itself a model and can be wrong; uncertain findings are marked \"can't tell\" and never quoted.",
                  "Conversion results from outreach are still early and are not reported here."]),
    "lessons": ul(["Guardrails have to exist before you remove a human from the loop, not after.",
                   "Let models make judgment calls and let deterministic code do the rendering, checking and sending.",
                   "Recording evidence for every automated claim makes the whole system easier to trust and debug."]),
    "next": ul(["Expand discovery to more regions with the same pipeline.",
                "Measure which design directions get replies, and feed that back into the art director.",
                "Package the reviewer as a reusable QA service for other site generators."]),
    "repo": "<p>The repository is private because it contains customer data and business logic. I'm happy to walk through the code and architecture in an interview.</p>",
}

CONTENT = {
    "slug": "content-studio", "name": "Ano Content Studio", "eyebrow": "Case study 03 · Video intelligence",
    "lede": "A local video pipeline that finds the best moments in long videos and renders captioned vertical clips, plus Film Room, its sports-analysis branch: YOLO11 player detection, ByteTrack tracking, ball trajectories and a local vision model, measured against hand-labelled frames.",
    "desc": "Ano Content Studio and Film Room: local video pipeline with faster-whisper, Qwen via Ollama, OpenCV reframing, YOLO11s + ByteTrack player tracking, ball trajectories and FFmpeg rendering.",
    "tags": ["Python", "YOLO11", "ByteTrack", "PyTorch", "OpenCV", "faster-whisper", "Ollama", "Qwen-VL", "FFmpeg", "pytest"],
    "facts": [("Role", "Sole engineer"), ("Type", "Independent project"), ("Runs on", "Laptop CPU · RTX 2060 for Film Room"), ("Repository", "Private")],
    "visual": cv_showcase(),
    "wide_visual": True,
    "titles": {"screens": "Computer vision on real footage"},
    "overview": "<p>Content Studio turns long-form video into short vertical clips. It downloads a source, transcribes it with faster-whisper, asks a local Qwen model (through Ollama) to rank moments, analyses each shot with OpenCV to decide where to crop, finds the music's beats for cut timing, and renders captioned 9:16 clips with FFmpeg.</p><p><strong>Film Room</strong> started inside Content Studio as a film-study pipeline and became its own repository. It detects players with YOLO11s, follows them with ByteTrack, tracks the ball, groups players by jersey color, reads the scoreboard with a local Qwen vision model and draws telestration (spotlights, arrows, shaded spaces) on short breakdown drafts.</p><p>Everything runs on local hardware with free models: no paid API is needed.</p>",
    "problem": "<p>Finding the best 30 seconds in an hour of footage and reframing a 16:9 broadcast into 9:16 without losing the action is slow manual editing. I wanted to see how far a fully local pipeline could automate it, and how to make it fail safely when the vision or language model is unsure.</p>",
    "objectives": ul(["Transcribe long sources locally with word-level timestamps.",
                      "Rank candidate moments with a local LLM, with a deterministic fallback when it's unavailable.",
                      "Reframe 16:9 footage to 9:16 by detecting faces, people and motion, not by cropping the center.",
                      "Block bad renders automatically before they reach a human."]),
    "solution": "<p>A Python CLI orchestrates worker processes. The transcription worker runs faster-whisper; the moment finder sends transcript windows to Qwen through Ollama's local API and falls back to a speech-density heuristic if the model is down. The shot worker makes a small 640×360 proxy, samples two frames per shot and measures how much of the frame is hardwood floor (wide broadcast shots), the largest face (Haar cascades), the tallest person (OpenCV's HOG people detector), team colors and motion, then chooses the crop center.</p><p>A shot counts as <strong>wide</strong> when more than 28% of the frame is floor and nobody is close to the camera. Wide shots are skipped on the first pass; if one is needed, the full 16:9 frame is placed over a blurred 9:16 background instead of being cropped. A beat worker computes an onset envelope from spectral flux and estimates tempo by autocorrelation, so cuts land on the beat. FFmpeg renders the clip with word-by-word captions.</p><p><strong>Film Room perception</strong> runs as staged jobs with cached, content-addressed artifacts: ingest, a structural camera-cut detector, a detection cache (YOLO11s at 1280 px; RF-DETR-S boxes fill gaps in the ball trajectory), ByteTrack, an orange-blob ball tracker that links candidates into trajectories and labels every frame <em>detected</em>, <em>interpolated</em> or <em>unknown</em>, and k-means jersey-color grouping. A local <code>qwen3-vl:2b</code> model reads the scoreboard and clock; because small vision models lean toward one answer, each yes/no question is asked twice, worded both ways, and only a consistent answer counts.</p>",
    "stack": stack([("Language", "Python 3.12"), ("Speech", "faster-whisper (local)"), ("Language model", "Qwen via Ollama (local)"),
                    ("Vision", "OpenCV Haar cascades, HOG people detector, frame differencing"), ("Audio", "NumPy spectral-flux onsets, autocorrelation tempo"),
                    ("Detection & tracking", "YOLO11s (Ultralytics), ByteTrack (supervision), RF-DETR-S ball assist, PyTorch"),
                    ("Vision-language", "qwen3-vl:2b via Ollama (local)"), ("Media", "FFmpeg, PyAV, yt-dlp, ffprobe"), ("Quality", "pytest, 677 offline tests (Film Room)")]),
    "architecture": arch("Content Studio processing pipeline", [[
        ("01", "Source", "Downloads only the requested section of a source video, tagged with a permission level (own, campaign, allowed or unknown).", ["yt-dlp", "Permissions"]),
        ("02", "Transcribe", "faster-whisper produces word-level timestamps on CPU (about 7–8 minutes per 8 minutes of audio).", ["faster-whisper"]),
        ("03", "Find moments", "A local Qwen model ranks transcript windows; if Ollama is unavailable, a speech-density heuristic takes over.", ["Ollama", "Qwen", "Fallback"]),
        ("04", "Shot analysis", "Samples two frames per shot: floor share, biggest face, tallest person, team color, motion. Picks a 9:16 crop center: face first, then person, then motion centroid, using the median of the two samples.", ["OpenCV", "Haar", "HOG"]),
        ("05", "Render", "Beat-aligned cuts, word-by-word captions and a hook title, rendered with FFmpeg.", ["FFmpeg", "Beat tracking"]),
        ("06", "Quality check", "ffprobe and FFmpeg filters block wrong size or codec, missing or silent audio, black frames and wrong length. Unknown-permission sources stay drafts.", ["ffprobe", "blackdetect", "volumedetect"], True),
    ]]),
    "screens": filmroom_player() + bench_table()
               + '<p class="source">Not shown: the Film Room\'s telestration and narrated breakdown drafts, and Content Studio\'s captioned highlight renders. All were produced from NBA broadcast footage that is not licensed for publication, so they stay private.</p>',
    "challenges": ul(["<strong>Uncertain detections.</strong> Single-frame face detections are noisy, so the crop uses the median across samples, which ignores one-frame false positives, and falls back from face to person to motion.",
                      "<strong>Model availability.</strong> The local LLM can be slow or offline, so every model call has a deterministic fallback.",
                      "<strong>Platform limits.</strong> Windows Application Control blocked a fresh speech-library install, so transcription runs in an isolated worker process using an allowed environment.",
                      "<strong>CPU-only.</strong> Downloading and transcribing only the requested section, and analysing a low-resolution proxy, keeps a laptop run practical.",
                      "<strong>Small, hidden ball.</strong> In a half-court set the ball is small, in a player's hands and often behind a body. Blob trajectories alone missed it, so detector boxes are accepted only where the ball could physically have travelled from its last known position.",
                      "<strong>Players at the sideline.</strong> The court gate that removes fans also removed players whose feet sit on the edge of the visible floor; widening it let in more coaches than players, so the miss is reported rather than tuned away."]),
    "testing": "<p>Content Studio checks every render with a QC report (resolution, codecs, audio level, black-frame detection, duration) saved beside the video; anything from a source without clear permission stays a draft. It has no unit-test suite yet.</p><p>Film Room has <strong>677 offline pytest tests</strong> (1 skipped) covering schemas, the artifact store, job transitions, perception, events and the review gate, and a benchmark harness that scores every perception change against hand-labelled frames, with a held-out set that is never tuned on.</p>",
    "results": ul(["End-to-end local pipeline from URL to finished vertical clip with captions.",
                   f"Shot-aware reframing for basketball broadcast footage: {sum(r['wide'] for v in SHOTS.values() for r in v)} of {sum(len(v) for v in SHOTS.values())} measured shots were classified as wide in the two sources above.",
                   "Automatic QC report for every render; nothing is posted automatically.",
                   "Film Room: player detection F1 raised from 0.69 to 0.82 and ball recall from 0.48 to 0.76 (precision 1.00) on hand-labelled NBA frames; YOLO11s with ByteTrack ran at 24.4 fps on 1080p video on an RTX 2060."]),
    "limits": ul(["Content Studio's reframing still uses Haar cascades and HOG, which miss faces at sharp angles.",
                  "Film Room met three of its six perception targets: player recall, player precision and camera-cut F1 are below target, and there is no court calibration or player identification.",
                  "Its autonomous film analyst writes a study for 2 possessions in 10 and declines the rest; on an unseen game it produced none.",
                  "Moment ranking reflects the LLM's judgment, not measured audience response.",
                  "Content Studio itself has no unit tests yet (Film Room has 677)."]),
    "lessons": ul(["Measure against hand labels, including a held-out set, before believing a vision change helped.",
                   "Always design the fallback path before relying on a model.",
                   "Simple classical vision, aggregated over many frames, goes a long way for framing decisions.",
                   "Respecting content permissions has to be built into the pipeline, not left to the end."]),
    "next": ul(["Use Film Room's YOLO11 tracks for Content Studio's reframing instead of Haar/HOG.", "Court keypoint calibration so positions can be drawn on a court diagram.",
                "Add unit tests to Content Studio around crop selection and QC thresholds."]),
    "repo": "<p>Both repositories are private. Code walkthroughs are available on request.</p>",
}

DESKTOP = {
    "slug": "ano-desktop", "name": "Ano Desktop", "eyebrow": "Case study 04 · Desktop AI assistant",
    "lede": "A Windows desktop assistant built with PySide6 and QML that runs local models by default, uses tools behind explicit permissions, and keeps paid AI calls under hard budget limits.",
    "desc": "Ano Desktop: PySide6/QML desktop AI assistant with local Ollama models, tool orchestration, persistent memory, permission-gated automation and 1,700+ tests.",
    "tags": ["Python", "PySide6", "QML", "Ollama", "OpenAI API", "Claude API", "SQLite", "pytest"],
    "facts": [("Role", "Sole engineer"), ("Type", "Independent project"), ("Platform", "Windows desktop"), ("Repository", "Private")],
    "visual": '<div class="rig"><div class="pair">' + img("desk-chat.webp", "Ano Desktop answering a calendar question and offering to restart a stopped service", 380, 560, eager=True)
              + img("desk-fix.webp", "Ano Desktop asking permission before running a fix", 680, 800, eager=True) + "</div></div>",
    "titles": {},
    "overview": "<p>Ano Desktop is a personal AI assistant that lives on the Windows desktop. Ordinary conversation runs on small local models through Ollama; actions like opening apps, reading files, browsing or drafting documents go through a tool layer with permission checks; and paid models (OpenAI, Claude) are only used when explicitly requested, under hard spending caps.</p>",
    "problem": "<p>Cloud assistants are expensive to run all day and can't safely act on a local machine. I wanted an assistant that is local and free by default, can actually use the computer's tools, and never takes an action or spends money without a clear permission path.</p>",
    "objectives": ul(["Run everyday chat on local models with no per-message cost.",
                      "Give the model real tools without giving it unchecked control.",
                      "Remember useful context across sessions.",
                      "Make paid model use explicit, capped and logged."]),
    "solution": "<p>The UI is PySide6 with QML views. A routing layer sends simple commands straight to built-in handlers, conversation to a small local Qwen model, and tool tasks to a local agent model; screenshots switch to a vision model. A tool registry exposes only the tools relevant to the current task, with a <code>find_tool</code> call for the rest.</p><p>Memory is stored locally and recalled into context. Paid routes need an explicit <code>paid:</code> prefix or a menu setting, with per-call, per-task, daily and total limits recorded in a local spending ledger. Keys live in Windows Credential Manager, never in files.</p>",
    "stack": stack([("UI", "PySide6, QML"), ("Local AI", "Ollama (Qwen models), local vision model"), ("Paid AI", "OpenAI API, Claude API (opt-in)"),
                    ("Storage", "SQLite, local memory store"), ("Security", "Windows Credential Manager, permission checks, spend ledger"), ("Quality", "pytest (1,700+ tests)")]),
    "architecture": arch("Ano Desktop request routing", [[
        ("01", "Desktop UI", "PySide6 window with QML views; Stop and Pause interrupt model waits and discard late tool calls.", ["PySide6", "QML"]),
        ("02", "Router", "Built-in commands run directly; conversation goes to a small local model; actions go to a local agent model; images go to a vision model.", ["Routing", "Ollama"]),
        ("03", "Memory", "Relevant saved facts and recent context are recalled into each request.", ["SQLite", "Recall"]),
        ("04", "Tools", "Only task-relevant tools are offered; every action checks its permission and records a receipt.", ["Tool registry", "Permissions"], True),
        ("05", "Paid models", "Only with an explicit prefix or setting. Limits per call, per task, per day and in total, logged in a spending ledger.", ["OpenAI", "Claude", "Budget"]),
    ]]) + router(),
    "screens": '<div class="desk-stage reveal" data-tilt><div class="rig">'
               + '<figure class="d1">' + img("desk-chat.webp", "Ano answers a calendar question, then explains a stopped service and offers a fix", 380, 560) + "<figcaption>1 · Understands the request</figcaption></figure>"
               + '<figure class="d2">' + desk_video() + "<figcaption>2 · Shows the command, waits for Run fix</figcaption></figure>"
               + '<figure class="d3">' + img("desk-result.webp", "After approval: Fix Restart the Example service finished, Status: Running", 380, 560) + "<figcaption>3 · Reports the result</figcaption></figure>"
               + "</div></div>"
               + fig("desk-settings.webp", "AI settings: provider switch between Claude, OpenAI and Local, model choices and a price list", 1100, 894,
                     "AI settings: switch provider between Claude, OpenAI and local models. The key shown is a masked test value.")
               + '<p class="source">Recorded offscreen with the app\'s own UI test harness: the real QML interface, permission dialog and fix runner, driven with sample messages and a test service, an empty temporary memory and test values. No personal data appears, and no live model was called for these frames.</p>',
    "challenges": ul(["<strong>Slow CPU inference.</strong> Local models on a laptop CPU are slow, so the router keeps short prompts, sends only relevant tools, and gives each call a bounded time allowance that Stop can always interrupt.",
                      "<strong>Safe actions.</strong> Tools that touch the system (startup apps, files, browser) only change what the assistant owns and report honestly when they can't confirm an effect.",
                      "<strong>Cost control.</strong> Paid fallbacks were removed from ordinary messages entirely; paid use is opt-in per task."]),
    "testing": "<p><strong>1,700+ pytest tests</strong> cover routing, tool permissions, budget limits, memory, cancellation and UI-facing behavior.</p>",
    "results": "<p>Implemented and in daily use:</p><ul class=\"status-list\">"
               + "".join(f'<li><span class="pill done">Done</span><span>{t}</span></li>' for t in [
                   "PySide6 + QML desktop app with start-with-Windows option", "Local model routing through Ollama, including a vision model for screenshots",
                   "Tool orchestration with task-relevant tool selection and permission checks", "Persistent local memory and recall",
                   "Opt-in OpenAI and Claude providers with hard spending limits", "Secure key storage in Windows Credential Manager"])
               + "".join(f'<li><span class="pill plan">Planned</span><span>{t}</span></li>' for t in [
                   "Faster local inference on a GPU machine", "A plugin interface for third-party tools"]) + "</ul>",
    "limits": ul(["Local model quality and speed depend on the hardware; CPU-only runs can take minutes for hard tasks.",
                  "Windows only.", "Not packaged for other users yet."]),
    "lessons": ul(["Routing is the biggest performance lever for local AI: most requests don't need the big model.",
                   "Permissions and receipts make an agent's actions explainable after the fact."]),
    "next": ul(["Signed installer and first-run setup for other users.", "GPU-backed local inference.", "Evaluation set for tool-use accuracy."]),
    "repo": "<p>The repository is private because it includes personal data and integrations. Walkthroughs are available on request.</p>",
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
            f'<button type="button" class="skill" data-level="{lvl}" data-projects="{" ".join(ps)}" aria-pressed="false" style="{brand_vars(slug)}">'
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
            f'<div class="skill-panel" aria-live="polite"><span class="hint">Select a technology to see where I used it, or filter by project.</span></div>')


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
        return ('<div class="visual v-score" data-tilt><div class="rig">'
                + f'<div class="shot-frame s1">{img("pm-card.webp", "PropMadness: points in the last 20 games against tonight\'s line", 1079, 592)}</div>'
                + f'<div class="mini"><div class="mini-card"><div class="h"><span>Calibration, 1,518 matches</span><b>ECE {EVAL["calibrated"]["ece"]:.4f}</b></div>{reliability_chart(mini=True)}</div></div>'
                + "</div></div>")
    if slug == "ano-web-studio":
        return ('<div class="visual v-aws" data-tilt><div class="rig">'
                + f'<div class="shot-frame s1">{img("aws-leads.webp", "Ano Web Studio dashboard lead list (demo data)", 1600, 1000)}</div>'
                + '<div class="stat st1"><b data-count="11137">11,137</b>websites audited</div>'
                + '<div class="stat st2"><b data-count="314">314</b>AI design reviews</div>'
                + "</div></div>")
    if slug == "content-studio":
        return cs_tile_visual()
    return ('<div class="visual v-desk" data-tilt><div class="rig">'
            + f'<div class="w1">{img("desk-chat.webp", "Ano Desktop answering a request", 380, 560)}</div>'
            + f'<div class="w2">{img("desk-fix.webp", "Ano Desktop asking before it runs a fix", 680, 800)}</div>'
            + "</div></div>")


SUMMARIES = {
    "scorpred": "Soccer, NBA and NFL analytics: a calibrated Random Forest validated on 1,518 held-out matches and tested against bookmaker odds, plus PropMadness for player props.",
    "ano-web-studio": "Multi-agent automation that discovers businesses, audits their websites, generates a unique demo site for each and gates outreach behind an AI reviewer.",
    "content-studio": "Local video pipeline that turns long videos into captioned 9:16 clips, and Film Room: YOLO11 player detection, ByteTrack tracking and ball trajectories, benchmarked on hand-labelled frames.",
    "ano-desktop": "PySide6/QML desktop assistant: local models by default, provider switching, persistent memory and tools that ask before they act.",
}
TILE_CLS = {"scorpred": "t-score", "ano-web-studio": "t-aws", "content-studio": "t-content", "ano-desktop": "t-desk"}


def home() -> str:
    tiles = "".join(f"""<a class="tile {TILE_CLS[p['slug']]} reveal" href="/{p['slug']}/" style="--d:{i * 0.06:.2f}s">
  <div class="copy">
    <span class="tile-id">{pmark(p['slug'], 44)}<span class="kicker"><span class="n">0{i + 1}</span>{p['eyebrow'].split('·')[1].strip()}</span></span>
    <h3 style="view-transition-name:t-{p['slug']}">{p['name']}</h3>
    <p>{SUMMARIES[p['slug']]}</p>
    {tags(p['tags'][:5])}
    <span class="go">Read case study {ARROW_SVG}</span>
  </div>
  {tile_visual(p['slug'])}
</a>""" for i, p in enumerate(PROJECTS))

    body = f"""
<section class="hero"><div class="wrap hero-grid">
  <div>
    <div class="hello">
      <span class="avatar">{img("headshot.webp", f"Portrait of {NAME}", 560, 560, eager=True)}</span>
      <span class="status"><i aria-hidden="true"></i>Open to software engineering and AI roles</span>
    </div>
    <h1>{NAME}</h1>
    <p class="role">Software Engineer &amp; <b>AI Systems Developer</b></p>
    <p class="lede">I build backend systems, AI automation and data-driven tools, and I test and measure whether they actually work.</p>
    <div class="btns">
      <a class="btn btn-primary" href="#projects">View projects {ic("down")}</a>
      <a class="btn" href="{RESUME}" download>{ic("download")}Résumé</a>
      <a class="btn" href="{GITHUB}" rel="me">{ic("github")}GitHub</a>
      <a class="btn" href="{LINKEDIN}" rel="me">{ic("linkedin")}LinkedIn</a>
    </div>
    <div class="meta">
      <span>{ic("cap")}B.S. Information Technology, Strayer University · expected March 2027</span>
      <span>{ic("globe")}US based · remote, hybrid or relocation</span>
    </div>
  </div>
  <div class="stage" data-stage aria-hidden="true">
    <div class="stage-rig">
      <div class="layer l1">{img("aws-pipeline.webp", "", 1600, 1000, eager=True)}</div>
      <div class="layer l2 float d2">{img("pm-card.webp", "", 1079, 592)}</div>
      <div class="layer l3 float d3">{img("desk-chat.webp", "", 380, 560)}</div>
      <div class="chip c1 float"><b>11,207</b>businesses discovered</div>
      <div class="chip c2 float d2"><b>0.0216</b>calibration error, 1,518 matches</div>
    </div>
  </div>
</div></section>

<section id="achievements" aria-labelledby="h-ach" style="padding-top:24px"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Engineering results</span><h2 id="h-ach">Measured, not estimated</h2></div>
  <p>Numbers from my own systems' databases and test suites, counted on 8 December 2026.</p></div>
  <div class="metrics reveal">
    <div class="metric"><b data-count="11200" data-suffix="+">11,200+</b><span>businesses discovered by Ano Web Studio's lead finder</span><small>11,207 records</small></div>
    <div class="metric"><b data-count="11100" data-suffix="+">11,100+</b><span>websites audited against 19 evidence-backed rules</span><small>11,137 sites</small></div>
    <div class="metric"><b data-count="200" data-suffix="+">200+</b><span>unique responsive demo websites generated and QA-tested</span><small>216 demos · 441 versions</small></div>
    <div class="metric"><b data-count="4000" data-suffix="+">4,000+</b><span>automated tests across these projects</span><small>pytest + Playwright</small></div>
  </div>
  <p class="source">Also: 5,157 qualified leads · 314 AI design reviews with 191 automatic rebuilds · ScorPred ECE 0.0216 on a 1,518-match holdout.</p>
</div></section>

<section id="projects" aria-labelledby="h-proj"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Selected work</span><h2 id="h-proj">Projects</h2></div>
  <p>Each case study covers the problem, architecture, testing, real results and what didn't work.</p></div>
  <div class="bento">{tiles}</div>
</div></section>

<section id="skills" aria-labelledby="h-skills"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Toolkit</span><h2 id="h-skills">Technical skills</h2></div>
  <p>Tap a technology to see which projects use it. Coursework and current learning are marked separately from shipped work.</p></div>
  {skills_html()}
</div></section>

<section id="credentials" aria-labelledby="h-cred"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Professional development</span><h2 id="h-cred">Certifications</h2></div></div>
  <div class="creds">{creds_html()}</div>
  <p class="learning"><b>Currently learning:</b> cloud fundamentals (AWS and Azure). These are learning goals, not completed certifications.</p>
</div></section>

<section id="about" aria-labelledby="h-about"><div class="wrap about">
  <div class="facts">
    <span class="eyebrow">About</span>
    <h2 id="h-about">How I work</h2>
    <div class="fact"><span>Education</span><b>B.S. Information Technology, Strayer University. Expected March 2027</b></div>
    <div class="fact"><span>Focus</span><b>Backend systems, automation and applied AI</b></div>
    <div class="fact"><span>Location</span><b>United States, open to remote, hybrid or relocation</b></div>
  </div>
  <div class="text">
    <p>I'm an Information Technology undergraduate at Strayer University who learns best by building. Most of what I know about software engineering comes from projects I designed, shipped and had to keep running: a web studio's automation platform, a sports analytics app, a desktop assistant and a video pipeline.</p>
    <p>My approach is the same in each: define what \"correct\" means, write tests for it, measure the result honestly, and automate the parts that don't need a person. When a model is involved, I put deterministic checks and guardrails around it, and I report its limits as clearly as its results. ScorPred's write-up says plainly that it hasn't beaten the betting market.</p>
    <p>I'm especially interested in intelligent software systems: how to make AI agents reliable, evaluable and safe enough to act on their own. I plan to pursue graduate study in AI after my degree, and I'm looking for engineering roles where I can learn from strong teams while contributing to real production work.</p>
  </div>
</div></section>

<section id="contact" class="contact" aria-labelledby="h-contact"><div class="wrap">
  <div class="contact-card reveal">
    <div><span class="eyebrow">Contact</span><h2 id="h-contact">Let's talk</h2>
    <p>I'm open to software engineering and AI engineering roles, internships, research collaborations and graduate programs. The fastest way to reach me is email.</p></div>
    <div class="links">
      <a href="mailto:{EMAIL}">{ic("mail")}<span>{EMAIL}</span></a>
      <a href="{LINKEDIN}" rel="me">{ic("linkedin")}<span>LinkedIn</span></a>
      <a href="{GITHUB}" rel="me">{ic("github")}<span>github.com/AnoHondz</span></a>
      <a href="{BUSINESS}">{ic("globe")}<span>anowebstudio.com</span></a>
      <a href="{RESUME}" download>{ic("download")}<span>Download résumé (PDF)</span></a>
    </div>
  </div>
</div></section>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {**PERSON},
        {"@type": "ProfilePage", "url": f"{SITE}/", "name": f"{NAME}, Portfolio", "mainEntity": {"@type": "Person", "name": NAME}},
        *[{"@type": "CreativeWork", "name": p["name"], "url": f"{SITE}/{p['slug']}/", "description": p["desc"],
           "author": {"@type": "Person", "name": NAME}} for p in PROJECTS]]}
    return page(path="/", title=f"{NAME} · Software Engineer & AI Systems Developer",
                description="Portfolio of Anotida Hondonga: software engineering and AI systems projects with real architecture, testing and measured results.",
                body=body, jsonld=ld)


def main() -> None:
    (OUT / "index.html").write_text(home(), encoding="utf-8")
    for i, p in enumerate(PROJECTS):
        d = OUT / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(case_study(p, PROJECTS[i - 1], PROJECTS[(i + 1) % len(PROJECTS)]), encoding="utf-8")
    print("built", 1 + len(PROJECTS), "pages")


if __name__ == "__main__":
    main()

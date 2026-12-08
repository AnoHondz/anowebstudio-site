"""Builds the static portfolio pages in /portfolio from the content below (shared header, footer and metadata).

    python tools/build_portfolio.py

Plain HTML output, no runtime dependencies. Every number here was checked against the project's own data or
reports (see tools/VERIFICATION.md) and should be re-checked before it is changed.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "portfolio"
SITE = "https://anowebstudio.com"
NAME = "Anotida Hondonga"
EMAIL = "hondonga05@gmail.com"
GITHUB = "https://github.com/AnoHondz"
LINKEDIN = "https://www.linkedin.com/in/anotida-hondonga-517666302/"
RESUME = "/portfolio/Anotida-Hondonga-Resume.pdf"

# ------------------------------------------------------------------ icons (inline SVG, stroke = currentColor)
def ic(name: str) -> str:
    p = {
        "github": '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
        "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
        "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
        "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
        "arrow": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
        "down": '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
        "back": '<path d="M19 12H5"/><path d="m12 19-7-7 7-7"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
        "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
        "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
        "cap": '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
        "award": '<circle cx="12" cy="8" r="6"/><path d="M15.5 13 17 22l-5-3-5 3 1.5-9"/>',
        "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 0 20M12 2a15.3 15.3 0 0 0 0 20"/>',
        "ext": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    }[name]
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{p}</svg>')


ARROW_SVG = ic("arrow")

# ------------------------------------------------------------------ layout
def page(*, path: str, title: str, description: str, body: str, jsonld: dict, nav: str = "", og_image: str = "/portfolio/assets/img/og.jpg") -> str:
    url = f"{SITE}{path}"
    navlinks = [("/portfolio/#projects", "Projects"), ("/portfolio/#skills", "Skills"), ("/portfolio/#about", "About"),
                ("/portfolio/#contact", "Contact")]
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
<link rel="icon" href="/portfolio/assets/img/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="{'profile' if path == '/portfolio/' else 'article'}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#fbfbfa" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b0c0f" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600&family=Instrument+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/portfolio/assets/portfolio.css">
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap">
    <a class="brand" href="/portfolio/"><span class="dot" aria-hidden="true">AH</span>{NAME}</a>
    <nav aria-label="Portfolio"><ul class="nav">{nav_html}</ul></nav>
    <a class="btn" href="{RESUME}" download>{ic("download")}<span>Résumé</span></a>
    <button class="icon-btn" type="button" data-theme-toggle aria-label="Switch theme"><span class="theme-moon">{ic("moon")}</span><span class="theme-sun">{ic("sun")}</span></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <span>© <span id="yr">2026</span> {NAME}</span>
    <span><a href="{GITHUB}" rel="me">GitHub</a> · <a href="{LINKEDIN}" rel="me">LinkedIn</a> · <a href="mailto:{EMAIL}">Email</a> · <a href="/">Ano Web Studio</a></span>
  </div>
</footer>
<script src="/portfolio/assets/portfolio.js"></script>
</body>
</html>
"""


PERSON = {
    "@type": "Person", "name": NAME, "url": f"{SITE}/portfolio/", "email": f"mailto:{EMAIL}",
    "jobTitle": "Software Engineer & AI Systems Developer", "image": f"{SITE}/portfolio/assets/img/headshot.webp",
    "sameAs": [GITHUB, LINKEDIN],
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "Strayer University"},
    "knowsAbout": ["Python", "TypeScript", "React", "FastAPI", "Flask", "SQL", "Machine learning", "AI agents", "Computer vision"],
}


def img(src: str, alt: str, w: int, h: int, cls: str = "", eager: bool = False) -> str:
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="/portfolio/assets/img/{src}" alt="{alt}" width="{w}" height="{h}" {load} decoding="async"{f" class={cls!r}" if cls else ""}>'


def fig(src: str, alt: str, w: int, h: int, caption: str) -> str:
    return f'<figure><div class="frame">{img(src, alt, w, h)}</div><figcaption>{caption}</figcaption></figure>'


def arch(label: str, rows: list[list[tuple]], note: str = "Select a stage to see what it does") -> str:
    """rows: list of rows; each row a list of (key, title, detail, tech, gate?)"""
    out = [f'<div class="arch" role="group" aria-label="{label}"><div class="arch-label"><span>{label}</span><span>{note}</span></div>']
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


SECTIONS = [("overview", "Overview"), ("problem", "Problem"), ("objectives", "Objectives"), ("solution", "Solution"),
            ("stack", "Technology"), ("architecture", "Architecture"), ("screens", "Screens"), ("challenges", "Challenges"),
            ("testing", "Testing"), ("results", "Results"), ("limits", "Limitations"), ("lessons", "Lessons"),
            ("next", "Next steps"), ("repo", "Repository")]


def case_study(p: dict, prev: dict, nxt: dict) -> str:
    toc = "".join(f'<li><a href="#{k}">{t}</a></li>' for k, t in SECTIONS)
    secs = "".join(f'<section id="{k}" aria-labelledby="h-{k}"><h2 id="h-{k}">{p["titles"].get(k, t)}</h2>{p[k]}</section>'
                   for k, t in SECTIONS)
    facts = "".join(f"<div><span>{a}</span><b>{b}</b></div>" for a, b in p["facts"])
    body = f"""
<div class="cs-hero"><div class="wrap">
  <a class="crumb" href="/portfolio/#projects">{ic("back")}<span>All projects</span></a>
  <span class="eyebrow">{p["eyebrow"]}</span>
  <h1>{p["name"]}</h1>
  <p class="lede">{p["lede"]}</p>
  {tags(p["tags"])}
  <div class="facts-row">{facts}</div>
</div></div>
<div class="wrap cs-layout">
  <nav class="toc" aria-label="On this page"><ol>{toc}</ol></nav>
  <article class="cs-body">{secs}
    <div class="next">
      <a href="/portfolio/{prev["slug"]}/"><span>← Previous</span><b>{prev["name"]}</b></a>
      <a href="/portfolio/{nxt["slug"]}/"><span>Next →</span><b>{nxt["name"]}</b></a>
    </div>
  </article>
</div>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CreativeWork", "name": p["name"], "headline": p["lede"], "url": f"{SITE}/portfolio/{p['slug']}/",
         "author": {"@type": "Person", "name": NAME, "url": f"{SITE}/portfolio/"}, "keywords": ", ".join(p["tags"]),
         "inLanguage": "en", **({"codeRepository": p["repo_url"]} if p.get("repo_url") else {})},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Portfolio", "item": f"{SITE}/portfolio/"},
            {"@type": "ListItem", "position": 2, "name": p["name"], "item": f"{SITE}/portfolio/{p['slug']}/"}]}]}
    return page(path=f"/portfolio/{p['slug']}/", title=f"{p['name']} · Case study · {NAME}", description=p["desc"],
                body=body, jsonld=ld, nav="Projects")


# ================================================================== PROJECTS
SCORPRED = {
    "slug": "scorpred", "name": "ScorPred", "eyebrow": "Case study 01 · Sports analytics",
    "lede": "A soccer, NBA and NFL analysis platform with a React dashboard, a Flask API and a calibrated machine-learning pipeline, built to report what the model can and cannot do.",
    "desc": "ScorPred: sports analytics platform with a calibrated Random Forest, chronological validation, market comparison and 1,100+ automated tests.",
    "tags": ["Python", "Flask", "SQLAlchemy", "scikit-learn", "React 19", "TypeScript", "Tailwind", "Playwright", "pytest"],
    "facts": [("Role", "Sole engineer"), ("Type", "Independent project"), ("Stack", "Flask API · React SPA"), ("Repository", "Public on GitHub")],
    "repo_url": "https://github.com/AnoHondz/scorpred",
    "titles": {},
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
    ]]),
    "screens": fig("pm-chart.webp", "PropMadness player view: Victor Wembanyama's last 20 games against a 30.5-point line, with Memphis's defence ranks against forwards", 1390, 715, "PropMadness player view on the 8 December 2026 board: last 20 games against the line (green cleared, red missed) and how the opponent defends the position.")
               + fig("pm-lines.webp", "PropMadness line breakdown with odds, ScorPred probability, last-10 chart, hit rates, matchup and the case for and against", 1390, 1230, "Line breakdown: the book's price next to ScorPred's probability, recent form, hit rates, matchup, and a written case for and against the bet.")
               + '<div class="gallery wide-narrow">' + fig("pm-gamelog.webp", "PropMadness game log, season splits and head-to-head history", 1390, 980, "Game log, season splits and every recent meeting with tonight's opponent.")
               + fig("pm-phone.webp", "PropMadness player view on a phone", 520, 1037, "The same analysis on a phone.") + "</div>",
    "challenges": ul(["<strong>Leakage.</strong> Early experiments mixed future matches into rolling features. Fixing the windows and grouping by date lowered accuracy but made the numbers real.",
                      "<strong>Draws.</strong> The calibrated model never picked a draw as its top class in the test window. That is reported as a limitation rather than hidden by threshold tricks.",
                      "<strong>Unreliable providers.</strong> Public sports APIs change and rate-limit. Each client now raises explicit errors with timeouts and retries, and the UI shows missing data as missing.",
                      "<strong>A probability that just echoed the market.</strong> An audit of the player-prop numbers found ScorPred's percentage mostly tracked the sportsbook's own price (same AUC, slightly lower accuracy), so it couldn't spot a mispriced line. I added an independent projection that never sees a price: projected minutes × per-minute rate × opponent factor, with a negative-binomial spread fitted per stat on earlier games and computed only from games before each date, so it can be backtested honestly.",
                      "<strong>Audit trail.</strong> Locked, atomic writes were needed so a recorded prediction can't be edited after kickoff."]),
    "testing": "<p>The backend suite has <strong>1,100+ pytest tests</strong> that isolate their database and history, block live network requests and disable background jobs. The frontend has <strong>10 Playwright end-to-end specs</strong> covering navigation, prediction layout, the prediction lifecycle and readiness states, run against a Vite dev server.</p>",
    "results": "<p>Evaluation generated on 2026-10-16 from a historical dataset ending 2026-04-19:</p>"
               + '<div class="table-wrap"><table class="data"><thead><tr><th>Measurement</th><th class="num">Model</th><th class="num">Reference</th></tr></thead><tbody>'
               + '<tr><td>Test accuracy (1,518 matches)</td><td class="num">52.0%</td><td class="num">43.7% majority baseline</td></tr>'
               + '<tr><td>Winners picked vs bookmakers</td><td class="num">52.0%</td><td class="num">54.2%</td></tr>'
               + '<tr><td>Log loss (lower is better)</td><td class="num">1.003</td><td class="num">0.973 bookmakers</td></tr>'
               + '<tr><td>Brier score (3-class average)</td><td class="num">0.1995</td><td class="num">—</td></tr>'
               + '<tr><td>Expected calibration error</td><td class="num">0.0216</td><td class="num">—</td></tr></tbody></table></div>'
               + '<div class="callout"><b>No betting edge is established.</b> The model beats a naive baseline and is well calibrated, but its probabilities are worse than the market\'s in every league (log-loss gap 0.029, 95% interval 0.021–0.037). Flat stakes on every pick returned −3.9% (95% interval −9.2% to +1.4%).</div>',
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
    "repo": f'<p>The source is public: <a href="https://github.com/AnoHondz/scorpred">github.com/AnoHondz/scorpred</a>. The newest development happens in a private monorepo, so the public repository may lag behind the version described here.</p>',
}

AWS = {
    "slug": "ano-web-studio", "name": "Ano Web Studio", "eyebrow": "Case study 02 · AI business automation",
    "lede": "A multi-agent platform that finds local businesses, audits their websites, designs a custom demo site for each one, has an AI reviewer check it, and handles the outreach.",
    "desc": "Ano Web Studio: Python/FastAPI and React automation platform that discovered 11,200+ businesses, audited 11,100+ websites and generated 200+ demo sites, gated by an AI reviewer.",
    "tags": ["Python", "FastAPI", "SQLite", "React", "TypeScript", "Playwright", "Claude API", "Jinja2", "pytest"],
    "facts": [("Role", "Founder & sole engineer"), ("Type", "Production business tool"), ("Stack", "FastAPI · React · SQLite"), ("Repository", "Private")],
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
        ("04", "Build", "A brand reader and an art director plan a unique design per business; the site engine renders a responsive demo with their real details.", ["Jinja2", "Claude", "Art direction"]),
    ], [
        ("05", "Browser QA", "Playwright opens each demo at desktop and phone sizes and checks for broken links, overflow, missing images and layout problems.", ["Playwright", "Screenshots"]),
        ("06", "AI reviewer", "Compares the demo with the business's real website screenshots: are the audit findings true, does the demo fit the business, is anything broken? It approves, or sends notes back for one automatic rebuild.", ["Claude Sonnet", "Vision"], True),
        ("07", "Outreach", "Only approved demos reach the sales agent, which writes a grounded email (only verified findings), attaches a private preview link and sends within daily limits.", ["SMTP", "Private links", "Daily cap"]),
        ("08", "Replies", "Incoming replies are classified, a draft answer is written, and the owner is notified on their phone.", ["Inbox", "Notifications"]),
    ]]),
    "screens": fig("aws-dashboard.webp", "Ano Web Studio command center showing businesses found, websites tested, qualified leads and spend", 792, 610, "Command center (November 2026 snapshot): every stage's throughput and the month's spend against its cap.")
               + fig("aws-demos.webp", "Grid of eight different generated demo website designs", 1400, 938, "Generated demos: each business gets its own layout, type and colour direction instead of a template.")
               + fig("aws-before-after.webp", "Before and after comparison of a generated demo site", 1200, 1159, "Engine upgrade, before and after: the same business rendered by an older and a newer version of the site engine."),
    "challenges": ul(["<strong>Never fabricate.</strong> Early drafts quoted audit findings that weren't true on the live site. The reviewer now verifies each finding against a screenshot, and the sales agent only quotes confirmed ones.",
                      "<strong>Unique designs at low cost.</strong> Template output looked generic. A brand-reading step and an art-director model now plan each site, while deterministic code does the rendering.",
                      "<strong>Safe automation.</strong> Removing the human review step meant building guardrails first: a permission gate on every side effect, budget checks before paid calls, daily send limits and a send-time check that blocks any business whose demo failed review.",
                      "<strong>Running on a laptop.</strong> Long builds and audits had to share a laptop. A memory-aware job queue, a watchdog and restart ordering keep the server responsive."]),
    "testing": "<p><strong>500+ pytest tests</strong> run against local fixture websites with no network access: permission gates, approval binding, budget limits, email wording, the host guard, the reviewer's approve and fix paths, and site rendering for every engine. Every generated demo also passes automated Playwright QA at two screen sizes before the reviewer sees it.</p>",
    "results": results([("11,207", "businesses discovered across 71 cities and 13 categories"), ("11,137", "websites audited, 19,976 evidence-backed findings"),
                        ("5,157", "leads qualified by the scoring model"), ("216", "unique demo websites generated (440 versions)"),
                        ("313", "AI reviews; 292 sent back with fixes"), ("191", "demos rebuilt automatically after review")])
               + '<p class="source">Counted from the production database on 2026-12-07.</p>'
               + '<div class="callout ok"><b>The reviewer is strict on purpose.</b> It approved 21 of 313 demos on first review and returned the rest with specific notes. That catches problems before an email is sent, at about one cent per review.</div>',
    "limits": ul(["Discovery so far covers one metro area (the Richmond, Virginia region); the system itself isn't tied to a location.",
                  "Website audits check technical and usability signals, not business outcomes.",
                  "The reviewer is itself a model and can be wrong; uncertain findings are marked \"can't tell\" and never quoted.",
                  "Conversion results from outreach are still early and are not reported here."]),
    "lessons": ul(["Guardrails have to exist before you remove a human from the loop, not after.",
                   "Let models make judgement calls and let deterministic code do the rendering, checking and sending.",
                   "Recording evidence for every automated claim makes the whole system easier to trust and debug."]),
    "next": ul(["Expand discovery to more regions with the same pipeline.",
                "Measure which design directions get replies, and feed that back into the art director.",
                "Package the reviewer as a reusable QA service for other site generators."]),
    "repo": "<p>The repository is private because it contains customer data and business logic. I'm happy to walk through the code and architecture in an interview.</p>",
}

CONTENT = {
    "slug": "content-studio", "name": "Ano Content Studio", "eyebrow": "Case study 03 · Video intelligence",
    "lede": "A local video pipeline that transcribes long videos, uses a local language model to find the best moments, analyses each shot with computer vision and renders captioned vertical clips, with automated quality checks.",
    "desc": "Ano Content Studio: local video pipeline using faster-whisper, a local Qwen model via Ollama, OpenCV shot analysis and FFmpeg rendering with automated QC.",
    "tags": ["Python", "OpenCV", "faster-whisper", "Ollama", "Qwen", "FFmpeg", "yt-dlp", "NumPy"],
    "facts": [("Role", "Sole engineer"), ("Type", "Independent project"), ("Runs on", "CPU-only laptop, fully local"), ("Repository", "Private")],
    "titles": {},
    "overview": "<p>Content Studio turns long-form video into short vertical clips. It downloads a source, transcribes it with faster-whisper, asks a local Qwen model (through Ollama) to rank moments, analyses each shot with OpenCV to decide where to crop, finds the music's beats for cut timing, and renders captioned 9:16 clips with FFmpeg.</p><p>Everything runs on a CPU-only laptop with free, local models: no paid API is needed to run it.</p>",
    "problem": "<p>Finding the best 30 seconds in an hour of footage and reframing a 16:9 broadcast into 9:16 without losing the action is slow manual editing. I wanted to see how far a fully local pipeline could automate it, and how to make it fail safely when the vision or language model is unsure.</p>",
    "objectives": ul(["Transcribe long sources locally with word-level timestamps.",
                      "Rank candidate moments with a local LLM, with a deterministic fallback when it's unavailable.",
                      "Reframe 16:9 footage to 9:16 by detecting faces, people and motion, not by cropping the centre.",
                      "Block bad renders automatically before they reach a human."]),
    "solution": "<p>A Python CLI orchestrates worker processes. The transcription worker runs faster-whisper; the moment finder sends transcript windows to Qwen through Ollama's local API and falls back to a speech-density heuristic if the model is down. The shot worker samples frames and measures, for each shot, how much of the frame is hardwood floor (wide basketball broadcast shots), the largest face (Haar cascades), the tallest person (OpenCV's HOG people detector) and motion, then chooses the crop centre.</p><p>A beat worker computes an onset envelope from spectral flux and estimates tempo by autocorrelation, so cuts land on the beat. FFmpeg renders the clip with word-by-word captions.</p>",
    "stack": stack([("Language", "Python 3.12"), ("Speech", "faster-whisper (local)"), ("Language model", "Qwen via Ollama (local)"),
                    ("Vision", "OpenCV Haar cascades, HOG people detector, frame differencing"), ("Audio", "NumPy spectral-flux onsets, autocorrelation tempo"),
                    ("Media", "FFmpeg, yt-dlp, ffprobe")]),
    "architecture": arch("Content Studio processing pipeline", [[
        ("01", "Source", "Downloads only the requested section of a source video, tagged with a permission level (own, campaign, allowed or unknown).", ["yt-dlp", "Permissions"]),
        ("02", "Transcribe", "faster-whisper produces word-level timestamps on CPU (about 7–8 minutes per 8 minutes of audio).", ["faster-whisper"]),
        ("03", "Find moments", "A local Qwen model ranks transcript windows; if Ollama is unavailable, a speech-density heuristic takes over.", ["Ollama", "Qwen", "Fallback"]),
        ("04", "Shot analysis", "Samples frames per shot: floor share, biggest face, tallest person, motion. Picks a 9:16 crop centre: face first, then person, then motion centroid.", ["OpenCV", "Haar", "HOG"]),
        ("05", "Render", "Beat-aligned cuts, word-by-word captions and a hook title, rendered with FFmpeg.", ["FFmpeg", "Beat tracking"]),
        ("06", "Quality check", "ffprobe and FFmpeg filters block wrong size or codec, missing or silent audio, black frames and wrong length. Unknown-permission sources stay drafts.", ["ffprobe", "blackdetect", "volumedetect"], True),
    ]]),
    "screens": '<div class="callout">No screenshots or sample renders are shown: the clips are made from other creators\' footage and aren\'t mine to republish. The diagram above shows the real pipeline, and I can demo it live.</div>',
    "challenges": ul(["<strong>Uncertain detections.</strong> Single-frame face detections are noisy, so the crop uses the median of the largest face across samples, which ignores one-frame false positives, and falls back from face to person to motion.",
                      "<strong>Model availability.</strong> The local LLM can be slow or offline, so every model call has a deterministic fallback.",
                      "<strong>Platform limits.</strong> Windows Application Control blocked a fresh speech-library install, so transcription runs in an isolated worker process using an allowed environment.",
                      "<strong>CPU-only.</strong> Downloading and transcribing only the requested section keeps a laptop run practical."]),
    "testing": "<p>Quality assurance is automated at the output: every render passes a QC report (resolution, codecs, audio level, black-frame detection, duration) saved beside the video. Failed renders are marked failed, and anything from a source without clear permission stays a draft. There is no unit-test suite yet, which is the next thing I'd add.</p>",
    "results": ul(["End-to-end local pipeline from URL to finished vertical clip with captions.",
                   "Shot-aware reframing for basketball broadcast footage (wide floor shots versus close-ups).",
                   "Automatic QC report for every render; nothing is posted automatically."]),
    "limits": ul(["Haar cascades and HOG are fast but less accurate than modern deep detectors; they miss faces at sharp angles.",
                  "There is no ball tracking or player identification.",
                  "Moment ranking reflects the LLM's judgement, not measured audience response.",
                  "No automated unit tests yet."]),
    "lessons": ul(["Always design the fallback path before relying on a model.",
                   "Simple classical vision, aggregated over many frames, goes a long way for framing decisions.",
                   "Respecting content permissions has to be built into the pipeline, not left to the end."]),
    "next": ul(["Replace Haar/HOG with a modern detector (for example YOLO) and add ball tracking for sports footage.",
                "Add unit tests around crop selection and QC thresholds.",
                "Use a local vision-language model to describe shots, not just measure them."]),
    "repo": "<p>The repository is private. Code walkthroughs are available on request.</p>",
}

DESKTOP = {
    "slug": "ano-desktop", "name": "Ano Desktop", "eyebrow": "Case study 04 · Desktop AI assistant",
    "lede": "A Windows desktop assistant built with PySide6 and QML that runs local models by default, uses tools behind explicit permissions, and keeps paid AI calls under hard budget limits.",
    "desc": "Ano Desktop: PySide6/QML desktop AI assistant with local Ollama models, tool orchestration, persistent memory, permission-gated automation and 1,700+ tests.",
    "tags": ["Python", "PySide6", "QML", "Ollama", "OpenAI API", "Claude API", "SQLite", "pytest"],
    "facts": [("Role", "Sole engineer"), ("Type", "Independent project"), ("Platform", "Windows desktop"), ("Repository", "Private")],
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
    ]]),
    "screens": '<div class="callout">No public screenshots yet: the live app shows personal files and conversations. The diagram above reflects the implemented architecture.</div>',
    "challenges": ul(["<strong>Slow CPU inference.</strong> Local models on a laptop CPU are slow, so the router keeps short prompts, sends only relevant tools, and gives each call a bounded time allowance that Stop can always interrupt.",
                      "<strong>Safe actions.</strong> Tools that touch the system (startup apps, files, browser) only change what the assistant owns and report honestly when they can't confirm an effect.",
                      "<strong>Cost control.</strong> Paid fallbacks were removed from ordinary messages entirely; paid use is opt-in per task."]),
    "testing": "<p><strong>1,700+ pytest tests</strong> cover routing, tool permissions, budget limits, memory, cancellation and UI-facing behaviour.</p>",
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

LIFTS = {
    "slug": "ano-lifts", "name": "Ano Lifts", "eyebrow": "Case study 05 · Full-stack application",
    "lede": "A mobile-first workout planner and tracker with a FastAPI backend, SQLAlchemy models and migrations, token authentication and a Next.js frontend.",
    "desc": "Ano Lifts: full-stack workout tracker with Next.js, FastAPI, SQLAlchemy 2, Alembic migrations, JWT auth and 19 API tests.",
    "tags": ["Python", "FastAPI", "SQLAlchemy 2", "Alembic", "Next.js 15", "React 19", "TypeScript", "pytest"],
    "facts": [("Role", "Sole developer"), ("Type", "Course project (CIS375)"), ("Stack", "Next.js · FastAPI · SQL"), ("Repository", "Private")],
    "titles": {},
    "overview": "<p>Ano Lifts plans a Push / Pull / Legs rotation, shows today's workout with sets, reps and rest, records each set as it's done, and tracks history and body weight. I built it for my CIS375 course at Strayer University as a complete full-stack application.</p>",
    "problem": "<p>Gym notes apps don't know your program: you have to remember what's next and what you lifted last time. The goal was an app that tells you today's workout, shows last session's numbers next to each exercise, and keeps every user's data separate and consistent.</p>",
    "objectives": ul(["Design a relational data model for programs, sessions and sets.",
                      "Build a documented REST API with authentication.",
                      "Keep data consistent: no duplicate sets, no editing finished workouts, no cross-user access.",
                      "Make the frontend usable one-handed on a phone."]),
    "solution": "<p>The FastAPI backend uses Pydantic schemas and SQLAlchemy 2 models with Alembic migrations (SQLite locally, PostgreSQL in production). Login issues signed tokens; every query is scoped to the signed-in user. A unique constraint on (session, exercise, set number) makes saving a set idempotent, so a retried request can't create duplicates. The next workout is chosen by a rule-based rotation after each completed session.</p><p>The Next.js 15 + React 19 frontend shows the previous performance beside each exercise and handles offline errors without losing input.</p>",
    "stack": stack([("Frontend", "Next.js 15, React 19, TypeScript"), ("Backend", "Python 3.12, FastAPI, Pydantic"),
                    ("Database", "SQLAlchemy 2, Alembic; SQLite / PostgreSQL"), ("Auth", "Hashed passwords, signed tokens"), ("Quality", "pytest (19 API tests), TypeScript checks")]),
    "architecture": arch("Ano Lifts request flow", [[
        ("01", "Next.js app", "Mobile-first screens: today's workout, set logging, history and body weight.", ["Next.js", "React", "TypeScript"]),
        ("02", "FastAPI", "REST endpoints for auth, program, sessions, sets, history and body weight, documented with OpenAPI.", ["FastAPI", "Pydantic", "OpenAPI"]),
        ("03", "Auth", "Passwords are hashed; signed tokens identify the user; every query is scoped to that user.", ["Tokens", "Scoping"], True),
        ("04", "Data model", "Users, program days, exercises, sessions, set logs and body-weight entries. A unique constraint keeps set saves idempotent.", ["SQLAlchemy 2", "Alembic", "PostgreSQL"]),
    ]]),
    "screens": '<div class="gallery">'
               + fig("lifts-dashboard.webp", "Ano Lifts today screen with the Push Day workout", 420, 909, "Today's workout")
               + fig("lifts-logging.webp", "Ano Lifts set logging with last session's numbers", 420, 909, "Logging sets with last time shown")
               + fig("lifts-offline.webp", "Ano Lifts offline error message keeping entered values", 420, 909, "Offline error keeps the input")
               + fig("lifts-history.webp", "Ano Lifts workout history with volume", 420, 909, "History and volume") + "</div>"
               + '<div class="gallery two">' + fig("lifts-api.webp", "Ano Lifts OpenAPI documentation", 800, 729, "Interactive API documentation")
               + fig("lifts-model.webp", "Ano Lifts entity relationship diagram", 800, 447, "Data model") + "</div>",
    "challenges": ul(["<strong>Duplicate saves.</strong> Retries on a bad connection could save a set twice; a database unique constraint made the operation idempotent.",
                      "<strong>Data isolation.</strong> Every endpoint scopes queries to the signed-in user, with a test proving users can't read or change each other's workouts.",
                      "<strong>Workout lifecycle.</strong> Rules stop finishing an empty workout or editing a finished one."]),
    "testing": "<p><strong>19 pytest API tests</strong> cover registration and login, validation, the workout lifecycle, rotation to the next day, and isolation between users. All 19 pass. The frontend is type-checked with <code>tsc</code>.</p>",
    "results": results([("19 / 19", "API tests passing"), ("6", "related tables with migrations"), ("4", "core screens on mobile")]),
    "limits": ul(["Next-workout selection is a fixed rotation, not a personalised recommendation model.",
                  "Built and tested for a course; not deployed for public users."]),
    "lessons": ul(["Constraints in the database are more reliable than checks in application code alone.",
                   "Writing the isolation test first makes multi-user bugs much less likely."]),
    "next": ul(["Progressive-overload suggestions based on logged history.", "Offline queue that syncs when the connection returns.", "Deployment with PostgreSQL."]),
    "repo": "<p>The repository is private as coursework. Code is available to reviewers on request.</p>",
}

PROJECTS = [SCORPRED, AWS, CONTENT, DESKTOP, LIFTS]


# ================================================================== HOME
def home() -> str:
    cards = []
    shots = {
        "scorpred": img("pm-card.webp", "PropMadness player analysis: points in the last 20 games against tonight's line", 1079, 592),
        "ano-web-studio": img("aws-demos.webp", "Grid of generated demo website designs", 1400, 938),
        "content-studio": '<div class="diagram-thumb">' + mini_flow(["Transcribe", "Rank moments", "Shot analysis", "Render", "QC"]) + "</div>",
        "ano-desktop": '<div class="diagram-thumb">' + mini_flow(["QML UI", "Router", "Memory", "Tools", "Budget"]) + "</div>",
        "ano-lifts": img("lifts-dashboard.webp", "Ano Lifts today screen on a phone", 420, 909),
    }
    summaries = {
        "scorpred": "Soccer, NBA and NFL analytics: a calibrated Random Forest tested against bookmaker odds, plus PropMadness, a player-prop workspace built on 20-game form, matchup and minutes data.",
        "ano-web-studio": "Multi-agent automation that discovers businesses, audits their websites, generates a unique demo site for each and gates outreach behind an AI reviewer.",
        "content-studio": "Local video pipeline: Whisper transcription, a local LLM to rank moments, OpenCV shot analysis for 9:16 reframing, FFmpeg rendering and automated QC.",
        "ano-desktop": "PySide6/QML desktop assistant with local models by default, permission-checked tools, persistent memory and capped, opt-in paid AI.",
        "ano-lifts": "Full-stack workout tracker: Next.js frontend, FastAPI and SQLAlchemy backend, migrations, token auth and isolation tests.",
    }
    for i, p in enumerate(PROJECTS):
        featured = " featured" if i == 0 else ""
        contain = " contain" if p["slug"] == "ano-lifts" else ""
        cards.append(f"""<a class="project{featured} reveal" href="/portfolio/{p['slug']}/">
  <div class="body">
    <span class="kicker"><span class="n">0{i + 1}</span>{p['eyebrow'].split('·')[1].strip()}</span>
    <h3>{p['name']}</h3>
    <p>{summaries[p['slug']]}</p>
    {tags(p['tags'][:6])}
    <span class="go">Read case study <span aria-hidden="true">→</span></span>
  </div>
  <div class="shot{contain}">{shots[p['slug']]}</div>
</a>""")

    skills = [
        ("Languages", [("Python", "primary"), ("TypeScript", "projects"), ("JavaScript", "projects"), ("SQL", "projects"), ("Java", "coursework"), ("HTML & CSS", "projects")]),
        ("Backend", [("FastAPI", "projects"), ("Flask", "projects"), ("REST API design", "projects"), ("SQLAlchemy & Alembic", "projects"), ("Authentication", "projects"), ("Object-oriented design", "projects")]),
        ("Frontend", [("React", "projects"), ("Next.js", "projects"), ("Responsive web", "projects"), ("Accessibility", "projects"), ("Tailwind CSS", "projects")]),
        ("AI & machine learning", [("Claude API & OpenAI API", "projects"), ("AI agent workflows", "projects"), ("Ollama & local LLMs", "projects"), ("scikit-learn & calibration", "projects"), ("Computer vision (OpenCV)", "projects"), ("Whisper", "projects")]),
        ("Data", [("SQLite", "projects"), ("PostgreSQL", "projects"), ("MySQL", "coursework"), ("pandas", "projects"), ("MongoDB", "learning")]),
        ("Engineering practice", [("Git & GitHub", "daily"), ("pytest", "projects"), ("Playwright", "projects"), ("FFmpeg", "projects"), ("VS Code & IntelliJ", "daily")]),
    ]
    skill_html = "".join(
        f'<div class="skill reveal"><h3>{h}</h3><ul>' + "".join(f"<li>{n}<em>{lvl}</em></li>" for n, lvl in items) + "</ul></div>"
        for h, items in skills)

    creds = [("Building AI Agents with MongoDB", "MongoDB · November 2026"),
             ("Claude Academy: Claude Code 101", "Anthropic · November 2026"),
             ("Introduction to Generative AI", "Google Cloud Skills Boost · November 2026"),
             ("Complete 2026 Python Bootcamp: Learn Python from Scratch", "Udemy")]
    cred_html = "".join(f'<div class="cred reveal"><span class="ic">{ic("award")}</span><div><h3>{t}</h3><p>{s}</p></div></div>' for t, s in creds)

    body = f"""
<section class="hero"><div class="wrap hero-grid">
  <div>
    <span class="status"><i aria-hidden="true"></i>Open to software engineering and AI roles: remote, hybrid or relocation</span>
    <h1>{NAME}</h1>
    <p class="role">Software Engineer &amp; AI Systems Developer</p>
    <p class="lede">Building intelligent software, scalable backend systems and AI-powered automation that solve real-world problems.</p>
    <div class="btns">
      <a class="btn btn-primary" href="#projects">View projects {ic("down")}</a>
      <a class="btn" href="{RESUME}" download>{ic("download")}Download résumé</a>
      <a class="btn" href="{GITHUB}" rel="me">{ic("github")}GitHub</a>
      <a class="btn" href="{LINKEDIN}" rel="me">{ic("linkedin")}LinkedIn</a>
      <a class="btn" href="#contact">{ic("mail")}Contact</a>
    </div>
    <div class="meta">
      <span>{ic("cap")}B.S. Information Technology, Strayer University · expected March 2027</span>
      <span>{ic("globe")}Based in the US · open to work anywhere</span>
    </div>
  </div>
  <div class="portrait">{img("headshot.webp", f"Portrait of {NAME}", 560, 560, eager=True)}</div>
</div></section>

<section id="achievements" aria-labelledby="h-ach"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Engineering results</span><h2 id="h-ach">Measured, not estimated</h2></div>
  <p>Numbers from my own systems' databases and test suites, counted on 7 December 2026.</p></div>
  <div class="metrics reveal">
    <div class="metric"><b>11,200+</b><span>businesses discovered by Ano Web Studio's lead finder</span><small>11,207 records</small></div>
    <div class="metric"><b>11,100+</b><span>websites audited against 19 evidence-backed rules</span><small>11,137 sites</small></div>
    <div class="metric"><b>200+</b><span>unique responsive demo websites generated and QA-tested</span><small>216 demos · 440 versions</small></div>
    <div class="metric"><b>3,400+</b><span>automated tests across my projects</span><small>pytest + Playwright</small></div>
  </div>
  <p class="source">Also: 5,157 qualified leads · 313 AI design reviews with 191 automatic rebuilds · ScorPred ECE 0.0216 on a 1,518-match holdout.</p>
</div></section>

<section id="projects" aria-labelledby="h-proj"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Selected work</span><h2 id="h-proj">Projects</h2></div>
  <p>Each case study covers the problem, architecture, testing, real results and what didn't work.</p></div>
  <div class="projects">{''.join(cards)}</div>
</div></section>

<section id="skills" aria-labelledby="h-skills"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Toolkit</span><h2 id="h-skills">Technical skills</h2></div>
  <p>Grouped by how I've used them, so you can see what's backed by shipped projects.</p></div>
  <div class="skills">{skill_html}</div>
  <p class="legend"><b>projects</b>: used in the projects above · <b>coursework</b>: used in university assignments · <b>learning</b>: currently studying.</p>
</div></section>

<section id="credentials" aria-labelledby="h-cred"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Professional development</span><h2 id="h-cred">Certifications</h2></div></div>
  <div class="creds">{cred_html}</div>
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
    <p>I'm especially interested in intelligent software systems: how to make AI agents reliable, evaluable and safe enough to act on their own. I plan to pursue graduate study in AI after my degree, and I'm looking for engineering roles where I can learn from strong teams while contributing from day one.</p>
  </div>
</div></section>

<section id="contact" class="contact" aria-labelledby="h-contact"><div class="wrap">
  <div class="contact-card">
    <div><span class="eyebrow">Contact</span><h2 id="h-contact">Let's talk</h2>
    <p>I'm open to software engineering and AI engineering roles, internships, research collaborations and graduate programmes. The fastest way to reach me is email.</p></div>
    <div class="links">
      <a href="mailto:{EMAIL}">{ic("mail")}<span>{EMAIL}</span></a>
      <a href="{LINKEDIN}" rel="me">{ic("linkedin")}<span>LinkedIn</span></a>
      <a href="{GITHUB}" rel="me">{ic("github")}<span>github.com/AnoHondz</span></a>
      <a href="/">{ic("globe")}<span>anowebstudio.com</span></a>
      <a href="{RESUME}" download>{ic("download")}<span>Download résumé (PDF)</span></a>
    </div>
  </div>
</div></section>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {**PERSON},
        {"@type": "ProfilePage", "url": f"{SITE}/portfolio/", "name": f"{NAME}, Portfolio", "mainEntity": {"@type": "Person", "name": NAME}},
        *[{"@type": "CreativeWork", "name": p["name"], "url": f"{SITE}/portfolio/{p['slug']}/", "description": p["desc"],
           "author": {"@type": "Person", "name": NAME}} for p in PROJECTS]]}
    return page(path="/portfolio/", title=f"{NAME} · Software Engineer & AI Systems Developer",
                description="Portfolio of Anotida Hondonga: software engineering and AI systems projects with real architecture, testing and measured results.",
                body=body, jsonld=ld)


def mini_flow(steps: list[str]) -> str:
    """Small static flow used as a project-card visual where no shareable screenshot exists."""
    items = "".join(
        (f'<span class="arrow" aria-hidden="true">{ARROW_SVG}</span>' if i else "")
        + f'<span class="node" style="cursor:default"><span class="k">0{i + 1}</span><span class="t">{s}</span></span>'
        for i, s in enumerate(steps))
    return f'<div class="flow" role="img" aria-label="Pipeline: {", ".join(steps)}">{items}</div>'


def main() -> None:
    (OUT / "index.html").write_text(home(), encoding="utf-8")
    for i, p in enumerate(PROJECTS):
        d = OUT / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(case_study(p, PROJECTS[i - 1], PROJECTS[(i + 1) % len(PROJECTS)]), encoding="utf-8")
    print("built", 1 + len(PROJECTS), "pages")


if __name__ == "__main__":
    main()

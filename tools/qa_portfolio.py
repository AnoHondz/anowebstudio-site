"""Playwright QA for /portfolio: every page at desktop, tablet and phone sizes in light and dark themes.

    python -m http.server 8791      (in the site folder)
    python tools/qa_portfolio.py [base_url] [shots_dir]

Checks: HTTP status, console errors, horizontal overflow, broken images, internal links and anchors,
the résumé download, theme toggle and diagram interaction. Exit code 1 if anything fails.
"""
from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8791"
SHOTS = Path(sys.argv[2]) if len(sys.argv) > 2 else None
PAGES = ["/portfolio/", "/portfolio/scorpred/", "/portfolio/ano-web-studio/", "/portfolio/content-studio/",
         "/portfolio/ano-desktop/", "/portfolio/ano-lifts/"]
SIZES = {"desktop": (1440, 900), "tablet": (820, 1180), "phone": (390, 844)}
IGNORE_CONSOLE = ("cloudflareinsights", "fonts.g")   # third-party noise on localhost / offline


def main() -> int:
    problems: list[str] = []
    checked_links: dict[str, int] = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for theme in ("light", "dark"):
            for size, (w, h) in SIZES.items():
                ctx = b.new_context(viewport={"width": w, "height": h}, color_scheme=theme, accept_downloads=True)
                pg = ctx.new_page()
                errors: list[str] = []
                pg.on("console", lambda m: m.type == "error" and not any(s in m.text for s in IGNORE_CONSOLE) and errors.append(m.text))
                pg.on("pageerror", lambda e: errors.append(str(e)))
                for path in PAGES:
                    errors.clear()
                    r = pg.goto(BASE + path, wait_until="networkidle")
                    tag = f"{path} [{size}/{theme}]"
                    if not r or r.status != 200:
                        problems.append(f"{tag}: HTTP {r.status if r else 'none'}")
                        continue
                    pg.evaluate("document.querySelectorAll('.reveal').forEach(e => e.classList.add('in'))")
                    over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if over > 1:
                        wide = pg.evaluate("""[...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > document.documentElement.clientWidth + 1)
                                              .slice(0, 3).map(e => e.tagName + '.' + e.className)""")
                        problems.append(f"{tag}: horizontal overflow {over}px {wide}")
                    broken = pg.evaluate("""Promise.all([...document.images].map(i => { i.loading = 'eager';
                        return i.complete ? i : new Promise(r => { i.onload = i.onerror = () => r(i); }); }))
                        .then(a => a.filter(i => !i.naturalWidth).map(i => i.getAttribute('src')))""")
                    if broken:
                        problems.append(f"{tag}: broken images {broken}")
                    applied = pg.evaluate("getComputedStyle(document.body).backgroundColor")
                    dark = applied in ("rgb(11, 12, 15)",)
                    if dark != (theme == "dark"):
                        problems.append(f"{tag}: theme not applied (bg {applied})")
                    if SHOTS and path in ("/portfolio/", "/portfolio/ano-web-studio/", "/portfolio/scorpred/"):
                        SHOTS.mkdir(parents=True, exist_ok=True)
                        name = path.strip("/").replace("/", "-") or "home"
                        pg.screenshot(path=str(SHOTS / f"{name}-{size}-{theme}.png"), full_page=(size == "phone" and path == "/portfolio/"))
                    if errors:
                        problems.append(f"{tag}: console {errors[:3]}")
                    # internal links and anchors (once per page)
                    if size == "desktop" and theme == "light":
                        hrefs = pg.evaluate("[...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href'))")
                        for href in hrefs:
                            if href.startswith(("mailto:", "http")) and not href.startswith(BASE):
                                continue
                            url = urljoin(BASE + path, href)
                            u = urlparse(url)
                            page_url = f"{u.scheme}://{u.netloc}{u.path}"
                            if page_url not in checked_links:
                                checked_links[page_url] = ctx.request.get(page_url).status
                            if checked_links[page_url] != 200:
                                problems.append(f"{tag}: link {href} -> {checked_links[page_url]}")
                            if u.fragment and u.path == urlparse(BASE + path).path:
                                if not pg.evaluate(f"!!document.getElementById({u.fragment!r})"):
                                    problems.append(f"{tag}: missing anchor #{u.fragment}")
                ctx.close()

        # interactions: theme toggle persists, diagram nodes update, résumé downloads
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, color_scheme="light", accept_downloads=True)
        pg = ctx.new_page()
        pg.goto(BASE + "/portfolio/")
        pg.click("[data-theme-toggle]")
        if pg.evaluate("document.documentElement.dataset.theme") != "dark":
            problems.append("theme toggle did not switch to dark")
        pg.reload()
        if pg.evaluate("document.documentElement.dataset.theme") != "dark":
            problems.append("theme choice not remembered")
        with pg.expect_download() as d:
            pg.click("a.btn[download] >> nth=1")
        dl = d.value
        if not dl.suggested_filename.endswith(".pdf"):
            problems.append(f"résumé download name {dl.suggested_filename}")
        head = Path(dl.path()).read_bytes()[:5]
        if head != b"%PDF-":
            problems.append("résumé download is not a PDF")
        pg.goto(BASE + "/portfolio/ano-web-studio/")
        nodes = pg.locator(".arch .node")
        nodes.nth(5).click()
        if "reviewer" not in pg.locator(".arch .detail h4").inner_text().lower():
            problems.append("diagram detail did not update on click")
        pg.keyboard.press("Tab")
        ctx.close()
        b.close()

    print(f"checked {len(PAGES)} pages x {len(SIZES)} sizes x 2 themes, {len(checked_links)} unique internal URLs")
    for pr in problems:
        print("FAIL", pr)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

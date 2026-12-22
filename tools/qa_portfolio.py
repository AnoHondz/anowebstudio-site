"""Playwright QA for /portfolio: every page at desktop, tablet and phone sizes in the light theme (the site is light only).

    python -m http.server 8795      (in portfolio-site/)
    python tools/qa_portfolio.py [base_url] [shots_dir]

Checks: HTTP status, console errors, horizontal overflow, broken images, internal links and anchors,
the résumé download and diagram interaction. Exit code 1 if anything fails.
"""
from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8795"
SHOTS = Path(sys.argv[2]) if len(sys.argv) > 2 else None
PAGES = ["/", "/scorpred/", "/ano-web-studio/", "/content-studio/",
         "/ano-desktop/"]
SIZES = {"desktop": (1440, 900), "tablet": (820, 1180), "phone": (390, 844)}
IGNORE_CONSOLE = ("cloudflareinsights", "fonts.g")   # third-party noise on localhost / offline


def main() -> int:
    problems: list[str] = []
    checked_links: dict[str, int] = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for theme in ("light",):
            for size, (w, h) in SIZES.items():
                ctx = b.new_context(viewport={"width": w, "height": h}, color_scheme="light", accept_downloads=True)
                ctx.add_init_script(f"localStorage.setItem('ah-theme', '{theme}')")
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
                    broken = pg.evaluate("""Promise.all([...document.images].filter(i => i.hasAttribute('src')).map(i => { i.loading = 'eager';
                        return i.complete ? i : new Promise(r => { i.onload = i.onerror = () => r(i); }); }))
                        .then(a => a.filter(i => !i.naturalWidth).map(i => i.getAttribute('src')))""")
                    if broken:
                        problems.append(f"{tag}: broken images {broken}")
                    if size == "phone" and path == "/scorpred/":
                        for index, expected in enumerate([("54.2%",), ("912 bets", "650 bets", "+2.6%")]):
                            chart = pg.locator("[data-chart]").nth(index)
                            chart.locator("button[data-state]").last.click()
                            table = chart.locator(".chart-readings")
                            if not table.is_visible() or any(v not in table.inner_text() for v in expected):
                                problems.append(f"{tag}: mobile table {index + 1} did not update")
                    applied = pg.evaluate("getComputedStyle(document.body).backgroundColor")
                    light = applied == "rgb(250, 249, 245)"  # profile.css --bg (#faf9f5)
                    if light != (theme == "light"):
                        problems.append(f"{tag}: theme not applied (bg {applied})")
                    if SHOTS and path in ("/", "/ano-web-studio/", "/scorpred/"):
                        SHOTS.mkdir(parents=True, exist_ok=True)
                        name = path.strip("/").replace("/", "-") or "home"
                        pg.screenshot(path=str(SHOTS / f"{name}-{size}-{theme}.png"), full_page=(size == "phone" and path == "/"))
                    if errors:
                        problems.append(f"{tag}: console {errors[:3]}")
                    # internal links and anchors (once per page)
                    if size == "desktop":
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

        # interactions: light even when the OS prefers dark, diagram nodes update, résumé downloads
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark", accept_downloads=True)
        pg = ctx.new_page()
        pg.goto(BASE + "/")
        if pg.evaluate("document.documentElement.dataset.theme") != "light" or pg.locator("[data-theme-toggle]").count():
            problems.append("site is not light only")
        with pg.expect_download() as d:
            pg.click("a.btn[download] >> nth=0")
        dl = d.value
        if not dl.suggested_filename.endswith(".pdf"):
            problems.append(f"résumé download name {dl.suggested_filename}")
        head = Path(dl.path()).read_bytes()[:5]
        if head != b"%PDF-":
            problems.append("résumé download is not a PDF")
        pg.goto(BASE + "/ano-web-studio/")
        nodes = pg.locator(".arch .node")
        selected = nodes.nth(5)
        selected.click()
        if (selected.get_attribute("aria-pressed") != "true" or
                pg.locator(".arch .detail h4").text_content() != selected.locator(".t").text_content() or
                pg.locator(".arch .detail p").text_content() != selected.get_attribute("data-detail")):
            problems.append("diagram detail did not update on click")
        pg.keyboard.press("Tab")
        # funnel, slider
        pg.locator("[data-funnel]").scroll_into_view_if_needed(); pg.wait_for_timeout(1800)
        if pg.evaluate("document.querySelector('[data-funnel] .fill').getBoundingClientRect().width") < 50:
            problems.append("funnel bars did not fill")
        # demo gallery: six cards, scroll previews measured, full-page preview opens, switches and closes
        if pg.locator(".demo").count() != 6:
            problems.append(f"gallery has {pg.locator('.demo').count()} demos, expected 6")
        first = pg.locator(".demo-open").first
        first.scroll_into_view_if_needed(); pg.wait_for_timeout(1200)
        if pg.evaluate("parseFloat(getComputedStyle(document.querySelector('[data-pan]')).getPropertyValue('--d'))||0") < 200:
            problems.append("scroll preview distance not measured")
        first.click(); pg.wait_for_timeout(500)
        if not pg.locator(".demo-box").is_visible():
            problems.append("full-page preview did not open")
        else:
            if not pg.evaluate("document.activeElement === document.querySelector('[data-box-close]')"):
                problems.append("preview did not focus close control")
            pg.wait_for_function("document.querySelector('[data-box-img]').complete && document.querySelector('[data-box-img]').naturalWidth > 0")
            pg.locator("[data-view='m']").click(); pg.wait_for_timeout(300)
            if "-m.webp" not in pg.evaluate("document.querySelector('[data-box-img]').src"):
                problems.append("phone view did not switch")
            pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
            if pg.locator(".demo-box").is_visible():
                problems.append("full-page preview did not close on Escape")
            elif not first.evaluate("e => e === document.activeElement"):
                problems.append("full-page preview did not restore opener focus")
        # ScorPred chart states
        pg.goto(BASE + "/scorpred/")
        pg.locator("[data-chart] >> nth=1").locator("button[data-state='2']").click(); pg.wait_for_timeout(200)
        if "Pinnacle" not in pg.locator("[data-chart] >> nth=1").locator(".chart-tip").inner_text():
            problems.append("ROI chart tip did not change")
        pg.goto(BASE + "/content-studio/")
        fr = pg.locator("[data-fr]")
        fr.scroll_into_view_if_needed()
        if not fr.locator("video").evaluate_all("v => v.every(e => e.paused)"):
            problems.append("Film Room autoplayed")
        fr.locator("[data-fr-play]").click()
        pg.wait_for_timeout(2500)
        times = pg.evaluate("[...document.querySelectorAll('[data-fr] video')].map(v => v.currentTime)")
        if len(times) != 3 or min(times) == 0 or max(times) - min(times) > 0.3:
            problems.append(f"Film Room videos not playing in sync {times}")
        fr.locator("[data-fr-play]").click(); pg.wait_for_timeout(300)
        if not pg.evaluate("[...document.querySelectorAll('[data-fr] video')].every(v => v.paused)"):
            problems.append("Film Room pause failed")
        pg.evaluate("(() => { const r = document.querySelector('[data-fr-range]'); r.value = r.max / 2; r.dispatchEvent(new Event('input', {bubbles: true})); })()")
        pg.wait_for_timeout(500)
        t = pg.evaluate("document.querySelector('[data-fr] video').currentTime")
        if not (7 < t < 10.5):
            problems.append(f"Film Room seek failed ({t:.2f}s)")
        if pg.locator("canvas[data-face-mesh]").count() != 1:
            problems.append("face mesh canvas missing")
        # Desktop router
        pg.goto(BASE + "/ano-desktop/")
        pg.locator("[data-route]").nth(4).click()
        if "Paid" not in pg.locator(".router .hop b").first.inner_text():
            problems.append("router did not update")
        dv = pg.locator("video.desk-vid")
        dv.scroll_into_view_if_needed()
        if not dv.evaluate("v => v.paused && v.controls"):
            problems.append("desktop recording should wait for the visitor to play it")
        dv.evaluate("v => v.play()")
        pg.wait_for_timeout(1500)
        if pg.evaluate("(() => { const v = document.querySelector('video.desk-vid'); return v.paused || v.currentTime === 0; })()"):
            problems.append("desktop recording did not play")
        # anchored headings must land below the sticky header
        for path in ["/ano-desktop/", "/scorpred/"]:
            pg.goto(BASE + path)
            for href in pg.eval_on_selector_all(".toc a", "els => els.map(e => e.getAttribute('href'))")[:6]:
                pg.locator(f".toc a[href='{href}']").first.click(); pg.wait_for_timeout(900)
                gap = pg.evaluate(f"""(() => {{ const h = document.querySelector('header').getBoundingClientRect().bottom;
                    const t = document.getElementById('{href[1:]}'); const el = t.querySelector('h2,h3') || t;
                    return el.getBoundingClientRect().top - h; }})()""")
                if gap < 4:
                    problems.append(f"{path}{href}: heading hidden under header ({gap:.0f}px)")
        pg.goto(BASE + "/")
        for href in ["#projects", "#skills", "#about", "#contact"]:
            pg.locator(f".nav a[href$='{href}']").first.click(); pg.wait_for_timeout(900)
            gap = pg.evaluate(f"""(() => {{ const h = document.querySelector('header').getBoundingClientRect().bottom;
                const el = document.querySelector('{href} h2') || document.querySelector('{href}');
                return el.getBoundingClientRect().top - h; }})()""")
            if gap < 4:
                problems.append(f"home{href}: heading hidden under header ({gap:.0f}px)")
        # skills
        pg.goto(BASE + "/")
        pg.locator(".skill", has_text="OpenCV").click()
        if "Content Studio" not in pg.locator(".skill-panel").inner_text():
            problems.append("skill panel did not show projects")
        pg.locator("[data-filter='ano-desktop']").click()
        if pg.locator(".skill.match").count() < 4:
            problems.append("skill filter matched too few")
        ctx.close()
        # every page is light, and nothing breaks with reduced motion
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark", reduced_motion="reduce")
        pg = ctx.new_page()
        errs: list[str] = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        for path in PAGES:
            pg.goto(BASE + path, wait_until="networkidle")
            if pg.evaluate("document.documentElement.dataset.theme") != "light":
                problems.append(f"{path}: not light")
            hidden = pg.evaluate("[...document.querySelectorAll('.reveal')].filter(e => getComputedStyle(e).opacity !== '1').length")
            if hidden:
                problems.append(f"{path}: {hidden} reveal blocks hidden with reduced motion")
        if errs:
            problems.append(f"reduced motion errors {errs[:3]}")
        ctx.close()
        b.close()

    print(f"checked {len(PAGES)} pages x {len(SIZES)} sizes x light theme, {len(checked_links)} unique internal URLs")
    for pr in problems:
        print("FAIL", pr)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

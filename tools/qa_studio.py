"""Run with python tools/qa_studio.py [review directory] using Playwright.
Only serves local files on a temporary loopback port. Never submits live forms.
"""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def check(browser, base, width, review):
    page = browser.new_page(viewport={"width":width, "height":850})
    page.set_default_timeout(6500)
    problems = []
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.on("response", lambda r: problems.append(r.url) if r.status >= 400 else None)
    page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
    page.goto(base)
    assert page.locator(".logo img").first.get_attribute('src') == 'ano-webstudio.png'
    assert page.locator(".dock").count()==0
    assert page.locator(".email").get_attribute('href')=='mailto:anowebstudio@gmail.com'
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    if width <= 920:
        page.click('.menu')
        assert page.locator('#nav').is_visible()
        assert page.evaluate("document.activeElement === document.querySelector('#nav a')")
        page.keyboard.press('Escape')
        assert page.evaluate("document.activeElement === document.querySelector('.menu')")
        page.click('.menu')
        page.click('#nav a[href="#work"]')
        assert not page.locator('#nav').is_visible()
    page.select_option('#industry','Beauty')
    assert page.locator('.card').count()==2
    page.select_option('#industry','All')
    page.click('#more-work')
    assert page.locator('.card').count()==8
    first = page.locator('.card').first
    first.click()
    assert page.locator('#viewer').is_visible()
    assert page.evaluate("document.activeElement === document.querySelector('#v-close')")
    page.keyboard.press('ArrowRight')
    assert 'Phone Depot' in page.locator('#v-title').inner_text()
    page.keyboard.press('Escape')
    page.wait_for_function("document.activeElement === document.querySelector('.card')")
    assert not page.locator('#viewer').is_visible()
    first.click()
    assert page.locator('#viewer').evaluate("d=>d.scrollWidth<=d.clientWidth")
    for i in range(8 if width==390 else 1):
        for mode in ['desk','mob']:
            page.click('#v-'+mode)
            page.wait_for_function("""()=>{const images=[...document.querySelectorAll('#v-pages img')];
                for(const img of images) img.loading='eager';
                return images.length>0 && images.every(i=>i.complete && i.naturalWidth>0)}""")
        page.click('#v-try')
        page.locator('[data-option]').last.click()
        page.click('.sample-action')
        assert 'Demo summary' in page.locator('.selection').inner_text()
        page.click('#v-next')
    page.click('#inquire')
    page.wait_for_function("document.activeElement === document.querySelector('#form')")
    assert page.locator('#summary').is_visible() and page.locator("textarea").input_value()
    for plan in ['Premium','Starter','Business']:
        page.click(f'[data-choice="{plan}"]')
        page.click(f'[data-plan="{plan}"]')
        assert page.input_value('#plan')==plan
    page.locator('#faq summary').first.click()
    assert page.locator('#faq details').first.get_attribute('open') is not None
    page.fill('input[name=name]','Local Test')
    page.fill('input[name=business]','Sample')
    page.fill('input[name=email]','test@example.invalid')
    page.click('#send')
    assert 'preview' in page.locator('#form-note').inner_text().lower()
    if review:
        if width<=920:
            page.click('.menu')
        page.click('#nav .port')
        assert 'Anotida' in page.locator('h1').inner_text()
        if page.locator('.menu').is_visible():
            page.click('.menu')
            page.click('.nav a[href$="#skills"]')
        page.locator('.skill',has_text='OpenCV').click()
        assert 'Content Studio' in page.locator('.skill-panel').inner_text()
        page.locator('.skill-panel a').first.click()
        assert 'content-studio' in page.url
        page.goto(base+'portfolio-site/ano-web-studio/')
        page.locator('.demo-open').first.click()
        for view in ['m','d']:
            page.click(f'[data-view="{view}"]')
            page.wait_for_function("()=>document.querySelector('[data-box-img]').naturalWidth>0")
    assert not problems,problems
    page.close()
    print('PASS',width,flush=True)

if __name__=="__main__":
    review = len(sys.argv)>1
    root=Path(sys.argv[1]) if review else Path(__file__).resolve().parents[1]
    ThreadingHTTPServer.request_queue_size=64
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root))) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        with sync_playwright() as p:
            browser=p.chromium.launch()
            for width in (390,320,820,1440):
                check(browser,f'http://127.0.0.1:{server.server_port}/',width,review)
            browser.close()
        server.shutdown()

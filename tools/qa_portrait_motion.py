"""Portfolio portrait and motion regression. Run against local preview."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

URL=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8779/"
root=Path(sys.argv[2]) if len(sys.argv)>2 else Path(".git/full-rebuild-focus")
root.mkdir(parents=True,exist_ok=True)
pages=[("home",""),("scorpred","scorpred/"),("webstudio","ano-web-studio/"),("content","content-studio/"),("desktop-assistant","ano-desktop/")]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    for name,viewport,reduced in [("desktop",{"width":1440,"height":900},"no-preference"),("iphone",{"width":440,"height":956},"no-preference"),("reduced",{"width":390,"height":844},"reduce")]:
        c=b.new_context(viewport=viewport,reduced_motion=reduced,device_scale_factor=1)
        pg=c.new_page();errors=[];requests=[]
        pg.on("pageerror",lambda e:errors.append(str(e)))
        pg.on("request",lambda r:requests.append(r.url))
        for key,slug in pages:
            requests.clear()
            r=pg.goto(URL+slug,wait_until="domcontentloaded");assert r.ok
            pg.wait_for_timeout(850)
            assert pg.evaluate("document.documentElement.scrollWidth===window.innerWidth"),(name,key,"overflow")
            assert pg.locator("h1").is_visible()
            assert pg.evaluate("typeof window.gsap === 'object'"),(name,key,"GSAP")
            if key=="home":
                assert pg.locator("h1").inner_text()=="Anotida\nHondonga."
                assert pg.locator(".portrait").evaluate("(img)=>img.naturalWidth===911 && img.complete")
                assert pg.locator(".portrait-mini").evaluate("e=>e.getBoundingClientRect().width<=105")
                assert pg.locator(".portrait-stage").count()==0
                assert pg.locator(".signal-image img").evaluate("e=>e.complete && e.naturalWidth===960")
                pg.locator("[data-evidence-mode='raw']").click()
                pg.locator("[data-evidence-mode='raw'][aria-pressed='true']").wait_for()
                pg.wait_for_timeout(350)
                assert pg.locator(".evidence-frame").get_attribute("src").endswith("fr-raw-poster.jpg")
                pg.locator("[data-evidence-mode='vertical']").click()
                pg.locator("[data-evidence-mode='vertical'][aria-pressed='true']").wait_for()
                pg.wait_for_timeout(350)
                assert pg.locator(".evidence-frame").evaluate("e=>e.naturalHeight>e.naturalWidth")
                pg.locator("[data-evidence-mode='tracked']").click()
                pg.locator("[data-evidence-mode='tracked'][aria-pressed='true']").wait_for()
                pg.wait_for_timeout(350)
                video=pg.locator(".signal-preview video")
                assert video.evaluate("v=>v.paused&&v.controls&&v.muted&&v.preload==='none'")
                assert c.request.get(URL+"assets/media/signature-workflow-preview.mp4?v=1225e").ok
                assert not any("three.module" in r for r in requests)
                assert pg.locator(".project-grid .project").count()==4
                pg.screenshot(path=str(root/f"{name}-home.png"))
                pg.locator("[data-frame-case]").nth(1).click()
                assert pg.locator("[data-frame-center]").inner_text()=="28.9%"
                pg.locator("[data-load-pipeline]").click()
                pg.wait_for_function("document.querySelector('[data-load-pipeline]').disabled === false",timeout=15000)
                assert pg.locator("[data-pipeline-stage] canvas").count()==1,pg.locator("[data-pipeline-status]").inner_text()
                pg.locator("[data-frame-case]").last.click()
                assert pg.locator("[data-frame-decision]").inner_text()=="Preserve wide source"
                pg.locator("#engineering").scroll_into_view_if_needed()
                if name=="desktop": pg.screenshot(path=str(root/"desktop-pipeline.png"))
                pg.locator("[data-load-pipeline]").click()
                assert pg.locator(".pipeline-fallback").is_visible()
                assert pg.locator(".pipeline-webgl canvas").count()==0
            else:
                assert pg.locator(".chapter-heading").count()==14,(key,"missing chapters")
                assert pg.locator(".study-lead h1").evaluate("e=>getComputedStyle(e).opacity")=="1"
                assert pg.locator(".toc a").count()==14
                pg.screenshot(path=str(root/f"{name}-{key}.png"))
                nodes=pg.locator(".arch .node")
                if nodes.count()>1:
                    nodes.nth(1).click()
                    assert nodes.nth(1).get_attribute("aria-pressed")=="true"
                if name=="desktop":
                    pg.locator("#architecture").scroll_into_view_if_needed()
                    pg.screenshot(path=str(root/f"{name}-{key}-architecture.png"))
            print(name,key,"OK",flush=True)
        assert not errors,errors
        c.close()
    b.close()
print("Focused QA passed: all five pages at desktop, iPhone, reduced motion; 3D control and architecture nodes.")

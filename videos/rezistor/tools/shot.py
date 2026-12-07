import sys,time
from playwright.sync_api import sync_playwright
ts=[float(x) for x in sys.argv[1:]]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":720,"height":1280}); errs=[]
    pg.on("console",lambda m: errs.append(m.text) if m.type in("error","warning") else None); pg.on("pageerror",lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:8765/scenes/built.html"); pg.wait_for_function("window.READY===true",timeout=120000)
    for t in ts:
        t0=time.time(); pg.evaluate(f"window.seek({t})"); pg.screenshot(path=f"out/prev_{t:05.1f}.png"); print(t,"render",round(time.time()-t0,2),"s")
    print("\n".join(errs[:10])); b.close()

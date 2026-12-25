import sys, os, json
from playwright.sync_api import sync_playwright
src,out=sys.argv[1],sys.argv[2]; js=sys.argv[3] if len(sys.argv)>3 else ''
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1254,"height":1881},device_scale_factor=1654/1254)
    pg.goto("file://"+os.path.abspath(src));pg.wait_for_timeout(1200)
    if js: print(pg.evaluate(js))
    pg.wait_for_timeout(300);pg.screenshot(path=out);b.close()

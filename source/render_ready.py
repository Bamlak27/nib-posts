import sys,os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1254,"height":1254},device_scale_factor=1654/1254)
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto("file://"+os.path.abspath(sys.argv[1]));pg.wait_for_selector('body[data-ready="1"]',timeout=30000);pg.wait_for_timeout(800);pg.screenshot(path=sys.argv[2]);b.close()

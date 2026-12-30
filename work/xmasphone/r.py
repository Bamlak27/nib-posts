import sys,os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1254,"height":1254},device_scale_factor=float(sys.argv[3]))
    pg.goto("file://"+os.path.abspath(sys.argv[1]));pg.wait_for_timeout(1000);pg.screenshot(path=sys.argv[2]);b.close()

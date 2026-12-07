import sys, os
from playwright.sync_api import sync_playwright
src,out,size=sys.argv[1],sys.argv[2],int(sys.argv[3])
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1254,"height":1254},device_scale_factor=size/1254)
    pg.goto("file://"+os.path.abspath(src));pg.wait_for_timeout(1200);pg.screenshot(path=out);b.close()

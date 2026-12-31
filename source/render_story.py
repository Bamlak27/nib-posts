import sys,os
from playwright.sync_api import sync_playwright
src,out=sys.argv[1],sys.argv[2]; H=int(sys.argv[3]) if len(sys.argv)>3 else 1920
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1080,"height":H},device_scale_factor=1656/1080)
    pg.goto("file://"+os.path.abspath(src));pg.wait_for_timeout(1500);pg.screenshot(path=out);b.close()

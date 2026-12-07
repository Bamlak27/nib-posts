import sys, os
from playwright.sync_api import sync_playwright
src,out,w,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":w,"height":h})
    pg.goto("file://"+os.path.abspath(src));pg.wait_for_timeout(1000);pg.screenshot(path=out);b.close()

from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1200,'height':1600});g.goto('file://'+os.path.abspath('ticket_faces.html'));g.wait_for_timeout(800)
    for i in ('logo','am','en'): g.locator('#'+i).screenshot(path=f'face_{i}.png',omit_background=True)
    b.close()

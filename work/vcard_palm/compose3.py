import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops

base_path = sys.argv[1]
out_path = sys.argv[2]
base = Image.open(base_path).convert('RGBA')
W, H = base.size

S = 3  # supersample
cards = [
    ('../../source/virtual_card_flat.png', 6),
    ('../../source/elite_card.png', 0),
    ('../../source/mc_card.png', -6),
]
CW = 204                      # card width in output px (identical for all three)
GAP = 10
cy_mid = 790                  # vertical centre of the middle card
cx_mid = 470                  # horizontal centre of the middle card
dy = {6: 9, 0: 0, -6: 9}      # outer cards sit slightly lower: even arc

def make_card(path, angle):
    im = Image.open(path).convert('RGBA')
    w = CW * S
    h = round(w * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    r = int(w * 0.045)
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel('A'), m))
    # glass rim
    rim = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(rim)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, outline=(255, 244, 214, 215), width=4 * S // 2)
    d.rounded_rectangle((7 * S // 2, 7 * S // 2, w - 1 - 7 * S // 2, h - 1 - 7 * S // 2), r - 6, outline=(255, 214, 120, 70), width=S)
    im = Image.alpha_composite(im, rim)
    # soft diagonal sheen
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sheen = np.clip(1 - (xx / w * 0.9 + yy / h * 0.6), 0, 1) ** 2.2 * 40
    sh = Image.fromarray(np.dstack([np.full((h, w), 255), np.full((h, w), 255), np.full((h, w), 255), (sheen * (np.asarray(m) / 255)).astype(np.uint8)]).astype(np.uint8), 'RGBA')
    im = Image.alpha_composite(im, sh)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)

layer = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
glow = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
shadow = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
edge = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
step = CW + GAP + 6
for i, (p, a) in enumerate(cards):
    c = make_card(p, a)
    cx = cx_mid + (i - 1) * step
    cy = cy_mid + dy[a]
    x = int(cx * S - c.width / 2)
    y = int(cy * S - c.height / 2)
    al = c.getchannel('A')
    # warm glow beneath (honey), dark soft shadow offset
    g = Image.new('RGBA', c.size, (255, 190, 60, 255)); g.putalpha(al.point(lambda v: int(v * 0.9)))
    glow.alpha_composite(g, (x, y + 14 * S))
    s = Image.new('RGBA', c.size, (20, 8, 0, 255)); s.putalpha(al.point(lambda v: int(v * 0.85)))
    shadow.alpha_composite(s, (x + 2 * S, y + 16 * S))
    e = Image.new('RGBA', c.size, (35, 14, 2, 255)); e.putalpha(al.filter(ImageFilter.MaxFilter(2 * S * 2 + 1)).point(lambda v: int(v * 0.8)))
    edge.alpha_composite(e, (x, y))
    layer.alpha_composite(c, (x, y))

glow = glow.filter(ImageFilter.GaussianBlur(22 * S))
glow.putalpha(glow.getchannel('A').point(lambda v: int(v * 0.25)))
shadow = shadow.filter(ImageFilter.GaussianBlur(14 * S))
comp = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
comp.alpha_composite(glow)
comp.alpha_composite(shadow)
comp.alpha_composite(shadow)
edge = edge.filter(ImageFilter.GaussianBlur(S))
comp.alpha_composite(edge)
comp.alpha_composite(layer)
comp = comp.resize((W, H), Image.LANCZOS)
out = Image.alpha_composite(base, comp).convert('RGB')
out.save(out_path)
print('saved', out_path)

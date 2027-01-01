import random, math, base64
random.seed(7)
W, H = 1702, 630
img64 = base64.b64encode(open('/home/claude/xmas/orig.jpg','rb').read()).decode()

def quad(p0, p1, p2, t):
    x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
    y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
    return x, y

# garland swags
anchors = [250, 480, 720, 950, 1190, 1440, 1702+40]
SAG = 44
swags = []
for a, b in zip(anchors, anchors[1:]):
    p0 = (a, -6); p2 = (b, -6); p1 = ((a+b)/2, SAG*2 - 6)
    swags.append((p0, p1, p2))

greens_back = ['#123320', '#18402a', '#1d4a2f']
greens_mid = ['#245c36', '#2b6a3d', '#2f7241']
greens_front = ['#3d8a4c', '#4a9a56', '#5aa862']
needles = {0: [], 1: [], 2: []}
for (p0, p1, p2) in swags:
    n = 260
    for i in range(n+1):
        t = i/n
        x, y = quad(p0, p1, p2, t)
        # tangent
        x2, y2 = quad(p0, p1, p2, min(1, t+0.01))
        ang = math.atan2(y2-y, x2-x)
        for layer, cols, cnt, L in ((0, greens_back, 4, 19), (1, greens_mid, 4, 16), (2, greens_front, 3, 12)):
            for _ in range(cnt):
                off = random.gauss(0, 5)
                cx = x - math.sin(ang)*off; cy = y + math.cos(ang)*off
                a2 = random.uniform(0, 2*math.pi)
                l = random.uniform(0.55, 1.0)*L
                ex = cx + math.cos(a2)*l; ey = cy + math.sin(a2)*l*0.85 + 2
                needles[layer].append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{random.choice(cols)}" stroke-width="{random.uniform(1.4,2.3):.2f}"/>')

# lights: wire slightly below garland centre
lights = []; wire = []
bulb_cols = ['#ffd54a', '#fff3c4', '#e8342f', '#fdb913', '#fff3c4', '#e8342f']
k = 0
for (p0, p1, p2) in swags:
    q0 = (p0[0], p0[1]+10); q1 = (p1[0], p1[1]+14); q2 = (p2[0], p2[1]+10)
    wire.append(f'M{q0[0]},{q0[1]} Q{q1[0]},{q1[1]} {q2[0]},{q2[1]}')
    for i in range(1, 8):
        t = i/8
        x, y = quad(q0, q1, q2, t)
        c = bulb_cols[k % len(bulb_cols)]; k += 1
        lights.append((x, y, c))

# ornaments hanging below swags: (x, length, radius, palette)
pal = {
    'gold': ('#fff1b8', '#fdb913', '#a86e05'),
    'brown': ('#d99a63', '#8a4d1f', '#3e1f08'),
    'red': ('#ff8a80', '#d62828', '#6e0d0d'),
}
orn = [(360, 95, 15, 'gold'), (585, 70, 13, 'red'), (835, 100, 16, 'brown'), (1010, 62, 12, 'gold'),
       (1120, 105, 15, 'red'), (1315, 60, 11, 'gold'), (1585, 115, 16, 'brown'), (1672, 70, 12, 'red')]

def garland_y(x):
    for (p0, p1, p2) in swags:
        if p0[0] <= x <= p2[0]:
            # solve t for x (x is linear in t since p1 is midpoint)
            t = (x-p0[0])/(p2[0]-p0[0])
            return quad(p0, p1, p2, t)[1]
    return 0

orn_svg = []
for i, (x, L, r, p) in enumerate(orn):
    gy = garland_y(x) + 4
    cy = gy + L
    hi, mid, lo = pal[p]
    gid = f'og{i}'
    orn_svg.append(f'''
    <defs><radialGradient id="{gid}" cx="35%" cy="30%" r="75%">
      <stop offset="0" stop-color="{hi}"/><stop offset="0.45" stop-color="{mid}"/><stop offset="1" stop-color="{lo}"/></radialGradient></defs>
    <line x1="{x}" y1="{gy}" x2="{x}" y2="{cy-r-4}" stroke="#9a6a1c" stroke-width="1.1"/>
    <g filter="url(#drop)">
      <circle cx="{x}" cy="{cy}" r="{r}" fill="url(#{gid})"/>
      <rect x="{x-r*0.32}" y="{cy-r-5}" width="{r*0.64}" height="6" rx="1.5" fill="url(#cap)"/>
      <ellipse cx="{x-r*0.35}" cy="{cy-r*0.4}" rx="{r*0.22}" ry="{r*0.13}" fill="#fff" opacity="0.75" transform="rotate(-35 {x-r*0.35} {cy-r*0.4})"/>
      <path d="M{x-r*0.92},{cy+r*0.1} Q{x},{cy+r*0.45} {x+r*0.92},{cy+r*0.1}" stroke="#ffffff" stroke-opacity="0.35" stroke-width="{r*0.12:.1f}" fill="none"/>
    </g>''')

# bows at anchors (skip first? keep all visible ones)
def bow(x, y, s=1.0):
    return f'''<g transform="translate({x},{y}) scale({s})" filter="url(#drop)">
      <path d="M0,0 C-14,-12 -26,-6 -22,4 C-19,12 -8,8 0,0Z" fill="url(#ribbon)"/>
      <path d="M0,0 C14,-12 26,-6 22,4 C19,12 8,8 0,0Z" fill="url(#ribbon)"/>
      <path d="M-2,2 L-12,26 L-6,23 L-3,29 L2,4Z" fill="#b51f1f"/>
      <path d="M2,2 L12,26 L6,23 L3,29 L-2,4Z" fill="#c62828"/>
      <circle r="5.5" fill="#fdb913" stroke="#a86e05" stroke-width="1"/>
    </g>'''
bows = ''.join(bow(a, 10, 1.0) for a in anchors[:-1])

# snowflakes avoiding content boxes
avoid = [(30, 10, 245, 75), (435, 175, 975, 440), (470, 570, 830, 625), (1010, 190, 1225, 315),
         (990, 325, 1190, 455), (1125, 140, 1510, 630), (1460, 245, 1700, 395), (1435, 385, 1675, 545),
         (0, 60, 330, 630), (0, 410, 430, 630), (240, -10, 1702, 75), (1440, 500, 1702, 630), (940, 450, 1130, 630)]
def ok(x, y, m=8):
    return not any(a-m <= x <= c+m and b-m <= y <= d+m for a, b, c, d in avoid)
flakes = []
tries = 0
pts = []
while len(pts) < 70 and tries < 20000:
    tries += 1
    x, y = random.uniform(5, W-5), random.uniform(5, H-5)
    if ok(x, y) and all((x-px)**2+(y-py)**2 > 38**2 for px, py in pts):
        pts.append((x, y))
for x, y in pts:
    on_yellow = x > 1000 or (x > 860 and y > 380)
    if random.random() < 0.55:
        s = random.uniform(4, 8.5)
        arms = ''
        for j in range(6):
            a = j*math.pi/3
            ex, ey = x+math.cos(a)*s, y+math.sin(a)*s
            arms += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{ex:.1f}" y2="{ey:.1f}"/>'
            for f in (0.55,):
                bx, by = x+math.cos(a)*s*f, y+math.sin(a)*s*f
                for d in (-0.6, 0.6):
                    arms += f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{bx+math.cos(a+d)*s*0.35:.1f}" y2="{by+math.sin(a+d)*s*0.35:.1f}"/>'
        col = '#ffffff' if on_yellow else '#e9c37a'
        op = random.uniform(0.75, 0.95) if on_yellow else random.uniform(0.6, 0.85)
        flakes.append(f'<g stroke="{col}" stroke-width="1.3" stroke-linecap="round" opacity="{op:.2f}" filter="url(#soft)">{arms}</g>')
    else:
        r = random.uniform(1.6, 3.4)
        col = '#ffffff' if on_yellow else '#f0cf8d'
        flakes.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" opacity="{random.uniform(0.6,0.95):.2f}" filter="url(#soft)"/>')

# gift boxes bottom-right + small tree between cards and phone
def gift(x, y, w, h, box, boxd, rib):
    return f'''<g filter="url(#drop2)">
      <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{box}"/>
      <rect x="{x}" y="{y}" width="{w*0.18}" height="{h}" fill="{boxd}" opacity="0.35"/>
      <rect x="{x-4}" y="{y-12}" width="{w+8}" height="14" rx="2" fill="{box}"/>
      <rect x="{x-4}" y="{y-1}" width="{w+8}" height="3" fill="#000" opacity="0.15"/>
      <rect x="{x+w/2-5}" y="{y-12}" width="10" height="{h+12}" fill="{rib}"/>
      <path d="M{x+w/2},{y-12} C{x+w/2-8},{y-30} {x+w/2-26},{y-30} {x+w/2-20},{y-16} C{x+w/2-16},{y-10} {x+w/2-6},{y-11} {x+w/2},{y-12}Z" fill="{rib}" stroke="#00000040" stroke-width="0.8"/>
      <path d="M{x+w/2-4},{y-14} C{x+w/2-10},{y-24} {x+w/2-18},{y-22} {x+w/2-16},{y-16}Z" fill="#000" opacity="0.18"/>
      <path d="M{x+w/2},{y-12} C{x+w/2+8},{y-30} {x+w/2+26},{y-30} {x+w/2+20},{y-16} C{x+w/2+16},{y-10} {x+w/2+6},{y-11} {x+w/2},{y-12}Z" fill="{rib}" stroke="#00000040" stroke-width="0.8"/>
      <path d="M{x+w/2+4},{y-14} C{x+w/2+10},{y-24} {x+w/2+18},{y-22} {x+w/2+16},{y-16}Z" fill="#000" opacity="0.18"/>
      <circle cx="{x+w/2}" cy="{y-12}" r="4" fill="{rib}" stroke="#00000033"/>
    </g>'''
gifts = (gift(1540, 575, 70, 60, '#8a4d1f', '#000', '#fdb913')
         + gift(1622, 548, 64, 90, '#d62828', '#000', '#ffd54a')
         + gift(1486, 598, 46, 40, '#fff6e0', '#8a4d1f', '#d62828'))

def tree(cx, base, h):
    rnd = random.Random(11)
    out = [f'<rect x="{cx-7}" y="{base-h*0.13}" width="14" height="{h*0.13}" fill="#5a3112"/>']
    cols = ['#143a22', '#1d4a2f', '#245c36', '#2f7241', '#3d8a4c', '#4a9a56']
    tiers = [(base-h*0.12, base-h*0.58, h*0.40), (base-h*0.40, base-h*0.82, h*0.31), (base-h*0.64, base-h*1.0, h*0.21)]
    for (yb, yt, hw) in tiers:
        for _ in range(int(hw*hw*0.9)):
            v = rnd.random()**0.8
            y = yt + (yb-yt)*v
            half = hw*v
            x = cx + rnd.uniform(-half, half)
            side = 1 if x >= cx else -1
            a = math.pi/2 - side*rnd.uniform(0.5, 1.2)
            l = rnd.uniform(6, 12)
            shade = min(5, max(0, int((v*2.5) + (1 - abs(x-cx)/(half+1))*2 + rnd.uniform(-1,1))))
            out.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x+math.cos(a)*l:.1f}" y2="{y+math.sin(a)*l:.1f}" stroke="{cols[shade]}" stroke-width="1.7" stroke-linecap="round"/>')
    dec = ''
    for (dx, dy, c, r) in [(-24, 0.22, '#d62828', 5), (20, 0.30, '#fdb913', 5.5), (-6, 0.40, '#8a4d1f', 4.5), (10, 0.52, '#d62828', 4.5),
                        (-16, 0.58, '#fdb913', 4.5), (14, 0.68, '#8a4d1f', 4), (-5, 0.77, '#d62828', 4), (4, 0.88, '#fdb913', 3.5)]:
        x, y = cx+dx*h/150, base - h*dy - h*0.06
        dec += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="#00000030" stroke-width="0.6"/><circle cx="{x-r*0.35}" cy="{y-r*0.35}" r="{r*0.3}" fill="#fff" opacity="0.7"/>'
    for (dx, dy) in [(-30, 0.16), (28, 0.2), (-12, 0.3), (2, 0.24), (-26, 0.44), (24, 0.46), (0, 0.5), (-14, 0.66), (18, 0.62), (4, 0.72), (-6, 0.9), (8, 0.8)]:
        x, y = cx+dx*h/150, base - h*dy - h*0.06
        dec += f'<circle cx="{x}" cy="{y}" r="2.2" fill="#fff3c4" filter="url(#glow)"/>'
    star_y = base - h*1.0 - 6
    pts = []
    for j in range(10):
        a = -math.pi/2 + j*math.pi/5
        rr = 11 if j % 2 == 0 else 4.6
        pts.append(f'{cx+math.cos(a)*rr:.1f},{star_y+math.sin(a)*rr:.1f}')
    star = f'<polygon points="{" ".join(pts)}" fill="#fdb913" stroke="#fff3c4" stroke-width="1" filter="url(#glow)"/>'
    return f'<g filter="url(#drop2)">{"".join(out)}</g>{dec}{star}'

trees = tree(1035, 630, 140)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <filter id="drop" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="1.5" dy="3" stdDeviation="2.2" flood-color="#3e1f08" flood-opacity="0.35"/></filter>
  <filter id="drop2" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="-2" dy="3" stdDeviation="3" flood-color="#5a3a05" flood-opacity="0.35"/></filter>
  <filter id="gdrop" x="-10%" y="-50%" width="120%" height="250%"><feDropShadow dx="0" dy="4" stdDeviation="3.5" flood-color="#1b2a12" flood-opacity="0.35"/></filter>
  <filter id="soft"><feDropShadow dx="0" dy="0.6" stdDeviation="0.6" flood-color="#8a4d1f" flood-opacity="0.35"/></filter>
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <linearGradient id="cap" x1="0" x2="1"><stop offset="0" stop-color="#a86e05"/><stop offset="0.5" stop-color="#ffe08a"/><stop offset="1" stop-color="#a86e05"/></linearGradient>
  <linearGradient id="ribbon" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ef4444"/><stop offset="1" stop-color="#a51b1b"/></linearGradient>
</defs>
<image href="data:image/jpeg;base64,{img64}" x="0" y="0" width="{W}" height="{H}"/>
{''.join(flakes)}
{''.join(orn_svg)}
<g filter="url(#gdrop)" stroke-linecap="round">
  <g>{''.join(needles[0])}</g><g>{''.join(needles[1])}</g><g>{''.join(needles[2])}</g>
</g>
<path d="{' '.join(wire)}" stroke="#2a2a1a" stroke-width="1" fill="none" opacity="0.6"/>
{''.join(f'<g filter="url(#glow)"><ellipse cx="{x:.1f}" cy="{y+4:.1f}" rx="3.2" ry="4.6" fill="{c}"/></g><rect x="{x-2:.1f}" y="{y-2:.1f}" width="4" height="3" fill="#3a3a2a"/>' for x, y, c in lights)}
{bows}
{trees}
{gifts}
</svg>'''
open('/home/claude/xmas/decor.svg', 'w').write(svg)
open('/home/claude/xmas/page.html', 'w').write(f'<html><body style="margin:0">{svg}</body></html>')
print('ok', len(svg))

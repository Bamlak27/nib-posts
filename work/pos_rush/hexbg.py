import random,math
random.seed(7);W=H=1254;R=96;g=7
def pts(cx,cy,r): return ' '.join(f'{cx+r*math.cos(math.radians(60*i)):.1f},{cy+r*math.sin(math.radians(60*i)):.1f}' for i in range(6))
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#f5f2eb"/>']
dx,dy=1.5*R,math.sqrt(3)*R
for i in range(-1,11):
  for j in range(-1,9):
    x,y=i*dx+20,j*dy+(dy/2 if i%2 else 0)
    k=random.random()
    if k<.30: o.append(f'<polygon points="{pts(x,y,R-g)}" fill="#f0e8d3"/>')
    elif k<.48: o.append(f'<polygon points="{pts(x,y,R-g-7)}" fill="none" stroke="#eee5cd" stroke-width="13"/>')
    elif k<.58: o.append(f'<polygon points="{pts(x,y,R-g)}" fill="#f2ede0"/>')
for _ in range(22):
  o.append(f'<polygon points="{pts(random.randint(0,W),random.randint(0,H),random.choice([18,24,32]))}" fill="#eee4ca"/>')
open('hex_beige_bg.svg','w').write(''.join(o)+'</svg>')

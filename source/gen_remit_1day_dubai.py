import numpy as np, random
from PIL import Image, ImageFilter
# background: upscale the supplied scene to the export size
im=Image.open('photo_remit_1day_dubai_raw.jpg').convert('RGB').resize((1654,1654),Image.LANCZOS)
im.filter(ImageFilter.UnsharpMask(1.4,55,2)).save('photo_remit_1day_dubai.png')
K=1254/1024
def P(x,y): return (x*K,y*K)
def homography(w,h,q):
    A=[];b=[]
    for (x,y),(u,v) in zip([(0,0),(w,0),(w,h),(0,h)],q):
        A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];b+=[u,v]
    a,bb,c,d,e,f,g,hh=np.linalg.solve(A,b)
    return f"matrix3d({a},{d},0,{g},{bb},{e},0,{hh},0,0,1,0,{c},{f},0,1)"
# screen corners (bezel stays black under multiply)
M=homography(500,1150,[P(621,201),P(842,183),P(771,837),P(537,812)])
phone="M{} {} L{} {} Q{} {} {} {} L{} {} Q{} {} {} {} L{} {} Q{} {} {} {} L{} {} Q{} {} {} {} Z".format(*sum([list(P(*p)) for p in [(640,195),(832,173),(871,170),(873,215),(805,810),(798,858),(765,855),(552,830),(522,826),(526,792),(598,235),(603,198),(640,195)]],[]))
random.seed(7)
cols=['#fdb913','#fdb913','#81481d','#ffd76a','#fff6ed']
keep=[(30,20,500,200),(880,20,1254,140),(50,190,345,640),(400,280,720,610)]
conf=[]
def free(x,y): return not any(a-15<x<c+15 and b-15<y<d+15 for a,b,c,d in keep)
n=0
while n<120:
    # burst out of the phone
    import math
    ang=random.uniform(-math.pi,0.25); r=random.uniform(150,620)
    x=900+math.cos(ang)*r*1.05; y=480+math.sin(ang)*r*.85
    if not(0<x<1254 and 0<y<900) or not free(x,y) or (720<x<1060 and 230<y<900): continue
    n+=1; c=random.choice(cols); s=random.uniform(.6,1.5)*(1+r/900); rot=math.degrees(ang)+random.uniform(-40,40)
    blur=' filter="url(#b)"' if random.random()<.18 else ''
    if random.random()<.45:
        conf.append(f'<path d="M-14 0 q7 -10 14 0 t14 0" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round" transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f}) scale({s:.2f})"{blur}/>')
    else:
        conf.append(f'<rect x="-8" y="-4" width="16" height="{random.choice([7,9,4])}" rx="1.5" fill="{c}" transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f}) skewX({random.randint(-25,25)}) scale({s:.2f})"{blur}/>')
def badge(kind):
    if kind=='a': return '<div class="b"><img src="apple_w.png" style="position:absolute;left:12px;top:9px;height:30px"><span style="left:46px;top:8px;font-size:9.5px">Download on the</span><span style="left:45px;top:21px;font-size:20px;font-weight:700">App Store</span></div>'
    return '<div class="b"><svg style="position:absolute;left:12px;top:9px" width="27" height="30" viewBox="0 0 34 40"><polygon fill="#00c3ff" points="0,0 0,40 21,20"/><polygon fill="#00f076" points="0,0 28.9,17 21,20"/><polygon fill="#ff3a44" points="0,40 28.9,23 21,20"/><polygon fill="#ffc400" points="28.9,17 36,20 28.9,23 21,20"/></svg><span style="left:48px;top:8px;font-size:9.5px">GET IT ON</span><span style="left:47px;top:21px;font-size:19px;font-weight:700">Google Play</span></div>'
rays=''.join(f'<polygon points="0,0 1100,{-30} 1100,{34}" transform="rotate({a})"/>' for a in range(-190,30,17))
html=f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:Alk;src:url(Menbere-VariableFont_wght.ttf);font-weight:100 900}}
@font-face{{font-family:PopL;src:url(Poppins-Light.ttf)}}
@font-face{{font-family:NokiaB;src:url(NokiaBold.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1254px;height:1254px;position:relative;overflow:hidden;font-family:Helvetica,Arial,sans-serif}}
.full{{position:absolute;left:0;top:0;width:1254px;height:1254px}}
.scr{{position:absolute;left:0;top:0;width:500px;height:1150px;transform-origin:0 0;transform:{M};mix-blend-mode:multiply;overflow:hidden;border-radius:58px}}
.lg{{position:absolute;left:52px;top:34px;padding:10px 26px 10px 16px;background:#fff;border-radius:999px;box-shadow:0 8px 22px rgba(60,32,12,.16)}}.lg img{{height:56px;display:block}}
.rl{{position:absolute;right:48px;top:30px;padding:9px 26px;background:#fff;border-radius:999px;box-shadow:0 8px 22px rgba(60,32,12,.16)}}.rl img{{display:block;height:70px}}
.b{{position:relative;width:174px;height:50px;border-radius:9px;background:#000;border:1.3px solid #8f8f8f;color:#fff}}.b span{{position:absolute;white-space:nowrap;line-height:1}}
.cta{{position:absolute;left:52px;top:1055px;display:flex;gap:12px}}
.foot{{position:absolute;left:34px;width:1186px;bottom:22px;height:104px;border-radius:26px;background:#fff6ed;border:3px solid #81481d;box-shadow:0 10px 26px rgba(30,14,4,.35)}}.foot img{{position:absolute;display:block}}
</style>
<img class="full" src="photo_remit_1day_dubai.png">
<img class="full" src="photo_remit_1day_dubai.png" style="filter:blur(2.6px) brightness(1.05) saturate(.85);-webkit-mask-image:linear-gradient(#000 76%,transparent 88%)">
<div class="full" style="background:linear-gradient(rgba(255,238,212,.14),rgba(255,238,212,.14) 70%,transparent 86%)"></div>
<svg class="full" viewBox="0 0 1254 1254" style="-webkit-mask-image:linear-gradient(#000 45%,transparent 66%)"><defs><radialGradient id="rg" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="780"><stop offset="0" stop-color="#ffd45a" stop-opacity=".95"/><stop offset=".45" stop-color="#fdb913" stop-opacity=".5"/><stop offset="1" stop-color="#fdb913" stop-opacity="0"/></radialGradient></defs><g transform="translate(890 500)" fill="url(#rg)">{rays}</g></svg>
<div class="full" style="background:radial-gradient(ellipse 480px 450px at 355px 510px,rgba(255,246,228,.82),rgba(255,246,228,.5) 45%,rgba(255,246,228,0) 100%)"></div>
<svg class="full" viewBox="0 0 1254 1254" style="filter:drop-shadow(0 0 26px rgba(255,196,50,.95))"><defs><clipPath id="ph"><path d="{phone}"/></clipPath></defs><image href="photo_remit_1day_dubai.png" width="1254" height="1254" clip-path="url(#ph)"/></svg>
<div class="scr">
 <svg width="500" height="1150" viewBox="0 0 500 1150"><g transform="translate(250 450)" fill="#ffe29a">{''.join(f'<polygon points="0,0 800,-48 800,48" transform="rotate({a})"/>' for a in range(0,360,24))}</g><circle cx="250" cy="450" r="215" fill="#fff" opacity=".75"/></svg>
 <img src="remit_icon_round.png" style="position:absolute;left:105px;top:305px;width:290px;filter:drop-shadow(0 26px 26px rgba(129,72,29,.45))">
 <div style="position:absolute;left:0;width:500px;top:668px;text-align:center;font-family:PopL;color:#81481d;line-height:1;font-size:82px">NIBtera</div>
 <div style="position:absolute;left:0;width:500px;top:760px;text-align:center;font-family:PopL;color:#81481d;line-height:1;font-size:124px;-webkit-text-stroke:3px #81481d">Remit</div>
 <div style="position:absolute;left:80px;top:945px;width:340px;height:24px;border-radius:99px;background:#e6d3bd"></div>
 <div style="position:absolute;left:80px;top:945px;width:322px;height:24px;border-radius:99px;background:#81481d"></div>
</div>
<img class="full" src="confetti_layer.png">
<div class="lg"><img src="logo3.png"></div><div class="rl"><img src="nt_remit_logo.png"></div>
<svg class="full" viewBox="0 0 1254 1254" style="filter:drop-shadow(0 18px 16px rgba(70,35,10,.45)) drop-shadow(0 0 22px rgba(255,248,232,.9))">
 <defs><linearGradient id="hg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd352"/><stop offset=".55" stop-color="#fdb913"/><stop offset="1" stop-color="#f0a500"/></linearGradient></defs>
 <g transform="rotate(-6 200 420)" font-family="NokiaB" font-size="560" text-anchor="middle">
  {''.join(f'<text x="{196+i*1.3:.1f}" y="{610+i*1.6:.1f}" fill="#81481d" stroke="#81481d" stroke-width="12" stroke-linejoin="round">1</text>' for i in range(16,0,-1))}
  <text x="196" y="610" fill="url(#hg)" stroke="url(#hg)" stroke-width="12" stroke-linejoin="round">1</text>
 </g>
 <g transform="rotate(-6 555 450)" font-family="Alk" font-weight="700" text-anchor="middle" fill="#81481d" stroke="#81481d" stroke-linejoin="round">
  <text x="528" y="410" font-size="148" stroke-width="3" id="w1">ቀን</text>
  <text x="506" y="562" font-size="148" stroke-width="3" id="w2">ብቻ!</text>
  
 </g>
</svg>
<div id="t3" style="position:absolute;left:350px;top:694px;transform:translate(-50%,-50%) rotate(-6deg);white-space:nowrap;font-family:NokiaB;font-size:80px;line-height:1;color:#81481d;-webkit-text-stroke:1.5px #81481d;filter:drop-shadow(0 0 14px rgba(255,248,232,.95)) drop-shadow(0 8px 10px rgba(70,35,10,.28))">NIBtera Remit</div>
<div id="t2" style="position:absolute;left:358px;top:800px;transform:translate(-50%,-50%) rotate(-6deg);white-space:nowrap;font-family:Alk;font-weight:700;font-size:62px;line-height:1;color:#fff6ed;background:#81481d;border-radius:999px;padding:16px 40px 20px;box-shadow:0 14px 26px rgba(70,35,10,.38)">ከተፍ እያልን ነው!</div>
<div class="cta">{badge('a')}{badge('g')}</div>
<div class="foot" id="ft"></div>
<script>const F=document.getElementById('ft'),W=1180,H=98,m=34;
const it=[['b_soc',1776/580,66],['b_qr',1972/609,58],['b_hot',1873/503,52],['b_sig',1352/761,96]];
const ws=it.map(i=>i[1]*i[2]),gap=(W-2*m-ws.reduce((a,b)=>a+b,0))/3;let x=m;
it.forEach((i,k)=>{{const e=new Image();e.src=i[0]+'.png';e.style.cssText=`left:${{x}}px;height:${{i[2]}}px;width:${{ws[k]}}px;top:${{k==3?H-i[2]-4:(H-i[2])/2}}px`;F.appendChild(e);x+=ws[k]+gap}});</script>'''
open('nibtera-remit-1day-dubai.html','w').write(html)

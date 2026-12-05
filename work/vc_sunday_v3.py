import math,random,re
random.seed(11)
R=118; w=math.sqrt(3)*R
grads=[('g0','#fff4d6','#ffe9b3'),('g1','#fff8e6','#fff0c9'),('g2','#ffeec2','#fde09a'),('g3','#fffaf0','#fff1d2'),('g4','#ffe7a6','#fdd676')]
polys=[]
for row in range(-1,10):
    for col in range(-1,9):
        cx=col*w+(w/2 if row%2 else 0); cy=row*R*1.5
        pts=' '.join(f'{cx+R*.94*math.cos(math.radians(60*i-30)):.1f},{cy+R*.94*math.sin(math.radians(60*i-30)):.1f}' for i in range(6))
        d=math.hypot(cx-960,cy-560)
        g=random.choice(['g0','g1','g3','g1']) if d>520 else random.choice(['g2','g0','g4'])
        polys.append(f'<polygon points="{pts}" fill="url(#{g})"/>')
defs=''.join(f'<linearGradient id="{i}" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>' for i,a,b in grads)
svg=f'''<svg class="bg" width="1254" height="1254" viewBox="0 0 1254 1254"><defs>{defs}
<filter id="emb" x="-5%" y="-5%" width="110%" height="110%"><feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#8a4d1f" flood-opacity=".13"/></filter>
<radialGradient id="vig" cx="40%" cy="42%" r="75%"><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#e8b04a" stop-opacity=".28"/></radialGradient></defs>
<rect width="1254" height="1254" fill="#fffaf0"/>
<g filter="url(#emb)" stroke="#ffffff" stroke-width="9" stroke-linejoin="round">{''.join(polys)}</g>
<rect width="1254" height="1254" fill="url(#vig)"/></svg>'''
src=open('source/nibtera-vcard-sunday.html',encoding='utf-8').read()
# keep badges + footer + status bar svg from old source
badges=re.search(r'<div class="bd">.*?</div>\s*</div></div>',src,re.S).group(0)
sbsvg=re.search(r'<svg width="70" height="14".*?</svg>',src,re.S).group(0)
foot=re.search(r'<div class="foot">.*?</div>',src,re.S).group(0)
html=f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:NokiaB;src:url(NokiaBold.ttf)}}
*{{margin:0;box-sizing:border-box}}
body{{width:1254px;height:1254px;position:relative;overflow:hidden;font-family:Inter,Helvetica,Arial,sans-serif;background:#fffaf0}}
svg.bg{{position:absolute;left:0;top:0}}
.glow{{position:absolute;left:480px;top:140px;width:860px;height:860px;border-radius:50%;background:radial-gradient(circle,rgba(253,185,19,.38) 0%,rgba(253,185,19,.16) 45%,rgba(253,185,19,0) 70%)}}
.circle{{position:absolute;left:590px;top:250px;width:640px;height:640px;border-radius:50%;background:radial-gradient(circle at 38% 32%,#ffe9a8 0%,#fdcf4d 48%,#fdb913 82%,#f1a90c 100%);box-shadow:0 0 0 20px rgba(253,185,19,.20),0 0 0 44px rgba(253,185,19,.09),inset -18px -26px 50px rgba(160,90,20,.22)}}
.lg{{position:absolute;left:62px;top:38px}}.lg img{{height:70px;display:block}}
.tr{{position:absolute;right:62px;top:30px;padding:8px 26px;background:#fff;border-radius:999px;box-shadow:0 8px 22px rgba(90,52,24,.2)}}.tr img{{height:68px;display:block}}
.ph{{position:absolute;left:648px;top:196px;width:629px;height:1225px;transform-origin:0 0;transform:scale(.72) rotate(-7deg);filter:drop-shadow(0 40px 36px rgba(90,45,10,.42)) drop-shadow(0 10px 10px rgba(90,45,10,.25))}}
.scr{{position:absolute;left:33px;top:29px;width:563px;height:1157px;border-radius:72px;overflow:hidden;background:#fefbf6}}
.sb{{position:absolute;left:0;top:0;width:563px;height:58px;background:#feb914;color:#fff;font-weight:600;font-size:23px}}
.sb .t{{position:absolute;left:62px;top:20px}}
.sb svg{{position:absolute;right:46px;top:22px;transform:scale(1.35);transform-origin:right top}}
.scr img{{position:absolute;left:0;top:56px;width:563px;display:block}}
.body{{position:absolute;left:0;top:0;width:629px;height:1225px}}
.gl{{position:absolute;left:33px;top:29px;width:563px;height:1157px;border-radius:72px;background:linear-gradient(115deg,rgba(255,255,255,.22) 0%,rgba(255,255,255,.06) 28%,rgba(255,255,255,0) 40%);pointer-events:none}}
h1{{position:absolute;left:62px;font-family:NokiaB;font-weight:400;font-size:124px;line-height:1.02;white-space:nowrap}}
h1 span{{display:block}}
h1 .ha{{color:#8a4d1f;-webkit-text-stroke:4.5px #8a4d1f}}
h1 .hb{{color:#fdb913;text-shadow:0 5px 0 rgba(138,77,31,.32)}}
.pill{{position:absolute;left:62px;font-family:NokiaB;font-size:42px;color:#fff;background:#8a4d1f;border-radius:999px;padding:11px 34px 14px;-webkit-text-stroke:1px #fff;box-shadow:0 10px 22px rgba(90,45,10,.22);white-space:nowrap}}
.cta{{position:absolute;left:64px;width:620px}}
.cta p{{font-family:NokiaB;font-size:28px;line-height:1.2;color:#8a4d1f;-webkit-text-stroke:.6px #8a4d1f;margin-bottom:14px}}
.bd{{display:flex;gap:10px}}.b{{position:relative;width:151px;height:45px;border-radius:8px;background:#000;border:1.3px solid #8f8f8f;color:#fff}}.b svg{{position:absolute}}.b .t1{{white-space:nowrap;position:absolute;font-size:8.4px;letter-spacing:.02em;line-height:1}}.b .t2{{white-space:nowrap;position:absolute;font-size:18.5px;font-weight:600;letter-spacing:-.02em;line-height:1}}
.foot{{position:absolute;left:0;right:0;bottom:0;height:104px;background:#81481d;overflow:visible}}.foot img{{position:absolute;display:block}}
</style>
{svg}
<div class="glow"></div><div class="circle"></div>
<div class="lg"><img src="logo3.png"></div><div class="tr"><img src="nt_online_logo.png"></div>
<h1 id="h"><span class="ha">መልካም</span><span class="hb">ዕለተ</span><span class="hb">ሰንበት!</span></h1>
<div class="pill" id="pill">ንብ ቨርችዋል ካርድ</div>
<div class="cta" id="cta"><p>ንብተራ ኦንላይንን አውርደው ይጠቀሙ!</p>{badges}
<div class="ph"><div class="scr"><img src="vc_ui_brown.png"><div class="sb"><span class="t">9:41</span>{sbsvg}</div></div><img class="body" src="phone_gold_clean.png"><div class="gl"></div></div>
{foot}
<script>
document.fonts.ready.then(()=>{{const h=document.getElementById('h'),p=document.getElementById('pill'),c=document.getElementById('cta');
const top0=150,bot0=1150-26;const hh=h.offsetHeight,ph=p.offsetHeight,ch=c.offsetHeight,g1=28,g2=46,G1=70,G2=84;
const tot=hh+g1+ph+g2+ch;let y=top0+(bot0-top0-tot)/2;h.style.top=y+'px';y+=hh+G1;p.style.top=y+'px';y+=ph+G2;c.style.top=y+'px';}});
</script>'''
open('source/nibtera-vcard-sunday.html','w',encoding='utf-8').write(html)
print('ok')

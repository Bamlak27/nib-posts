import sys
badges = open('work/vc/badges.html').read()
badges = badges[:-len('</div>')]  # drop the extra cta close

V = {
 'jumma': dict(
    bg='#fbf8f1', pat='jumma', circ='radial-gradient(circle at 45% 40%,#e4efe6 0%,#cfe3d4 60%,#b9d6c1 100%)',
    ring='rgba(10,85,42,.10)', c1='#0a552a', c2='#dca15d', sh='rgba(10,85,42,.30)',
    pillbg='#0a552a', pilltx='#ffffff', foot='#0a552a', piece='g', ctac='#0a552a',
    ui='vc_ui_halal.png', top='nib_halal_logo.png', toph=74, topw='auto',
    l1='ጁምዓ', l2='ሙባረክ!', l3='', fs=190),
 'sunday': dict(
    bg='#fff7e2', pat='honey', circ='radial-gradient(circle at 45% 40%,#ffe08a 0%,#fdc63a 60%,#fdb913 100%)',
    ring='rgba(253,185,19,.22)', c1='#8a4d1f', c2='#fdb913', sh='rgba(138,77,31,.35)',
    pillbg='#8a4d1f', pilltx='#ffffff', foot='#81481d', piece='c', ctac='#8a4d1f',
    ui='vc_ui_brown.png', top='nt_online_logo.png', toph=70, topw='auto',
    l1='መልካም', l2='ዕለተ', l3='ሰንበት!', fs=176),
}

PAT = {
 'jumma': '''<pattern id="p" width="120" height="120" patternUnits="userSpaceOnUse">
  <g fill="none" stroke="#0a552a" stroke-opacity=".09" stroke-width="2.2">
   <rect x="25" y="25" width="70" height="70"/><rect x="25" y="25" width="70" height="70" transform="rotate(45 60 60)"/>
   <circle cx="60" cy="60" r="16"/><path d="M0 0L25 25M120 0L95 25M0 120L25 95M120 120L95 95"/>
  </g></pattern>''',
 'honey': '''<pattern id="p" width="180" height="311.77" patternUnits="userSpaceOnUse">
  <g fill="#fff0c9" stroke="#ffffff" stroke-width="7">
   <polygon points="90,0 180,52 180,156 90,208 0,156 0,52" transform="translate(0,-52) scale(.92) translate(7.8,8)"/>
   <polygon points="90,0 180,52 180,156 90,208 0,156 0,52" transform="translate(-90,104) scale(.92) translate(7.8,8)"/>
   <polygon points="90,0 180,52 180,156 90,208 0,156 0,52" transform="translate(90,104) scale(.92) translate(7.8,8)"/>
   <polygon points="90,0 180,52 180,156 90,208 0,156 0,52" transform="translate(0,260) scale(.92) translate(7.8,8)"/>
  </g></pattern>''',
}

def build(k):
    v = V[k]
    lines = f'<span class="ha">{v["l1"]}</span><span class="hb">{v["l2"]}</span>' + (f'<span class="hb">{v["l3"]}</span>' if v['l3'] else '')
    pieces = v['piece']
    return f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:NokiaB;src:url(NokiaBold.ttf)}}
*{{margin:0;box-sizing:border-box}}
body{{width:1254px;height:1254px;position:relative;overflow:hidden;font-family:Inter,Helvetica,Arial,sans-serif;background:{v["bg"]}}}
svg.bg{{position:absolute;left:0;top:0}}
.circle{{position:absolute;left:640px;top:230px;width:700px;height:700px;border-radius:50%;background:{v["circ"]};box-shadow:0 0 0 22px {v["ring"]}}}
.lg{{position:absolute;left:62px;top:40px}}.lg img{{height:72px;display:block}}
.tr{{position:absolute;right:70px;top:40px}}.tr.pl{{right:75px;top:30px;padding:8px 26px;background:#fff;border-radius:999px;box-shadow:0 8px 22px rgba(90,52,24,.22)}}.tr img{{height:{v["toph"]}px;display:block}}
.ph{{position:absolute;left:742px;top:182px;width:426px;height:870px;border-radius:66px;transform:rotate(-7deg);
 background:linear-gradient(135deg,#5b5b60,#1c1c1f 18%,#2b2b2f 60%,#0f0f11);padding:13px;
 box-shadow:0 40px 60px rgba(40,25,10,.38),inset 0 0 0 2px #77777c}}
.ph:before,.ph:after{{content:"";position:absolute;left:-5px;width:6px;border-radius:3px;background:#2a2a2e}}
.ph:before{{top:190px;height:70px}}.ph:after{{top:280px;height:70px}}
.btn{{position:absolute;right:-5px;top:250px;width:6px;height:110px;border-radius:3px;background:#2a2a2e}}
.scr{{position:relative;width:400px;height:844px;border-radius:54px;overflow:hidden;background:#fefbf6}}
.sb{{height:36px;background:#feb914;position:relative;color:#fff;font-weight:600;font-size:17px}}
.sb .t{{position:absolute;left:44px;top:11px}}
.isl{{position:absolute;left:142px;top:11px;width:116px;height:33px;border-radius:20px;background:#000;z-index:3}}
.sb svg{{position:absolute;right:30px;top:13px}}
.scr img{{display:block;width:400px}}
h1{{position:absolute;left:62px;top:{300 if k=="jumma" else 238}px;font-family:NokiaB;font-weight:400;font-size:{v["fs"]}px;line-height:1.0;white-space:nowrap}}
h1 span{{display:block}}
h1 .ha{{color:{v["c1"]};-webkit-text-stroke:6px {v["c1"]}}}
h1 .hb{{color:{v["c2"]};-webkit-text-stroke:6px {v["c2"]};text-shadow:0 7px 0 {v["sh"]}}}{'h1 .hb{paint-order:stroke fill;-webkit-text-stroke:12px #8a4d1f;text-shadow:0 7px 0 rgba(138,77,31,.35)}' if k=='sunday' else ''}
.pill{{position:absolute;left:62px;font-family:NokiaB;font-size:58px;color:{v["pilltx"]};background:{v["pillbg"]};border-radius:999px;padding:12px 38px 16px;transform:rotate(-5deg);transform-origin:0 50%;-webkit-text-stroke:1.2px {v["pilltx"]};box-shadow:0 10px 22px rgba(0,0,0,.18);white-space:nowrap}}
.cta{{position:absolute;left:66px;width:620px}}
.cta p{{font-family:NokiaB;font-size:30px;line-height:1.2;color:{v["ctac"]};-webkit-text-stroke:.7px {v["ctac"]};margin-bottom:14px}}
.bd{{display:flex;gap:10px}}.b{{position:relative;width:151px;height:45px;border-radius:8px;background:#000;border:1.3px solid #8f8f8f;color:#fff}}.b svg{{position:absolute}}.b .t1{{white-space:nowrap;position:absolute;font-size:8.4px;letter-spacing:.02em;line-height:1}}.b .t2{{white-space:nowrap;position:absolute;font-size:18.5px;font-weight:600;letter-spacing:-.02em;line-height:1}}
.foot{{position:absolute;left:0;right:0;bottom:0;height:104px;background:{v["foot"]};overflow:visible}}.foot img{{position:absolute;display:block}}
</style>
<svg class="bg" width="1254" height="1254"><defs>{PAT[v["pat"]]}</defs><rect width="1254" height="1254" fill="url(#p)"/></svg>
<div class="circle"></div>
<div class="lg"><img src="logo3.png"></div><div class="tr{' pl' if k=='sunday' else ''}"><img src="{v["top"]}"></div>
<h1>{lines}</h1>
<div class="pill" id="pill">ንብ ቨርችዋል ካርድ</div>
<div class="cta" id="cta"><p>ንብተራ ኦንላይንን አውርደው ይጠቀሙ!</p>{badges}</div>
<div class="ph"><div class="btn"></div><div class="scr"><div class="sb"><span class="t">9:41</span><div class="isl"></div>
<svg width="70" height="14" viewBox="0 0 70 14"><g fill="#fff"><rect x="0" y="9" width="3.5" height="5" rx="1"/><rect x="5.5" y="6" width="3.5" height="8" rx="1"/><rect x="11" y="3" width="3.5" height="11" rx="1"/><rect x="16.5" y="0" width="3.5" height="14" rx="1"/>
<path d="M33 3.5a11 11 0 0 1 14 0l-1.6 1.8a8.5 8.5 0 0 0-10.8 0zM35.6 6.6a7 7 0 0 1 8.8 0l-1.7 1.9a4.5 4.5 0 0 0-5.4 0zM38.3 9.8a2.6 2.6 0 0 1 3.4 0L40 12z"/>
<rect x="52" y="1.5" width="15" height="11" rx="3" fill="none" stroke="#fff" stroke-width="1.4"/><rect x="54" y="3.5" width="11" height="7" rx="1.5"/><rect x="68" y="5" width="1.6" height="4" rx=".8"/></g></svg></div>
<img src="{v["ui"]}"></div></div>
<div class="foot">
<img src="{pieces}_soc.png" style="left:60px;top:17px;height:62px">
<img src="{pieces}_qr.png" style="left:342.3px;top:20px;height:56px">
<img src="{pieces}_hot.png" style="left:616.1px;top:21px;height:54px">
<img src="{pieces}_sig.png" style="left:909.6px;top:-81px;height:160px">
</div>
<script>
document.fonts.ready.then(()=>{{const h=document.querySelector('h1').getBoundingClientRect();
const p=document.getElementById('pill');p.style.top=(h.bottom+22)+'px';
const pr=p.getBoundingClientRect();document.getElementById('cta').style.top=(pr.bottom+44)+'px';}});
</script>
'''

for k in V:
    open(f'source/nibtera-vcard-{k}.html', 'w').write(build(k))
print('ok')

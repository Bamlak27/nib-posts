import re
S='/home/claude/nib-posts/source/'
src=open(S+'nibtera-remit-gena.html',encoding='utf-8').read()
BADGES=re.search(r'(<div class="cta">.*?</div></div>)\s*</div>',src,re.S).group(1)

HEAD='''<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="remit2_common.css"><style>
.scene{left:0;top:0;width:1254px;height:1254px}
.nk{font-family:NokiaB;line-height:1;white-space:nowrap;position:absolute}
.dlr{display:flex;flex-direction:column;align-items:center;gap:7px;transform:translateX(-50%)}
.dl{font-family:NokiaB;font-size:21px;line-height:1.2;color:#fdb913;-webkit-text-stroke:.4px #fdb913;white-space:nowrap}
.cta{display:flex;gap:10px;zoom:.72}
.ftp img{position:absolute;display:block}
</style>'''

FOOTJS='''<script>
// footer: four pieces, equal gaps, centred in the band
function foot(id,W,H,M,P){const F=document.getElementById(id);let ws=P.map(p=>p[2]*p[1]),g=(W-2*M-ws.reduce((a,b)=>a+b,0))/(P.length-1),x=M;
P.forEach((p,i)=>{const e=new Image();e.src=p[0];e.style.cssText=`left:${x}px;top:${p[3]??(H-p[2])/2}px;height:${p[2]}px;width:${ws[i]}px`;F.appendChild(e);x+=ws[i]+g});return x}
</script>'''

def dl(text,cx,top,shadow):
    return f'<div class="dlr" style="left:{cx}px;top:{top}px"><div class="dl" style="text-shadow:{shadow}">{text}</div>\n{BADGES}</div>'

R={'soc':1776/580,'qr':1972/609,'hot':1873/503,'sig':1352/331}

# ---------------- ONLINE: holiday trip home, bus tickets ----------------
online=HEAD+'''<style>
.h1{left:648px;top:196px;font-size:104px;color:#81481d;-webkit-text-stroke:3.8px #81481d}
.h2{left:648px;top:310px;font-size:80px;color:#fdb913;-webkit-text-stroke:3px #fdb913;text-shadow:0 4px 0 #81481d,0 8px 16px rgba(80,40,8,.35)}
.pill{left:650px;top:418px;background:#81481d;color:#fff6ed;font-size:46px;-webkit-text-stroke:1.2px #fff6ed;padding:12px 34px 10px;border-radius:999px;box-shadow:0 8px 18px rgba(60,28,6,.3)}
.ph{left:880px;top:540px;width:214px;height:452px;border-radius:34px;background:#1d1410;padding:9px;transform:rotate(-8deg);box-shadow:0 22px 40px rgba(60,28,6,.38),0 4px 10px rgba(60,28,6,.3)}
.ph img{width:100%;height:100%;border-radius:26px;object-fit:cover;object-position:top;display:block}
.ph:after{content:"";position:absolute;left:50%;top:16px;width:54px;height:14px;margin-left:-27px;border-radius:10px;background:#1d1410}
.fb{left:0;right:0;bottom:0;height:112px;background:#81481d}
</style>
<img class="scene" src="photo_genna_travel.png">
<div class="lg"><img src="logo3.png"></div><div class="rl"><img src="nt_online_logo.png"></div>
<div class="nk h1">የበዓል ጉዞዎን</div>
<div class="nk h2">በንብተራ ኦንላይን</div>
<div class="nk pill">ቀለል ያድርጉ!</div>
<div class="ph"><img src="ui_bus_tickets.png"></div>
'''+dl('ንብተራ ኦንላይንን አውርደው ይጠቀሙ!',752,1010,'0 1px 2px rgba(60,28,6,.9),0 0 6px rgba(60,28,6,.55)')+'''
<div class="fb ftp" id="ft"></div>
<img src="sig_arc_yellow.png" style="position:absolute;left:918px;top:1086px;width:284px;filter:drop-shadow(0 2px 2px rgba(58,28,8,.9)) drop-shadow(0 0 5px rgba(58,28,8,.6))">
'''+FOOTJS+'''<script>foot('ft',1254,112,62,[['c_soc.png',R.soc,62],['c_qr.png',R.qr,56],['c_hot.png',R.hot,54],['sig_text_yellow.png',R.sig,60,36]])</script>'''

# ---------------- QR: Christmas-tree seller, merchant side ----------------
qr=HEAD+'''<style>
.scrim{left:560px;top:560px;width:900px;height:700px;background:radial-gradient(closest-side,rgba(30,14,4,.62),rgba(30,14,4,.35) 55%,rgba(30,14,4,0))}
.r{right:62px;text-align:right}
.h0{top:640px;font-size:56px;color:#fff6ed;-webkit-text-stroke:1.4px #fff6ed;text-shadow:0 3px 12px rgba(30,12,2,.55)}
.h1{top:712px;font-size:116px;color:#fdb913;-webkit-text-stroke:4.5px #fdb913;text-shadow:0 5px 14px rgba(30,12,2,.5)}
.h2{top:836px;font-size:116px;color:#fff6ed;-webkit-text-stroke:4.5px #fff6ed;text-shadow:0 5px 14px rgba(30,12,2,.5)}
.rib{top:968px;display:flex;align-items:center;background:#fdb913;color:#81481d;font-size:46px;-webkit-text-stroke:1.3px #81481d;padding:2px 36px 8px 34px;border-radius:999px;box-shadow:0 8px 20px rgba(30,12,2,.35)}.rib .big{font-size:70px;-webkit-text-stroke:2px #81481d}
.fp{left:34px;width:1186px;bottom:20px;height:96px;border-radius:999px;background:#81481d;box-shadow:0 10px 26px rgba(20,8,2,.4)}
</style>
<img class="scene" src="photo_qr_treestall.png">
<div class="scrim"></div>
<div class="lg"><img src="logo3.png"></div>
<div class="rl"><img src="nt_qr.png" style="height:66px"></div>
<div class="nk r h0">የበዓል ሽያጭዎን</div>
<div class="nk r h1">በንብ 'QR'</div>
<div class="nk r h2">ያገበያዩ!</div>
<div class="nk r rib"><span>የ</span><span class="big">5%</span><span style="margin-left:16px">ጉርሻ ያግኙ!</span></div>
<div class="fp ftp" id="ft"></div>
<img src="sig_arc_yellow.png" style="position:absolute;left:896px;top:1080px;width:284px;filter:drop-shadow(0 2px 3px rgba(30,12,2,.6))">
'''+FOOTJS+'''<script>foot('ft',1186,96,60,[['c_soc.png',R.soc,58],['c_qr.png',R.qr,52],['c_hot.png',R.hot,50],['sig_text_yellow.png',R.sig,56,30]])</script>'''

# ---------------- REMIT: snow globe, money home for Genna ----------------
remit=HEAD+'''<style>
.wash{left:-120px;top:60px;width:820px;height:560px;background:radial-gradient(closest-side,rgba(255,246,237,.55),rgba(255,246,237,0))}
.h1{left:64px;top:164px;font-size:90px;color:#81481d;-webkit-text-stroke:3.4px #81481d}
.h2{left:64px;top:266px;font-size:90px;color:#fdb913;-webkit-text-stroke:3.4px #fdb913;text-shadow:0 4px 0 #81481d,0 8px 16px rgba(80,40,8,.35)}
.pill{left:66px;top:384px;background:#81481d;color:#fff6ed;font-size:40px;-webkit-text-stroke:1px #fff6ed;padding:12px 32px 10px;border-radius:999px;box-shadow:0 8px 18px rgba(60,28,6,.3)}
.fb{left:0;right:0;bottom:0;height:112px;background:#fff6ed;box-shadow:0 -6px 18px rgba(60,28,6,.22)}
</style>
<img class="scene" src="photo_remit_snowglobe.png">
<div class="wash"></div>
<div class="lg"><img src="logo3.png"></div><div class="rl"><img src="nt_remit_logo.png"></div>
<div class="nk h1">የበዓል ስጦታዎን</div>
<div class="nk h2">በንብተራ ሬሚት!</div>
<div class="nk pill">ከባሕር ማዶ በቅፅበት ይላኩ!</div>
'''+dl('የንብተራ ሬሚት መተግበሪያን አሁኑኑ አውርደው ይጠቀሙ!',627,1020,'0 1px 2px rgba(40,16,2,.95),0 0 7px rgba(40,16,2,.7)')+'''
<div class="fb ftp" id="ft"></div>
<img src="sig_arc_brown.png" style="position:absolute;left:918px;top:1086px;width:284px;filter:drop-shadow(0 0 2px #fff6ed) drop-shadow(0 0 3px #fff6ed) drop-shadow(0 0 6px rgba(255,246,237,.9))">
'''+FOOTJS+'''<script>foot('ft',1254,112,62,[['br_soc.png',R.soc,62],['br_qr.png',R.qr,56],['br_hot.png',R.hot,54],['sig_text_brown.png',R.sig,60,36]])</script>'''

for n,h in [('nibtera-genna-travel',online),('nibtera-qr-treestall',qr),('nibtera-remit-snowglobe',remit)]:
    h=h.replace('R.soc',str(R['soc'])).replace('R.qr',str(R['qr'])).replace('R.hot',str(R['hot'])).replace('R.sig',str(R['sig']))
    open(S+n+'.html','w',encoding='utf-8').write(h)
print('ok')

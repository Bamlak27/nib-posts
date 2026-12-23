import re
v=open('nibtera-vcard-rome.html').read()
style=v[v.index('<style>')+7:v.index('.scene{')]
cta=v[v.index('<div class="cta">')+17:v.index('<div class="foot">')].strip()
assert cta.endswith('</div>'); badges=cta[:-6]
def footer(prefix,H,M,css,sig_top):
    return '''<div class="foot" id="ft"></div>
<script>const F=document.getElementById('ft'),W=F.clientWidth,H=%d,M=%d;
const it=[['%s_soc',1776/580,62],['%s_qr',1972/609,56],['%s_hot',1873/503,52],['%s_sig',1352/761,140]];
const ws=it.map(i=>i[1]*i[2]),gap=(W-2*M-ws.reduce((a,b)=>a+b,0))/3;let x=M;
it.forEach((i,k)=>{const e=new Image();e.src=i[0]+'.png';e.style.cssText=`position:absolute;left:${x}px;height:${i[2]}px;width:${ws[k]}px;top:${k==3?%s:(H-i[2])/2}px`;F.appendChild(e);x+=ws[k]+gap});</script>'''%(H,M,prefix,prefix,prefix,prefix,sig_top)
head=lambda extra:'<!doctype html><meta charset="utf-8"><style>'+style+'.scene{position:absolute;left:0;top:0;width:1254px;height:1254px}'+extra+'</style>\n'
logos='<div class="lg"><img src="logo3.png"></div><div class="pill"><img src="nt_online_logo.png"></div>\n'

# ---- Cardless (man at ATM) ----
x='''.foot{position:absolute;left:0;right:0;bottom:0;height:104px;background:#81481d;border-top:4px solid #fdb913;z-index:4}
.wash{position:absolute;left:0;top:0;width:700px;height:760px;background:radial-gradient(ellipse 70% 62% at 20% 45%,rgba(255,246,237,.82),rgba(255,246,237,.55) 55%,rgba(255,246,237,0) 100%)}
.shade{position:absolute;left:0;top:960px;width:760px;height:294px;background:radial-gradient(ellipse 75% 80% at 30% 70%,rgba(45,22,6,.78),rgba(45,22,6,0))}
.h{position:absolute;left:60px;top:186px;font-family:NokiaB;font-size:66px;line-height:1.32;color:#81481d;-webkit-text-stroke:3px #81481d;white-space:nowrap}
.h b{font-weight:400;font-size:70px}
.sp{position:absolute;left:62px;top:478px;font-family:NokiaB;font-size:32px;line-height:1.45;color:#81481d;-webkit-text-stroke:.6px #81481d;white-space:nowrap}
.ph{position:absolute;left:128px;top:604px;width:200px;height:413px;border-radius:34px;background:#111;padding:8px;box-shadow:0 20px 36px rgba(45,22,6,.38),0 0 0 2px #6b5a4a}
.ph img{display:block;width:184px;height:397px;border-radius:27px;object-fit:cover;object-position:top}
.dl{position:absolute;left:30px;width:396px;top:1038px;text-align:center;font-family:NokiaB;font-size:30px;color:#fdb913;-webkit-text-stroke:.8px #fdb913;white-space:nowrap;text-shadow:0 2px 8px rgba(40,18,4,.9)}
.cta{position:absolute;left:0;top:0}.cta .b{position:absolute;top:1088px}.cta .b:first-child{left:66px}.cta .b:last-child{left:239px}
.hot{position:absolute;left:1105px;width:120px;top:431px;text-align:center;font:700 23px/1.1 Helvetica,Arial,sans-serif;color:#fdb913}'''
html=head(x)+'<img class="scene" src="photo_cardless_man.png"><div class="wash"></div><div class="shade"></div>\n'+logos+'''<div class="h">ካርድ<br>አያስፈልግም፣<br><b>ስልክዎ ይበቃል!</b></div>
<div class="sp">ከንብ ኤቲኤም ገንዘብ<br>በስልክዎ ብቻ ያውጡ</div>
<div class="hot">24/7<br>9698</div>
<div class="ph"><img src="cardless_ui.png"></div>
<div class="dl">ንብተራ ኦንላይንን አውርደው ይጠቀሙ!</div>
<div class="cta">'''+badges+'</div>\n'+footer('c',104,58,'','-61')
open('nibtera-cardless-man.html','w').write(html)

# ---- NIBtera Online (top-down) v2: honeycomb ----
x='''.foot{position:absolute;left:40px;width:1174px;bottom:22px;height:92px;background:#fdb913;border-radius:999px;box-shadow:0 10px 26px rgba(80,44,10,.20)}
.sh{position:absolute;left:560px;top:862px;width:220px;height:34px;border-radius:50%;background:radial-gradient(closest-side,rgba(95,55,15,.42),rgba(95,55,15,0))}
.h{position:absolute;left:0;width:1254px;top:905px;text-align:center;font-family:NokiaB;font-size:142px;line-height:1.15;color:#81481d;-webkit-text-stroke:6px #81481d;white-space:nowrap}
.row{position:absolute;left:0;width:1254px;top:1083px;height:34px;display:flex;justify-content:center;align-items:center}
.row>span{font-family:NokiaB;font-size:23px;color:#81481d;-webkit-text-stroke:.5px #81481d;white-space:nowrap}
.bx{width:114px;height:34px;margin-left:10px}.bx .b{transform:scale(.755);transform-origin:0 0}'''
import re
parts=['<div class="b">'+t for t in badges.split('<div class="b">')[1:]]
bx=''.join('<div class="bx">'+t.strip()+'</div>' for t in parts)
html=head(x)+'<img class="scene" src="hex_cream_bg.svg"><div class="sh"></div><img class="scene" src="online_woman_cut.png">\n'+logos+'<div class="h">ባንክዎ በእጅዎ ነው!</div>\n<div class="row"><span>ንብተራ ኦንላይንን አውርደው ይጠቀሙ!</span>'+bx+'</div>\n'+footer('b',92,62,'','-60')
open('nibtera-online-top.html','w').write(html)

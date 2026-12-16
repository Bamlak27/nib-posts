import re
# Mastercard: add 60px of headroom so the top-right pill clears his head
import cv2
im=cv2.imread('photo_mc_hotel.png'); d=round(62*1654/1254)
cv2.imwrite('photo_mc_hotel_low.png',cv2.copyMakeBorder(im,d,0,0,0,cv2.BORDER_REFLECT_101)[:1654])
m=open('nib-mastercard-traveller.html').read()
m=m.replace('<img class="bg" src="honey_bg.svg">','<img class="bg" src="photo_mc_hotel_low.png"><div class="wash"></div>')
m=re.sub(r'<div style="position:absolute;left:909\.6px;top:1073px.*?</div>\n','',m)
m=re.sub(r'<img class="woman"[^>]*>\n','',m)
g=open('nib-mastercard-giant.html').read()
ftcss=re.search(r'\.ft\{[^}]*\}',g).group(0); ft=g[g.index('<div class="ft">'):]
m=m[:m.index('<div class="foot">')]+ft
BD=open('nibtera-vcard4.html').read(); bd=BD[BD.index('<div class="bd">'):BD.index('<div class="fb">')]
bd=bd.strip().replace('class="b"','class="sb"')
assert bd.endswith('</div>'); bd=bd[:-6]  # drop .cta close
bcss='''.bd{display:flex;gap:10px}.sb{position:relative;width:151px;height:45px;border-radius:8px;background:#000;border:1.3px solid #8f8f8f;color:#fff}.sb svg{position:absolute}.sb .t1,.sb .t2{white-space:nowrap;position:absolute;line-height:1}.sb .t1{font-size:8.4px;letter-spacing:.02em}.sb .t2{font-size:17.6px;font-weight:600;letter-spacing:-.02em}'''
extra='''.wash{position:absolute;left:0;top:0;width:760px;height:1254px;background:linear-gradient(90deg,rgba(255,246,237,.72),rgba(255,246,237,.5) 55%,rgba(255,246,237,0))}
.ft img{position:absolute;display:block}
.rw{top:824px;height:178px;padding:20px 18px 6px 8px}.tab{top:792px}
.cta{position:absolute;left:62px;top:1012px;width:376px;display:flex;flex-direction:column;align-items:center;gap:8px}
.cta p{font-family:NokiaB;font-size:24px;line-height:1.1;color:#81481d;-webkit-text-stroke:.7px #81481d;white-space:nowrap}
'''
m=m.replace('</style>',ftcss+'\n'+bcss+'\n'+extra+'</style>')
m=m.replace('<div class="ft">','<div class="cta"><p>ንብተራ ኦንላይንን አውርደው ይጠቀሙ!</p>'+bd+'</div>\n<div class="ft">')
open('nib-mastercard-hotel.html','w').write(m)

q=open('nibtera-qr-fashion.html').read()
head=q[:q.index('.shade{')]
css='''.lg{position:absolute;left:62px;top:28px;padding:8px 28px 8px 16px;background:#fff;border-radius:999px;box-shadow:0 8px 22px rgba(60,32,12,.22);display:flex;align-items:center}.lg img{height:56px;display:block}
.pill{position:absolute;right:62px;top:28px;padding:8px 26px;background:#fff;border-radius:999px;box-shadow:0 8px 22px rgba(60,32,12,.22);display:flex;align-items:center}.pill img{height:68px;display:block}
.hl{position:absolute;left:700px;top:188px}
.hd{font-family:NokiaB;font-weight:400;font-size:104px;line-height:1.1;color:#81481d;-webkit-text-stroke:4px #81481d;white-space:nowrap}
.hd .y{color:#fdb913;-webkit-text-stroke:4px #fdb913;text-shadow:4px 5px 0 #81481d}
.rib{display:inline-flex;align-items:center;margin-top:20px;background:#81481d;color:#fff6ed;font-family:NokiaB;font-size:46px;line-height:1;-webkit-text-stroke:1.3px #fff6ed;padding:6px 36px 10px 32px;border-radius:999px;box-shadow:0 8px 20px rgba(60,30,8,.3);white-space:nowrap}
.rib .big{font-size:76px;color:#fdb913;-webkit-text-stroke:2px #fdb913;margin:0 8px 0 4px}
.tag{position:absolute;font-family:NokiaB;line-height:1.2;white-space:nowrap;box-shadow:0 8px 22px rgba(60,30,8,.3)}
.ta{left:700px;top:712px;background:#fdb913;color:#81481d;font-size:42px;-webkit-text-stroke:1.2px #81481d;padding:16px 40px 20px;border-radius:40px;text-align:center}
.tb{left:470px;top:142px;transform:rotate(5deg);background:#81481d;color:#fdb913;font-size:42px;-webkit-text-stroke:1.2px #fdb913;padding:6px 30px 10px;border-radius:999px}
'''
tr=open('nib-mastercard-traveller.html').read()
foot=re.search(r'\.foot\{[^}]*\}\.foot img\{[^}]*\}',tr).group(0)
fm=tr[tr.index('<div class="foot">'):]
body='''<img class="bg" src="photo_qr_florist.png">
<div class="lg"><img src="logo3.png"></div>
<div class="pill"><img src="nt_qr.png"></div>
<div class="tag tb">“ነጋዴ ነኝ!”</div>
<div class="hl"><div class="hd">“በንብ <span class="y">'QR'</span></div><div class="hd">እያገበያየሁ</div><div class="hd">ነው!”</div><div class="rib"><span>ከ</span><span class="big">5%</span><span style="margin-left:8px">ጉርሻ ጋር!</span></div></div>
<div class="tag ta">እርስዎም እያገበያዩ<br>ጉርሻ ያግኙ!</div>
<div style="position:absolute;left:909.6px;top:1073px;width:300px;height:81px;overflow:hidden;z-index:1"><img src="c_sig.png" style="position:absolute;left:0;top:0;height:160px"></div>
'''
open('nibtera-qr-florist.html','w').write(head+css+foot+'\n</style>\n'+body+fm)

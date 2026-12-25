import re
s=open('nibtera-online-hub-hand.html',encoding='utf8').read()
s=s.replace('photo_nt_hub_hand.png','photo_nt_hub_hand2.png')
# drop old tile css + markup
s=re.sub(r'\.tile\{.*?\n(?=\.scrim)','@@CSS@@\n',s,flags=re.S)
s=re.sub(r'<div class="tile".*?(?=<div class="lg">)','@@CARDS@@\n',s,flags=re.S)
css='''.g{transform-origin:0 0;border-radius:30px;box-shadow:0 24px 40px rgba(52,24,6,.30)}
.g .gl{position:absolute;inset:0;border-radius:inherit;backdrop-filter:blur(9px) saturate(1.25) brightness(.84);background:linear-gradient(155deg,rgba(160,122,90,.16),rgba(129,80,44,.24) 55%,rgba(190,146,100,.12))}
.g .sh{position:absolute;inset:0;border-radius:inherit;background:linear-gradient(120deg,rgba(255,250,240,.26) 0%,rgba(255,250,240,.04) 34%,rgba(255,250,240,0) 60%,rgba(255,236,200,.18) 100%)}
.g .ed,.g .gw{position:absolute;inset:0;border-radius:inherit;padding:2px;background:conic-gradient(from 300deg at 50% 50%,rgba(255,255,255,.95),rgba(255,244,220,.35) 70deg,rgba(255,226,150,.95) 125deg,rgba(255,244,220,.25) 185deg,rgba(255,232,170,.9) 250deg,rgba(255,255,255,.95) 360deg);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.gb{position:absolute;inset:0;filter:blur(6px);opacity:1;border-radius:30px}.gb .gw{padding:6px}
.g b{position:absolute;left:0;right:0;text-align:center;font-weight:700;color:#fff;line-height:1;white-space:nowrap;text-shadow:0 2px 6px rgba(60,28,6,.55)}
.g .ap{position:absolute;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 8px 16px rgba(60,28,6,.26)}.g .ap img{display:block}'''
def g(x,y,w,h,inner,r=30):
    return f'<div class="g" style="left:0;top:0;width:{w}px;height:{h}px;border-radius:{r}px;transform:matrix(.984,-.178,.286,.958,{x},{y})"><div class="gb" style="border-radius:{r}px"><div class="gw"></div></div><div class="gl"></div><div class="sh"></div><div class="ed"></div>{inner}</div>'
def card(x,y,label,ic,iw):
    W,H,T=190,206,104
    return g(x,y,W,H,f'<b style="top:27px;font-size:29px">{label}</b><div class="ap" style="left:{(W-T)/2}px;top:74px;width:{T}px;height:{T-4}px;border-radius:25px"><img src="ic_app_{ic}.png" style="width:{iw}px"></div>')
cards=card(72,286,'NIBSend','send',68)+card(488,176,'TeleBirr','telebirr',58)+card(700,440,'Cardless','cardless',70)
cards+=g(112,776,236,72,'<b style="left:44px;top:21px;font-size:29px">NIBTap</b><div class="ap" style="left:-26px;top:-4px;width:80px;height:78px;border-radius:20px"><img src="ic_app_nibtap.png" style="width:48px"></div>',24)
s=s.replace('@@CSS@@',css).replace('@@CARDS@@',cards)
# tagline higher, download row smaller
s=re.sub(r'\.h1\{right:74px;top:\d+px','.h1{right:74px;top:738px',s)
s=re.sub(r'\.h2\{right:78px;top:\d+px','.h2{right:78px;top:856px',s)
s=re.sub(r'\.dl\{right:78px;top:\d+px;font-family:NokiaB;font-size:\d+px','.dl{right:78px;top:1026px;font-family:NokiaB;font-size:25px',s)
s=re.sub(r'\.cta\{[^}]*\}','.cta{right:78px;top:1064px;display:flex;gap:12px;transform:scale(.8);transform-origin:100% 0}',s)
s=s.replace('ellipse 720px 560px at 1060px 1010px','ellipse 520px 470px at 1090px 930px')
open('nibtera-online-hub-hand2.html','w',encoding='utf8').write(s)

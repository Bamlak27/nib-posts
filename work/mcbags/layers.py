# build transparent card/phone layers at 2x of the 1254 grid (same look as nibtera-vcard-rewards v6)
from PIL import Image, ImageDraw, ImageChops
S=4  # supersample; output at 2x
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255)
    im=im.convert('RGBA'); im.putalpha(ImageChops.multiply(im.getchannel('A'),m)); return im
def card(path,out,CW=230):
    im=Image.open(path).convert('RGBA'); w=CW*S; h=round(w*im.height/im.width)
    im=rounded(im.resize((w,h),Image.LANCZOS),int(w*.045))
    im.resize((w//2,h//2),Image.LANCZOS).save(out)
def phone(out,ph_w=160):
    ui=Image.open('../../source/vcard_ui.jpg').convert('RGB').crop((0,0,540,1088))
    bz=5.0; sw=ph_w-2*bz; sh=sw*ui.height/ui.width
    pw=int(ph_w*S); ph=int((sh+2*bz)*S)
    body=Image.new('RGBA',(pw,ph),(0,0,0,0)); d=ImageDraw.Draw(body); R=int(ph_w*.15*S)
    d.rounded_rectangle((0,0,pw-1,ph-1),R,fill=(190,128,8,255))
    d.rounded_rectangle((int(1.2*S),int(1.2*S),pw-1-int(1.2*S),ph-1-int(1.2*S)),R-int(1.2*S),fill=(253,185,25,255))
    d.rounded_rectangle((int(2.8*S),int(2.8*S),pw-1-int(2.8*S),ph-1-int(2.8*S)),R-int(2.8*S),fill=(12,12,14,255))
    scr=rounded(ui.resize((int(sw*S),int(sh*S)),Image.LANCZOS),int(ph_w*.11*S))
    body.alpha_composite(scr,(int(bz*S),int(bz*S)))
    d=ImageDraw.Draw(body); cx=pw//2; cy=int((bz+5.5)*S); r=int(2.4*S); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(10,10,12,255))
    body.resize((pw//2,ph//2),Image.LANCZOS).save(out)
card('../../source/elite_card.png','../../source/mcb_elite.png')
card('../../source/mc_card.png','../../source/mcb_mc.png')
phone('../../source/mcb_phone.png')
for f in ['mcb_elite','mcb_mc','mcb_phone']:
    print(f,Image.open('../../source/'+f+'.png').size)

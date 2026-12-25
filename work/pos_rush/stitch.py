import numpy as np
from PIL import Image
d='work/pos_rush/'
def st(p):
    can=np.zeros((1517,838,3),np.float32)
    for i,ty in enumerate([0,540,1080]):
        a=np.asarray(Image.open(d+f'{p}{i}.png').convert('RGB')).astype(np.float32)
        h=a.shape[0]; can[ty:ty+h]=a[:1517-ty]
    return can
B=st('b');W=st('w')
print(np.abs(B[540:560]-st('b')[540:560]).max())
alpha=1-(W-B).mean(2)/255.0
alpha=np.clip(alpha,0,1)
alpha[alpha>0.94]=1.0
F=np.where(alpha[...,None]>0.01,B/np.maximum(alpha[...,None],1e-3),0)
F=np.clip(F,0,255)
out=np.dstack([F,alpha*255]).astype(np.uint8)
Image.fromarray(out,'RGBA').save(d+'pos_cut.png')
im=Image.fromarray(out,'RGBA');print(im.getbbox())
bg=Image.new('RGBA',im.size,(243,231,211,255));bg.alpha_composite(im);bg.convert('RGB').save('/tmp/cut_prev.jpg')

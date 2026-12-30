# rebuild a transparent asset from 1:1 screen captures on white and black
import cv2,numpy as np,glob,sys
D='/tmp/claude-tool-results/9a0da44c-5140-548d-9e7e-bf3b70e39c46/'
def load(i):return cv2.imread(glob.glob(D+f'*{i}*')[0]).astype(np.float32)
def stack(top,bot,off=525):
    h=off+bot.shape[0];c=np.zeros((h,top.shape[1],3),np.float32);c[:top.shape[0]]=top;c[off:]=bot
    print('overlap diff',np.abs(top[off:]-bot[:top.shape[0]-off]).mean());return c
def alpha(W,B,out):
    a=np.clip(1-(W-B).mean(2)/255,0,1);a=np.where(a<.03,0,np.where(a>.97,1,a))
    col=np.clip(B/np.maximum(a,1e-3)[...,None],0,255)
    ys,xs=np.where(a>.05);box=(max(ys.min()-4,0),ys.max()+5,max(xs.min()-4,0),xs.max()+5)
    r=np.dstack([col,a*255])[box[0]:box[1],box[2]:box[3]]
    cv2.imwrite(out,r.astype(np.uint8));print(out,r.shape)

# NIBtera Remit coffee-call v2: warp the "money received" screen onto the blank phone
from playwright.sync_api import sync_playwright
import os,cv2,numpy as np
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':370,'height':880});pg.goto('file://'+os.path.abspath('phone_remit_recv.html'));pg.wait_for_timeout(800);pg.screenshot(path='/tmp/ui.png');b.close()
im=cv2.imread('photo_remit_coffee_call_v2.png'); ui=cv2.imread('/tmp/ui.png'); H,W=ui.shape[:2]; K=3
q=np.float32([[551,411],[625,416],[616,589],[542,586]])
M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),q*K)
w=cv2.resize(cv2.warpPerspective(ui,M,(1254*K,1254*K),borderMode=cv2.BORDER_REPLICATE),(1254,1254),interpolation=cv2.INTER_AREA)
quad=np.zeros((1254*K,1254*K),np.uint8); cv2.fillPoly(quad,[((q+[[-4,-4],[4,-4],[4,4],[-4,4]])*K).astype(np.int32)],255)
quad=cv2.resize(quad,(1254,1254),interpolation=cv2.INTER_AREA)
white=((im.min(axis=2)>232)&(quad>0)).astype(np.uint8)*255
n,l,s,_=cv2.connectedComponentsWithStats(white); white=np.where(l==1+np.argmax(s[1:,4]),255,0).astype(np.uint8)
a=cv2.GaussianBlur(cv2.dilate(white,np.ones((2,2),np.uint8)),(0,0),0.6).astype(np.float32)[...,None]/255
out=(w*a+im*(1-a)).round().astype(np.uint8)
cv2.imwrite('photo_remit_coffee_call_v2_ui.png',out)
cv2.imwrite('/tmp/ph.png',cv2.resize(out[390:610,500:660],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))

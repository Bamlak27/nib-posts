import cv2,numpy as np
raw=cv2.imread('star_raw.png')
def gc(rect_pts,thick,extra=None):
    m=np.zeros(raw.shape[:2],np.uint8)
    pts=np.array(rect_pts,np.int32)
    cv2.polylines(m,[pts],False,int(cv2.GC_PR_BGD),thick+40)
    cv2.polylines(m,[pts],False,int(cv2.GC_PR_FGD),thick)
    cv2.polylines(m,[pts],False,int(cv2.GC_FGD),10)
    b=np.zeros((1,65));f=np.zeros((1,65))
    cv2.grabCut(raw,m,None,b,f,8,cv2.GC_INIT_WITH_MASK)
    r=np.isin(m,(1,3)).astype(np.uint8)*255
    n,l,s,_=cv2.connectedComponentsWithStats(r);return (l==1+np.argmax(s[1:,4])).astype(np.uint8)*255
up=gc([(314,393),(405,491)],54)
lo=gc([(760,896),(855,996),(880,1022),(905,1045),(930,1058),(955,1052),(968,1035),(970,1018)],58)
cv2.imwrite('/tmp/up.png',up);cv2.imwrite('/tmp/lo.png',lo)
v=raw.copy();v[(up>0)|(lo>0)]=(v[(up>0)|(lo>0)]*.3+np.array([255,0,0])*.7)
cv2.imwrite('/tmp/v.png',np.hstack([v[360:560,270:470],cv2.resize(v[760:1100,720:1000],(200,200))]).repeat(3,0).repeat(3,1))

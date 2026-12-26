# exact logo / Amharic / English onto the three blank tickets (1654 px space)
import cv2,numpy as np,sys
f=sys.argv[1]; im=cv2.imread(f).astype(np.float32); S=1654/1254; U=20
panels={'am':[(467,1060),(643,1043),(665,1112),(478,1133)],
        'logo':[(731,1049),(897,1048),(913,1124),(724,1125)],
        'en':[(974,1053),(1145,1050),(1174,1126),(981,1129)]}
stubs=[[(643,1043),(692,1038),(714,1107),(665,1112)],[(897,1048),(947,1047),(963,1123),(913,1124)],[(1145,1050),(1194,1048),(1226,1124),(1174,1126)]]
def put(art,q,box):
    global im
    h,w=art.shape[:2]; q=(np.float32(q)-[0,U])*S
    # box: fractions of the panel the art fills
    M0=cv2.getPerspectiveTransform(np.float32([[0,0],[1,0],[1,1],[0,1]]),np.float32(q))
    x0,y0,x1,y1=box; pts=cv2.perspectiveTransform(np.float32([[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]]),M0)[0]
    K=4; M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(pts*K))
    lx,ly=np.floor(pts.min(0)).astype(int)-3; hx,hy=np.ceil(pts.max(0)).astype(int)+3
    T=np.float64([[1,0,-lx*K],[0,1,-ly*K],[0,0,1]])
    p=art.astype(np.float32); p[...,:3]*=p[...,3:]/255
    wp=cv2.warpPerspective(p,T@M,((hx-lx)*K,(hy-ly)*K),flags=cv2.INTER_AREA)
    wp=cv2.resize(wp,(hx-lx,hy-ly),interpolation=cv2.INTER_AREA)
    a=wp[...,3:]/255*.97; r=im[ly:hy,lx:hx]
    im[ly:hy,lx:hx]=r*(1-a)+wp[...,:3]*.97
def trim(n):
    a=cv2.imread(n,-1); ys,xs=np.where(a[...,3]>12); return a[ys.min():ys.max()+1,xs.min():xs.max()+1]
put(trim('face_am.png'),panels['am'],(.24,.14,.86,.86))
put(trim('face_logo.png'),panels['logo'],(.13,.10,.95,.90))
put(trim('face_en.png'),panels['en'],(.15,.18,.92,.84))
bee=trim('../../source/bee_brown.png')
for s in stubs: put(bee,s,(.2,.3,.68,.68))
cv2.imwrite(f,np.clip(im,0,255).astype(np.uint8))

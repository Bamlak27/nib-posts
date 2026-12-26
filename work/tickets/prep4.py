# shift scene4 up so the tickets clear the footer; the added strip of desk sits under the footer
import cv2,numpy as np
U=20
a=cv2.imread('scene4.png'); b=np.vstack([a[U:],a[-U:][::-1]]); cv2.imwrite('scene4s.png',b)

import cv2, numpy as np
from PIL import Image, ImageEnhance, ImageFilter

scene = cv2.imread('scene_v3.png').astype(np.float32)
card = Image.open('card.jpg').convert('RGB')
card = ImageEnhance.Color(card).enhance(1.06)
card = ImageEnhance.Brightness(card).enhance(1.02)
card = np.asarray(card)[:, :, ::-1].astype(np.float32)
h, w = card.shape[:2]

# card-art quad inside the glass rim (TL, TR, BR, BL)
quad = np.float32([[324.5, 666.5], [721.0, 666.0], [720.5, 907.0], [325.0, 907.5]])
K = 3
src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
M = cv2.getPerspectiveTransform(src, quad * K)
H, W = scene.shape[:2]
warp = cv2.warpPerspective(card, M, (W * K, H * K), flags=cv2.INTER_CUBIC)
warp = cv2.resize(warp, (W, H), interpolation=cv2.INTER_AREA)

# rounded-rect mask in source space
mask = np.zeros((h, w), np.uint8)
r = int(w * 0.042)
cv2.rectangle(mask, (r, 0), (w - r, h), 255, -1)
cv2.rectangle(mask, (0, r), (w, h - r), 255, -1)
for cx, cy in [(r, r), (w - r, r), (w - r, h - r), (r, h - r)]:
    cv2.circle(mask, (cx, cy), r, 255, -1, lineType=cv2.LINE_AA)
mw = cv2.warpPerspective(mask.astype(np.float32), M, (W * K, H * K), flags=cv2.INTER_LINEAR)
mw = cv2.resize(mw, (W, H), interpolation=cv2.INTER_AREA) / 255.0
mw = cv2.GaussianBlur(mw, (0, 0), 0.7)

# soft glassy sheen: diagonal highlight from top-left, warm glow toward bottom edge
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u = (xx - quad[0, 0]) / (quad[1, 0] - quad[0, 0])
v = (yy - quad[0, 1]) / (quad[3, 1] - quad[0, 1])
sheen = np.clip(1 - (u * 0.7 + v), 0, 1) ** 2 * 0.10
warp = warp + (255 - warp) * sheen[..., None]
glow = np.clip((v - 0.85) / 0.15, 0, 1) * 0.06
warp = warp + (np.float32([60, 200, 255]) - warp) * glow[..., None]

warp = cv2.GaussianBlur(warp, (0, 0), 0.45)
out = scene * (1 - mw[..., None]) + warp * mw[..., None]
cv2.imwrite('scene_final3.png', np.clip(out, 0, 255).astype(np.uint8))
cv2.imwrite('../../source/photo_vcard_palm.png', np.clip(out, 0, 255).astype(np.uint8))

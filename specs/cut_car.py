import cv2, numpy as np
a = cv2.imread("assets/garage/mult_silver.jpg"); h, w = a.shape[:2]; k = w / 600
s = cv2.resize(a, (960, int(h * 960 / w)), interpolation=cv2.INTER_AREA); f = 960 / 600
P = lambda l: np.array([[x * f, y * f] for x, y in l], np.int32)
poly = P([(28,250),(34,220),(80,192),(142,180),(138,155),(150,115),(180,75),(218,43),(270,32),(430,27),(520,30),(549,38),(558,95),(567,122),(569,180),(563,232),(548,257),(530,259),(512,240),(400,308),(399,350),(384,392),(355,411),(328,404),(300,386),(230,391),(180,381),(100,343),(46,308),(33,285)])
full = np.zeros(s.shape[:2], np.uint8); cv2.fillPoly(full, [poly], 255); E = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
m = np.where(cv2.dilate(full, E(13)) > 0, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8); m[cv2.erode(full, E(13)) > 0] = cv2.GC_FGD
cv2.grabCut(s, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
b = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8); b = cv2.morphologyEx(b, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(b); b = np.where(lab == 1 + st[1:, 4].argmax(), 255, 0).astype(np.uint8)
b = cv2.GaussianBlur(cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 2.6); b = np.clip((b.astype(np.float32) - 140) * 2.6, 0, 255).astype(np.uint8)
ys, xs = np.where(b > 20); o = np.dstack([a, b])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; e = np.full(o.shape[:2], 255, np.uint8)
for q in ([(165, 160), (203, 152), (264, 86), (322, 48), (362, 24), (330, 10), (170, 10)], [(0, 296), (34, 296), (20, 336), (10, 362), (0, 368)]): cv2.fillPoly(e, [np.array(q, np.int32) * 2], 0)
o[..., 3] = np.minimum(o[..., 3], cv2.GaussianBlur(e, (0, 0), 1.6)); cv2.imwrite("assets/garage/car.png", o); print(o.shape)
g = np.full(o.shape[:2] + (3,), (90, 200, 90), np.uint8); al = o[..., 3:] / 255.; cv2.imwrite("controle/car.jpg", cv2.resize((o[..., :3] * al + g * (1 - al)).astype(np.uint8), None, fx=.5, fy=.5))

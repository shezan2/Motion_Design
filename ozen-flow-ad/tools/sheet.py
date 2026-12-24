"""Contact sheet with times. python sheet.py <dir> <out.jpg> <cols> <tile width> <frame ...>"""
import sys, cv2, numpy as np
d, o, c, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); T = []
for f in map(int, sys.argv[5:]): im = cv2.imread(f'{d}/{f:04d}.jpg'); im = np.zeros((w * 9 // 16, w, 3), np.uint8) if im is None else cv2.resize(im, (w, w * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{f / 24:.2f}s', (8, 20), 0, .5, (0, 0, 255), 1, cv2.LINE_AA); T.append(im)
while len(T) % c: T.append(np.zeros_like(T[0]))
cv2.imwrite(o, np.vstack([np.hstack(T[i:i + c]) for i in range(0, len(T), c)]))

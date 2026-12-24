"""Draws the circuit board: traces that turn at 45 degrees, pads, vias, white print. -> assets/pcb.png (colour), assets/pcb_m.png (white = bare metal)"""
import cv2, numpy as np
N = 2048; r = np.random.default_rng(8); C = np.full((N, N, 3), (38, 52, 10), np.uint8); M = np.zeros((N, N), np.uint8); occ = np.zeros((64, 64), bool); c0, tr, pad, ink = (38, 52, 10), (58, 92, 22), (105, 190, 232), (215, 225, 220)
C = np.clip(C + r.normal(0, 3, (N, N, 1)), 0, 255).astype(np.uint8)
for _ in range(520):
    p = r.integers(1, 63, 2); d = r.integers(0, 8); P = [p.copy()]; D = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    if occ[p[0], p[1]]: continue
    for _ in range(r.integers(4, 26)):
        if r.random() < .22: d = (d + r.choice([-1, 1])) % 8
        q = p + D[d]
        if (q < 1).any() or (q > 62).any() or occ[q[0], q[1]]: break
        occ[q[0], q[1]] = True; p = q; P.append(p.copy())
    if len(P) < 3: continue
    A = (np.array(P) * 32 + 16).astype(np.int32); cv2.polylines(C, [A], False, tr, int(r.choice([5, 7, 7, 12])), cv2.LINE_AA)
    for e in (A[0], A[-1]): cv2.circle(C, tuple(map(int, e)), 11, pad, -1, cv2.LINE_AA); cv2.circle(M, tuple(map(int, e)), 11, 255, -1, cv2.LINE_AA); cv2.circle(C, tuple(map(int, e)), 4, (10, 14, 6), -1, cv2.LINE_AA)
for _ in range(70):
    x, y = map(int, r.integers(80, N - 200, 2)); w, h = [(70, 34), (34, 70), (110, 110), (52, 26)][r.integers(4)]; cv2.rectangle(C, (x - 6, y - 6), (x + w + 6, y + h + 6), ink, 2, cv2.LINE_AA); k = max(2, w // 18)
    for i in range(k): u = x + int((i + .5) * w / k); [(cv2.rectangle(C, (u - 4, v), (u + 4, v + 12), pad, -1), cv2.rectangle(M, (u - 4, v), (u + 4, v + 12), 255, -1)) for v in (y, y + h - 12)]
    cv2.putText(C, "RCUQL"[r.integers(5)] + str(r.integers(1, 99)), (x, y - 12), 0, .55, ink, 1, cv2.LINE_AA)
cv2.imwrite("assets/pcb.jpg", C, [1, 92]); cv2.imwrite("assets/pcb_m.jpg", M, [1, 85])

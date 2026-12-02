#!/usr/bin/env python3
"""Xóa nền vẽ sẵn (ô caro giả trong suốt hoặc nền trắng) khỏi sprite sheet do AI tạo.

Chỉ xóa vùng nền sáng, xám, NỐI LIỀN với mép ảnh, cộng các túi ô caro kẹt giữa ngọn lửa.
Vì vậy mắt trắng, cổ áo trắng, lõi lửa trắng nằm bên trong nhân vật được giữ lại
(xóa theo màu sẽ làm thủng chúng).

    python3 cutout.py in.png out.png [--haze 55] [--preview prev.png]

--haze N   xóa thêm quầng sáng nhạt (lửa phát sáng đè lên nền cũ) dính với nền;
           N là độ bão hòa tối đa (0-255) của quầng. 0 = tắt. Dùng ~55 cho ảnh ô caro.
"""
import argparse
import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--haze", type=int, default=0)
ap.add_argument("--preview", help="ảnh xem trước trên nền tối")
args = ap.parse_args()

a = np.asarray(Image.open(args.src).convert("RGBA")).astype(np.int32)
rgb = a[..., :3]
mx, mn = rgb.max(-1), rgb.min(-1)
sat = mx - mn
had_alpha = a[..., 3] > 0

# giống nền: sáng và xám (ô caro ~200-255, nền trắng)
cand = (mx >= 180) & (sat <= 22)

# đường kẻ lưới: điểm xám trung bình (không phải vest đen) thành vệt dài giữa các điểm nền
line = (sat <= 22) & (mx >= 60) & (mx < 180)
near = ndimage.binary_dilation(cand, iterations=3)
cand |= line & near & ndimage.binary_opening(line | cand, structure=np.ones((1, 9)))
cand |= line & near & ndimage.binary_opening(line | cand, structure=np.ones((9, 1)))

lab, n = ndimage.label(cand)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
# túi ô caro kẹt giữa lửa: có nhiều xám vừa (ô tối của caro), khác với mắt trắng tinh
midgrey = (mx >= 185) & (mx <= 238) & (sat <= 14)
idx = np.arange(1, n + 1)
size = ndimage.sum(np.ones_like(lab), lab, idx)
mid = ndimage.sum(midgrey, lab, idx)
checker = set(idx[(size >= 40) & (mid / np.maximum(size, 1) > 0.2)])
bg = np.isin(lab, list(border | checker)) | ~had_alpha

# quầng sáng nhạt dính với nền
if args.haze:
    haze = (mx >= 200) & (sat <= args.haze) & ~bg
    hl, _ = ndimage.label(haze | bg)
    keep = set(np.unique(hl[bg])) - {0}
    bg |= np.isin(hl, list(keep)) & haze

# gọt viền: điểm sáng xám sát nền (khử răng cưa trộn với nền cũ)
for _ in range(3):
    edge = ndimage.binary_dilation(bg) & ~bg
    bg |= edge & (mx >= 150) & (sat <= 40)

alpha = np.where(bg, 0, 255).astype(np.uint8)
alpha[ndimage.binary_dilation(bg) & ~bg] = 200      # làm mềm 1px viền
out = Image.fromarray(np.dstack([rgb.astype(np.uint8), alpha]), "RGBA")
out.save(args.dst)
print(f"{args.dst}: nền chiếm {bg.mean():.0%}")

if args.preview:
    bgimg = Image.new("RGBA", out.size, (35, 45, 50, 255))
    bgimg.alpha_composite(out)
    bgimg.convert("RGB").save(args.preview)

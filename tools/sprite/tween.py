#!/usr/bin/env python3
"""Tạo khung trung gian cho sprite sheet bằng nội suy chuyển động (ffmpeg minterpolate),
giữ được nền trong suốt.

    python3 tween.py in.png out.png --frames 8 [--mul 3] [--loop] [--cell 320] [--cols 8] [--quantize]

--frames  số khung trong sheet vào     --mul  gấp bao nhiêu lần (3: thêm 2 khung giữa mỗi cặp)
--loop    động tác lặp: nội suy cả đoạn khung cuối -> khung đầu
--quantize  nén về PNG 256 màu (nhẹ ~4 lần, nhìn gần như không khác)

ffmpeg không nội suy được kênh alpha, nên mỗi khung được ghép thành ảnh đôi:
trái = nhân vật trên nền xám, phải = alpha vẽ thành ảnh trắng đen. Hai nửa cùng hình dáng nên
chuyển động như nhau; sau đó tách lại và gỡ phần xám đã trộn vào: màu = (C - (1-a)*xám) / a.
(Đặt nền xanh lá thì màu xanh lá ám vào lửa ở khung trung gian.)
"""
import argparse, os, subprocess, tempfile, glob, shutil
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--frames", type=int, required=True)
ap.add_argument("--mul", type=int, default=3)
ap.add_argument("--loop", action="store_true")
ap.add_argument("--cell", type=int, default=320)
ap.add_argument("--cols", type=int, default=8)
ap.add_argument("--quantize", action="store_true")
args = ap.parse_args()
CELL, COLS, GREY = args.cell, args.cols, 128

sheet = Image.open(args.src).convert("RGBA")
frames = [sheet.crop(((i % COLS) * CELL, (i // COLS) * CELL, (i % COLS + 1) * CELL, (i // COLS + 1) * CELL))
          for i in range(args.frames)]
seq = frames + ([frames[0]] if args.loop else [])

tmp = tempfile.mkdtemp()
try:
    # thêm 3 bản sao khung cuối: minterpolate hụt vài khung ở cuối đoạn
    for i, f in enumerate(seq + [seq[-1]] * 3):
        bg = Image.new("RGBA", f.size, (GREY, GREY, GREY, 255))
        bg.alpha_composite(f)
        pair = Image.new("RGB", (CELL * 2, CELL))
        pair.paste(bg.convert("RGB"), (0, 0))
        pair.paste(f.getchannel("A").convert("RGB"), (CELL, 0))
        pair.save(f"{tmp}/in{i:03d}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "1", "-i", f"{tmp}/in%03d.png",
                    "-vf", f"minterpolate=fps={args.mul}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none",
                    "-pix_fmt", "rgb24", f"{tmp}/out%04d.png"], check=True)
    total = (len(seq) - 1) * args.mul + (0 if args.loop else 1)
    outs = sorted(glob.glob(f"{tmp}/out*.png"))[:total]

    res = []
    for p in outs:
        pair = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
        col, al = pair[:, :CELL], pair[:, CELL:, 0] / 255.0
        al = np.where(al < 0.04, 0, al)
        rgb = np.clip((col - (1 - al[..., None]) * GREY) / np.maximum(al, 1e-3)[..., None], 0, 255)
        res.append(Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA"))
finally:
    shutil.rmtree(tmp)

rows = (len(res) + COLS - 1) // COLS
big = Image.new("RGBA", (CELL * min(COLS, len(res)), CELL * rows), (0, 0, 0, 0))
for i, f in enumerate(res):
    big.paste(f, ((i % COLS) * CELL, (i // COLS) * CELL))
if args.quantize:
    big = big.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
big.save(args.dst, optimize=True)
print(f"{args.dst}: {len(res)} khung")

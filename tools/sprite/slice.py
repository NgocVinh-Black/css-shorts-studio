#!/usr/bin/env python3
"""Cắt sprite sheet (đã có nền trong suốt) thành từng khung, xếp vào các ô vuông bằng nhau,
COLS khung một hàng. Nhân vật cùng cỡ và đứng trên cùng một mặt đất ở mọi động tác.

    python3 slice.py sheets.json outdir/

sheets.json (đường dẫn ảnh tính từ thư mục chứa file json):
    {
      "cell": 320, "base": 304, "cols": 8, "head": 104,
      "sheets": {
        "idle": { "file": "cut/idle-ignite.png", "row": 0, "frames": 7 },
        "run":  { "file": "cut/run.png",         "row": 1, "frames": 8 }
      }
    }

cell  cỡ ô (px)            base  dòng mặt đất trong ô
cols  số khung mỗi hàng    head  bề ngang tóc/đầu sau khi thu phóng (px): mốc để mọi sheet cùng cỡ
row   hàng thứ mấy trong ảnh (ảnh có nhiều hàng động tác)

Cách làm:
- Tìm các hàng bằng khoảng trống ngang. Chia hàng thành `frames` khung tại các cột thưa nhất
  quanh điểm chia đều. Mỗi mảng liền (đầu, lửa) thuộc trọn về khung chứa tâm của nó, nên đầu
  lấn qua đường cắt vẫn nguyên vẹn. Mẩu nhỏ của khung bên cạnh dính ở mép thì bị bỏ.
- Cỡ: đo bề ngang phần tối (tóc) ở 1/4 trên của nhân vật, lấy trung vị, thu phóng về `head`.
- Căn ngang theo tâm đầu, căn dọc theo mặt đất chung của cả hàng (nên cú nhảy vẫn là nhảy).
"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage

cfg_path, OUT = sys.argv[1], sys.argv[2]
cfg = json.load(open(cfg_path))
ROOT = os.path.dirname(os.path.abspath(cfg_path))
CELL, BASE, COLS, HEAD = cfg.get("cell", 320), cfg.get("base", 304), cfg.get("cols", 8), cfg.get("head", 104)
os.makedirs(OUT, exist_ok=True)


def bands(mask, min_gap=12):
    """Các dải hàng có điểm ảnh, gộp khe hở ngắn hơn min_gap."""
    prof = mask.any(axis=1)
    runs, start, gap, end = [], None, 0, 0
    for i, v in enumerate(prof):
        if v:
            if start is None:
                start = i
            gap, end = 0, i
        elif start is not None:
            gap += 1
            if gap >= min_gap:
                runs.append((start, end + 1))
                start = None
    if start is not None:
        runs.append((start, end + 1))
    return [r for r in runs if r[1] - r[0] > 60]


def clean(mask):
    """Bỏ hạt bụi và vệt đường lưới còn sót."""
    lab, n = ndimage.label(mask)
    if n == 0:
        return mask
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool)
    for i, (sl, s) in enumerate(zip(ndimage.find_objects(lab), sizes), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        keep[i] = s >= 6 and not (min(h, w) <= 3 and max(h, w) >= 30)
    return keep[lab]


def split_cols(mask, n):
    """n khung dọc theo một hàng: cắt ở cột thưa nhất gần các điểm chia đều."""
    prof = mask.sum(axis=0).astype(float)
    xs = np.nonzero(prof)[0]
    x0, x1 = xs[0], xs[-1] + 1
    w = (x1 - x0) / n
    cuts = [x0]
    for i in range(1, n):
        c = x0 + i * w
        lo, hi = int(c - 0.35 * w), int(c + 0.35 * w)
        win = prof[lo:hi]
        cuts.append(lo + int(np.argmin(win + np.linspace(0, 1e-3, len(win)))))
    cuts.append(x1)
    return [(cuts[i], cuts[i + 1]) for i in range(n)]


def frames_of(band, n):
    m = band[..., 3] > 16
    cuts = split_cols(m, n)
    lab, k = ndimage.label(m, structure=np.ones((3, 3)))
    owner = np.full(k + 1, -1)
    which = lambda x: max(0, sum(x >= c0 for c0, _ in cuts) - 1)
    for j, sl in enumerate(ndimage.find_objects(lab), 1):
        cx = (sl[1].start + sl[1].stop) / 2
        c0, c1 = cuts[which(cx)]
        if sl[1].stop - sl[1].start <= 1.15 * (c1 - c0):   # mảng quá rộng (lửa dính 2 khung): cắt cứng
            owner[j] = which(cx)
    cols = np.arange(m.shape[1])[None, :]
    out = []
    for i, (c0, c1) in enumerate(cuts):
        mine = (lab > 0) & ((owner[lab] == i) | ((owner[lab] == -1) & (cols >= c0) & (cols < c1)))
        xs = np.nonzero(mine.any(0))[0]
        f = band[:, xs[0]:xs[-1] + 1].copy()
        f[..., 3] = np.where(mine[:, xs[0]:xs[-1] + 1], f[..., 3], 0)
        # bỏ mẩu nhỏ của khung bên cạnh dính ở mép
        fm = f[..., 3] > 16
        fl, fk = ndimage.label(fm, structure=np.ones((3, 3)))
        if fk:
            sizes = ndimage.sum(fm, fl, range(1, fk + 1))
            for j, sl in enumerate(ndimage.find_objects(fl), 1):
                if (sl[1].start == 0 or sl[1].stop == f.shape[1]) and sizes[j - 1] < 0.08 * fm.sum():
                    f[fl == j, 3] = 0
        out.append(f)
    return out


def dark(f):
    return (f[..., 3] > 16) & (f[..., :3].max(-1) < 90)


for name, sh in cfg["sheets"].items():
    im = np.asarray(Image.open(os.path.join(ROOT, sh["file"])).convert("RGBA")).copy()
    m = clean(im[..., 3] > 16)
    im[..., 3] = np.where(m, im[..., 3], 0)
    y0, y1 = bands(m)[sh.get("row", 0)]
    n = sh["frames"]
    frames = frames_of(im[y0:y1], n)

    widths = []
    for f in frames:
        d = dark(f)
        ys = np.nonzero(d.any(1))[0]
        if len(ys):
            top = d[ys[0]: ys[0] + max(8, (ys[-1] - ys[0]) // 4)]
            widths.append(max(np.ptp(np.nonzero(r)[0]) if r.any() else 0 for r in top))
    s = HEAD / float(np.median(widths))
    ground = max(np.nonzero((f[..., 3] > 16).any(1))[0][-1] for f in frames)

    rows = (n + COLS - 1) // COLS
    sheet = Image.new("RGBA", (CELL * min(n, COLS), CELL * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        fi = Image.fromarray(f, "RGBA")
        fi = fi.resize((max(1, round(fi.width * s)), max(1, round(fi.height * s))), Image.LANCZOS)
        fa = np.asarray(fi)
        ys, xs = np.nonzero(dark(fa))
        top = ys < ys.min() + (ys.max() - ys.min()) * 0.3
        ox = round(CELL / 2 - xs[top].mean())
        oy = round(BASE - ground * s)
        cell = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
        cell.paste(fi, (ox, oy), fi)
        sheet.paste(cell, ((i % COLS) * CELL, (i // COLS) * CELL))
    sheet.save(os.path.join(OUT, name + ".png"), optimize=True)
    print(f"{name}: {n} khung, thu phóng {s:.3f}")

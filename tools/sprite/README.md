# Bộ công cụ sprite

Biến sprite sheet do AI tạo ảnh vẽ ra thành hoạt ảnh mượt, dùng được trong game hoặc app.
Đây là quy trình đã dùng để làm bot người que bốc lửa của Zone-C.

| Script | Việc làm |
|---|---|
| `cutout.py` | Xóa nền vẽ sẵn (ô caro giả trong suốt, nền trắng) mà vẫn giữ mắt, cổ áo, lõi lửa màu trắng |
| `slice.py` | Cắt thành từng khung, xếp vào ô vuông bằng nhau; nhân vật cùng cỡ và cùng mặt đất ở mọi động tác |
| `tween.py` | Tạo khung trung gian bằng nội suy chuyển động: 8 khung thành 24, giữ nền trong suốt |
| `flame.frag` | Shader Qt 6: đổi màu lửa theo màu theme, cho lửa uốn lượn liên tục giữa các khung |

## Cài

Cần Python 3 và `ffmpeg`. Ba script dùng thêm Pillow, NumPy, SciPy:

```bash
python3 -m venv .venv
.venv/bin/pip install -r tools/sprite/requirements.txt
```

## Quy trình

**1. Xóa nền** từng ảnh AI tạo ra. Ảnh nền ô caro thì thêm `--haze 55` để xóa luôn quầng lửa nhạt đè lên nền cũ.
Ảnh đã có nền trong suốt thật thì bỏ qua bước này.

```bash
.venv/bin/python tools/sprite/cutout.py ai/run.png cut/run.png --haze 55 --preview cut/run-preview.png
```

**2. Cắt khung.** Khai báo các động tác trong một file json (đường dẫn tính từ thư mục chứa file json):

```json
{
  "cell": 320, "base": 304, "cols": 8, "head": 104,
  "sheets": {
    "idle": { "file": "cut/idle.png", "row": 0, "frames": 7 },
    "run1": { "file": "cut/run.png",  "row": 0, "frames": 8 },
    "run2": { "file": "cut/run.png",  "row": 1, "frames": 8 }
  }
}
```

- `cell`: cỡ ô mỗi khung. `base`: dòng mặt đất trong ô. `cols`: số khung mỗi hàng của sheet xuất ra.
- `head`: bề ngang đầu/tóc sau khi thu phóng. Mọi động tác được thu phóng theo mốc này nên nhân vật cùng cỡ.
- `row`: hàng thứ mấy trong ảnh (ảnh có nhiều hàng động tác). `frames`: số khung của hàng đó.

```bash
.venv/bin/python tools/sprite/slice.py sheets.json sprites/
```

**3. Tạo khung trung gian.** `--loop` cho động tác lặp lại (nội suy cả đoạn từ khung cuối về khung đầu).
`--quantize` nén về PNG 256 màu, nhẹ khoảng 4 lần.

```bash
.venv/bin/python tools/sprite/tween.py sprites/run1.png smooth/run1.png --frames 8 --loop --quantize
```

Phát sheet mới với tốc độ khoảng 3 lần cũ (ví dụ 6 khung/giây thành 18 khung/giây).

## Mẹo khi tạo ảnh bằng AI

- Xin **nền trong suốt thật** (PNG có kênh alpha). Không được thì xin nền **xanh lá #00FF00** phẳng. Nền trắng
  không tách được khi nhân vật có nhiều chi tiết trắng.
- Xin **khoảng trống giữa các khung** (`at least 24px of empty space between frames`) để lửa các khung không dính nhau.
- Đính kèm **hình nhân vật 3 mặt** ở mọi lần tạo để nhân vật giống nhau giữa các bộ hình.
- Muốn mượt thật sự: tạo **video** bằng AI (nền xanh lá, camera đứng yên) rồi tách khung bằng ffmpeg.
  Ảnh tạo từng khung riêng lẻ luôn lệch nhau một chút; nội suy chỉ làm mượt chứ không sửa được độ lệch đó.

## Cách tạo khung trung gian hoạt động

`ffmpeg minterpolate` chia mỗi khung thành các ô nhỏ, dò xem mỗi ô dịch đi đâu ở khung sau (theo cả hai chiều),
rồi dựng khung giữa bằng cách đẩy các ô đi một phần đường. Khi hai khung khác nhau quá nhiều (lửa bùng, xoay người),
khung giữa thành ảnh trộn mờ, trông như vệt nhòe chuyển động.

ffmpeg không nội suy được kênh alpha, nên mỗi khung được ghép thành ảnh đôi: trái là nhân vật trên nền xám,
phải là alpha vẽ thành ảnh trắng đen. Hai nửa cùng hình dáng nên chuyển động như nhau. Sau đó tách ra và gỡ phần xám
đã trộn vào: `màu = (điểm ảnh − (1 − alpha) × xám) / alpha`.

## Shader lửa

`flame.frag` dùng làm `layer.effect` của Item chứa các `AnimatedSprite` trong QML:

```qml
Item {
    layer.enabled: true
    layer.effect: ShaderEffect {
        property color target: "#9fd3e0"   // màu theme
        property real time: 0
        property real flicker: 1          // 0 = lửa đứng yên
        fragmentShader: Qt.resolvedUrl("flame.frag.qsb")
        NumberAnimation on time { from: 0; to: 600; duration: 600000; loops: Animation.Infinite }
    }
    AnimatedSprite { /* ... */ }
}
```

Biên dịch trước khi dùng:

```bash
/usr/lib/qt6/bin/qsb --glsl "100es,120,150" --hlsl 50 --msl 12 -o flame.frag.qsb flame.frag
```

# css-shorts-studio

Tự động làm video **Shorts dạy hiệu ứng game bằng CSS thuần**: video dọc 1080×1920, code được gõ trực tiếp trên màn hình, hiệu ứng thay đổi theo từng dòng code, kèm nhạc lo-fi tự tạo (không dính bản quyền). Mỗi video xuất 2 bản tiếng Anh và tiếng Việt.

Mỗi video gồm 4 phần:

1. **Mở đầu:** chiếu hiệu ứng hoàn chỉnh.
2. **Cách làm:** gõ CSS từng bước, có nhãn cho mỗi bước. Hiệu ứng được vẽ bằng chính đoạn CSS đang gõ.
3. **Thả vào game:** đặt hiệu ứng vào một cảnh game.
4. **Kết:** lời nhắc lưu video và follow kênh.

## Yêu cầu

- Node.js 18 trở lên
- Google Chrome hoặc Chromium. Nếu Chrome không nằm ở `/usr/bin/google-chrome-stable`, đặt biến môi trường `CHROME_PATH`.
- `ffmpeg` và `ffprobe`
- Python 3 (chỉ dùng thư viện chuẩn)

```bash
npm install
```

## Dùng

```bash
# xem trước vài khung hình (giây 1, 10, 20) -> out/preview_<tên>.png
tools/preview.sh campfire en 1 10 20

# xuất video hoàn chỉnh -> out/<tên>-en.mp4 và out/<tên>-vi.mp4
tools/build.sh campfire

# tuỳ chọn nhạc: tempo (bpm), seed (đổi giai điệu), vòng hợp âm a|b
tools/build.sh chest 84 11 b
```

Ghi hình mất khoảng 1 phút cho mỗi bản video.

## Hiệu ứng có sẵn

| Tên | Nội dung |
|---|---|
| `campfire` | Lửa trại: củi bắt chéo, ngọn lửa bập bùng, tàn lửa bay lên |
| `chest` | Rương báu: nắp bật mở, lòng rương phát sáng, luồng sáng, ngôi sao lấp lánh |
| `healthbar` | Thanh máu trúng đòn: mất máu, vệt trễ, rung, số sát thương bật lên |
| `coin` | Đồng xu game 3D: viền răng cưa, sao nổi, độ dày, vệt sáng |
| `neon` | Nút neon phát sáng khi hover |

`coin` và `neon` là hai cảnh viết riêng (`scenes/coin.html`, `scenes/neon.html`). Các hiệu ứng còn lại dùng khuôn chung `scenes/fx.html`.

## Thêm hiệu ứng mới

1. Chép `scenes/fx/_template.js` thành `scenes/fx/<tên>.js`.
2. Viết HTML (`html`), CSS (`code`, mỗi dòng tối đa khoảng 42 ký tự), chia bước (`steps`) và chữ tiếng Anh/tiếng Việt.
3. Xem trước: `tools/preview.sh <tên> en 1 10 20`. Sửa đến khi đẹp.
4. Xuất video: `tools/build.sh <tên>`.

Một số lưu ý khi viết:

- **Hiệu ứng chỉ được tạo kiểu bằng CSS trong `code`.** Mỗi dòng có hiệu lực ngay khi gõ xong, nên CSS hoàn chỉnh phải tự chạy được khi dán vào một trang bất kỳ.
- **Animation được tua theo thời gian** (`document.getAnimations()`) nên video ra giống hệt nhau ở mọi lần quay. Nếu một animation phải chạy khớp nhịp với animation khác, khai báo trong `clock`.
- **3D với `preserve-3d`:** đừng để mặt phẳng này cắt xuyên qua mặt phẳng khác. Chrome sẽ cắt hình và để lộ đường nối. Xem cách xử lý cạnh xu trong `scenes/coin.html`.

## Cấu trúc

```
scenes/
  fx.html          khuôn video chung (timeline, cửa sổ code, cảnh game, phụ đề EN/VI)
  fx/*.js          mỗi file là một hiệu ứng
  coin.html        cảnh đồng xu (viết riêng)
  neon.html        cảnh nút neon (viết riêng)
tools/
  record.mjs       Chrome chạy ngầm -> chụp từng khung -> ffmpeg
  music.py         tạo nhạc lo-fi (piano điện, bass, trống, tiếng rè đĩa than)
  build.sh         ghi hình EN + VI, tạo nhạc, ghép thành video
  preview.sh       chụp vài khung hình để xem trước
  sprite/          xử lý sprite sheet AI tạo: xóa nền, cắt khung, tạo khung trung gian, shader lửa
                   (xem tools/sprite/README.md)
out/               video và ảnh xuất ra (không đưa lên git)
```

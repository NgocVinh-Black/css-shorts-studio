# CLAUDE.md: hướng dẫn cho Claude làm tiếp video

Repo này tự động làm **YouTube Shorts dạy hiệu ứng game bằng HTML/CSS/JS** cho kênh **Zone-C** (https://www.youtube.com/@Zone-C.Official). Video dọc 1080×1920; code được gõ trực tiếp trên màn hình, và hiệu ứng được vẽ bằng chính đoạn code đang gõ.

Người dùng nói tiếng Việt: trả lời bằng tiếng Việt. Video thì **chỉ xuất tiếng Anh**, trừ khi người dùng yêu cầu khác.

## Quy tắc làm việc

- **Hỏi lại khi yêu cầu mơ hồ.** Ví dụ "12 hệ trong repo mẫu" nghĩa là 12 *nhóm* (fire, critters, ...), không phải 12 hiệu ứng cùng nhóm. Đã từng hiểu nhầm và phải xoá cả bộ. Khi người dùng nói "giống repo mẫu", mở repo mẫu ra xem rồi làm sát theo.
- **Không để rác trong repo.** Ảnh xem thử nằm ở `out/preview/`, file tạm ở `out/tmp/`; cả hai bị `.gitignore`. `out/` chỉ chứa video thành phẩm `out/<tên>-en.mp4`, và các video này **được commit**. Ảnh kiểm tra của riêng agent thì để ở thư mục scratchpad, không để trong repo.
- **Commit không có dòng Co-Authored-By hay chữ ký Claude.** Repo chỉ dùng nhánh `main`.
- **Xuất video lần lượt từng cái, chạy nền** (mỗi video mất khoảng 2 phút). Đừng chạy song song nhiều bản Chrome: máy sẽ chậm, có lúc Chrome sập (`TargetCloseError`).

## Lệnh

```bash
npm install                                   # một lần
tools/preview.sh <tên> en 1 10 20             # chụp khung ở giây 1, 10, 20 -> out/preview/<tên>.png
tools/build.sh <tên>                          # -> out/<tên>-en.mp4 (tự dọn out/tmp)
LANGS="en vi" tools/build.sh <tên>            # thêm bản tiếng Việt
tools/build.sh <tên> 84 11 b                  # nhạc: bpm, seed, vòng hợp âm a|b
python3 -I tools/critters.py                  # tạo lại 12 file scenes/fx/cr-*.js
node tools/export-html.mjs cr-slime ...       # -> code/<tên>.html: trang HTML hoàn chỉnh để chia sẻ
```

Cần Node 18+, Chrome hoặc Chromium mới (có `sibling-index()`, `mod()`; đường dẫn mặc định `/usr/bin/google-chrome-stable`, đổi bằng `CHROME_PATH`), `ffmpeg`/`ffprobe` và Python 3.

## Cách hoạt động

- `scenes/fx.html` là khuôn video chung, gồm 4 cảnh: **mở đầu** (hiệu ứng hoàn chỉnh), **cách làm** (gõ code theo từng bước, mỗi bước có nhãn), **thả vào game**, và **kết** ("Save this for later!").
- Mỗi hiệu ứng là một file `scenes/fx/<tên>.js` đặt `window.FX`. Xem `scenes/fx/_template.js` để biết các trường.
- `tools/record.mjs` mở Chrome chạy ngầm, tua thời gian bằng `document.getAnimations()` để quay ra kết quả giống hệt nhau mỗi lần, chụp từng khung, rồi ghép bằng ffmpeg (`yuv420p`, bt709, faststart).
- `tools/music.py` tự tạo nhạc lo-fi không bản quyền. `tools/build.sh` ghép hình với nhạc.
- `coin` và `neon` là cảnh viết riêng (`scenes/coin.html`, `scenes/neon.html`).

### Các trường `FX` hay dùng

`file`, `w`, `h`, `bgGlow`, `hook {en,vi}`, `gameSub {en,vi}`, `heroHook/heroCode/heroOutro {y,s}`, `html`, `code` (mảng dòng), `steps`, `game` (các bản sao `{x,y,s,ph}`), `gameHTML` (nền cảnh game), `clock`, `cps` (số ký tự gõ mỗi giây), `hold`, `gameDur`, `onRender(t, {ginst})`.

### Ràng buộc khi viết hiệu ứng

- **Mỗi dòng trong `code` dài tối đa 42 ký tự,** nếu dài hơn thì bị tràn cửa sổ code.
- **Mỗi dòng CSS có hiệu lực ngay khi gõ xong,** nên mọi trạng thái trung gian phải trông hợp lý. Dùng giá trị dự phòng như `var(--k, 1)` cho biến chưa được khai báo.
- **`steps` là các khoảng dòng `[from, to)`.** Thay vì đếm tay, dùng mẫu `at` (lấy dòng đầu của mỗi bước), như ở cuối `pf-campfire.js`:
  ```js
  FX.steps = FX.steps.map((s, k, a) => ({ from: FX.code.indexOf(s.at), js: s.js,
    to: k + 1 < a.length ? FX.code.indexOf(a[k + 1].at) : FX.code.length, label: s.label }));
  ```
- **Bước JS:** một bước có `js: true` là JavaScript. Nó hiện trong cửa sổ code nhưng không vào stylesheet; gõ xong bước nào thì bước đó chạy luôn. Bên trong, `document.querySelector` chỉ tìm trong bản sao hiệu ứng đó.
- **Hai animation phải chạy khớp nhịp:** khai báo trong `clock: { tênCon: "tênGốc" }`. Bộ sinh vật tự khai báo việc này trong `critters.py`.
- **Kiểm tra trước khi xuất:** chạy `tools/preview.sh` rồi tự xem ảnh, so với bản gốc. Chỉ build khi đã đẹp.

## Các bộ video đã có (`out/`)

| Bộ | File | Ghi chú |
|---|---|---|
| Ban đầu | `campfire`, `chest`, `healthbar`, `coin`, `neon` | CSS thuần |
| Lửa pixel | `pf-campfire` | Theo `fire/campfire` của [patch-gg/pixelfx](https://github.com/patch-gg/pixelfx) (MIT). Lưới 4px, `round()` + `steps()` |
| Sinh vật pixel | `cr-slime`, `cr-ghost`, `cr-bat`, `cr-bird`, `cr-butterfly`, `cr-eyeball`, `cr-fish`, `cr-skull`, `cr-frog`, `cr-jellyfish`, `cr-snake`, `cr-wisp` | Theo nhóm `critters` của pixelfx. HTML + CSS + JS |

**Bộ sinh vật** được tạo từ `tools/critters.py`, nên đừng sửa tay `cr-*.js`. Mỗi video có 5 bước:

1. CSS: một khung và một pixel 4px.
2. JS: bảng màu `C` và hàm `px()` biến bản đồ ký tự thành `box-shadow`.
3. JS: bản đồ ký tự (khung A/B), gán vào `--a`/`--b`.
4. CSS: lật khung (`steps(1)`) và chuyển động.
5. CSS: hạt và ánh sáng.

Muốn thêm một sinh vật thì thêm một mục vào `SPECS` trong `critters.py`.

## Khi làm xong một video mới

1. `tools/preview.sh`: xem ảnh, sửa đến khi giống bản gốc.
2. `tools/build.sh <tên>`: xuất video.
3. `node tools/export-html.mjs <tên>`: xuất code để người xem tải về (link trong bình luận ghim).
4. Thêm tiêu đề, mô tả, hashtag và ngày đăng vào `publish/`.
5. Commit, kèm video, rồi push lên `main`.

## Ý tưởng làm tiếp

pixelfx còn nhiều nhóm chưa làm, chẳng hạn magic, weather, UI, pickups. Hãy hỏi người dùng muốn nhóm nào, chạy gallery của repo mẫu để cùng xem, rồi làm cả bộ theo một khuôn chung (có thể viết generator kiểu `critters.py`).

Mẹo đăng Shorts đã tư vấn cho người dùng (lịch đăng và nội dung đầy đủ nằm ở `publish/`):
- Đăng 1 video/ngày lúc 19–22h giờ Việt Nam, lên lịch trong YouTube Studio.
- Mỗi video 3–5 hashtag (`#css #javascript #pixelart #gamedev #webdev`).
- Ghim bình luận có link code, ghi công pixelfx (MIT).
- Gom video cùng bộ vào một playlist.

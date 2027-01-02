---
name: mantomo
description: Use when the user wants a short vertical 3D cutaway video that explains how something is built or works (hồ cá, giếng, đường nhựa, hầm, móng nhà), a script or storyboard for one, a new topic for the Mận Tò Mò channel, or a change to a film made here. Triggers include "cái này xây thế nào", "video mặt cắt", "video 3D giải thích", "làm phim mantomo".
---

# Mận Tò Mò

Video dọc 3D mặt cắt, cho thấy một thứ được làm từ chỗ làm ẩu tới chỗ làm đúng. Chỉ cắt đôi thứ cần nhìn vào bên trong: chuyện xảy ra dưới đất mới cắt đất. Mận là nhân vật duy nhất. Giọng đọc là đồng hồ: mọi chuyển động và góc máy bám theo chữ đang được nói.

## Sand3d structural geometry

Mantomo now exposes an optional Sand3d bridge through `kit`:

- `sand_box(name, size, at, material, edge)` creates a deterministic metre-based box with `at` as its centre.
- `structural_slice(...)` creates a wall, foundation, and soil block sharing one `ground_z` plane.
- Use `sand3d_available()` and `sand3d_status()` for diagnostics; the bridge falls back to the existing Blender box when Sand3d is unavailable.

For any wide shot that explains a wall or foundation, prefer `structural_slice` (or `sand_box`) for the structural shell. Keep the wall bottom, foundation top, and soil top on the same z plane. Add decorative plaster, paint, cracks, pipes, and animation with the normal Mantomo helpers. Run `stills` at phone size and check that the structure remains visibly connected to its floor or yard.


Trả lời bằng ngôn ngữ của người dùng.

## Một phim gồm

Thư mục `films/<tên>/` ở nơi đang làm việc:

- `film.json`: lời đọc, thuật ngữ, nhạc, màu riêng của phim, nguồn kiểm chứng
- `scene.py`: dựng hình, chuyển động, góc máy

Mẫu đầy đủ để bắt chước: [examples/san-gach](examples/san-gach). Đọc cả hai tệp trước khi viết phim đầu tiên.

## Các bước

`M="python3 <thư mục skill>/scripts/mantomo.py"`. Lần đầu trên máy mới: `python3 <thư mục skill>/scripts/setup.py`. Trên Windows gõ `python` thay cho `python3`.

| Bước | Việc | Xong khi |
|---|---|---|
| 1. Kiểm chứng | Tra từng giải pháp kỹ thuật, ghi nguồn vào `sources` | mỗi câu "Thế là" đều có nguồn |
| 2. Kịch bản | Viết `film.json` theo [references/script.md](references/script.md). Chủ kênh đưa sẵn kịch bản thì coi như đã duyệt: dùng nguyên văn, làm tiếp luôn; chỉ [góp ý lời](references/script.md#góp-ý-lời) khi được nhờ | có kịch bản của chủ kênh, hoặc **chủ kênh duyệt lời** bạn viết |
| 3. Giọng | `$M voice films/<tên>` ([giọng đọc](#giọng-đọc)) | đủ các câu; câu bị báo "nghe lại" thì ghi vào báo cáo cuối, không dừng |
| 4. Dựng cảnh | Chọn [màu cho phim](references/scene.md#màu-của-phim) vào mục `look` của `film.json`, viết `scene.py` theo [references/scene.md](references/scene.md), `$M stills films/<tên>` | bạn đã xem `stills.jpg` và sửa hết lỗi trong danh sách dưới; mỗi dòng `LƯU Ý` máy in ra đã được sửa hoặc có lý do để giữ. Sửa xong thì chạy lại `stills` và xem lại, tới khi sạch lỗi |
| 5. Xem chuyển động | Phim từ 60 giây: dựng cảnh cho ba, bốn câu đầu rồi `$M draft films/<tên> 4`, chủ kênh ưng mới dựng tiếp. Xong thì `$M draft films/<tên>` | **chủ kênh xem `draft.mp4` và duyệt** |
| 6. Bản cuối | `$M render films/<tên>`, chạy nền vì mất khoảng một phút cho mỗi giây phim | `final.mp4` đủ hình, đủ tiếng; bạn đã xem ảnh trích đều cả phim để soát chuyển động |

Từ lúc có kịch bản, làm một mạch từ bước 3 tới `draft`, rồi dừng cho chủ kênh xem và góp ý; duyệt nháp rồi mới `render`. Trước đó chỉ dừng hỏi khi: kịch bản sai kỹ thuật, thiếu công cụ để vẽ đúng nguyên lí, hoặc hết lượt đọc giọng. Cuối cùng báo một lần: phim ở đâu, chỗ nào còn ngờ.

Trước khi `render`, đọc lại `scene.py` và rà các chuyển động mà ảnh tĩnh không cho thấy: vật bay đi đâu, có xuyên qua nhau không, xong trước khi cắt cảnh chưa. Sót lỗi ở đây là phải dựng lại cả bản cuối.

Sửa phim cũ: sửa tệp rồi chạy lại từ bước tương ứng. Đổi một câu thì cả đoạn chứa nó được đọc lại. Chỉ đổi các dòng `sound(...)`, `hush(...)` thì `render` dùng lại hình cũ và chỉ trộn lại tiếng.

## Giọng đọc

Một giọng duy nhất cho mọi phim: **Trí Phương** của VieNeu. Giọng này chỉ có trên máy chủ của VieNeu, nên lời đọc được gửi tới đó; không đưa thông tin riêng tư vào lời.

- Không có khoá: dùng phần miễn phí, tối đa 3.000 ký tự mỗi ngày và có hôm hết sớm vì dùng chung với mọi người. Khi bị báo hết thì dừng, không gọi lại liên tục (mạng sẽ bị chặn).
- Có khoá: chủ kênh tự điền vào `.env` ở thư mục skill (mẫu: [.env.example](.env.example)). Không mở hay in `.env`, không hỏi khoá trong khung chat.
- Được dùng trong video kiếm tiền, không cần ghi nguồn. Không được lấy tiếng này để nhân bản sang mô hình khác.

## Xem ảnh, tìm các lỗi này

- Tắt tiếng vẫn hiểu chuyện gì đang hỏng và được sửa ra sao.
- Thứ đang được nói tới to, rõ, không bị chữ che, không bị cắt ở mép.
- Nhà trông như nhà thật: tường nhạt, chỉ một, hai món có màu đậm; trắng ra trắng, không ám vàng.
- Đúng [tỉ lệ](references/scene.md#tỉ-lệ): vật phóng đại không đứng chung khung với Mận; tắt tiếng, che chữ vẫn gọi được tên vật trước khi nó bị cắt.
- Đúng các nguyên tắc ở cuối [references/scene.md](references/scene.md).
- Cảnh toàn có đủ [ba lớp và đúng dịp](references/scene.md#cảnh-toàn-phải-sống-động), không trống trải.
- Vật đang nói tới khác màu với mặt đặt nó, không chìm vào nền.
- Cảnh ngồi: mông nằm trên mặt ghế, lưng ghế ngay sau lưng, chỗ gác chân không trông như cái ghế thứ hai.
- Không gì lơ lửng hay xuyên qua nhau; chân Mận chạm đất, không đứng trong đống đất.
- Với cảnh ở nhà hoặc ngoài sân, góc toàn phải cho thấy tường nối với công trình và nền sàn hoặc sân kéo dài qua khung. Chỉ mở phần đất cắt ở góc cần giải thích cấu tạo. Xem góc toàn ở cỡ màn hình điện thoại để kiểm tra người xem có nhận ra Mận đang đứng ở đâu.
- Hai chất lỏng không chồng lên nhau: hiện cái này thì ẩn cái kia.
- Vật liệu mềm thì trùng xuống, vật nặng thì rơi và nảy; không gì tự nhiên xuất hiện.

## Giới hạn

- Một Mận, mười bốn dáng có sẵn, không nhép miệng: Mận phản ứng, không đối thoại. Chưa có mẫu bàn tay cho cảnh cận.
- Cần dáng chưa có thì hỏi chủ kênh trước. Được đồng ý mới thêm vào `POSES` trong [scripts/bake_man.py](scripts/bake_man.py) rồi chạy `~/.mantomo/blender/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/bake_man.py -- /đường/dẫn/clip-to-2D` (Linux: `~/.mantomo/blender/blender`). Cần repo `clip-to-2D` của chủ kênh. Lệnh ghi đè `assets/man.blend`, nên phim nào `render` lại sẽ dựng lại từ đầu.
- Cố định ở mọi phim chỉ có Mận và giọng đọc. Màu, ánh sáng, loại đất chọn riêng cho từng phim trong `film.json`. `assets/look.json` là bộ có sẵn dùng chung: thêm vật liệu mới thì được, sửa cái đang có thì hỏi chủ kênh, vì phim nào `render` lại cũng đổi theo.
- Lời, hình và đề tài tự làm; không chép kịch bản của kênh khác, không dùng logo thật.

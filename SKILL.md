---
name: mantomo
description: Use when the user wants a short vertical 3D cutaway video that explains how something is built or works (hồ cá, giếng, đường nhựa, hầm, móng nhà), a script or storyboard for one, a new topic for the Mận Tò Mò channel, or a change to a film made here. Triggers include "cái này xây thế nào", "video mặt cắt", "video 3D giải thích", "làm phim mantomo".
---

# Mận Tò Mò

Video dọc 3D cắt đôi mặt đất, cho thấy một công trình được xây từ chỗ làm ẩu tới chỗ làm đúng. Mận là nhân vật duy nhất. Giọng đọc là đồng hồ: mọi chuyển động và góc máy bám theo chữ đang được nói.

Trả lời bằng ngôn ngữ của người dùng.

## Một phim gồm

Thư mục `films/<tên>/` ở nơi đang làm việc:

- `film.json`: lời đọc, thuật ngữ, nhạc, nguồn kiểm chứng
- `scene.py`: dựng hình, chuyển động, góc máy

Mẫu đầy đủ để bắt chước: [examples/ho-ca](examples/ho-ca). Đọc cả hai tệp trước khi viết phim đầu tiên.

## Các bước

`M="python3 <thư mục skill>/scripts/mantomo.py"`. Lần đầu trên máy mới: `python3 <thư mục skill>/scripts/setup.py`.

| Bước | Việc | Xong khi |
|---|---|---|
| 1. Kiểm chứng | Tra từng giải pháp kỹ thuật, ghi nguồn vào `sources` | mỗi câu "Thế là" đều có nguồn |
| 2. Kịch bản | Viết `film.json` theo [references/script.md](references/script.md). Chủ kênh đưa sẵn lời thì [góp ý và sửa cho ra giọng người](references/script.md#góp-ý-lời) trước, không đọc giọng ngay | **chủ kênh duyệt lời** |
| 3. Giọng | `$M voice films/<tên>` ([giọng đọc](#giọng-đọc)) | không câu nào bị báo "nghe lại" |
| 4. Dựng cảnh | Viết `scene.py` theo [references/scene.md](references/scene.md), `$M stills films/<tên>` | bạn đã xem `stills.jpg` và sửa hết lỗi trong danh sách dưới; mỗi dòng `LƯU Ý` máy in ra đã được sửa hoặc có lý do để giữ |
| 5. Xem chuyển động | Phim từ 60 giây: dựng cảnh cho ba, bốn câu đầu rồi `$M draft films/<tên> 4`, chủ kênh ưng mới dựng tiếp. Xong thì `$M draft films/<tên>` | **chủ kênh xem `draft.mp4` và duyệt** |
| 6. Bản cuối | `$M render films/<tên>` | `final.mp4` đủ hình, đủ tiếng |

Sửa phim cũ: sửa tệp rồi chạy lại từ bước tương ứng. Đổi một câu thì cả đoạn chứa nó được đọc lại.

## Giọng đọc

Một giọng duy nhất cho mọi phim: **Trí Phương** của VieNeu. Giọng này chỉ có trên máy chủ của VieNeu, nên lời đọc được gửi tới đó; không đưa thông tin riêng tư vào lời.

- Không có khoá: dùng phần miễn phí, tối đa 3.000 ký tự mỗi ngày và có hôm hết sớm vì dùng chung với mọi người. Khi bị báo hết thì dừng, không gọi lại liên tục (mạng sẽ bị chặn).
- Có khoá: chủ kênh tự điền vào `.env` ở thư mục skill (mẫu: [.env.example](.env.example)). Không mở hay in `.env`, không hỏi khoá trong khung chat.
- Được dùng trong video kiếm tiền, không cần ghi nguồn. Không được lấy tiếng này để nhân bản sang mô hình khác.

## Xem ảnh, tìm các lỗi này

- Tắt tiếng vẫn hiểu chuyện gì đang hỏng và được sửa ra sao.
- Thứ đang được nói tới to, rõ, không bị chữ che, không bị cắt ở mép.
- Đúng các nguyên tắc ở cuối [references/scene.md](references/scene.md).
- Không gì lơ lửng hay xuyên qua nhau; chân Mận chạm đất, không đứng trong đống đất.
- Hai chất lỏng không chồng lên nhau: hiện cái này thì ẩn cái kia.
- Vật liệu mềm thì trùng xuống, vật nặng thì rơi và nảy; không gì tự nhiên xuất hiện.

## Giới hạn

- Một Mận, mười dáng có sẵn, không nhép miệng: Mận phản ứng, không đối thoại.
- Phong cách nằm trong `assets/look.json`. Chỉ đổi khi chủ kênh yêu cầu, vì mọi phim sau đều đổi theo.
- Lời, hình và đề tài tự làm; không chép kịch bản của kênh khác, không dùng logo thật.

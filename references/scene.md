# Dựng cảnh

`scene.py` bắt đầu bằng `from kit import *`. Đơn vị mét, z lên trên, mặt đất ở z = 0, máy quay nhìn về +y, **mặt cắt ở y = 0**: thứ nằm trong đất phải có phần chạm y = 0 mới thấy được. Đất kéo dài từ x = -5,5 đến 5,5 và y = 0 đến 7. Mận cao 1,36 m, dùng làm thước.

Đèn, trời, vật liệu và máy quay đã có sẵn, không tự đặt.

## Thời gian

Không viết số giây cứng. Lấy mốc từ lời đọc, khi đọc lại câu thì hình tự theo:

| | |
|---|---|
| `T("lot")` | giây bắt đầu câu `lot` |
| `T("lot", "tấm bạt")` | giây nói tới cụm chữ đó |
| `T("lot", "bạt", 0.2)` | cộng thêm 0,2 giây |
| `end("lot")` | giây câu kết thúc |

## Đất và thứ trong hố

| | |
|---|---|
| `hole = pit(rộng, sâu_vào, cao, x=0)` | hình cái hố |
| `cutter(lathe(...))`, `cutter(box(..., None))` | hố hình khác: giếng, đường hầm, rãnh |
| `ground(cuts=[hole], top="grass")` | đất nhiều lớp; `top` là `grass` hoặc một vật liệu như `tile`, `asphalt` |
| `yard()` | nhà, tường rào, cây: dùng cho mọi phim ngoài trời |
| `dig(hole, t, dur)` | hố sâu dần |
| `lining(hole, "concrete", 0.12)` | lớp áo thành hố; `level(...)` để đổ dần từ đáy, `drape(...)` để trùng xuống như bạt |
| `fill(hole, "water", rim=-1.6)` | nước, cát, bê tông trong hố; `rim` dưới đáy là đang rỗng |
| `level(o, t, z, dur)` | mực của `fill` hay `lining` lên xuống tới cao độ `z` |

## Khối

`box(kích_thước, tâm, vật_liệu)`, `lathe([(bán_kính, cao), ...], chỗ, vật_liệu)`, `pipe(điểm, bán_kính, vật_liệu)`, `scatter(điểm, (nhỏ, lớn), vật_liệu)`, `leaves(...)`, `mesh(tên, đỉnh, mặt, vật_liệu)`, `potted(chỗ)`, `tree(chỗ)`, `palm(chỗ)`.

Tên vật liệu lấy trong `assets/look.json`; thiếu thì thêm một dòng ở đó. Vật cần chi tiết thì ghép từ `lathe`, `pipe` và khối vát cạnh, đừng để một cái hộp trơn.

## Chuyển động

| | |
|---|---|
| `drop(o, t)` | bộ phận cứng rơi vào chỗ, nảy nhẹ, có tiếng |
| `grow(o, t)` | ống, dây, thanh thép dài dần |
| `move(o, t, tới, dur, hop=0)` | đi, nhảy |
| `show(o, t)`, `hide(o, t)` | hiện, ẩn |
| `key(o, "location", giá_trị, t)` | mọi chuyển động khác |
| `burst(từ, tới, t)` | đất đá văng |
| `crack(điểm, t)` | vết nứt lan |
| `arrow(a, b, t, until)` | mũi tên lực |
| `flow(điểm, t, until)` | giọt sáng chạy theo đường nước, khí |
| `sign("60 cm", chỗ, t, until)` | số đo; tối đa một bảng trong khung |
| `sound("dig", t)` | tiếng trong `assets/sfx`; mỗi thay đổi lớn nên có một tiếng |

## Mận

`me = man((x, y, 0), turn=0)`, rồi `pose(me, t, "shock")` với một trong: `stand cheer shock think point proud hold kneel dig_down dig_up`. `shovel(me, t, hits, beat)` là xúc đất. Mận có mặt lúc mở đầu, lúc hỏng nặng nhất và lúc khoe thành phẩm; ở các cảnh khác để công trình chiếm khung. Dáng mới: [scripts/bake_man.py](../scripts/bake_man.py).

## Máy quay

`shot(t, nhìn_vào, dist, az, el)` cắt sang góc mới từ giây `t`. Khung hình cao 0,72 × `dist`, rộng 0,4 × `dist`: công trình rộng 4 m cần `dist` ít nhất 11.

- Mỗi 1,5 đến 3 giây một góc; câu dài thì hai góc. Cảnh đầu bắt đầu ở giây 0.
- Đổi rõ giữa hai góc liền nhau: `az` sang bên kia (từ 10 sang -12), hoặc đổi cỡ từ toàn (11) sang cận (3 đến 5).
- Chỗ hỏng và chỗ kỹ thuật quay cận; mở đầu và thành phẩm quay toàn.
- Chữ nằm ở 70% chiều cao khung, nên đặt điểm nhìn để vật chính nằm phía trên đó.

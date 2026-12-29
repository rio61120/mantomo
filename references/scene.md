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
| `shatter(o, t, pieces, onto=[đất])` | vật gãy thành mảnh, rơi, va vào `onto` rồi nằm lại, có tiếng; `pieces=1` là sập nguyên khối; `push=(x, y, z)` là bị hất. Đất là kết quả của `ground(...)`; gọi sau `dig` |
| `crack(điểm, t)` | vết nứt lan |
| `arrow(a, b, t, until)` | mũi tên lực |
| `flow(điểm, t, until)` | giọt sáng chạy theo đường nước, khí |
| `ruler(a, b, "60 cm", t, until, side=(0.45, 0, 0))` | thước đo kẻ ngay trên vật, số đo đặt lệch về phía `side` |
| `sign("NH3", chỗ, t, until)` | bảng tên, ký hiệu; tối đa một bảng trong khung, tính cả bảng của `ruler` |
| `sound("dig", t)` | tiếng trong `assets/sfx`; mỗi thay đổi lớn nên có một tiếng |

## Mận

`me = man((x, y, 0), turn=0)`, rồi `pose(me, t, "shock")` với một trong: `stand cheer shock think point proud hold kneel dig_down dig_up`. `shovel(me, t, hits, beat)` là xúc đất. Mận có mặt lúc mở đầu, lúc hỏng nặng nhất và lúc khoe thành phẩm; ở các cảnh khác để công trình chiếm khung.

## Máy quay

`shot(t, nhìn_vào, dist, az, el)` cắt sang góc mới từ giây `t`. Khung hình cao 0,72 × `dist`, rộng 0,4 × `dist`: công trình rộng 4 m cần `dist` ít nhất 11.

- Mỗi 1,5 đến 3 giây một góc; câu dài thì hai góc. Cảnh đầu bắt đầu ở giây 0.
- Đổi rõ giữa hai góc liền nhau: `az` sang bên kia (từ 10 sang -12), hoặc đổi cỡ từ toàn (11) sang cận (3 đến 5).
- Chỗ hỏng và chỗ kỹ thuật quay cận; mở đầu và thành phẩm quay toàn.
- Chữ nằm ở 70% chiều cao khung, nên đặt điểm nhìn để vật chính nằm phía trên đó.

## Máy tự soát nhịp

`stills` và `draft` in `LƯU Ý` khi một cảnh quá ngắn hoặc quá dài, khi máy cắt đi mà người xem chưa kịp thấy kết quả (vật chưa xong, hoặc xong chưa đủ 0,4 giây, và cảnh sau không còn thấy nó), và khi một cảnh đứng yên quá 2 giây. Máy chỉ biết các hàm ở bảng trên; chuyển động tự đặt bằng `key` thì phải tự xem.

## Để người xem hiểu và tin

**Giải thích**

- Vẽ cơ chế, không chỉ vẽ cái tên. Lúc nói "Đây là...", hình cho thấy nó đang làm việc: hạt bẩn chạy vào, gặp vi khuẩn, đổi màu rồi đi ra. Một cái thùng đứng yên có tên chưa giải thích gì.
- Vẽ đúng chỗ khác biệt. Sửa xong thì thử lại đúng tác động đã làm hỏng, từ cùng góc máy với lúc hỏng, để người xem tự so trước và sau.
- Lời có số đo thì hình có `ruler` ngay trên vật, đúng chữ đang nói số đó.

**Chuyển động**

- Mỗi lúc một thứ chuyển động chính, đúng chữ đang gọi tên nó. Thứ khác đứng yên, trừ nước và cá.
- Trước cú hỏng lớn, để mọi thứ yên khoảng nửa giây, rồi cho sập thật nhanh.
- Hỏng theo thứ tự: dấu hiệu nhỏ (`crack`, rung), đứt gãy (`shatter`, `burst`), hậu quả nằm lại. Mận phản ứng sau đó vài khung hình, không trước.
- Vật nặng rơi nhanh, nảy ít; vật mềm đến sau và trùng xuống; nước dâng chậm dần. Không gì chuyển động đều đều từ đầu tới cuối.
- Hậu quả giữ trên màn hình ít nhất một giây trước khi sang "Thế là".

**Khung hình**

- Mỗi khung một điểm nhìn. Vật chính chiếm ít nhất một phần ba chiều rộng, không chạm mép.
- Nút bấm và tiêu đề của ứng dụng che 15% bên phải ở nửa dưới, 10% trên cùng và 20% dưới cùng: không đặt gì quan trọng ở đó.
- Vật chính khác nền cả về màu lẫn độ sáng: đồ sáng trên đất tối, đồ tối trên nền sáng. Màu đỏ chỉ dành cho lực và mối nguy.
- Mận nhìn về phía thứ đang được nói tới.

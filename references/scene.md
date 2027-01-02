# Dựng cảnh

`scene.py` bắt đầu bằng `from kit import *`. Đơn vị mét, z lên trên, mặt đất ở z = 0, máy quay nhìn về +y, **mặt cắt ở y = 0**: thứ nằm trong đất phải có phần chạm y = 0 mới thấy được. Đất có hố kéo dài từ x = -5,5 đến 5,5 và y = 0 đến 7. Mận cao 1,6 m, dùng làm thước.

Đèn, trời, vật liệu và máy quay đã có sẵn, `scene.py` không tự đặt; màu thì chọn ở [mục dưới](#màu-của-phim).

Mẫu ngắn nhất, đủ một vòng làm, hỏng, sửa rồi thử lại: [examples/san-gach](../examples/san-gach), gồm [scene.py](../examples/san-gach/scene.py) và [film.json](../examples/san-gach/film.json).

## Màu của phim

Mỗi phim một bộ màu, ghi trong `film.json`, chọn theo đề tài và khác phim vừa làm:

```json
"look": {
  "light": "trong",
  "soil": "nau",
  "colors": {"house": "#d5e0e3", "shutter": ["#6b4630", "#8a6044"], "roof": ["#4b4f55", "#6a7077"], "rubber": "#c98a3c"}
}
```

| | |
|---|---|
| `light` | `trong` nắng trong, `trua` nắng gắt, `chieu` nắng cam trời hồng, `sau-mua` dịu và mát, `dem` đêm trăng. Phim ban ngày dùng `trong` hoặc `trua`; ba kiểu kia chỉ khi câu chuyện cần |
| `soil` | `nau`, `bazan` đỏ, `xam`, `cat` |
| `colors` | màu của bất kỳ vật liệu nào trong `assets/look.json`: một mã màu, hoặc hai mã đậm và nhạt. Tường: `house` nhà ngoài sân, `wall` phòng của `room()`, `wall_low` phòng tầng trệt khi `upstairs=True`. Hay đổi: `shutter`, `roof`, `wood`, `ceramic`, `flower` |

Phải trông như nhà thật, không như nhà đồ chơi:

- **Tường nhạt** như sơn nhà: trắng kem, xanh xám, hồng đất, be. Không tô tường mint, hồng, tím đậm.
- **Cửa, mái, sàn, gạch** theo màu vật liệu thật: gỗ, ngói đỏ nâu hoặc xám, xanh rêu, đá.
- **Một, hai món được đậm màu**: sofa, chậu hoa, quần áo, dụng cụ. Tươi là nhờ ánh sáng trắng và trời xanh, không phải nhờ mọi thứ đều rực.
- Màu mang nghĩa thì để riêng: xanh nước, đỏ tươi của lực, xanh lá của màng chống thấm.

`stills` in dòng `LƯU Ý` khi phim chưa chọn màu, tường quá đậm, màu dễ lẫn với thứ mang nghĩa, hoặc tường trùng ba phim gần nhất. Món nhỏ bị nhắc mà nhìn ảnh vẫn phân biệt được thì giữ.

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
| `ground(cuts=[hole], top="grass")` | đất nhiều lớp; `top` là `grass` hoặc một vật liệu như `tile`, `asphalt`. Chuyện không xảy ra dưới đất (pháo hoa, đồ trên bàn) thì bỏ `cuts`: được mặt sân liền, không lộ đất |
| `yard()` | nhà, tường rào, cây: dùng cho mọi phim ngoài trời |
| `village()` | cả xóm quanh `yard()`: nhà hai bên, dãy nhà xa, cây; đêm thì cửa sổ sáng. Dùng khi có cảnh toàn thấy chân trời. Dời `yard()` thì truyền cùng độ dời `x` |
| `yard(style="pho")`, `village(style="pho")` | phố hiện đại: nhà ống nhiều tầng, ban công, mái hiên bạt, cửa sáng, cột đèn. Luôn dùng chung một `style`; mặc định là xóm quê |
| `dig(hole, t, dur)` | hố sâu dần |
| `lining(hole, "concrete", 0.12)` | lớp áo thành hố; `level(...)` để đổ dần từ đáy, `drape(...)` để trùng xuống như bạt |
| `fill(hole, "water", rim=-1.6)` | nước, cát, bê tông trong hố; `rim` dưới đáy là đang rỗng |
| `level(o, t, z, dur)` | mực của `fill` hay `lining` lên xuống tới cao độ `z` |

## Phòng trong nhà

| | |
|---|---|
| `r = room(rộng=4.4, sâu_vào=3.2, cao=2.6)` | phòng cắt đôi, không trần, có tường và cửa sổ; mặt gạch ở z = 0, dưới là vữa rồi bê tông cốt thép, vẽ dày hơn thật. Đã kèm đất và sân: không gọi `ground` hay `yard` nữa |
| `room(upstairs=True)` | phòng ở tầng lầu, thấy cả phòng tầng trệt bên dưới; mặt đất lùi xuống z = -2,9 |
| `r.tiles[hàng][cột]` | từng viên gạch 0,4 m; hàng 0 ở mặt cắt, cột 0 ở bên trái |
| `room(top="glazed", glue="screed")` | vật liệu gạch và vữa: bộ này là gạch men sáng trên vữa đậm; mặc định là gạch đỏ nâu trên vữa vàng |
| `r.mortar`, `r.slab`, `r.walls`, `r.glass`, `r.earth` | lớp vữa, sàn bê tông, ba bức tường [sau, trái, phải], kính cửa sổ, khối đất |
| `r.calendar` | chỗ treo lịch trên tường, đưa vào `days(..., at=r.calendar)` |

## Kết cấu tường, móng và nền đất bằng Sand3d

`sand_box(...)` và `structural_slice(...)` được xuất từ `kit`. Đây là lớp hình học tùy chọn, dùng Sand3d trong Blender để các khối có tên, kích thước và vị trí xác định. Khi Sand3d chưa có, chúng tự rơi về `box(...)` cũ.

```python
structure = structural_slice(
    "Mặt cắt móng",
    at=(0, 0, 0),                 # đáy tường và mặt đất chung z = 0
    wall=(0.78, 0.86, 2.56),
    foundation=(0.84, 0.84, 0.13),
    soil=(1.14, 0.94, 0.58),
    materials=("brick", "concrete", "dark_earth"),
)
```

Quy ước bắt buộc: `at` là tâm đáy tường; đáy tường, mặt trên móng và mặt trên đất phải cùng cao độ. Dùng kết quả `structure.wall`, `structure.foundation`, `structure.soil` để thêm animation hoặc ẩn/hiện từng lớp. Dùng `sand_box(...)` cho các lớp phủ như vữa, sơn, mặt sân. Không tạo một bức tường đứng riêng không có sàn, móng hoặc nền nối tiếp trong cùng khung hình.

## Khối

`box(kích_thước, tâm, vật_liệu)`, `lathe([(bán_kính, cao), ...], chỗ, vật_liệu)`, `pipe(điểm, bán_kính, vật_liệu)`, `scatter(điểm, (nhỏ, lớn), vật_liệu)`, `leaves(...)`, `mesh(tên, đỉnh, mặt, vật_liệu)`, `potted(chỗ)`, `tree(chỗ)`, `palm(chỗ)`.

Tên vật liệu lấy trong `assets/look.json`; thiếu thì thêm một dòng ở đó. Vật cần chi tiết thì ghép từ `lathe`, `pipe` và khối vát cạnh, đừng để một cái hộp trơn.

Kích thước đồ vật theo mục [Tỉ lệ](#tỉ-lệ).

## Chuyển động

| | |
|---|---|
| `drop(o, t)` | bộ phận cứng rơi vào chỗ, nảy nhẹ, có tiếng |
| `grow(o, t)` | ống, dây, thanh thép dài dần |
| `move(o, t, tới, dur, hop=0)` | đi, nhảy |
| `squeeze(o, t, tỉ_lệ, dur, axis="x", keep=0)` | co, nở, bị ép theo một trục; `tỉ_lệ` tính theo bề dài lúc dựng (0.95 là co, 1 là về như cũ); `keep` là chỗ đứng yên: -1 đầu trái, trước, dưới; 0 tâm; 1 đầu phải, sau, trên |
| `show(o, t)`, `hide(o, t)` | hiện, ẩn |
| `key(o, "location", giá_trị, t)` | mọi chuyển động khác |
| `burst(từ, tới, t)` | đất đá văng |
| `shatter(o, t, pieces, onto=[đất])` | vật gãy thành mảnh, rơi, va vào `onto` rồi nằm lại, có tiếng; `pieces=1` là sập nguyên khối; `push=(x, y, z)` là bị hất. Đất là kết quả của `ground(...)`; gọi sau `dig` |
| `crack(điểm, t)` | vết nứt lan |
| `arrow(a, b, t, until)` | mũi tên lực |
| `flow(điểm, t, until)` | giọt sáng chạy theo đường nước, khí |
| `rain(t, until)` | mưa cả sân, có tiếng; có `room()` thì thêm `y=(3.5, 6.8)` để mưa ở sau tường, ở tầng lầu thêm `floor=-2.9` |
| `days(t, dur, count=7)` | lịch bloc lật `count` tờ: thời gian trôi mà nắng không đổi. Không có `at` thì lịch treo trên cọc giữa sân; gọi lại cùng chỗ thì lật tiếp |
| `ruler(a, b, "60 cm", t, until, side=(0.45, 0, 0))` | thước đo kẻ ngay trên vật, số đo đặt lệch về phía `side` |
| `sign("NH3", chỗ, t, until)` | bảng tên, ký hiệu; tối đa một bảng trong khung, tính cả bảng của `ruler` |
| `sound("dig", t)` | tiếng trong `assets/sfx`; mỗi thay đổi lớn nên có một tiếng |
| `hush(t, until)` | nhạc im bặt ở giây `t`, vào lại ở giây `until` |

## Mận

`me = man((x, y, 0), turn=0)`, rồi `pose(me, t, "shock")` với một trong: `stand cheer shock think point proud hold kneel dig_down dig_up walk walk_2 sit lie`. `shovel(me, t, hits, beat)` là xúc đất.

| | |
|---|---|
| đi bộ | đổi `walk` và `walk_2` mỗi 0,2 đến 0,3 giây, cùng lúc `move(me, t, tới, dur)`; xoay người theo hướng đi bằng `key(me, "rotation_euler", góc, t, index=2)` |
| `pose(me, t, "sit")` | ngồi trên mặt cao 0,21 m so với gốc Mận. Ngồi ghế thì dùng `chair((x, y, 0), turn, lift)`, đặt Mận ở `(x, y, lift)` cùng `turn`; không tự ghép ghế bằng hộp. `lift` để tay tới mặt bàn |
| `pose(me, t, "lie")` | nằm ngửa ngủ, hông ở gốc, dài 1,53 m; `turn=-90` thì đầu ở bên phải khung |
| `look(me, t, (x, y, z))` | quay đầu và người về phía điểm đó; gọi sau `pose` của dáng đang dùng. Ngồi thì chỉ quay đầu; `shock` và `think` có tay chạm đầu nên chỉ quay người |

Mận có mặt lúc mở đầu, lúc hỏng nặng nhất và lúc khoe thành phẩm; ở các cảnh khác để công trình chiếm khung.

## Máy quay

`shot(t, nhìn_vào, dist, az, el)` cắt sang góc mới từ giây `t`. Thêm `fstop=1.6` thì hậu cảnh mờ hẳn, dùng khi quay cận mà phía sau đông đồ. Khung hình cao 0,72 × `dist`, rộng 0,4 × `dist`: công trình rộng 4 m cần `dist` 12 đến 13 để không chạm mép.

- Mỗi 1,5 đến 3 giây một góc; câu dài thì hai góc. Cảnh đầu bắt đầu ở giây 0.
- Đổi rõ giữa hai góc liền nhau: `az` sang bên kia (từ 10 sang -12), hoặc đổi cỡ từ toàn (12) sang cận (3 đến 5).
- Chỗ hỏng và chỗ kỹ thuật quay cận; mở đầu và thành phẩm quay toàn.
- Chữ nằm ở 70% chiều cao khung tính từ mép trên xuống, tức cách đáy 30%, nên đặt điểm nhìn để vật chính nằm phía trên đó.

## Máy tự soát nhịp

`stills`, `draft` và `render` in `LƯU Ý` khi một cảnh quá ngắn hoặc quá dài, khi máy cắt đi mà người xem chưa kịp thấy kết quả (vật chưa xong, hoặc xong chưa đủ 0,4 giây, và cảnh sau không còn thấy nó), và khi một cảnh đứng yên quá 2 giây. Máy chỉ biết các hàm ở bảng trên; chuyển động tự đặt bằng `key` thì phải tự xem.

## Tỉ lệ

**Cảnh dùng thật:** Mận, đồ vật và nhà cửa cùng một tỉ lệ, theo kích thước thật. Mận luôn cao 1,6 m, không phóng to thu nhỏ. Vật phóng đại không bao giờ nằm chung khung với Mận hay đồ thật.

**Nhà, hố, đường:** cắt ngay tại chỗ, đúng tỉ lệ. Lớp quá mỏng thì được vẽ dày hơn cho dễ thấy.

**Vật nhỏ** (chuột máy tính, khoá kéo, bút bi) đi theo thứ tự:

1. Vật nguyên vẹn, cỡ thật, ở đúng chỗ người ta dùng nó, có Mận bên cạnh: 1 đến 2 giây, quay từ góc ba phần tư (`az` 30 đến 45).
2. Cắt sang mô hình rộng 2 đến 3 m, dựng riêng ở xa (ví dụ quanh x = 30) trên bệ, có phông một màu phía sau. Góc đầu tiên còn nguyên vẹn, có `sign("Mô hình phóng đại", chỗ, t, until)`.
3. Mặt cắt của chính mô hình đó: cùng đường bao, cùng màu vỏ, cùng tỉ lệ giữa các bộ phận. Dựng một hàm cho vật rồi gọi với hai cỡ, để vật thật và mô hình không lệch nhau.
4. Quay lại cảnh dùng thật thì vật về cỡ thật.

**Nhận ra vật trước khi cắt:** trước khi dựng phần bên trong, chạy `stills` rồi xem ảnh của góc nguyên vẹn trong `build/stills-*/` (ảnh chưa có chữ), thu còn rộng khoảng 360 px như trên điện thoại. Không đọc tên phim mà vẫn gọi được tên vật thì mới làm tiếp; chưa được thì thêm chi tiết đặc trưng (chuột có dây, hai nút, con lăn) hoặc sửa dáng.

**Thấy rõ:** vật nhỏ đang được nói phải khác màu với mặt đặt nó (chuột gỗ không đặt trên bàn gỗ cùng màu), và không bị vật khác che ở góc máy đó.

**Tay:** Mận chỉ có các dáng ở mục [Mận](#mận), không điều khiển được từng ngón. Cầm hay chạm thì quay cận để soát: tay chạm đúng chỗ, không xuyên, vật vừa tay. Cảnh cần ngón tay bấm, kéo mà chưa có mẫu bàn tay thì cho vật tự chuyển động; không lấy cục tròn thay ngón tay. Câu chuyện bắt buộc phải thấy tay thì báo chủ kênh.

## Thay bộ phận

Khi cách sửa là tháo cái cũ ra, lắp cái mới vào:

1. **Tháo:** bộ phận hỏng ra khỏi chỗ (`move`) đủ chậm để người xem nhận ra nó, rồi mới `hide`. Đi theo đường tháo thật được: không xuyên qua tường, sàn hay bộ phận khác.
2. **Chỗ trống:** để hở khoảng nửa giây cho thấy bên trong.
3. **Lắp:** bộ phận mới vào theo đúng đường bộ phận cũ đi ra, kèm tiếng khớp.
4. **Khác biệt:** chỗ được cải tiến (hàng lỗ, vòng cao su) phải nhìn ra ngay: quay cận.
5. **Thử lại:** cho đúng tác động đã làm hỏng chạy qua, từ cùng góc máy.

## Phóng đại chuyển động

Thứ mắt thường không thấy được (bê tông co, thép nở vì nóng) thì phóng đại cho thấy, nhưng đúng chiều và đúng thứ tự: cái gì co thì vẽ co, cái gì xảy ra trước thì vẽ trước. Lúc đó đặt `sign("Hình phóng đại", chỗ, t, until)`. Bảng này tính vào giới hạn một bảng trong khung, nên không dùng cùng lúc với `ruler` hay bảng khác.

## Âm thanh

- Lời đọc rõ nhất, rồi tới tiếng động, rồi tới nhạc.
- Nhạc tắt khoảng nửa giây trước cú hỏng lớn, vào lại ở "Thế là": `hush(nổ - 0.5, T("câu Thế là"))`. Chỉ nhạc im, lời và tiếng động vẫn chạy.

- Chọn đúng tiếng cho việc: `crack` nứt, vỡ; `thud` vật nặng rơi; `tile` đặt gạch, đồ sành chạm nhẹ; `hammer` gõ búa; `trowel` trét vữa, xi măng; `dig` xúc đất; `drill` khoan, cắt; `rustle` lật giấy; `pour` `water` `drain` `bubbles` `rain` `shower` nước; `whoosh` vật bay; `pop` vật hiện ra; `tada` xong việc; `birds` `night` `wind` `thunder` nền.
- Không xếp chồng nhiều tiếng gắt cùng lúc: một cú vỡ là `crack` cộng `thud`, thêm nhiều nhất hai tiếng nhỏ.
- Thêm tiếng mới thì dùng bản thu thật, CC0, gọt bớt phần trên 3 kHz, ghi nguồn vào `assets/LICENSES.md`.

## Không đủ công cụ

Cảnh cần thứ bộ dựng chưa có và không ghép được từ các khối ở trên thì báo chủ kênh: cảnh nào, thiếu gì. Không thay bằng một cảnh gần giống mà làm sai nguyên lí.

## Cảnh toàn phải sống động

Cảnh mở đầu, cảnh kết và mọi cảnh toàn ngoài trời:

- **Ba lớp:** tiền cảnh (rào, chậu, đồ đang dùng), trung cảnh (Mận, vật chính), hậu cảnh (xóm, cây). Không để nhà đứng trơ giữa sân hay trời.
- **Đúng dịp:** phim gắn với lễ, mùa, giờ trong ngày (Tết, Trung thu, mùa mưa) thì tắt tiếng, che chữ vẫn nhận ra. Đồ trang trí ghép từ các [khối](#khối), màu đậm được dùng nhiều hơn ngày thường.
- **Có chuyển động nhỏ:** đèn, dây treo, lá lay nhẹ, không giành mắt với vật chính.

Cảnh cận giải thích kỹ thuật thì ngược lại: gọn, chỉ giữ thứ đang nói.

## Để người xem hiểu và tin

**Giải thích**

- Vẽ cơ chế, không chỉ vẽ cái tên. Lúc nói "Đây là...", hình cho thấy nó đang làm việc: hạt bẩn chạy vào, gặp vi khuẩn, đổi màu rồi đi ra. Một cái thùng đứng yên có tên chưa giải thích gì.
- Vẽ đúng chỗ khác biệt. Sửa xong thì thử lại đúng tác động đã làm hỏng, từ cùng góc máy với lúc hỏng, để người xem tự so trước và sau.
- Lời có số đo thì hình có `ruler` ngay trên vật, đúng chữ đang nói số đó.

**Chuyển động**

- Mỗi lúc một thứ chuyển động chính, đúng chữ đang gọi tên nó. Thứ khác đứng yên, trừ nước, cá và chuyển động nhỏ ở [cảnh toàn](#cảnh-toàn-phải-sống-động).
- Trước cú hỏng lớn, để mọi thứ yên khoảng nửa giây, rồi cho sập thật nhanh.
- Hỏng theo thứ tự: dấu hiệu nhỏ (`crack`, rung), đứt gãy (`shatter`, `burst`), hậu quả nằm lại. Mận phản ứng sau đó vài khung hình, không trước.
- Vật nặng rơi nhanh, nảy ít; vật mềm đến sau và trùng xuống; nước dâng chậm dần. Không gì chuyển động đều đều từ đầu tới cuối.
- Hậu quả giữ trên màn hình ít nhất một giây trước khi sang "Thế là".

**Khung hình**

- Mỗi khung một điểm nhìn. Vật chính chiếm ít nhất một phần ba chiều rộng, không chạm mép.
- Nút bấm và tiêu đề của ứng dụng che 15% bên phải ở nửa dưới, 10% trên cùng và 20% dưới cùng: không đặt gì quan trọng ở đó.
- Vật chính khác nền cả về màu lẫn độ sáng: đồ sáng trên đất tối, đồ tối trên nền sáng. Đỏ tươi chỉ dành cho lực và mối nguy; gạch, mái ngói dùng đỏ nâu.
- Mận nhìn về phía thứ đang được nói tới.

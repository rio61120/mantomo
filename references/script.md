# Kịch bản

## Chọn đề tài

Ưu tiên thứ người ta ao ước có ở nhà (hồ bơi, nhà trên cây, bể cá) hoặc thấy hằng ngày mà không biết bên trong có gì (đường nhựa, dây điện ngầm, móng nhà). Kênh mẫu cùng thể loại đạt triệu lượt xem với nhóm này; hầm trú ẩn, biogas, ruộng muối thì không. Đề tài tốt phải có ít nhất bốn chỗ hỏng nối tiếp nhau.

## Khung

1. **"Nếu bạn..."** làm theo cách ngây thơ nhất và tưởng đã xong. Vào việc ngay, không chào hỏi.
2. **"Nhưng..."** nó hỏng. Chọn chỗ hỏng nhìn thấy được: nứt, sụt, tràn, đục, đổ.
3. **"Thế là bạn..."** một cách sửa duy nhất.
4. **"Đây là..."** gọi tên kỹ thuật, sau khi người xem đã hiểu nó để làm gì.
5. Lặp 2 đến 4. Chỗ hỏng sau nên do chính cách sửa trước gây ra.
6. **"Xin chúc mừng, bạn vừa xây xong..."**

Bốn vòng khoảng 60 giây, tám vòng khoảng 120 giây. Giữa phim chen một sự thật ngược với điều mọi người vẫn tưởng. Có thể thêm một câu "Vì..." để giải thích nguyên nhân.

## Câu chữ

- Mỗi câu một ý và một thay đổi trên hình, 8 đến 18 tiếng.
- Danh từ cụ thể, động từ mạnh: "nước rút sạch", không phải "xảy ra hiện tượng thất thoát".
- Số viết bằng chữ: "sáu mươi phân". Viết tắt viết như cách đọc.
- Phóng đại thời gian được, sai nguyên lí thì không.

## film.json

```json
{
  "title": "Cái hố giữa sân thành hồ cá",
  "music": "lang-xa",
  "lines": [
    {"id": "dao", "say": "Nếu bạn đào một cái hố giữa sân...", "feel": "bright", "term": "hồ cá"}
  ],
  "sources": ["điều đã kiểm chứng: đường dẫn"]
}
```

| Trường | Giá trị |
|---|---|
| `id` | tên ngắn không dấu, `scene.py` gọi câu bằng tên này |
| `feel` | `plain` (mặc định), `bright` cho mở và kết, `panic` cho chỗ hỏng nặng |
| `term` | cụm chữ có trong câu, hiện trọn cụm màu vàng; chỉ dùng cho tên kỹ thuật và thành phẩm |
| `music` | `lang-xa` ấm và chậm, `tung-tang` tưng tửng |

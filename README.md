# mantomo

Skill làm video dọc 3D mặt cắt cho kênh **Mận Tò Mò**: từ một đề tài ra kịch bản, giọng đọc, cảnh 3D, phụ đề và âm thanh, xuất MP4 1080x1920.

## Cài

Cần macOS (Apple Silicon), Linux x64 hoặc Windows x64, Python 3.11 trở lên và ffmpeg. Trên Windows cài bằng `winget install Python.Python.3.12 Gyan.FFmpeg` rồi gõ `python` thay cho `python3`.

```bash
git clone https://github.com/rio61120/mantomo ~/.claude/skills/mantomo
python3 ~/.claude/skills/mantomo/scripts/setup.py
```

Bộ cài đặt mọi thứ vào `~/.mantomo` (Blender và bộ nhận dạng tiếng Việt), khoảng 1,4 GB.

Giọng đọc là Trí Phương của VieNeu, chạy trên máy chủ của họ: có phần miễn phí mỗi ngày. Có khoá riêng thì `cp .env.example .env` trong thư mục skill rồi điền vào đó; `.env` không bị đẩy lên git.

## Dùng

Nói với Claude: "Làm phim mantomo về cái giếng". Hoặc chạy phim mẫu:

```bash
python3 scripts/mantomo.py voice examples/san-gach
python3 scripts/mantomo.py stills examples/san-gach      # mỗi cảnh một ảnh
python3 scripts/mantomo.py render examples/san-gach      # bản cuối
```

<!-- NHÁP đang tắt; mở lại thì trả hai dòng này vào khối lệnh trên, trước dòng render:
python3 scripts/mantomo.py draft examples/san-gach 3      # chỉ ba câu đầu
python3 scripts/mantomo.py draft examples/san-gach
-->

## Trong repo

| | |
|---|---|
| `SKILL.md`, `references/` | cách làm một phim |
| `studio/` | phần chạy trong Blender: ánh sáng, vật liệu, bộ phận dựng sẵn, máy quay |
| `scripts/` | dòng lệnh, giọng đọc, ghép chữ và tiếng, cài đặt, đóng gói Mận (`bake_man.py`) |
| `assets/` | Mận, phông chữ, nhạc, tiếng động, `look.json`; [bản quyền](assets/LICENSES.md) |
| `examples/san-gach/` | phim mẫu 16 giây |

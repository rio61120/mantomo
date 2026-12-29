# mantomo

Skill làm video dọc 3D mặt cắt cho kênh **Mận Tò Mò**: từ một đề tài ra kịch bản, giọng đọc, cảnh 3D, phụ đề và âm thanh, xuất MP4 1080x1920.

## Cài

Cần macOS (Apple Silicon) hoặc Linux x64, Python 3.11 trở lên và ffmpeg.

```bash
git clone https://github.com/rio61120/mantomo ~/.claude/skills/mantomo
python3 ~/.claude/skills/mantomo/scripts/setup.py
```

Bộ cài tải khoảng 2,6 GB vào `~/.mantomo` (giọng đọc tiếng Việt và Blender).

## Dùng

Nói với Claude: "Làm phim mantomo về cái giếng". Hoặc chạy phim mẫu:

```bash
python3 scripts/mantomo.py voice examples/ho-ca
python3 scripts/mantomo.py draft examples/ho-ca
```

## Trong repo

| | |
|---|---|
| `SKILL.md`, `references/` | cách làm một phim |
| `studio/` | phần chạy trong Blender: ánh sáng, vật liệu, bộ phận dựng sẵn, máy quay |
| `scripts/` | dòng lệnh, giọng đọc, ghép chữ và tiếng, cài đặt |
| `assets/` | Mận, phông chữ, nhạc, tiếng động, `look.json`; [bản quyền](assets/LICENSES.md) |
| `examples/ho-ca/` | phim mẫu 26 giây |

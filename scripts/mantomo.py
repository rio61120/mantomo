"""python3 scripts/mantomo.py LỆNH PHIM

  voice    đọc lời trong film.json, ghi mốc từng chữ          -> voice/
  stills   mỗi cảnh quay một ảnh, đã gắn chữ                  -> stills.jpg
  render   bản cuối 1080x1920                                 -> final.mp4

PHIM là thư mục có film.json và scene.py. Dừng giữa chừng thì gõ lại lệnh để chạy tiếp."""
# NHÁP đang tắt để thử làm thẳng bản cuối. Mở lại: tìm chữ "NHÁP" trong scripts/mantomo.py, studio/build.py, SKILL.md, README.md
# và references/scene.md, bỏ dấu comment ở đó (dòng thay thế nằm ngay cạnh thì xoá), rồi thêm lại vào phần hướng dẫn ở trên:
#   python3 scripts/mantomo.py LỆNH PHIM [SỐ_CÂU]
#   draft    cả phim cỡ nhỏ, có tiếng, để xem chuyển động       -> draft.mp4
#            thêm SỐ_CÂU thì chỉ dựng chừng ấy câu đầu
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from setup import EAR, PYTHON, ROOT, blender, environment

OUT = {"stills": "stills.jpg", "render": "final.mp4"}
# NHÁP: OUT = {"stills": "stills.jpg", "draft": "draft.mp4", "render": "final.mp4"}


def run(*command, env, show=lambda line: True):
    """Chạy một chương trình, in những dòng đáng đọc; hỏng thì in phần cuối và dừng."""
    p = subprocess.Popen([str(c) for c in command], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    tail = []
    for line in p.stdout:
        tail = [*tail[-25:], line]
        if show(line):
            print(line, end="", flush=True)
    if p.wait():
        sys.exit("".join(tail) + f"\nDỪNG: {Path(str(command[0])).name} báo lỗi ở trên")


def state(film):
    """Dấu vân tay của mọi thứ ảnh hưởng tới hình: đổi gì thì render lại từ đầu, không lẫn khung cũ.
    Dòng chỉ gọi sound() hay hush() không tính: đổi tiếng thì dùng lại hình, chỉ trộn lại âm thanh."""
    scene = re.sub(r"(?m)^[ \t]*(?:sound|hush)\((?!.*(?:;|rnd|random)).*\)[ \t]*(?:#.*)?\n", "", (film / "scene.py").read_text(encoding="utf-8"))
    files = [film / "voice" / "timing.json", ROOT / "assets" / "look.json", ROOT / "assets" / "man.blend", *sorted((ROOT / "studio").glob("*.py"))]
    chosen = json.dumps(json.loads((film / "film.json").read_text(encoding="utf-8")).get("look", {}))
    return hashlib.sha256((scene + chosen).encode() + b"".join(f.read_bytes() for f in files)).hexdigest()[:10]


def length(film, lines):
    """Phim dài bao nhiêu giây, hoặc `lines` câu đầu kết thúc ở giây nào."""
    timing = json.loads((film / "voice" / "timing.json").read_text(encoding="utf-8"))
    starts = [line["start"] for line in timing["lines"].values()]
    return starts[lines] if lines and lines < len(starts) else timing["seconds"]


def main(command, film, lines=0):
    env = environment()
    if not PYTHON.is_file() or not blender().is_file():
        sys.exit(f"chưa cài: python3 {ROOT / 'scripts' / 'setup.py'}")
    if command == "voice":
        return run(PYTHON, ROOT / "scripts" / "voice.py", film, EAR, env=env)
    if not (film / "voice" / "timing.json").is_file():
        sys.exit("chưa có giọng đọc: chạy lệnh voice trước")
    seconds = length(film, lines)
    frames = film / "build" / f"{command}-{state(film)}"
    for old in (film / "build").glob(f"{command}-*"):
        if old != frames:
            shutil.rmtree(old)
    run(blender(), "-b", "--factory-startup", "-P", ROOT / "studio" / "build.py", "--", film, frames, command, seconds, env=env, show=lambda s: s.startswith("LƯU Ý"))
    run(PYTHON, ROOT / "scripts" / "finish.py", film, frames, film / OUT[command], seconds, env=env)
    print(film / OUT[command])


if __name__ == "__main__":
    command, film, *few = sys.argv[1:] if len(sys.argv) > 2 else ("", "")
    if command not in ("voice", *OUT) or few:
    # NHÁP: if command not in ("voice", *OUT) or few and (command != "draft" or len(few) > 1 or not few[0].isdigit() or few[0] == "0"):
        sys.exit(__doc__)
    main(command, Path(film).resolve(), *map(int, few))

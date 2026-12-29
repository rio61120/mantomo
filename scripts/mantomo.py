"""python3 scripts/mantomo.py LỆNH PHIM

  voice    đọc lời trong film.json, ghi mốc từng chữ          -> voice/
  stills   mỗi cảnh quay một ảnh, đã gắn chữ                  -> stills.jpg
  draft    cả phim cỡ nhỏ, có tiếng, để xem chuyển động       -> draft.mp4
  render   bản cuối 1080x1920                                 -> final.mp4

PHIM là thư mục có film.json và scene.py. Dừng giữa chừng thì gõ lại lệnh để chạy tiếp."""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

from setup import EAR, PYTHON, ROOT, blender, environment

OUT = {"stills": "stills.jpg", "draft": "draft.mp4", "render": "final.mp4"}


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
    """Dấu vân tay của mọi thứ ảnh hưởng tới hình: đổi gì thì render lại từ đầu, không lẫn khung cũ."""
    files = [film / "scene.py", film / "voice" / "timing.json", ROOT / "assets" / "look.json", ROOT / "assets" / "man.blend", *sorted((ROOT / "studio").glob("*.py"))]
    return hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()[:10]


def main(command, film):
    env = environment()
    if not PYTHON.is_file() or not blender().is_file():
        sys.exit(f"chưa cài: python3 {ROOT / 'scripts' / 'setup.py'}")
    if command == "voice":
        return run(PYTHON, ROOT / "scripts" / "voice.py", film, EAR, env={**env, "HF_HUB_OFFLINE": "1"}, show=lambda s: ": " in s and "rõ" in s or s.startswith(("tổng", "câu")))
    if not (film / "voice" / "timing.json").is_file():
        sys.exit("chưa có giọng đọc: chạy lệnh voice trước")
    frames = film / "build" / f"{command}-{state(film)}"
    for old in (film / "build").glob(f"{command}-*"):
        if old != frames:
            shutil.rmtree(old)
    run(blender(), "-b", "--factory-startup", "-P", ROOT / "studio" / "build.py", "--", film, frames, command, env=env, show=lambda s: s.startswith("LƯU Ý"))
    run(PYTHON, ROOT / "scripts" / "finish.py", film, frames, film / OUT[command], env=env)
    print(film / OUT[command])


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("voice", *OUT):
        sys.exit(__doc__)
    main(sys.argv[1], Path(sys.argv[2]).resolve())

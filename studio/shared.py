"""Phần dùng chung của Blender (studio/) và của bước gắn chữ, trộn tiếng (scripts/finish.py)."""
import json
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
LOOK = json.loads((ASSETS / "look.json").read_text(encoding="utf-8"))
FPS = LOOK["video"]["fps"]


def bare(text):
    """Chữ thường, bỏ dấu câu: để so hai chữ với nhau."""
    return re.sub(r"[^\w ]", "", text.lower())

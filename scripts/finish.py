"""Gắn chữ, trộn tiếng, xuất video: finish.py PHIM KHUNG_HÌNH RA GIÂY. RA là .mp4 (cả phim) hoặc .jpg (tờ ảnh duyệt).
Chữ do Python vẽ nên không cần ffmpeg có libass."""
import json
import subprocess
import sys
from functools import cache
from pathlib import Path

import numpy as np
import soundfile
import soxr
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "studio"))

from shared import ASSETS, FPS, LOOK, bare

RATE = 48000


def captions(film, timing):
    """[(từ giây, tới giây, chữ, là thuật ngữ)]: từng chữ một; thuật ngữ (`term`) hiện trọn cụm, màu vàng."""
    out = []
    for line in film["lines"]:
        words = timing["lines"][line["id"]]["words"]
        term, i = bare(line.get("term", "")).split(), 0
        while i < len(words):
            n = len(term) if term and [bare(w[0]) for w in words[i:i + len(term)]] == term else 1
            text = " ".join(w[0] for w in words[i:i + n]).strip(".,:;!?\"")
            out.append((words[i][1], words[i + n - 1][2], text.upper() if n > 1 or term == [bare(text)] else text, bool(term) and [bare(x) for x in text.split()] == term))
            i += n
    return out


@cache
def label(text, term, width):
    c, k = LOOK["caption"], width / LOOK["video"]["width"]
    size = c["size"] * (1.25 if term else 1)
    font = ImageFont.truetype(str(ASSETS / "fonts" / c["font"]), round(size * k))
    if font.getlength(text) > width * 0.84:
        font = font.font_variant(size=int(font.size * width * 0.84 / font.getlength(text)))
    edge = max(1, round(c["edge_px"] * k))
    a, b, x, y = font.getbbox(text, stroke_width=edge)
    im = Image.new("RGBA", (int(x - a) + 2, int(y - b) + 2))
    ImageDraw.Draw(im).text((-a, -b), text, font=font, fill=c["term_color" if term else "color"], stroke_width=edge, stroke_fill=c["edge"])
    return im


def lettered(path, t, caps):
    im = Image.open(path).convert("RGB")
    for a, b, text, term in caps:
        if a <= t < b:
            tag = label(text, term, im.width)
            pop = min(1.0, 0.82 + (t - a) * 2.2)      # chữ bật lên trong ba khung hình
            tag = tag.resize((max(1, int(tag.width * pop)), max(1, int(tag.height * pop))), Image.LANCZOS)
            im.paste(tag, ((im.width - tag.width) // 2, round(im.height * LOOK["caption"]["y"] - tag.height / 2)), tag)
    return im


def load(path):
    w, rate = soundfile.read(path, dtype="float32", always_2d=True)
    return soxr.resample(w.mean(1), rate, RATE)


def hushed(tune, hushes):
    """Tắt nhạc trong từng khoảng [từ giây, tới giây]: tắt nhanh, vào lại êm."""
    at = np.arange(len(tune)) / RATE
    for t, until in hushes:
        tune = tune * np.interp(at, [t - 0.06, t, until, until + 0.35], [1, 0, 0, 1]).astype(np.float32)
    return tune


def mix(film, folder, sounds, hushes, seconds, out):
    total = np.zeros(int(seconds * RATE) + 1, np.float32)

    def add(w, t, db):
        i = int(t * RATE)
        w = w[:max(0, len(total) - i)]
        total[i:i + len(w)] += w * 10 ** (db / 20)

    level = LOOK["sound"]
    add(load(folder / "voice" / "voice.wav"), 0, level["voice_db"])
    tune = load(ASSETS / "music" / f"{film.get('music', 'lang-xa')}.ogg")
    tune = np.tile(tune, int(len(total) / len(tune)) + 1)[:len(total)]
    tune[-RATE:] *= np.linspace(1, 0, RATE)
    add(hushed(tune, hushes), 0, level["music_db"])
    for s in sounds:
        add(load(ASSETS / "sfx" / f"{s['name']}.ogg"), s["at"], s["db"] - 9)
    soundfile.write(out, np.tanh(total), RATE, subtype="PCM_16")


def sheet(frames, caps, out):
    """Mỗi cảnh một ảnh, xếp năm ảnh một hàng."""
    pages = [lettered(p, (int(p.stem) - 1) / FPS, caps).resize((432, 768), Image.LANCZOS) for p in frames]
    whole = Image.new("RGB", (min(5, len(pages)) * 432, -(-len(pages) // 5) * 768))
    for i, im in enumerate(pages):
        ImageDraw.Draw(im).text((12, 8), str(i + 1), font=ImageFont.truetype(str(ASSETS / "fonts" / LOOK["caption"]["font"]), 40), fill="white", stroke_width=4, stroke_fill="black")
        whole.paste(im, (i % 5 * 432, i // 5 * 768))
    whole.save(out, quality=88)


def video(film, folder, frames, caps, build, out, seconds):
    want = round(seconds * FPS)
    if len(frames) != want:
        sys.exit(f"thiếu khung hình: có {len(frames)}, cần {want}; chạy lại lệnh render")
    mix(film, folder, build["sounds"], build["hushes"], seconds, out.with_suffix(".wav"))
    w, h = Image.open(frames[0]).size
    pipe = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-i", str(out.with_suffix(".wav")),
                             "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
                             "-af", f"loudnorm=I={LOOK['sound']['loudness']}:TP=-1.5:LRA=7", "-ar", str(RATE), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for p in frames:
        pipe.stdin.write(lettered(p, (int(p.stem) - 1) / FPS, caps).tobytes())
    pipe.stdin.close()
    if pipe.wait():
        sys.exit("ffmpeg không xuất được video")
    out.with_suffix(".wav").unlink()


def main(folder, frames_dir, out, seconds):
    film = json.loads((folder / "film.json").read_text(encoding="utf-8"))
    timing = json.loads((folder / "voice" / "timing.json").read_text(encoding="utf-8"))
    caps, build = captions(film, timing), json.loads((frames_dir / "film.json").read_text())
    frames = sorted(frames_dir.glob("[0-9]*.png"))
    if out.suffix == ".jpg":
        sheet(frames, caps, out)
    else:
        video(film, folder, frames[:round(seconds * FPS)], caps, build, out, seconds)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]), float(sys.argv[4]))

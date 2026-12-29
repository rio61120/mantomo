"""Đọc lời của film.json bằng giọng Trí Phương của VieNeu và ghi mốc từng chữ: voice.py PHIM -> PHIM/voice/voice.wav, timing.json.
Lời được gửi tới máy chủ VieNeu, cả đoạn một lần để giọng liền mạch. Một bộ nhận dạng tiếng Việt trên máy nghe lại, chấm độ rõ và dò mốc."""
import hashlib
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from itertools import groupby
from pathlib import Path

import numpy as np
import onnxruntime
import soundfile
import soxr

ENV = Path(__file__).resolve().parents[1] / ".env"
RATE = 48000
VOICE, SPEED = "tri-phuong", 1.0
API = "https://api.vieneu.io/api/v1"
MOST = 1000                     # ký tự mỗi lần gửi: mức của bản miễn phí
GAP, TAIL, PAUSE = 0.16, 0.9, 0.12      # giây: nghỉ giữa câu, sau câu cuối, dài nhất trong câu


def letters(word):
    return "".join(re.findall(r"[^\W\d_]", unicodedata.normalize("NFC", word.lower())))


class Listener:
    """Nghe một câu: đúng bao nhiêu phần, và từng chữ bắt đầu ở giây nào."""

    def __init__(self, folder):
        self.vocab = json.loads((folder / "vocab.json").read_text(encoding="utf-8"))
        self.net = onnxruntime.InferenceSession(str(folder / "onnx" / "model_int8.onnx"))
        self.blank = self.vocab["[PAD]"]

    def __call__(self, wave, words):
        x = soxr.resample(wave, RATE, 16000).astype("float32")
        x = (x - x.mean()) / (x.std() + 1e-7)
        scores = self.net.run(None, {"input_values": x[None]})[0][0]
        want, first = [], []
        for word in words:
            if want:
                want.append(self.vocab["|"])
            first.append(len(want))
            want += [self.vocab.get(c, self.vocab["[UNK]"]) for c in letters(word)]
        heard = [i for i, _ in groupby(scores.argmax(1)) if i != self.blank]
        at = align(scores, want, self.blank) * len(wave) / RATE / len(scores)
        return likeness(want, heard), [round(float(at[i]), 3) for i in first]


def likeness(a, b):
    """1 trừ khoảng cách sửa chữ chia độ dài."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(new[-1] + 1, row[j] + 1, row[j - 1] + (x != y)))
        row = new
    return 1 - row[-1] / max(len(a), len(b), 1)


def align(scores, want, blank):
    """Bước đầu tiên của từng chữ cái trên đường đi tốt nhất (Viterbi, có khoảng trống giữa các chữ)."""
    path = np.full(2 * len(want) + 1, blank)
    path[1::2] = want
    best = np.full(len(path), -np.inf)
    best[0] = 0
    back = np.zeros((len(scores), len(path)), np.uint8)
    skip = (path != blank) & (path != np.roll(path, 2))
    skip[:2] = False
    for t, row in enumerate(scores):
        one = np.roll(best, 1)
        one[0] = -np.inf
        two = np.where(skip, np.roll(best, 2), -np.inf)
        back[t] = np.where(two > np.maximum(best, one), 2, one > best)
        best = np.maximum(np.maximum(best, one), two) + row[path]
    s = len(path) - 2 + int(best[-1] > best[-2])
    first = np.zeros(len(want), int)
    for t in reversed(range(len(scores))):
        if s % 2:
            first[s // 2] = t
        s -= int(back[t, s])
    return first


def loudness(w):
    return np.sqrt(np.convolve(w ** 2, np.ones(480) / 480, "same"))


def tight(w):
    """Bỏ khoảng lặng hai đầu, rút ngắn chỗ nghỉ trong câu."""
    e = loudness(w)
    on = np.flatnonzero(e > 0.04 * e.max())
    w, e = w[max(0, on[0] - 1400):on[-1] + 3000], e[max(0, on[0] - 1400):on[-1] + 3000]
    keep, most, i = np.ones(len(w), bool), int(PAUSE * RATE), 0
    for quiet, run in groupby(e < 0.03 * e.max()):
        n = len(list(run))
        if quiet and n > most:
            keep[i + most // 2:i + n - most // 2] = False
        i += n
    return w[keep]


def secret(name):
    """Giá trị của một dòng TÊN=giá_trị trong .env; không có tệp hay để trống thì là None."""
    lines = ENV.read_text(encoding="utf-8-sig").splitlines() if ENV.is_file() else []
    pairs = (line.strip().removeprefix("export ").split("=", 1) for line in lines if "=" in line and not line.lstrip().startswith("#"))
    return next((value.strip().strip("\"'") for key, value in pairs if key.strip() == name), None) or None


def ask(text, key):
    """Gửi một đoạn tới VieNeu, nhận WAV. Có khoá thì tính vào gói của chủ kênh, không thì dùng phần miễn phí mỗi ngày."""
    body = json.dumps({"input": text, "voice": VOICE, "speed": SPEED, "response_format": "wav"}).encode()
    request = urllib.request.Request(f"{API}/audio/speech" if key else f"{API}/free/audio/speech", body, {"Content-Type": "application/json", "User-Agent": "mantomo"})
    if key:
        request.add_header("Authorization", f"Bearer {key}")
    try:
        with urllib.request.urlopen(request, timeout=300) as answer:
            return answer.read()
    except urllib.error.HTTPError as e:
        said = e.read().decode("utf-8", "replace")
        try:
            said = json.loads(said)["error"]
            said = said.get("message_vi") or said["message"]
        except (ValueError, KeyError, TypeError, AttributeError):
            pass
        sys.exit(f"VieNeu từ chối ({e.code}): {said}" + ("" if key else f"\nCó khoá thì điền vào {ENV}"))


def parts(lines):
    """Gom các câu liền nhau thành đoạn vừa một lần gửi."""
    out = [[]]
    for line in lines:
        if out[-1] and len(" ".join(x["heard"] for x in [*out[-1], line])) > MOST:
            out.append([])
        out[-1].append(line)
    return out


def split(w, starts, counts):
    """Cắt đoạn thành từng câu, tại chỗ lặng nhất giữa chữ cuối câu trước và chữ đầu câu sau."""
    e, cuts, i = loudness(w), [0], 0
    for n in counts[:-1]:
        i += n
        a, b = int(starts[i - 1] * RATE), int(starts[i] * RATE) + 1
        cuts.append(a + int(e[a:b].argmin()))
    return [w[a:b] for a, b in zip(cuts, [*cuts[1:], len(w)])]


def read(lines, out, listen, key):
    """Đọc một đoạn; lời không đổi thì dùng lại bản đã tải. Trả về [(câu, tiếng, độ rõ, mốc từng chữ)]."""
    text = " ".join(x["heard"] for x in lines)
    kept = out / f"{hashlib.sha256(f'{VOICE}|{SPEED}|{text}'.encode()).hexdigest()[:12]}.wav"
    if not kept.is_file():
        kept.write_bytes(ask(text, key))
    w, rate = soundfile.read(kept, dtype="float32", always_2d=True)
    w = soxr.resample(w.mean(1), rate, RATE)
    w *= 0.13 / np.sqrt(np.mean(w[np.abs(w) > 0.02 * np.abs(w).max()] ** 2))
    pieces = split(w, listen(w, text.split())[1], [len(x["heard"].split()) for x in lines])
    return [(line, piece, *listen(piece, line["heard"].split())) for line, piece in zip(lines, map(tight, pieces))]


def main(film, ear):
    script = json.loads((film / "film.json").read_text(encoding="utf-8"))
    lines = script["lines"]
    for line in lines:
        if bad := [w for w in line["say"].split() if not letters(w) or re.search(r"\d", w)]:
            sys.exit(f"câu {line['id']}: viết {bad} bằng chữ, ví dụ 60 thành sáu mươi")
        line["heard"] = line["say"]      # chữ gửi đi đọc; chữ trên hình vẫn là `say`
        for written, spoken in script.get("read", {}).items():
            line["heard"] = line["heard"].replace(written, spoken)
        if len(line["heard"].split()) != len(line["say"].split()):
            sys.exit(f"câu {line['id']}: cách đọc trong `read` phải giữ nguyên số chữ, nối bằng gạch ngang")
    out = film / "voice"
    out.mkdir(exist_ok=True)
    listen, key = Listener(ear), secret("VIENEU_API_KEY")
    track, now, timing = [], 0.0, {}
    for line, w, score, starts in (said for part in parts(lines) for said in read(part, out, listen, key)):
        print(f"{line['id']}: {now:5.1f}s  rõ {score:.0%}  {line['say']}" + ("   <- nghe lại câu này" if score < 0.7 else ""), flush=True)
        long = len(w) / RATE
        starts = [now + s for s in starts] + [now + long]
        timing[line["id"]] = {"start": now, "end": now + long, "words": [[word, starts[i], starts[i + 1]] for i, word in enumerate(line["say"].split())]}
        rest = GAP if line is not lines[-1] else script.get("tail", TAIL)
        track += [w, np.zeros(int(rest * RATE), np.float32)]
        now += long + rest
    soundfile.write(out / "voice.wav", np.tanh(np.concatenate(track)), RATE, subtype="PCM_16")
    (out / "timing.json").write_text(json.dumps({"seconds": now, "lines": timing}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"tổng {now:.1f} giây")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))

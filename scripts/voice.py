"""Đọc lời của film.json bằng giọng Mận và ghi mốc từng chữ: voice.py PHIM -> PHIM/voice/voice.wav, timing.json.
Chạy trong Python riêng do setup.py cài. Mỗi câu đọc nhiều lần; một bộ nhận dạng tiếng Việt nghe lại, bỏ bản đọc sai,
rồi lấy bản có ngữ điệu nhất trong số đọc rõ."""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from itertools import groupby
from pathlib import Path

import numpy as np
import onnxruntime
import parselmouth
import soundfile
import soxr

ASSETS = Path(__file__).resolve().parents[1] / "assets"
RATE = 48000
SPEED = 4.6                     # tiếng mỗi giây
HEAT = (0.6, 0.75, 0.9)         # độ phóng khoáng của từng lần đọc
LEAST, MOST = 4, 10             # số lần đọc
GOOD, NEAR = 0.9, 0.08          # bản đọc rõ: đúng từng này chữ cái, hoặc kém bản rõ nhất không quá NEAR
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


def through(w, chain):
    """Qua bộ lọc của ffmpeg."""
    with tempfile.TemporaryDirectory() as tmp:
        a, b = f"{tmp}/a.wav", f"{tmp}/b.wav"
        soundfile.write(a, w, RATE)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", chain, "-ar", str(RATE), "-ac", "1", b], check=True)
        return soundfile.read(b, dtype="float32")[0]


def swing(w):
    """Giọng lên xuống bao nhiêu nửa cung: càng nhiều càng sống động."""
    hum = parselmouth.Sound(w.astype(float), RATE).to_pitch_ac(pitch_floor=70, pitch_ceiling=600).selected_array["frequency"]
    hum = hum[hum > 0]
    return 0.0 if len(hum) < 5 else float(12 * np.log2(np.percentile(hum, 90) / np.percentile(hum, 10)))


def speak(engine, listen, text, feel):
    words, takes = text.split(), []
    for k in range(MOST):
        if k >= LEAST and max(t[0] for t in takes) >= GOOD:
            break
        w = tight(np.asarray(engine.infer(text, temperature=HEAT[k % 3], ref_audio=str(ASSETS / "voice" / f"{feel}.flac")), np.float32).reshape(-1))
        tempo = float(np.clip(len(w) / RATE * SPEED / len(words), 0.88, 1.25))
        w = tight(through(w, f"atempo={tempo:.3f}"))
        takes.append((listen(w, words)[0], swing(w), w))
    clear = max(t[0] for t in takes) - NEAR
    w = max((t for t in takes if t[0] >= clear), key=lambda t: min(t[1], 12))[2]
    w = through(w, "highpass=f=70,acompressor=threshold=-20dB:ratio=1.8:attack=8:release=120")
    w *= 0.13 / np.sqrt(np.mean(w[np.abs(w) > 0.02 * np.abs(w).max()] ** 2))
    return np.tanh(w / 0.95) * 0.95, *listen(w, words)


def main(film):
    lines = json.loads((film / "film.json").read_text(encoding="utf-8"))["lines"]
    out = film / "voice"
    out.mkdir(exist_ok=True)
    engine = listen = None
    track, now, timing = [], 0.0, {}
    for line in lines:
        text, feel = line["say"], line.get("feel", "plain")
        if bad := [w for w in text.split() if not letters(w) or re.search(r"\d", w)]:
            sys.exit(f"câu {line['id']}: viết {bad} bằng chữ, ví dụ 60 thành sáu mươi")
        kept = out / hashlib.sha256(f"{feel}|{text}|{SPEED}".encode()).hexdigest()[:12]
        if not kept.with_suffix(".json").is_file():      # câu không đổi thì giữ bản đọc cũ
            if engine is None:
                from vieneu import Vieneu
                engine, listen = Vieneu(mode="v3turbo", precision="fp32"), Listener(Path(sys.argv[2]))
            w, score, starts = speak(engine, listen, text, feel)
            soundfile.write(kept.with_suffix(".wav"), w, RATE, subtype="PCM_16")
            kept.with_suffix(".json").write_text(json.dumps({"score": score, "starts": starts}))
        said, w = json.loads(kept.with_suffix(".json").read_text()), soundfile.read(kept.with_suffix(".wav"), dtype="float32")[0]
        print(f"{line['id']}: {now:5.1f}s  rõ {said['score']:.0%}  {text}" + ("   <- nghe lại câu này" if said["score"] < 0.7 else ""), flush=True)
        long = len(w) / RATE
        starts = [now + s for s in said["starts"]] + [now + long]
        timing[line["id"]] = {"start": now, "end": now + long, "words": [[word, starts[i], starts[i + 1]] for i, word in enumerate(text.split())]}
        rest = GAP if line is not lines[-1] else TAIL
        track += [w, np.zeros(int(rest * RATE), np.float32)]
        now += long + rest
    soundfile.write(out / "voice.wav", np.concatenate(track), RATE, subtype="PCM_16")
    (out / "timing.json").write_text(json.dumps({"seconds": now, "lines": timing}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"tổng {now:.1f} giây")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

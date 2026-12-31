"""Thời gian, chuyển động, máy quay, âm thanh và Mận. Mọi mốc đều tính bằng giây và lấy từ giọng đọc."""
import json
import math
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

from shapes import link
from shared import ASSETS, FPS, LOOK, bare

timing, shots, sounds, hushes, signs, acts = {}, [], [], [], [], []
SEEN, IDLE = 0.4, 2.0      # giây: kết quả phải còn trên hình bao lâu trước khi cắt; một cảnh được đứng yên bao lâu
NECK = Vector((0, 0, 0.864))      # khớp cổ của Mận khi đứng
HELD = ("shock", "think")      # tay đang chạm đầu: đầu không xoay riêng được
SMALL = 0.25      # mét: hạt, đất vụn nhỏ hơn mức này thì không cần chờ xong


def begin(path):
    """Nạp mốc giọng đọc; build.py gọi trước khi chạy scene.py."""
    timing.update(json.loads(Path(path).read_text(encoding="utf-8")))


def T(line, word=None, shift=0.0):
    """Giây bắt đầu của một câu, hoặc của một chữ hay cụm chữ trong câu đó."""
    said = timing["lines"][line]
    if word is None:
        return said["start"] + shift
    want, words = bare(word).split(), [bare(w[0]) for w in said["words"]]
    for i in range(len(words)):
        if words[i:i + len(want)] == want:
            return said["words"][i][1] + shift
    raise ValueError(f"câu {line} không có chữ '{word}'")


def end(line, shift=0.0):
    return timing["lines"][line]["end"] + shift


# ---------- chuyển động ----------
def frame(t):
    return max(1, round(t * FPS) + 1)


def key(o, prop, value, t, index=-1):
    """Đặt một mốc cho thuộc tính bất kỳ."""
    if index < 0:
        setattr(o, prop, value)
    else:
        getattr(o, prop)[index] = value
    o.keyframe_insert(prop, index=index, frame=frame(t))


def act(o, t, dur=0.0, ends=True):
    """Ghi lại một thay đổi trên hình để film_shots() soát nhịp; ends=False: chạy đều, không có lúc xong để chờ."""
    acts.append({"o": o, "from": t, "to": t + dur, "ends": ends and dur > 0})


def show(o, t, visible=True):
    """Hiện (hoặc ẩn) từ giây t, cả những gì gắn vào nó."""
    act(o, t)
    for part in (o, *o.children_recursive):
        if part.display_type == "WIRE":      # khối khoét thì không bao giờ hiện
            continue
        for prop in ("hide_render", "hide_viewport"):
            if frame(t) > 1:
                key(part, prop, visible, (frame(t) - 2) / FPS)
            key(part, prop, not visible, t)


def hide(o, t):
    show(o, t, False)


def move(o, t, to, dur=0.5, hop=0.0):
    """Đi từ chỗ đang đứng tới `to`; hop: nhảy cao bao nhiêu mét giữa đường."""
    dur = max(dur, 1.01 / FPS)      # ngắn hơn một khung thì hai mốc đè nhau, vật bị dời từ đầu phim
    act(o, t, dur)
    a, b = o.location.copy(), Vector(to)
    key(o, "location", a, t)
    if hop:
        key(o, "location", (a + b) / 2 + Vector((0, 0, hop)), t + dur / 2)
    key(o, "location", b, t + dur)


def drop(o, t, height=1.6, dur=0.45):
    """Vật rơi vào chỗ của nó rồi nảy nhẹ: cách mọi bộ phận mới xuất hiện."""
    home = o.location.copy()
    act(o, t, dur)
    show(o, t)
    for part, up in ((0, height), (0.62, 0), (0.8, height * 0.035), (1, 0)):
        key(o, "location", home + Vector((0, 0, up)), t + dur * part)
    sounds.append({"name": "thud", "at": t + dur * 0.62, "db": -8})


def grow(o, t, dur=0.6):
    """Ống, dây, vết nứt, mũi tên dài dần từ điểm đầu."""
    act(o, t, dur)
    show(o, t)
    key(o.data, "bevel_factor_end", 0.0, t)
    key(o.data, "bevel_factor_end", 1.0, t + dur)


def squeeze(o, t, ratio, dur=1.0, axis="x", keep=0):
    """Vật co, nở hoặc bị ép theo một trục của nó tới `ratio` lần bề dài lúc dựng: 0.9 là co, 1.05 là nở, 1 là về như cũ.
    keep: chỗ đứng yên; -1 là đầu nhỏ (trái, trước, dưới), 0 là tâm, 1 là đầu lớn (phải, sau, trên)."""
    i = "xyz".index(axis)
    along = [v.co[i] for v in o.data.vertices] if o.type == "MESH" else [p.co[i] for s in o.data.splines for p in (*s.points, *s.bezier_points)]
    low, high = min(along), max(along)
    pin = (low + (high - low) * (keep + 1) / 2) * (o.scale[i] - ratio)
    act(o, t, dur)
    key(o, "scale", o.scale[i], t, index=i)
    key(o, "location", o.location.copy(), t)
    key(o, "scale", ratio, t + dur, index=i)
    key(o, "location", o.location + o.rotation_euler.to_matrix() @ Vector([pin * (k == i) for k in range(3)]), t + dur)


def dig(cut, t, dur):
    """Cái hố sâu dần. cut là khối đã đưa vào ground(cuts=...)."""
    act(cut, t, dur)
    key(cut, "scale", (0.55, 0.6, 0.02), t)
    key(cut, "scale", (1, 1, 1), t + dur)


def sound(name, t, db=0):
    """Tiếng động trong assets/sfx, ví dụ sound("water", T("l2", "xả"))."""
    if not (ASSETS / "sfx" / f"{name}.ogg").is_file():
        raise ValueError(f"không có tiếng '{name}'; có: {', '.join(sorted(p.stem for p in (ASSETS / 'sfx').glob('*.ogg')))}")
    sounds.append({"name": name, "at": max(0, t), "db": db})


def hush(t, until):
    """Nhạc nền im bặt ở giây t, vào lại ở giây until; lời và tiếng động vẫn chạy. Trước cú hỏng lớn: hush(nổ - 0.5, T("câu Thế là"))."""
    if until <= t:
        raise ValueError(f"hush: nhạc vào lại ở giây {until:.1f} phải sau lúc tắt {t:.1f}")
    hushes.append([max(0, t), until])


# ---------- Mận ----------
def man(at=(0, 0, 0), turn=0.0):
    """Mận cao 1,6 m, đứng tại `at`; turn: độ, 0 là nhìn ra máy quay, dương là quay sang phải khung hình."""
    with bpy.data.libraries.load(str(ASSETS / "man.blend")) as (_, into):
        into.objects = ["Man"]
    o = into.objects[0]
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = at, (0, 0, math.radians(turn))
    o["pose"] = "stand"
    o.data.shape_keys.key_blocks["stand"].value = 1
    return o


def pose(o, t, name, dur=0.16):
    """Đổi sang dáng khác, bật nhanh và hơi quá đà rồi giữ yên."""
    keys = o.data.shape_keys.key_blocks
    if name not in keys:
        raise ValueError(f"Mận không có dáng '{name}'; có: {', '.join(k.name for k in keys)}")
    old, o["pose"] = o["pose"], name
    if old == name:
        return
    act(o, t, dur, ends=False)
    if name in HELD:
        gaze(o, t, None, dur)
    for u, v in ((0, 0.0), (0.7, 1.08), (1, 1.0)):
        key(keys[old], "value", 1 - v, t + dur * u)
        key(keys[name], "value", v, t + dur * u)


def gaze(o, t, name, dur):
    """Chuyển từ hướng nhìn riêng đang có sang hướng `name`; None là để đầu theo dáng."""
    keys = o.data.shape_keys.key_blocks
    for k, v in ((o.get("gaze"), 0.0), (name, 1.0)):
        if k:
            key(keys[k], "value", 1 - v, t)
            key(keys[k], "value", v, t + dur)
    o["gaze"] = name or ""


def turned(a):
    return Matrix.Rotation(a, 3, "Z")


def look(o, t, point, dur=0.25):
    """Mận quay đầu và người về phía `point`. Gọi sau pose() của dáng đang dùng; ngồi thì chỉ quay đầu, dáng có tay ôm đầu thì chỉ quay người."""
    keys, group = o.data.shape_keys.key_blocks, o.vertex_groups["head"].index
    head = np.array([v.index for v in o.data.vertices if any(g.group == group for g in v.groups)])

    def dots(name):
        v = np.empty(len(o.data.vertices) * 3, np.float32)
        keys[name].data.foreach_get("co", v)
        return v.reshape(-1, 3).astype(float)

    base, now = dots("stand"), dots(o["pose"])
    a, b = base[head], now[head]
    u, _, w = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0)))      # dáng này đang xoay đầu thế nào so với lúc đứng
    tilt = Matrix((w.T @ np.diag((1, 1, np.sign(np.linalg.det(w.T @ u.T)))) @ u.T).tolist())
    middle = Vector(b.mean(0))
    neck, front = middle + tilt @ (NECK - Vector(a.mean(0))), tilt @ Vector((0, -1, 0))

    facing, side = o.rotation_euler.z, math.atan2(front.x, -front.y)
    way = Vector(point) - (o.location + turned(facing) @ middle)
    need = math.remainder(math.atan2(way.x, -way.y) - facing - side, math.tau)
    most = math.radians(60 if o["pose"] == "sit" else 40)
    neck_turn = 0 if o["pose"] in HELD else max(-most, min(most, side + need * (1 if o["pose"] == "sit" else 0.6))) - side
    act(o, t, dur, ends=False)
    if o["pose"] != "sit":
        key(o, "rotation_euler", facing, t, index=2)
        key(o, "rotation_euler", facing + need - neck_turn, t + dur, index=2)
    if o["pose"] in HELD:
        return
    rise = max(-0.45, min(0.4, math.atan2(way.z, math.hypot(way.x, way.y))))
    turn = turned(side + neck_turn) @ Matrix.Rotation(-rise, 3, "X") @ tilt.transposed()
    pivot = np.array(neck)
    base[head] += (b - pivot) @ np.array(turn).T + pivot - b
    k = o.shape_key_add(name="look", from_mix=False)
    k.data.foreach_set("co", base.astype(np.float32).ravel())
    gaze(o, t, k.name, dur)


def shovel(o, t, hits=4, beat=0.62):
    """Mận xúc đất `hits` nhát, mỗi nhát `beat` giây."""
    for i in range(hits):
        pose(o, t + i * beat, "dig_down", beat * 0.4)
        sound("dig", t + (i + 0.35) * beat)
        pose(o, t + (i + 0.5) * beat, "dig_up", beat * 0.4)


# ---------- máy quay ----------
def shot(t, look, dist, az=10, el=18, push=None, orbit=None, fstop=None):
    """Từ giây t, máy nhìn vào điểm `look` từ khoảng cách `dist`; az: độ lệch sang phải, el: độ cao. Khung cao 0,72 x dist, rộng 0,4 x dist.
    fstop: nhỏ hơn thì hậu cảnh mờ hơn. Cảnh kéo dài tới cảnh sau; máy luôn tiến chậm (push < 1) và lượn nhẹ (orbit, độ)."""
    shots.append({"t": t, "fstop": fstop, "look": Vector(look), "dist": dist, "az": az, "el": el, "push": push or LOOK["camera"]["push"],
                  "orbit": LOOK["camera"]["orbit_deg"] if orbit is None else orbit})


def body(o):
    """Tâm ở khung hiện tại và bề dài của vật, tính từ lưới gốc vì lưới đã khoét có thể rỗng."""
    dots = [v.co for v in o.data.vertices] if o.type == "MESH" else [p.co.to_3d() for s in o.data.splines for p in s.points]
    if not dots:
        return o.matrix_world.translation, 0.0
    low, high = (Vector(f(p[i] for p in dots) for i in range(3)) for f in (min, max))
    return o.matrix_world @ ((low + high) / 2), (high - low).length


def rhythm():
    """Điều cần xem lại về nhịp: cắt đi khi chưa thấy kết quả, và cảnh không có gì thay đổi quá lâu."""
    scene, notes = bpy.context.scene, []
    for i, s in enumerate(shots):
        scene.frame_set(s["frames"][1])
        start, stop = s["t"], s["frames"][1] / FPS

        def seen(a, camera):
            x, y, depth = world_to_camera_view(scene, camera, body(a["o"])[0])
            return depth > 0 and 0 <= x <= 1 and 0 <= y <= 1

        here = [a for a in acts if a["from"] < stop and a["to"] >= start and seen(a, s["camera"])]
        if i + 1 < len(shots):
            lost = [a for a in here if a["ends"] and a["to"] > stop - SEEN and body(a["o"])[1] > SMALL and not seen(a, shots[i + 1]["camera"])]
            if lost:
                a = max(lost, key=lambda a: a["to"])
                notes.append((start, f"cảnh {i + 1} cắt ở giây {stop:.1f} nhưng '{a['o'].name}' (bắt đầu giây {a['from']:.1f}) tới giây {a['to']:.1f} mới xong, cảnh sau không còn thấy nó"))
        still, now = 0.0, start
        for a in sorted(here, key=lambda a: a["from"]):
            still, now = max(still, a["from"] - now), max(now, a["to"])
        if (still := max(still, stop - now)) > IDLE and i + 1 < len(shots):      # cảnh cuối là để ngắm
            notes.append((start, f"cảnh {i + 1} đứng yên {still:.1f} giây (nên dưới {IDLE:.0f}): thêm một thay đổi hoặc cắt sớm hơn"))
    return notes


def film_shots():
    """Dựng các máy quay, gắn vào dòng thời gian; trả về [(giây, điều cần xem lại)]."""
    scene, c, notes = bpy.context.scene, LOOK["camera"], []
    shots.sort(key=lambda s: s["t"])
    if not shots or frame(shots[0]["t"]) > 1:
        raise ValueError("cảnh quay đầu tiên phải bắt đầu ở giây 0")
    for i, s in enumerate(shots):
        last = frame(shots[i + 1]["t"]) - 1 if i + 1 < len(shots) else max(scene.frame_end, frame(s["t"]) + 1)      # xem vài câu đầu thì cảnh cuối nằm ngoài phim
        s["frames"] = (frame(s["t"]), last)
        lens = bpy.data.cameras.new(f"shot {i + 1}")
        lens.lens, lens.dof.use_dof, lens.dof.aperture_fstop = c["lens_mm"], True, s["fstop"] or max(c["fstop_min"], c["fstop"] * s["dist"])
        s["camera"] = cam = link(lens.name, lens)
        steps = 1 + int(abs(s["orbit"]) // 15)      # lượn rộng thì thêm mốc để máy đi theo cung tròn, không cắt thẳng lại gần vật
        for k in range(steps + 1):
            u = k / steps
            f = s["frames"][0] + (last - s["frames"][0]) * u
            az, el, d = math.radians(s["az"] + s["orbit"] * (u - 0.5)), math.radians(s["el"]), s["dist"] * (1 + (s["push"] - 1) * u)
            way = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
            cam.location, cam.rotation_euler, lens.dof.focus_distance = s["look"] + way * d, way.to_track_quat("Z", "Y").to_euler(), d
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
            lens.keyframe_insert("dof.focus_distance", frame=f)
        scene.timeline_markers.new(lens.name, frame=s["frames"][0]).camera = cam
        long = (last - s["frames"][0] + 1) / FPS
        if not 0.8 <= long <= 3.6:
            notes.append((s["t"], f"cảnh {i + 1} dài {long:.1f} giây (nên từ 0,8 đến 3,6)"))
    for o, t in signs:      # bảng chữ luôn quay về máy đang quay
        o.rotation_euler = next(s for s in reversed(shots) if s["t"] <= t + 0.05)["camera"].rotation_euler
    return sorted(notes + rhythm())

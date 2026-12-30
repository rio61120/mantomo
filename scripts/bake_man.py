"""Đóng gói Mận thành assets/man.blend: một lưới duy nhất, mỗi dáng là một shape key, đơn vị mét, gốc ở chân.
Chỉ chạy khi cần thêm dáng; dáng lấy từ bộ dựng người của repo clip-to-2D:
blender -b --factory-startup -P scripts/bake_man.py -- /đường/dẫn/clip-to-2D"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(sys.argv[-1]) / "scripts" / "toon3d"))
import kit

METRE = 0.17678      # một đơn vị của clip-to-2D; Mận cao 1,6 m
BELLY = (0, 0, 3.4)      # chỗ giấu những gì một dáng không dùng tới
OUT = Path(__file__).resolve().parents[1] / "assets" / "man.blend"


def soft(colour, *_, **__):
    """Màu của nhân vật với bề mặt thật, thay cho nét mực và màu phẳng."""
    if colour in kit._mats:
        return kit._mats[colour]
    m = bpy.data.materials.new(f"man {colour}")
    p = m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value = kit.lin(colour)
    p["Roughness"].default_value = 0.62
    p["Subsurface Weight"].default_value = 0.12
    p["Subsurface Radius"].default_value = (0.02, 0.01, 0.006)
    kit._mats[colour] = m
    return m


kit.mat, kit.ink, kit.outline = soft, lambda: soft(kit.INK), lambda o, w: None
import acts  # noqa: E402
import cast  # noqa: E402
import check  # noqa: E402
import people  # noqa: E402

EYE_LINE, pen = "#9a6650", people.stroke      # viền và mí mắt: nâu ấm, không đen như bản vẽ


def eye_line(name, P, w, parent=None, colour=None):
    if name.startswith("eye "):
        w, colour = np.asarray(w) * 0.5, EYE_LINE
    elif name.startswith("foot "):      # đường chỉ, dây giày
        colour = "#9aa1a9"
    return pen(name, P, w, parent, colour)


people.stroke = eye_line

EYE_SIZE = 0.88      # mắt so với bản vẽ
CUTS = ((0, 0.49), (0.60, 0.73), (0.84, 1))      # ba khúc lông mày bên phải, giữa chúng là hai vết cắt
eyes, limb_ = people.Body.ball_eyes, people.tube


def small_eyes(body, x, z, r, *args, **kw):
    eyes(body, x, z, r * EYE_SIZE, *args, **kw)


def cut_brow(name, P, R, *args, **kw):
    if name != "brow" or P[-1][0] > P[0][0]:      # chỉ lông mày bên phải của Mận (x âm)
        return limb_(name, P, R, *args, **kw)
    P, R, at = np.asarray(P), np.asarray(R), np.linspace(0, 1, len(P))

    R = R * np.interp(at, (0, 0.45, 1), (1, 1, 1.5))[:, None]      # đuôi dày hơn để ba khúc vẫn đọc ra một lông mày
    for a, b in CUTS:
        span = np.linspace(a, b, 9)
        limb_(name, np.stack([np.interp(span, at, c) for c in P.T], 1), np.stack([np.interp(span, at, c) for c in R.T], 1), *args, cap=(0, 0), **kw)


people.Body.ball_eyes, people.tube = small_eyes, cut_brow

check.solid = lambda o: o.type == "MESH" and not o.hide_render      # bản gốc nhận ra vật đặc nhờ nét mực

DIG = {"down": ((1.1, -1.5, 5.2), (-1.7, -1.6, 0.12)), "up": ((1.0, -1.7, 4.6), (-4.0, -0.6, 6.6))}      # cán, lưỡi xẻng


def digging(way, **pose):
    grip, tip = (np.array(p) for p in DIG[way])

    def hand(u):
        return {"to": {"world": [float(v) for v in grip + (tip - grip) * u]}, "shape": "fist"}

    return dict(right=hand(0.02), left=hand(0.42), **pose)


def stepping(front):
    """Giữa một bước chân; front: chân bước lên trước, 1 là trái, -1 là phải. Tay vung ngược chân."""
    def leg(q):
        ahead = q == front
        return {"to": (q * 0.62, -0.85 if ahead else 0.8, 0.96 if ahead else 0.72), "foot": (q * 0.15, 0.22 if ahead else -0.55), "pole": (q * 0.12, -1, 0)}

    def hand(q):
        return {"to": (q * 1.12, 0.6 if q == front else -0.95, 3.15 if q == front else 3.35), "pole": (q * 0.3, 1, -0.35), "shape": "fist"}

    return dict(face="happy", lean=5, twist=front * 7, dz=-0.12, legs=[leg(-1), leg(1)], right=hand(-1), left=hand(1))


def both(to, shape="open"):
    return {"left": {"to": to, "shape": shape}, "right": {"to": to, "shape": shape}}


POSES = {
    "stand": dict(face="happy"),
    "cheer": dict(face="laugh", nod=-6, dz=0.25, **both("up")),
    "shock": dict(face="startle", nod=4, lean=12, **both("head")),
    "think": dict(face="doubt", tilt=8, left={"to": "belly"}, right={"to": "chin", "shape": "point"}),
    "point": dict(face="happy", turn_head=-20, left={"to": "hip"}, right={"to": "side", "shape": "point"}),
    "proud": dict(face="laugh", left={"to": "hip"}, right={"to": "up", "shape": "thumb"}),
    "hold": dict(face="happy", **both("hold", "hold")),
    "kneel": dict(do="kneel", lean=22, nod=8, face="neutral",
                  left={"to": (0.75, -1.9, 1.5), "dir": (0, -1, -0.7), "shape": "flat"}, right={"to": (-0.75, -1.9, 1.5), "dir": (0, -1, -0.7), "shape": "flat"}),
    "dig_down": digging("down", turn=-22, lean=20, twist=-18, nod=14, look=(0, -0.3), dz=-0.28),
    "dig_up": digging("up", turn=-38, lean=-2, twist=-18, nod=2, face="happy", look=(-0.5, 0)),
    "walk": stepping(1),
    "walk_2": stepping(-1),
    "sit": dict(do="sit", seat=1.2, face="happy"),      # mặt ghế cao 0,21 m
    "lie": dict(do="lie", face="asleep", **both("belly", "flat")),      # nằm ngửa, hông ở gốc, đầu về +y
}


def shovel():
    o = kit.empty("shovel")
    wood, iron = soft("#b98350"), soft("#7d8791")
    kit.tube("handle", [(0, 0, 0), (0, 0, -4.6)], 0.17, wood, 12, parent=o)
    kit.tube("grip", [(-0.55, 0, 0.05), (0.55, 0, 0.05)], 0.17, wood, 10, parent=o)
    blade = [(q * w, -0.28 * q * q + d, -4.4 - 1.5 * u) for d in (0, 0.09)
             for u, w in zip(np.linspace(0, 1, 9), (0.3, 0.66, 0.7, 0.72, 0.72, 0.7, 0.64, 0.5, 0.12)) for q in np.linspace(-1, 1, 7)]
    face = [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(8) for j in range(6)]
    kit.obj("blade", blade, face + [tuple(v + 63 for v in f) for f in face], iron, parent=o)
    return o


def metal(name, colour, rough, metallic=1.0):
    m = bpy.data.materials.new(f"man {name}")
    look = m.node_tree.nodes["Principled BSDF"].inputs
    look["Base Color"].default_value = kit.lin(colour)
    look["Metallic"].default_value, look["Roughness"].default_value = metallic, rough
    return m


def earring(man):
    """Một khuyên vòng bạc ở tai phải, gắn vào tai nên đi theo đầu."""
    round_ = np.linspace(0, 2 * np.pi, 33)
    hoop = np.stack([-0.12 + 0.17 * np.sin(round_), np.full(33, -0.12), -0.66 + 0.17 * np.cos(round_)], 1)
    kit.tube("earring", hoop, 0.05, metal("silver", "#dfe3e8", 0.22), 10, line=0, parent=man.ears[0])


class Watch:
    """Đồng hồ thông minh ở cổ tay trái: dây đen, vỏ bạc, mặt kính có vòng vận động. follow() đặt lại theo từng dáng."""

    def __init__(self, man):
        self.man = man
        looks = [metal("strap", "#202328", 0.5, 0), metal("case", "#cfd4da", 0.25), metal("glass", "#07090c", 0.08, 0), soft("#4fe08a")]
        parent, zero = man.fore[1].parent, np.zeros((2, 3)) + [[0, 0, 0], [0, 0, 1]]
        self.strap = kit.tube("watch strap", zero, 0.3, looks[0], 24, cap=(0, 0), line=0, parent=parent)
        ring = np.linspace(0, 2 * np.pi, 32, endpoint=False)
        self.square = np.stack([np.sign(f(ring)) * np.abs(f(ring)) ** 0.5 for f in (np.cos, np.sin)], 1)
        faces = [(i, (i + 1) % 32, (i + 1) % 32 + 32, i + 32) for i in range(32)] + [tuple(range(32))[::-1], tuple(range(32, 64))]
        self.case, self.glass = (kit.obj(f"watch {n}", np.random.rand(64, 3), faces, m, None, 0, False, parent) for n, m in (("case", looks[1]), ("glass", looks[2])))
        self.dial = kit.tube("watch dial", np.zeros((33, 3)) + np.linspace(0, 1, 33)[:, None], 0.022, looks[3], 8, line=0, parent=parent)

    def follow(self):
        wrist, elbow = np.asarray(self.man.wrists[1], float), np.asarray(self.man.elbows[1], float)
        along = kit.unit(wrist - elbow)
        at, radius = wrist - along * 0.2, float(self.man.ar[2]) + 0.03
        out = np.array((0.6, -1.0, 0.0))      # mặt đồng hồ quay ra phía trước và ra ngoài
        out = kit.unit(out - along * (out @ along))
        side = np.cross(along, out)
        kit.move(self.strap, kit.sweep([at - along * 0.09, at + along * 0.09], [radius] * 2, 24, out, (0, 0)))

        def slab(o, half, low, high):
            flat = self.square[:, :1] * along * half + self.square[:, 1:] * side * half
            kit.move(o, np.concatenate([at + out * (radius + h) + flat for h in (low, high)]))

        slab(self.case, 0.18, -0.04, 0.09)
        slab(self.glass, 0.145, 0.05, 0.105)
        turn = np.linspace(0.6, 2 * np.pi, 33)
        dial = at + out * (radius + 0.11) + 0.085 * (np.cos(turn)[:, None] * along + np.sin(turn)[:, None] * side)
        kit.move(self.dial, kit.sweep(dial, [0.022] * 33, 8, (0.3, -0.5, 0.81)))


class Tattoo:
    """Hình xăm đen ở cẳng tay phải: sóng kiểu Nhật, hàng răng cưa, dải đen ở cổ tay. Vẽ trên lưới (dọc tay, vòng quanh) rồi dán lên
    đúng da của từng dáng; follow() đặt lại."""
    LONG, ROUND, RINGS, SIDES = 200, 150, 15, 18      # lưới hình xăm; số vòng và số cạnh của cẳng tay bên clip-to-2D

    def __init__(self, man):
        self.arm = man.fore[0]
        u, a = np.meshgrid(np.linspace(0, 1, self.LONG), np.arange(self.ROUND + 1) / self.ROUND * 2 * np.pi, indexing="ij")
        ink = self.ink(u, a)
        points, index, faces = [], {}, []

        def vertex(p, q):      # một góc ô (p == q), hoặc chỗ mép mực cắt cạnh p-q; dùng chung giữa các tam giác
            key = (p, q) if p <= q else (q, p)
            if key not in index:
                p, q = key
                t = 0.0 if p == q else ink[p] / (ink[p] - ink[q])
                index[key] = len(points)
                points.append((u[p] + t * (u[q] - u[p]), a[p] + t * (a[q] - a[p])))
            return index[key]

        for i in range(self.LONG - 1):
            for k in range(self.ROUND):
                p, q, r, w = (i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)
                for tri in ((p, q, r), (p, r, w)):
                    cut = []      # phần tam giác nằm trong mực
                    for m, n in zip(tri, tri[1:] + tri[:1]):
                        if ink[m] > 0:
                            cut.append(vertex(m, m))
                        if (ink[m] > 0) != (ink[n] > 0):
                            cut.append(vertex(m, n))
                    if len(cut) > 2:
                        faces.append(cut)
        self.u, self.a = np.array(points).T
        self.o = kit.obj("tattoo", np.random.rand(len(points), 3), faces, metal("tattoo", "#161b22", 0.85, 0), None, 0, True, self.arm.parent)

    @staticmethod
    def ink(u, a):
        """Dương là có mực, mép ở chỗ bằng 0. u từ khuỷu (0) tới cổ tay (1), a là góc quanh tay."""
        long, round_ = 1.3, 1.54      # cỡ phần cẳng tay lộ ra, để vảy sóng tròn đều
        x, y = u * long, a / (2 * np.pi) * round_

        def band(low, high):
            return np.minimum(u - low, high - u) * long

        radius = round_ / 10
        step, waves, free = radius * 0.62, np.full(u.shape, -1.0), np.ones(u.shape, bool)
        for row in range(int(long / step) + 2, -3, -1):      # hàng gần cổ tay nằm trên, che nửa dưới của hàng trước nó
            across = (y - row % 2 * radius) % (2 * radius)
            away = np.hypot(x - row * step, np.minimum(across, 2 * radius - across)) / radius
            here = free & (away <= 1)
            rings = np.maximum.reduce([np.minimum(away - 0.8, 1.01 - away), np.minimum(away - 0.46, 0.64 - away), 0.22 - away])
            waves[here], free[here] = rings[here] * radius, False
        tooth = round_ / 10
        teeth = np.minimum(tooth * 0.46 * (1 - (u - 0.7) / 0.115) - np.abs(y % tooth - tooth / 2), band(0.7, 0.815))
        return np.maximum.reduce([np.minimum(waves, (0.62 - u) * long), band(0.648, 0.672), teeth, band(0.836, 0.858), band(0.885, 0.955), band(0.972, 0.992)])

    def follow(self):
        co = np.empty(len(self.arm.data.vertices) * 3, np.float32)
        self.arm.data.vertices.foreach_get("co", co)
        rings = co.reshape(-1, 3)[6 * self.SIDES:(6 + self.RINGS) * self.SIDES].reshape(self.RINGS, self.SIDES, 3).astype(float)      # bỏ 6 vòng bo đầu
        j = 1.8 + self.u * (13.6 - 1.8)      # từ mép tay áo tới cổ tay
        k = self.a / (2 * np.pi) * self.SIDES
        j0, k0 = j.astype(int), k.astype(int) % self.SIDES
        fj, fk = (j - j0)[:, None], (k - k.astype(int))[:, None]
        at = lambda g: (g[j0, k0] * (1 - fk) + g[j0, (k0 + 1) % self.SIDES] * fk) * (1 - fj) + (g[j0 + 1, k0] * (1 - fk) + g[j0 + 1, (k0 + 1) % self.SIDES] * fk) * fj
        skin, centre = at(rings), at(np.repeat(rings.mean(1, keepdims=True), self.SIDES, 1))
        out = skin - centre
        kit.move(self.o, skin + out / np.linalg.norm(out, axis=1)[:, None] * 0.006)


class Necklace:
    """Dây chuyền bạc mắt xích nằm trên ngực áo, không mặt dây. follow() đặt lại theo từng dáng."""
    LINKS, WIDE, TOP, DROP = 26, 0.35, 5.41, 0.78      # số mắt; nửa bề ngang, chỗ chui vào cổ áo và độ võng, theo đơn vị bản vẽ

    def __init__(self, man):
        self.man = man
        silver, parent = metal("chain", "#b4bcc8", 0.2), man.collar.parent
        loop = np.zeros((17, 3)) + np.linspace(0, 1, 17)[:, None]
        self.links = [kit.tube("chain link", loop, 0.022, silver, 8, line=0, parent=parent) for _ in range(self.LINKS)]

    def follow(self):
        on, turn = self.man.on, np.linspace(0, 2 * np.pi, 17)
        t = np.linspace(-1, 1, 201)
        low = self.TOP - self.DROP * np.clip(1 - t * t, 0, 1) ** 0.65
        path = np.array([on(x, z, 0.06) for x, z in zip(t * self.WIDE, low)])
        out = np.array([on(x, z, 0.16) for x, z in zip(t * self.WIDE, low)]) - path      # hướng ra khỏi mặt áo
        long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        step = long[-1] / self.LINKS
        for i, link in enumerate(self.links):
            d = (i + 0.5) * step
            at = np.array([np.interp(d, long, c) for c in path.T])
            along = kit.unit(np.array([np.interp(d + step / 2, long, c) - np.interp(d - step / 2, long, c) for c in path.T]))
            n = np.array([np.interp(d, long, c) for c in out.T])
            n = kit.unit(n - along * (n @ along))
            across = np.cross(n, along) if i % 2 == 0 else n      # mắt nằm, mắt đứng xen nhau
            oval = at + step * 0.72 * np.cos(turn)[:, None] * along + 0.042 * np.sin(turn)[:, None] * across
            kit.move(link, kit.sweep(oval, [0.021] * 17, 8, np.cross(along, across)))


def put(o, grip, tip):
    grip, tip = Vector(grip), Vector(tip)
    turn = (grip - tip).to_track_quat("Z", "Y").to_matrix().to_4x4()
    o.matrix_basis = Matrix.Translation(grip) @ turn @ Matrix.Diagonal((1, 1, (tip - grip).length / 5.9, 1))


kit.reset()
bpy.context.scene.world = bpy.data.worlds.new("w")
cast.CAST["man"]["wear"]["shoes"] = {"kind": "sneakers", "colour": "#fbfaf7", "sole": "#d9dce1"}
cast.CAST["man"]["fine"] = 2      # đủ mịn cho cảnh trung, nhẹ bằng nửa bản gốc
man, spade = cast.person("man"), shovel()
earring(man)
extras = [Watch(man), Tattoo(man), Necklace(man)]
parts = man.objects() + list(spade.children)
keys = {}
for name, pose in POSES.items():
    acts.State(man, pose).apply()
    for extra in extras:
        extra.follow()
    way = name.removeprefix("dig_")
    if way in DIG:
        put(spade, *DIG[way])
    bpy.context.view_layer.update()
    rows = []
    for o in parts:
        v = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", v)
        m = np.array(o.matrix_world)
        v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        gone = o.hide_render or (o.parent == spade and way not in DIG)
        away = way not in DIG and o.parent == spade      # xẻng cất trong bụng; con ngươi, mí mắt ẩn thì thu nhỏ ngay tại chỗ của nó
        rows.append(np.broadcast_to(BELLY if away else v.mean(0), v.shape) if gone else v)
    keys[name] = np.concatenate(rows) * METRE

faces, slots, index, start, head = [], [], [], 0, []
for o in parts:
    up = o
    while up and up != man.headroot:
        up = up.parent
    if up:
        head += range(start, start + len(o.data.vertices))
    for f in o.data.polygons:
        m = o.data.materials[f.material_index]
        if m not in slots:
            slots.append(m)
        faces.append([v + start for v in f.vertices])
        index.append(slots.index(m))
    start += len(o.data.vertices)

mesh = bpy.data.meshes.new("man")
mesh.from_pydata(keys["stand"].tolist(), [], faces)
mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
for m in slots:
    mesh.materials.append(m)
mesh.polygons.foreach_set("material_index", index)
body = bpy.data.objects.new("Man", mesh)
bpy.context.scene.collection.objects.link(body)
for name, v in keys.items():
    key = body.shape_key_add(name=name, from_mix=False)
    key.data.foreach_set("co", v.ravel())
    key.value = 0
body.vertex_groups.new(name="head").add(head, 1, "REPLACE")      # look() xoay phần này
bpy.data.libraries.write(str(OUT), {body}, compress=True)
print(f"{OUT.name}: {start} đỉnh, {len(POSES)} dáng, cao {np.ptp(keys['stand'][:, 2]):.2f} m, {OUT.stat().st_size / 1e6:.1f} MB")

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

METRE = 0.15      # một đơn vị của clip-to-2D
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
    "sit": dict(do="sit", seat=1.2, face="happy"),      # mặt ghế cao 0,18 m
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


def put(o, grip, tip):
    grip, tip = Vector(grip), Vector(tip)
    turn = (grip - tip).to_track_quat("Z", "Y").to_matrix().to_4x4()
    o.matrix_basis = Matrix.Translation(grip) @ turn @ Matrix.Diagonal((1, 1, (tip - grip).length / 5.9, 1))


kit.reset()
bpy.context.scene.world = bpy.data.worlds.new("w")
cast.CAST["man"]["fine"] = 2      # đủ mịn cho cảnh trung, nhẹ bằng nửa bản gốc
man, spade = cast.person("man"), shovel()
parts = man.objects() + list(spade.children)
keys = {}
for name, pose in POSES.items():
    acts.State(man, pose).apply()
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

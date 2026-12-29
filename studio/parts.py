"""Bộ phận dựng sẵn cho cảnh mặt cắt: đất, nước, lớp lót, sân nhà Việt Nam, cây, mũi tên, vết nứt, bảng chữ."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from look import mat
from shapes import bevel, box, carve, cutter, inside, lathe, leaves, link, mesh, pipe, scatter
from shared import ASSETS, FPS
from stage import act, frame, grow, hide, key, show, signs, sound


# ---------- đất và thứ đổ vào hố ----------
def ground(cuts=(), width=11.0, back=7.0, depth=6.0, top="grass", seed=5):
    """Khối đất cắt đôi ở y = 0, khoét bởi `cuts`. top: "grass", hoặc tên vật liệu lát mặt như "tile", "asphalt"."""
    earth = box((width, back, depth), (0, 0, 0), "soil", edge=0)
    earth.data.transform(_shift(0, back / 2, -depth / 2))
    for c in cuts:
        carve(earth, c)
    rnd = random.Random(seed)

    def free(p, gap=0.05):
        return not any(inside(c, p, gap) for c in cuts)

    face = [(rnd.uniform(-width / 2, width / 2), 0.0, -rnd.uniform(0.25, depth)) for _ in range(520)]
    scatter([p for p in face if free(p)], (0.015, 0.075), "stone", seed=seed)
    if top == "grass":
        spots = [(rnd.uniform(-width / 2, width / 2), rnd.uniform(0.0, back), -0.01) for _ in range(26000)]
        leaves([p for p in spots if free(p)], 0.13, 0.016, "grass", up=0.8, seed=seed)
    else:
        slab = box((width, back, 0.06), (0, 0, 0), top, edge=0)
        slab.data.transform(_shift(0, back / 2, 0.03))
        for c in cuts:
            carve(slab, c)
    return earth


def _shift(*by):
    return Matrix.Translation(by)


def _clip(o, rim):
    """Chỉ giữ phần sau mặt cắt và dưới mực `rim`; level() nâng hạ mực này."""
    lid = cutter(box((40, 20, 20), (0, 0, 0), None, edge=0))
    lid.data.transform(_shift(0, 10.004, -10))
    lid.location = (0, 0, rim)
    carve(o, lid, keep=True)
    o["lid"] = lid
    return o


def fill(cut, material="water", rim=-0.1):
    """Đổ đầy hố bằng nước, cát, bê tông tới mực `rim`."""
    o = mesh("fill", [v.co for v in cut.data.vertices], [tuple(f.vertices) for f in cut.data.polygons], material, cut.location)
    return _clip(o, rim)


def lining(cut, material, thick=0.05, rim=0.02):
    """Lớp áo ôm sát vách và đáy hố: bạt, vữa, bê tông."""
    dots = [v.co for v in cut.data.vertices]
    keep = [tuple(f.vertices) for f in cut.data.polygons if any(dots[i].y > 0 for i in f.vertices) and any(dots[i].z < 0 for i in f.vertices)]
    o = mesh("lining", dots, keep, material, cut.location, smooth=True)
    m = o.modifiers.new("thick", "SOLIDIFY")
    m.thickness, m.offset = thick, -0.9      # ăn nhẹ vào đất để không hở kẽ
    _clip(o, rim)
    o["lid"].parent = o
    o["lid"].location = (-o.location.x, 0, rim)
    return o


def drape(o, t, dur=1.4):
    """Lớp lót mềm: tấm phẳng hạ xuống miệng hố rồi võng dần, chạm vách và đáy ở đâu thì nằm lại ở đó."""
    o.modifiers.remove(o.modifiers["carve"])      # lưới đang võng thì bẹp, không cắt khối được: giới hạn từng điểm
    v = np.array([p.co for p in o.data.vertices])
    v[:, 1], v[:, 2] = np.maximum(v[:, 1], 0), np.minimum(v[:, 2], 0.03)
    edge = np.maximum(np.abs(v[:, 0]) / np.abs(v[:, 0]).max(), v[:, 1] / v[:, 1].max())
    deep = v[:, 2].min() * (1 - 0.4 * edge ** 2)      # giữa tấm võng sâu hơn mép
    stages = [0.55 + 0.05 * np.sin(v[:, 0] * 5), *(np.maximum(v[:, 2], deep * sag) for sag in np.linspace(0, 1.7, 8))]
    o.shape_key_add(name="hole")
    show(o, t)
    act(o, t, dur)
    step = dur / (len(stages) - 1)
    for i, z in enumerate(stages):
        k = o.shape_key_add(name=f"sag {i}")
        k.data.foreach_set("co", np.column_stack([v[:, :2], z]).astype(np.float32).ravel())
        for at, w in ((i - 1, 0.0), (i, 1.0), (i + 1, 0.0)):
            if at >= 0 and (at <= i or i < len(stages) - 1):
                key(k, "value", w, t + step * at)


def level(o, t, z, dur=1.0):
    """Mực của fill() hay lining() dâng hoặc rút tới cao độ z."""
    act(o, t, dur)
    lid = o["lid"]
    key(lid, "location", lid.location.z, t, index=2)
    key(lid, "location", z, t + dur, index=2)


# ---------- sân nhà Việt Nam ----------
def yard(back=7.0, width=11.0):
    """Nhà cấp bốn mái ngói, cửa gỗ xanh, tường rào thấp, chum nước, chậu hoa. Dùng chung để mọi phim cùng một xóm."""
    y = back + 0.3
    box((width + 12, 3, 0.1), (0, back + 1.5, -0.03), "concrete")
    box((7.6, 0.3, 3.3), (-0.6, y + 1.2, 1.65), "plaster")
    box((7.7, 0.36, 0.5), (-0.6, y + 1.18, 0.25), "stone")
    box((8.2, 0.7, 0.14), (-0.6, y + 0.85, 3.32), "white")
    roof = box((8.6, 3.0, 0.16), (-0.6, y + 2.0, 4.0), "roof")
    roof.rotation_euler.x = math.radians(28)
    for x, w, z, h in ((-3.0, 1.3, 1.75, 1.35), (-0.6, 1.5, 1.25, 2.3), (1.8, 1.3, 1.75, 1.35)):
        box((w + 0.22, 0.12, h + 0.2), (x, y + 1.03, z), "white")
        for side in (-1, 1):
            box((w / 2 - 0.03, 0.08, h), (x + side * w / 4, y + 0.96, z), "shutter")
            for k in range(int(h / 0.16)):
                box((w / 2 - 0.16, 0.05, 0.05), (x + side * w / 4, y + 0.91, z - h / 2 + 0.12 + k * 0.16), "shutter", 0.004)
    for side in (-1, 1):
        x, long = side * (width / 2 - 0.9), 1.8
        box((long, 0.16, 1.1), (x, back - 0.15, 0.55), "brick")
        box((long + 0.1, 0.26, 0.08), (x, back - 0.15, 1.14), "white")
        box((0.34, 0.34, 1.5), (side * (width / 2 - 1.85), back - 0.15, 0.75), "brick")
        box((0.44, 0.44, 0.09), (side * (width / 2 - 1.85), back - 0.15, 1.54), "white")
    lathe([(0.24, 0), (0.42, 0.25), (0.46, 0.5), (0.34, 0.78), (0.3, 0.84), (0.34, 0.88)], (3.0, back - 0.5, 0), "clay")
    for i, (x, bloom) in enumerate(((-3.1, "flower"), (-2.3, "leaf"), (2.2, "flower"))):
        potted((x, back - 0.45, 0), 0.34, bloom, seed=i)
    tree((-4.9, back + 1.6, 0), 4.6)
    palm((4.7, back + 0.9, 0), 3.4)


def cloud(at, radius, count, seed):
    """Điểm rải trong một khối tròn, dày ở vỏ ngoài."""
    rng = np.random.default_rng(seed)
    p = rng.normal(size=(count, 3))
    return p / np.linalg.norm(p, axis=1)[:, None] * radius * rng.uniform(0.55, 1, (count, 1)) * (1, 1, 0.8) + np.array(at)


def potted(at, radius=0.34, bloom="leaf", seed=1):
    """Chậu đất trồng cây; bloom="flower" thì có hoa."""
    pot = lathe([(0.15, 0), (0.22, 0.28), (0.25, 0.3), (0.25, 0.35), (0.21, 0.35), (0.2, 0.3)], at, "clay")
    top = (0, 0, 0.35 + radius * 0.75)
    leaves(cloud(top, radius, 420, seed), 0.13, 0.06, "leaf", seed=seed).parent = pot
    if bloom != "leaf":
        leaves(cloud(top, radius * 1.08, 150, seed + 50), 0.08, 0.08, bloom, seed=seed).parent = pot
    return pot


def tree(at, height=4.0, seed=2):
    """Cây tán tròn: thân cong, vài cành, lá từng chiếc."""
    x, y, z = at
    rnd = random.Random(seed)
    pipe([(x, y, z - 0.1), (x + 0.12, y, z + height * 0.3), (x - 0.05, y, z + height * 0.62)], 0.13, "bark")
    for i in range(6):
        a = i * 1.05
        tip = (x + math.cos(a) * height * 0.2, y + math.sin(a) * height * 0.2, z + height * rnd.uniform(0.68, 0.9))
        pipe([(x - 0.05, y, z + height * 0.55), tip], 0.05, "bark")
        leaves(cloud(tip, height * 0.17, 900, seed + i), 0.17, 0.08, "leaf", seed=seed + i)


def palm(at, height=3.0, seed=4):
    """Cây cau cảnh: nhiều tàu lá cong, lá chét hai bên."""
    x, y, z = at
    rnd = random.Random(seed)
    pipe([(x, y, z - 0.1), (x, y, z + height * 0.6)], 0.08, "bark")
    for i in range(11):
        a, reach = i * 2.4, height * rnd.uniform(0.32, 0.45)
        rib = [Vector((x + math.cos(a) * reach * u, y + math.sin(a) * reach * u, z + height * (0.6 + 0.42 * u - 0.5 * u * u))) for u in np.linspace(0, 1, 14)]
        pipe([tuple(p) for p in rib[::4]], 0.014, "leaf")
        out = Vector((-math.sin(a), math.cos(a), 0))
        v, f = [], []
        for p in rib[2:]:
            for side in (-1, 1):
                tip = p + out * side * reach * 0.34 + Vector((0, 0, -reach * 0.12)) + (rib[-1] - rib[0]) * 0.12
                v += [p, p + (tip - p) * 0.5 + (rib[1] - rib[0]) * 0.35, tip, p + (tip - p) * 0.5 - (rib[1] - rib[0]) * 0.35]
                f.append(tuple(range(len(v) - 4, len(v))))
        mesh("frond", v, f, "leaf")


# ---------- giải thích ----------
def arrow(a, b, t, until, radius=0.05, material="force"):
    """Mũi tên lực từ a tới b, dài ra ở giây t, biến mất ở giây until."""
    a, b = Vector(a), Vector(b)
    neck = b - (b - a).normalized() * radius * 4
    shaft = pipe([a, neck], radius, material, rounded=False)
    head = lathe([(radius * 2.4, 0), (0.002, radius * 4.5)], (0, 0, 0), material, 24)
    head.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    grow(shaft, t, 0.3)
    show(head, t)
    key(head, "location", a, t)
    key(head, "location", neck, t + 0.3)
    for o in (shaft, head):
        show(o, until, False)


def flow(points, t, until, count=9, speed=1.2, radius=0.035, material="flow"):
    """Những giọt sáng chạy dọc đường đi của nước, khí, điện; speed: mét mỗi giây."""
    p = [Vector(q) for q in points]
    far = [0.0]
    for a, b in zip(p, p[1:]):
        far.append(far[-1] + (b - a).length)

    def spot(d):
        i = max(i for i in range(len(p) - 1) if far[i] <= d)
        return p[i].lerp(p[i + 1], (d - far[i]) / (far[i + 1] - far[i]))

    for k in range(count):
        o = scatter([(0, 0, 0)], (radius, radius), material, 1, k)
        act(o, t, until - t, ends=False)
        show(o, t)
        for f in range(frame(t), frame(until) + 1, 2):
            key(o, "location", spot((k / count * far[-1] + (f / FPS - t) * speed) % far[-1]), (f - 1) / FPS)
        show(o, until, False)


def crack(points, t, dur=0.5, radius=0.018, seed=8):
    """Vết nứt lan theo đường gấp khúc qua các điểm, nằm ngay trên bề mặt."""
    rnd = random.Random(seed)
    path = []
    on_face = [len({p[axis] for p in points}) > 1 for axis in range(3)]      # chỉ ngoằn ngoèo trong mặt đang nứt
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        path += [a.lerp(b, u) + Vector([rnd.uniform(-0.09, 0.09) * (b - a).length * (u > 0) * free for free in on_face]) for u in (0, 0.25, 0.5, 0.75)]
    o = pipe([*path, Vector(points[-1])], radius, "crack", rounded=False)
    for i, dot in enumerate(o.data.splines[0].points):
        dot.radius = 1.3 - i / len(path)
    grow(o, t, dur)
    return o


def burst(at, to, t, count=14, size=(0.03, 0.09), material="clod", high=0.7, dur=0.7, until=None, seed=1):
    """Đất đá văng từ `at` tới quanh `to`, nằm lại đó tới giây `until`."""
    rnd = random.Random(seed)
    for k in range(count):
        a = Vector(at) + Vector([rnd.uniform(-0.15, 0.15) for _ in range(3)])
        b = Vector(to) + Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.3), 0))
        o, t0, up = scatter([(0, 0, 0)], size, material, 0.7, seed * 100 + k), t + rnd.uniform(0, 0.15), high * rnd.uniform(0.7, 1.2)
        act(o, t0, dur, ends=False)
        show(o, t0)
        for i in range(6):
            u = i / 5
            key(o, "location", a.lerp(b, u) + Vector((0, 0, 4 * up * u * (1 - u))), t0 + dur * u)
        key(o, "rotation_euler", (0, 0, 0), t0)
        key(o, "rotation_euler", [rnd.uniform(-5, 5) for _ in range(3)], t0 + dur)
        if until:
            show(o, until, False)


def _solid(o, name):
    """Bản sao tĩnh của vật đúng hình dáng ở khung hiện tại."""
    data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    data.transform(o.matrix_world)
    return link(name, data)


def shatter(o, t, pieces=10, onto=(), push=(0, 0, 0), dur=2.0, seed=1):
    """Vật `o` gãy ở giây t thành `pieces` mảnh, rơi theo trọng lực rồi nằm lại; pieces=1 là cả vật sập nguyên khối.
    onto: những vật đỡ mảnh rơi, thường là [đất]; push: vận tốc bị hất ban đầu, mét mỗi giây. Gọi sau khi đã đặt mọi chuyển động của `onto`."""
    scene, rnd, start = bpy.context.scene, random.Random(seed), frame(t)
    scene.frame_set(start)
    whole = _solid(o, "whole")
    low, high = (Vector(f(v.co[i] for v in whole.data.vertices) for i in range(3)) for f in (min, max))
    hearts = [Vector([rnd.uniform(a, b) for a, b in zip(low, high)]) for _ in range(pieces)]
    shards = []
    for heart in hearts:      # mỗi mảnh là phần gần tâm của nó hơn mọi tâm khác
        b = bmesh.new()
        b.from_mesh(whole.data)
        for other in hearts:
            if other is not heart:
                cut = bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=(heart + other) / 2, plane_no=other - heart, clear_outer=True)
                bmesh.ops.holes_fill(b, edges=[e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
        if b.faces:
            data = whole.data.copy()
            b.to_mesh(data)
            middle = sum((v.co for v in data.vertices), Vector()) / len(data.vertices)
            data.transform(Matrix.Translation(-middle))
            shards.append(link("shard", data, middle))
        b.free()
    pane = box((40, 0.1, 40), (0, min(low.y, 0) - 0.05, 0), None, edge=0)      # không mảnh nào rơi ra trước mặt cắt
    floor = [pane, *(_solid(x, "floor") for x in onto)]
    act(o, t, min(dur, 1.0))      # phần lớn mảnh đã nằm yên sau một giây
    hide(o, t)
    sound("crack", t)

    bpy.ops.rigidbody.world_add()
    world = scene.rigidbody_world
    world.collection = bpy.data.collections.new("falling")
    world.substeps_per_frame, world.solver_iterations = 20, 30
    last = start + round(dur * FPS)
    world.point_cache.frame_start, world.point_cache.frame_end = start - 2, last
    for x in (*shards, *floor):
        world.collection.objects.link(x)
        body = x.rigid_body
        body.type, body.collision_shape = ("ACTIVE", "CONVEX_HULL") if x in shards else ("PASSIVE", "MESH")
        body.friction, body.restitution, body.use_margin, body.collision_margin = 0.8, 0.12, True, 0.002
    for x in shards:      # hai khung đầu do mốc điều khiển: chúng cho mảnh vỡ vận tốc ban đầu
        body, home = x.rigid_body, x.location.copy()
        body.mass = max(0.05, x.dimensions.x * x.dimensions.y * x.dimensions.z * 600)
        speed = Vector(push) + Vector([rnd.uniform(-0.25, 0.25) for _ in range(3)])
        for f, on in ((start - 2, True), (start, False)):
            body.kinematic = on
            body.keyframe_insert("kinematic", frame=f)
            x.location = home + speed * (f - start) / FPS
            x.keyframe_insert("location", frame=f)
    paths = {x: [] for x in shards}
    for f in range(start - 2, last + 1):
        scene.frame_set(f)
        for x in shards:
            paths[x].append(x.matrix_world.copy())
    bpy.ops.rigidbody.world_remove()
    for x in (whole, *floor):
        bpy.data.objects.remove(x)
    for x in shards:
        x.animation_data_clear()
        x.rotation_mode = "QUATERNION"
        for f, m in enumerate(paths[x][2:], start):
            x.location, turn = m.to_translation(), m.to_quaternion()
            turn.make_compatible(x.rotation_quaternion)
            x.rotation_quaternion = turn
            x.keyframe_insert("location", frame=f)
            x.keyframe_insert("rotation_quaternion", frame=f)
        show(x, t)
    return shards


def sign(text, at, t, until, size=0.16):
    """Bảng chữ nhỏ ghi số đo hoặc tên, quay mặt về máy quay."""
    data = bpy.data.curves.new("sign", "FONT")
    data.body, data.size, data.align_x, data.align_y, data.extrude = text, size, "CENTER", "CENTER", 0.002
    data.font = bpy.data.fonts.load(str(ASSETS / "fonts" / "Baloo2-ExtraBold.ttf"), check_existing=True)
    data.materials.append(mat("ink"))
    word = link("sign", data, (0, 0, 0.02))
    bpy.context.view_layer.update()
    plate = bevel(box((word.dimensions.x + size, size * 1.5, 0.02), at, "sign", edge=0), size * 0.3)
    word.parent = plate
    show(plate, t)
    show(plate, until, False)
    signs.append((plate, t))


def ruler(a, b, text, t, until, side=(0.45, 0, 0), radius=0.018):
    """Thước đo từ a tới b, có vạch chặn hai đầu và số đo đặt lệch về phía `side`."""
    a, b = Vector(a), Vector(b)
    tick = (b - a).cross(Vector((0, 1, 0))).normalized() * 0.12
    for p, q in ((a, b), (a - tick, a + tick), (b - tick, b + tick)):
        o = pipe([p, q], radius, "ink", rounded=False)
        grow(o, t, 0.3)
        hide(o, until)
    sign(text, (a + b) / 2 + Vector(side), t + 0.2, until, 0.26)

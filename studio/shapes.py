"""Khối cơ bản. Đơn vị mét, z lên trên, máy quay nhìn về +y, mặt cắt nằm ở y = 0."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from look import mat


def link(name, data, at=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh(name, verts, faces, material=None, at=(0, 0, 0), smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    data.polygons.foreach_set("use_smooth", [smooth] * len(faces))
    if material:
        data.materials.append(mat(material))
    return link(name, data, at)


def bevel(o, width):
    m = o.modifiers.new("bevel", "BEVEL")
    m.width, m.segments, m.limit_method = width, 2, "ANGLE"
    return o


def box(size, at, material, edge=0.012):
    """Hộp có cạnh vát; at là tâm."""
    x, y, z = (s / 2 for s in size)
    v = [(i, j, k) for i in (-x, x) for j in (-y, y) for k in (-z, z)]
    return bevel(mesh("box", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], material, at), edge)


def lathe(profile, at, material, sides=48):
    """Vật tròn xoay quanh trục đứng: chum, chậu, trụ, bể. profile: [(bán kính, cao độ), ...] từ dưới lên."""
    a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    v = [(r * math.cos(t), r * math.sin(t), z) for r, z in profile for t in a]
    f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j)
         for i in range(len(profile) - 1) for j in range(sides)]
    ends = [tuple(range(sides))[::-1], tuple(range(len(v) - sides, len(v)))]
    return mesh("lathe", v, f + ends, material, at, smooth=True)


def pipe(points, radius, material, rounded=True, ends=True):
    """Ống, thanh, dây đi qua các điểm; rounded: uốn cong mềm. Dài dần được bằng grow()."""
    data = bpy.data.curves.new("pipe", "CURVE")
    data.dimensions, data.bevel_depth, data.bevel_resolution, data.use_fill_caps = "3D", radius, 6, ends
    s = data.splines.new("BEZIER" if rounded else "POLY")
    dots = s.bezier_points if rounded else s.points
    dots.add(len(points) - 1)
    for dot, p in zip(dots, points):
        dot.co = p if rounded else (*p, 1)
        if rounded:
            dot.handle_left_type = dot.handle_right_type = "AUTO"
    data.materials.append(mat(material))
    return link("pipe", data)


def scatter(points, radius, material, squash=0.7, seed=1):
    """Nhiều viên đá, sỏi, cục đất trong một lưới. radius: (nhỏ nhất, lớn nhất)."""
    rnd = random.Random(seed)
    ico = bpy.data.meshes.new("ico")
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=2, radius=1)
    b.to_mesh(ico)
    b.free()
    base = np.array([v.co for v in ico.vertices])
    tris = [tuple(p.vertices) for p in ico.polygons]
    verts, faces = [], []
    for p in points:
        lumps = 1 + 0.35 * np.sin(base @ np.array([[rnd.uniform(-3, 3) for _ in range(3)] for _ in range(2)]).T).mean(1)
        v = base * lumps[:, None] * rnd.uniform(*radius) * (1, rnd.uniform(0.7, 1), rnd.uniform(squash, 1))
        faces += [tuple(i + len(verts) for i in t) for t in tris]
        verts += list(v + np.array(p))
    return mesh("scatter", verts, faces, material, smooth=True)


def leaves(points, length, width, material, up=0.3, seed=1):
    """Lá thật từng chiếc, gập nhẹ ở sống lá; up: 1 thì mọc thẳng lên như cỏ, 0 thì xòe mọi hướng."""
    rng = np.random.default_rng(seed)
    p = np.asarray(points, float)
    way = rng.normal(size=p.shape) * (1 - up) * 0.6 + (0, 0, up)
    way /= np.linalg.norm(way, axis=1)[:, None]
    side = np.cross(way, rng.normal(size=p.shape))
    side /= np.linalg.norm(side, axis=1)[:, None]
    fold = np.cross(side, way)
    size = rng.uniform(0.6, 1.15, (len(p), 1))
    a, b = way * length * size, side * width / 2 * size
    v = np.stack([p, p + a * 0.45 + b + fold * width * 0.25, p + a - fold * length * 0.12, p + a * 0.45 - b + fold * width * 0.25], 1).reshape(-1, 3)
    return mesh("leaves", v, [t for i in range(0, len(v), 4) for t in ((i, i + 1, i + 2), (i, i + 2, i + 3))], material)


# ---------- khoét và đổ đầy ----------
def pit(width, deep, height, x=0.0, taper=0.12, rough=0.05, seed=3):
    """Hình khối của cái hố hở mặt trước, để đưa vào ground(cuts=[...]). Gốc ở mặt đất, vách hơi nghiêng và lồi lõm."""
    n, rnd = 9, random.Random(seed)
    u = np.linspace(-1, 1, n)
    verts, faces, index = [], [], {}

    def dot(i, j, k):
        if (i, j, k) not in index:
            z = -height + (height + 0.5) * (k + 1) / 2
            lean = 1 - taper * max(0.0, -z / height)
            y = -0.5 + (deep * lean + 0.5) * (j + 1) / 2
            shake = [rnd.uniform(-rough, rough) * (z < -0.02) for _ in range(3)]
            index[i, j, k] = len(verts)
            verts.append((i * width / 2 * lean + shake[0], y + shake[1] * (y > 0), z + shake[2] * (k == -1)))
        return index[i, j, k]

    for axis in range(3):
        for end in (-1, 1):
            for a in range(n - 1):
                for b in range(n - 1):
                    ring = [(u[a], u[b]), (u[a + 1], u[b]), (u[a + 1], u[b + 1]), (u[a], u[b + 1])]
                    faces.append(tuple(dot(*np.insert(c, axis, end)) for c in (ring if (end > 0) != (axis == 1) else ring[::-1])))
    return cutter(mesh("pit", verts, faces, at=(x, 0, 0)))


def cutter(o):
    """Biến một khối (ống, hộp, vật tròn xoay) thành khối khoét: không hiện hình, chỉ để cắt."""
    o.hide_render, o.display_type = True, "WIRE"
    return o


def carve(o, tool, keep=False):
    """Khoét tool khỏi o, hoặc với keep chỉ giữ phần chung."""
    m = o.modifiers.new("carve", "BOOLEAN")
    m.object, m.operation, m.solver = tool, "INTERSECT" if keep else "DIFFERENCE", "EXACT"
    return o


def inside(cut, p, margin=0.05):
    """Điểm p có nằm trong khối khoét không."""
    q = Vector(p) - cut.location
    hit, near, normal, _ = cut.closest_point_on_mesh(q)
    return hit and (q - near).dot(normal) < margin

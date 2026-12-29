"""Cái hố giữa sân thành hồ cá: phim mẫu, dùng gần hết các bộ phận có sẵn."""
import math
import random

from kit import *

W, D, H = 3.2, 2.3, 1.3
hole = pit(W, D, H)
ground(cuts=[hole])
yard()
sound("birds", 0, -14)

# ---------- đào và xả nước ----------
filled, gone = T("dao", "xả"), T("can", "hút")
dig(hole, 0.1, filled - 0.2)
me = man((2.35, 0.75, 0), turn=-8)
shovel(me, 0, hits=4, beat=filled / 4.2)
for i in range(4):
    burst((1.0 - i * 0.4, 0.7, -0.2 - i * 0.2), (-2.3, 0.8, 0.05), (i + 0.4) * filled / 4.2, until=T("tham"), seed=i + 1)
water = fill(hole, "water", rim=-H - 0.3)
level(water, filled, -0.12, dur=1.0)
sound("water", filled)
pose(me, T("dao", "bạn có"), "cheer")


# ---------- cá ----------
def koi(at, bands):
    """Thân thuôn trắng, khoang cam theo `bands`, đuôi và vây là lá mỏng, đầu hướng về -z trước khi xoay."""
    outline = [(-0.2, 0.004), (-0.17, 0.035), (-0.12, 0.055), (-0.06, 0.066), (0.0, 0.067), (0.06, 0.06), (0.12, 0.046), (0.17, 0.028), (0.21, 0.014)]
    body = lathe([(r, z) for z, r in outline], at, "white", 24)
    parts = [lathe([(r * 1.03, z) for z, r in outline[a:b]], (0, 0, 0), "orange", 24) for a, b in bands]
    parts += [mesh("fin", [(0, 0, 0.19), (0.09, 0.01, 0.34), (0, 0, 0.29), (-0.09, -0.01, 0.34)], [(0, 1, 2), (0, 2, 3)], "orange"),
              scatter([(0.034, 0.022, -0.165), (-0.034, 0.022, -0.165)], (0.008, 0.008), "crack")]
    parts += [mesh("fin", [(side * 0.055, 0, -0.06), (side * 0.13, 0, 0.0), (side * 0.05, 0, 0.05)], [(0, 1, 2)], "white") for side in (-1, 1)]
    for part in parts:
        part.parent = body
    body.scale = (1.7, 1.7, 1.7)
    body.rotation_euler = (math.pi / 2, 0, 0)
    return body


def swim(fish, phase, t0, t1, height, speed=0.5):
    """Lượn vòng dẹt trong hồ, đầu luôn hướng tới trước."""
    for i in range(int((t1 - t0) * 6) + 1):
        t = t0 + i / 6
        a = phase + t * speed * 2
        key(fish, "location", (math.cos(a), 0.75 + math.sin(a) * 0.45, height(t)), t)
        key(fish, "rotation_euler", (math.pi / 2, 0, a + math.pi + 0.12 * math.sin(t * 9)), t)


school = [koi((0, 0.8, -0.6), bands) for bands in ([(1, 3), (4, 7)], [(3, 6)], [(1, 5)])]
for i, f in enumerate(school):
    show(f, T("dao", "bạn có"))
    swim(f, i * 2.1, T("dao", "bạn có"), gone, lambda t, i=i: -0.45 - i * 0.18)
    sound("pop", T("dao", "bạn có") + i * 0.12, -6)

# ---------- ngấm hết ----------
level(water, gone, -H - 0.3, dur=0.8)
sound("drain", gone)
for x, z in ((-1.3, -0.9), (-0.45, -1.3), (0.45, -1.3), (1.3, -0.9)):
    arrow((x, -0.08, z), (x * 1.35, -0.08, z - 0.75), gone + 0.2, T("lot"), 0.035, "flow")
for i, f in enumerate(sorted(school, key=lambda f: f.location.x)):      # mỗi con dạt về một chỗ, không chồng lên nhau
    key(f, "location", (-0.95 + i * 0.95, 0.6 + i * 0.12, -H + 0.12), gone + 0.7)
    key(f, "rotation_euler", (math.pi / 2, 0.9, 0.4 - i * 0.3), gone + 0.7)
pose(me, T("can", "cạn") + 0.1, "shock")

# ---------- bạt chống thấm ----------
sheet = lining(hole, "tarp", 0.045, rim=0.03)
drape(sheet, T("lot", "lót"), 1.5)
sound("rustle", T("lot", "lót") + 0.2)
for f in school:
    hide(f, T("lot"))
pose(me, T("lot"), "point")
clear = T("tham")
level(water, clear, -0.12, dur=0.9)
sound("water", clear, -2)

# ---------- nước đục ----------
bad, sick, good = T("duc", "nước"), T("doc"), T("loc", "vi khuẩn")
murky = fill(hole, "murky", rim=-0.115)
show(murky, bad)
hide(water, bad)
hide(murky, good + 0.8)
show(water, good + 0.8)
for i, f in enumerate(school):
    show(f, clear + 0.8)
    swim(f, i * 2.1, clear + 0.8, bad - 0.2, lambda t, i=i: -0.45 - i * 0.18)
    swim(f, i * 2.1, bad, good, lambda t, i=i: (-0.17 if t < sick else -0.42) + 0.02 * math.sin(t * 8 + i), speed=0.12)
    swim(f, i * 2.1, good + 0.4, end("xong", 0.9), lambda t, i=i: -0.4 - i * 0.2)
sound("bubbles", bad)
pose(me, bad, "think")
for k in range(40):      # chất độc lan quanh đàn cá
    r = random.Random(k)
    poison = scatter([(r.uniform(-1.3, 1.3), 0.02, r.uniform(-1.15, -0.25))], (0.018, 0.035), "force", 1, k)
    show(poison, T("doc", "chất") + k * 0.04)
    move(poison, T("doc", "chất") + k * 0.04, (poison.location.x, 0, r.uniform(0.0, 0.1)), 3)
    hide(poison, good + 0.2 + k * 0.02)
sign("NH3", (0.45, -0.15, -0.62), T("doc", "amoniac"), T("loc"), 0.26)

# ---------- thùng lọc ----------
X, Y = 2.35, 0.55
on = T("loc", "thùng")
tank = [box((0.95, 0.8, 0.05), (X, Y, 0.06), "pvc"), box((0.95, 0.04, 0.85), (X, Y + 0.38, 0.48), "pvc"),
        box((0.04, 0.8, 0.85), (X - 0.46, Y, 0.48), "pvc"), box((0.04, 0.8, 0.85), (X + 0.46, Y, 0.48), "pvc")]
rnd = random.Random(4)
stones = scatter([(X + rnd.uniform(-0.38, 0.38), Y + rnd.uniform(-0.3, 0.28), 0.13 + rnd.random() * 0.45) for _ in range(420)], (0.035, 0.06), "gravel")
wet = box((0.87, 0.74, 0.6), (X, Y - 0.02, 0.38), "water", edge=0)
glass = box((0.95, 0.02, 0.85), (X, Y - 0.4, 0.48), "glass")
for part in (*tank, stones, wet, glass):
    drop(part, T("loc", "bơm"), 1.2, 0.5)
key(me, "location", (2.35, 0.75, 0), T("doc") - 0.1)
key(me, "location", (-2.2, 0.9, 0), T("doc"))
up = [(1.0, 0.5, -H + 0.16), (1.35, 0.5, -0.5), (1.45, 0.5, 0.6), (1.6, 0.5, 1.15), (2.1, 0.5, 1.15), (2.2, 0.5, 0.75)]
back = [(X - 0.44, 0.95, 0.55), (1.6, 0.95, 0.5), (1.3, 0.95, 0.42)]
grow(pipe(up, 0.045, "pvc"), T("loc", "bơm"), 0.6)
grow(pipe(back, 0.055, "pvc"), on, 0.4)
flow([(p[0], p[1] - 0.09, p[2]) for p in up], on, end("sinh"), 10, 1.4, 0.03)
stream = pipe([back[-1], (1.18, 0.95, 0.3), (1.12, 0.95, -0.12)], 0.045, "flow")
grow(stream, on + 0.4, 0.3)
sound("water", on + 0.4, -6)
for k in range(60):
    germ = scatter([(X + rnd.uniform(-0.36, 0.36), Y - 0.33, 0.16 + rnd.random() * 0.42)], (0.014, 0.022), "germ", 1, k)
    show(germ, good + k * 0.03)

# ---------- khoe thành phẩm ----------
done = T("xong")
for i, x in enumerate((-3.0, -1.95, 1.95)):
    drop(potted((x, 1.9 - i * 0.2, 0), 0.24, "flower" if i % 2 else "leaf", seed=20 + i), done)
rim = scatter([(math.copysign(W / 2 + 0.1, s) + rnd.uniform(-0.05, 0.05), 0.12 + y * 0.24, 0.05) for s in (-1, 1) for y in range(9)]
              + [(-W / 2 + 0.1 + x * 0.25, D + 0.1, 0.05) for x in range(13)], (0.11, 0.17), "stone", 0.6, 9)
drop(rim, T("tham", "lớp"), 0.8)
pose(me, done, "proud")
sound("tada", T("xong", "hồ cá"), -8)

# ---------- máy quay ----------
shot(0, (0.55, 0.8, 0.2), 12, az=16, el=17)
shot(T("dao", "sân"), (0, 0.8, -0.35), 8.6, az=-12, el=24)
shot(T("dao", "bạn có"), (0.85, 0.8, 0.1), 10.8, az=10, el=12)
shot(T("can"), (0, 0.6, -0.6), 9.4, az=-9, el=14)
shot(T("can", "cạn"), (2.2, 0.7, 0.75), 3.9, az=-14, el=6)
shot(T("lot", "bạn"), (0, 0.8, 0.0), 10.4, az=14, el=24)
shot(T("tham"), (0, 0.8, -0.3), 8.8, az=-14, el=18)
shot(T("duc"), (0, 0.6, -0.35), 8.6, az=8, el=17)
shot(sick, (0, 0.5, -0.45), 5.6, az=-10, el=16)
shot(T("loc"), (0.9, 0.6, 0.1), 10.8, az=10, el=14)
shot(T("loc", "thùng"), (X - 0.15, Y, 0.45), 4.8, az=-14, el=14)
shot(good, (X, Y - 0.3, 0.4), 2.7, az=8, el=6)
shot(T("sinh"), (0.9, 0.5, 0.0), 10.8, az=-14, el=16)
shot(done, (-2.3, 0.9, 0.7), 4.4, az=10, el=7)
shot(T("xong", "vừa"), (0.1, 1.0, 0.2), 15.5, az=12, el=16)

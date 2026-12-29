"""Cái sân gạch không lún: phim mẫu ngắn, đúng một vòng làm, hỏng, sửa, rồi thử lại bằng chính cơn mưa đã làm hỏng."""
import random

from mathutils import Vector

from kit import *

SIDE, THICK, DEEP = 0.4, 0.06, 0.42      # cạnh viên, bề dày viên, độ sâu lớp móng
COLUMNS, ROWS = 7, 5
W, D = COLUMNS * SIDE, ROWS * SIDE
rnd = random.Random(3)
hole = cutter(box((W, D + 1, DEEP + 0.5), (0, (D - 1) / 2, (0.5 - DEEP) / 2), None, edge=0))
shallow = (THICK + 0.5) / (DEEP + 0.5)      # lúc đầu chỉ cạo đi đúng bề dày viên gạch
squeeze(hole, 0, shallow, 0, axis="z", keep=1)
earth = ground(cuts=[hole])
yard()
sound("birds", 0, -14)

# ---------- lát thẳng lên đất ----------
me = man((-1.95, 0.9, 0), turn=35)
tiles = [box((SIDE - 0.012, SIDE - 0.012, THICK), ((c + 0.5) * SIDE - W / 2, (r + 0.5) * SIDE - 0.004, -THICK / 2), "ceramic", 0.008) for r in range(ROWS) for c in range(COLUMNS)]
homes = [t.location.copy() for t in tiles]


def lay(t0, dur):
    """Từng cột gạch hạ xuống, từ trái sang phải."""
    beat = dur / (COLUMNS + 1)
    for i, tile in enumerate(tiles):
        t = t0 + i % COLUMNS * beat + i // COLUMNS * 0.02
        tile.location, tile.rotation_euler = homes[i] + Vector((0, 0, 0.5)), (0, 0, 0)
        key(tile, "rotation_euler", (0, 0, 0), t)
        show(tile, t)
        move(tile, t, homes[i], beat)
    for c in range(COLUMNS):
        sound("thud", t0 + (c + 0.9) * beat, -6)


lay(0, T("lat", "sân") - 0.45)
pose(me, T("lat", "phẳng"), "proud")

# ---------- mưa, đất mềm, gạch lún ----------
wet, soft, sink = T("mua", "mưa"), T("mua", "đất"), T("mua", "gạch")
away = T("da", "đào")
rain(wet, T("da"))
mud = box((W, D, 0.3), (0, D / 2 - 0.002, -THICK - 0.15), "mud", edge=0)
squeeze(mud, 0, 0.02, 0, axis="z", keep=1)
show(mud, soft)
squeeze(mud, soft, 1, sink - soft, axis="z", keep=1)      # nước ngấm từ trên xuống
for x in (-1.1, -0.7, -0.3, 0.1, 0.5, 0.9):      # nước vào rồi đọng lại trong đất
    flow([(x, -0.03, 0.0), (x + 0.03, -0.03, -0.33)], T("mua", "xuống"), T("da"), 2, 0.35, 0.022)
for i, tile in enumerate(tiles):
    low = (0.015, 0.085, 0.035, 0.11, 0.02, 0.095, 0.045)[(i + i // COLUMNS * 3) % COLUMNS]
    t = sink + rnd.uniform(0, 0.25)
    move(tile, t, homes[i] - Vector((0, 0, low)), 0.35)
    key(tile, "rotation_euler", (0, 0, 0), t)
    key(tile, "rotation_euler", (rnd.uniform(-0.09, 0.09), rnd.uniform(-0.13, 0.13), 0), t + 0.35)
hush(sink - 0.5, T("da"))
sound("crack", sink, -4)
sound("thud", sink + 0.3)
pose(me, sink + 0.5, "shock")
look(me, sink + 0.55, (0, 0.4, 0))

# ---------- đào, đổ đá dăm, đầm chặt ----------
pour, tamp, solid = T("da", "đổ"), T("da", "rồi"), T("mong")
for tile in tiles:
    hide(tile, T("da"))
pose(me, T("da"), "dig_down")
squeeze(hole, away, 1, pour - away - 0.1, axis="z", keep=1)
squeeze(mud, away, 0.02, pour - away - 0.15, axis="z", keep=-1)
hide(mud, pour - 0.12)
burst((-0.6, 0.6, -0.1), (-2.2, 0.4, 0.05), away + 0.1, material="mud", until=T("mong"), seed=2)
sound("dig", away)
sound("dig", away + 0.4)
top = -THICK      # mặt móng sau khi đầm
bed = box((W, D, DEEP - THICK), (0, D / 2 + 0.03, (top - DEEP) / 2), "stone", edge=0)
layers = []
for n in range(4):      # đá đổ thành từng lớp, viên to cạnh viên nhỏ
    z = -DEEP + 0.05 + n * 0.075
    front = [(-W / 2 + 0.05 + rnd.random() * (W - 0.1), rnd.uniform(0.045, 0.1), z + rnd.uniform(-0.03, 0.03)) for _ in range(170)]
    over = [(-W / 2 + 0.05 + rnd.random() * (W - 0.1), rnd.uniform(0.08, D - 0.05), z + 0.02) for _ in range(500 if n == 3 else 0)]
    layers.append(scatter(front + over, (0.03, 0.055), "stone", seed=n + 1))
squeeze(bed, 0, 0.02, 0, axis="z", keep=-1)
show(bed, pour)
squeeze(bed, pour, 1, tamp - pour, axis="z", keep=-1)
for n, layer in enumerate(layers):
    t = pour + n * (tamp - pour - 0.35) / 3
    layer.location.z = 0.6
    show(layer, t)
    move(layer, t, (0, 0, 0.012 * (n + 1)), 0.3)
sound("pour", pour, -4)

# Mận đứng trên đá, hai tay giữ cán đầm
key(me, "location", (-1.95, 0.9, 0), tamp - 0.1)
key(me, "location", (0, 0.75, top + 0.05), tamp)
key(me, "rotation_euler", 0, tamp, index=2)
pose(me, tamp - 0.2, "hold")
rammer = box((0.34, 0.26, 0.09), (0, 0.5, top + 0.09), "steel")
pipe([(0, 0, 0.04), (0, 0, 0.6)], 0.022, "wood", rounded=False).parent = rammer
show(rammer, tamp)
hits = 3
beat = (solid - tamp - 0.1) / hits
rest = rammer.location.copy()
for i in range(hits):
    t = tamp + i * beat
    rammer.location = rest
    move(rammer, t, rest, beat, hop=0.13)
    sound("thud", t + beat, 2)
for n, layer in enumerate(layers):      # đá xẹp xuống, khít lại
    move(layer, tamp + beat * 0.9, (0, 0, 0), solid - tamp - beat)
hide(rammer, solid)

# ---------- lát lại, mưa lại ----------
key(me, "location", (0, 0.75, top + 0.05), solid - 0.04)
key(me, "location", (-1.95, 0.9, 0), solid)
key(me, "rotation_euler", 0, solid - 0.04, index=2)
key(me, "rotation_euler", 0.6, solid, index=2)
pose(me, solid, "point")
lay(solid + 0.1, end("mong") - solid)
again = T("thu")
rain(again, T("xong") - 0.1)
for x in (-1.1, -0.7, -0.3, 0.1, 0.5, 0.9):
    flow([(x, -0.03, 0.0), (x + 0.03, -0.03, -0.2), (x - 0.03, -0.03, -DEEP), (x, -0.03, -DEEP - 0.35)], T("thu", "nước"), T("xong") - 0.1, 3, 0.7, 0.022)
sound("drain", T("thu", "nước"), -8)
look(me, T("thu", "gạch"), (0, 0.4, 0))

# ---------- khoe ----------
done = T("xong")
steps = 5
for i in range(steps):
    pose(me, done + i * 0.2, ("walk", "walk_2")[i % 2], 0.2)
key(me, "rotation_euler", me.rotation_euler.z, done - 0.04, index=2)
key(me, "rotation_euler", 1.4, done, index=2)
move(me, done, (0.0, 0.9, 0), steps * 0.2)
key(me, "rotation_euler", 1.4, done + steps * 0.2, index=2)
key(me, "rotation_euler", 0, done + steps * 0.2 + 0.2, index=2)
pose(me, done + steps * 0.2 + 0.05, "cheer")
for i, x in enumerate((-1.75, 1.75)):
    drop(potted((x, 1.5, 0), 0.24, "flower", seed=30 + i), T("xong", "vừa") + i * 0.12)
sound("tada", T("xong", "sân gạch"), -8)

# ---------- máy quay ----------
shot(0, (-0.3, 0.8, 0.1), 12.5, az=12, el=20)
shot(T("lat", "sân"), (-1.1, 0.8, 0.2), 8, az=-12, el=14)
shot(T("mua"), (-0.45, 0.6, -0.1), 10.6, az=10, el=20)
shot(sink, (-0.95, 0.5, 0.05), 7.6, az=-9, el=17)
shot(T("da"), (-0.4, 0.7, 0), 10.5, az=12, el=20)
shot(tamp, (0, 0.6, 0.15), 7, az=-10, el=16)
shot(solid, (0.1, 0.4, -0.25), 5.6, az=10, el=14)
shot(again, (-0.45, 0.6, -0.1), 10.6, az=10, el=20)
shot(T("thu", "gạch"), (-0.95, 0.5, 0.05), 7.6, az=-9, el=17)
shot(done, (0, 1.0, 0.2), 12.5, az=10, el=16)

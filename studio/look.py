"""Vẻ ngoài chung của mọi phim: ánh sáng, bầu trời, vật liệu, cách render. Con số nằm trong assets/look.json, cảnh không tự đặt."""
import math
from functools import cache

import bpy

from shared import LOOK


def rgba(colour):
    """#rrggbb sang màu tuyến tính mà Blender dùng."""
    c = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c), 1)


class Nodes:
    """Nối node ngắn gọn: n("TexNoise", Scale=5, Vector=ổ_cắm) trả về node; đầu vào là số hoặc ổ cắm của node khác."""

    def __init__(self, tree):
        self.tree = tree

    def __call__(self, kind, _set=None, **inputs):
        node = self.tree.nodes.new("ShaderNode" + kind)
        for name, value in (_set or {}).items():
            setattr(node, name, value)
        for name, value in inputs.items():
            self.plug(node.inputs[int(name[1:]) if name[0] == "_" else name.replace("_", " ")], value)
        return node

    def plug(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def ramp(self, fac, stops):
        node = self("ValToRGB", Fac=fac)
        e = node.color_ramp.elements
        while len(e) < len(stops):
            e.new(1)
        for item, (at, colour) in zip(e, stops):
            item.position, item.color = at, rgba(colour)
        return node.outputs["Color"]


def start(seconds):
    """Một cảnh trống đã có trời, nắng và cách render."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat.cache_clear()
    scene, v, light = bpy.context.scene, LOOK["video"], LOOK["light"]
    r = scene.render
    r.engine, r.fps, r.use_persistent_data = "BLENDER_EEVEE", v["fps"], True
    r.resolution_x, r.resolution_y = v["width"], v["height"]
    r.image_settings.file_format, r.image_settings.compression = "PNG", 15
    scene.frame_start, scene.frame_end = 1, round(seconds * v["fps"])
    scene.eevee.use_raytracing, scene.eevee.taa_render_samples = True, v["samples"]
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = light["exposure"]
    sky(scene, light)
    lamp = bpy.data.lights.new("sun", "SUN")
    lamp.energy, lamp.color, lamp.angle = light["sun_strength"], rgba(light["sun_color"])[:3], math.radians(light["sun_softness_deg"])
    sun = bpy.data.objects.new("sun", lamp)
    sun.rotation_euler = (math.radians(90 - light["sun_elevation_deg"]), 0, math.radians(light["sun_azimuth_deg"]))
    scene.collection.objects.link(sun)


def sky(scene, light):
    """Ảnh HDRI có sẵn trong Blender chiếu sáng và phản chiếu; máy quay thì thấy trời chuyển màu có mây."""
    scene.world = bpy.data.worlds.new("sky")
    n = Nodes(scene.world.node_tree)
    way = n("TexCoord").outputs["Generated"]
    turned = n("Mapping", Vector=way, Rotation=(0, 0, math.radians(light["hdri_turn_deg"]))).outputs[0]
    folder = bpy.utils.system_resource("DATAFILES", path="studiolights/world")
    lit = n("TexEnvironment", {"image": bpy.data.images.load(f"{folder}/{light['hdri']}")}, Vector=turned).outputs[0]
    z = n("SeparateXYZ", Vector=way).outputs["Z"]
    blue = n.ramp(z, [(0.0, light["horizon"]), (0.35, light["zenith"])])
    flat = n("Mapping", Vector=way, Scale=(1.6, 1.6, 6)).outputs[0]
    cloud = n("TexNoise", Vector=flat, Scale=1.8, Detail=9, Roughness=0.55).outputs[0]
    seen = n("Mix", {"data_type": "RGBA"}, _0=n.ramp(cloud, [(0.52, "#000000"), (0.75, "#c8c8c8")]), _6=blue, _7=(1, 1, 1, 1)).outputs[2]
    camera = n("LightPath").outputs["Is Camera Ray"]
    both = n("MixShader", _0=camera, _1=n("Background", Color=lit, Strength=light["hdri_strength"]).outputs[0], _2=n("Background", Color=seen).outputs[0])
    n.plug(next(x for x in scene.world.node_tree.nodes if x.type == "OUTPUT_WORLD").inputs[0], both.outputs[0])


@cache
def mat(name):
    """Vật liệu theo tên trong look.json; "soil" đổi màu theo độ sâu."""
    m = bpy.data.materials.new(name)
    n = Nodes(m.node_tree)
    skin = m.node_tree.nodes["Principled BSDF"]
    at = n("TexCoord").outputs["Object"]
    if name == "soil":
        colour, height, p = *soil(n, at), {"rough": 0.95, "bump": 0.9}
    else:
        p = LOOK["materials"][name]
        colour, height = PATTERNS[p.get("pattern", "noise")](n, at, p)
    n.plug(skin.inputs["Base Color"], colour)
    n.plug(skin.inputs["Roughness"], p["rough"])
    n.plug(skin.inputs["Metallic"], p.get("metal", 0))
    if p["bump"]:
        n.plug(skin.inputs["Normal"], n("Bump", Strength=p["bump"], Distance=0.03, Height=height).outputs[0])
    if "glow" in p:
        n.plug(skin.inputs["Emission Color"], colour)
        n.plug(skin.inputs["Emission Strength"], p["glow"])
    if "alpha" in p:
        n.plug(skin.inputs["Alpha"], p["alpha"])
        m.surface_render_method, m.use_transparency_overlap = "BLENDED", False
        m.use_backface_culling = True
    return m


def noise(n, at, p):
    fac = n("TexNoise", Vector=at, Scale=p["scale"], Detail=8).outputs[0]
    return n.ramp(fac, [(0.35, p["colors"][0]), (0.65, p["colors"][1])]), fac


def grain(n, at, p):
    """Thớ gỗ chạy dọc trục đứng của vật."""
    return noise(n, n("Mapping", Vector=at, Scale=(1, 1, 0.08)).outputs[0], p)


def wave(n, at, p):
    """Gờ chạy theo chiều dốc, như ngói lợp."""
    fac = n("TexWave", {"bands_direction": "X"}, Vector=at, Scale=p["scale"], Distortion=0.3).outputs[1]
    return n.ramp(fac, [(0, p["colors"][0]), (0.8, p["colors"][1])]), fac


def courses(n, at, p, upright, shift):
    """Hàng gạch: tường tính theo chiều cao, nền tính theo mặt phẳng ngang."""
    x = n("SeparateXYZ", Vector=at).outputs
    along = n("Math", {"operation": "ADD"}, _0=x[0], _1=x[1]).outputs[0] if upright else x[0]
    flat = n("CombineXYZ", X=along, Y=x[2] if upright else x[1]).outputs[0]
    w, h = p["size"]
    t = n("TexBrick", {"offset": shift}, Vector=flat, Scale=1, Brick_Width=w, Row_Height=h, Mortar_Size=0.006, Mortar_Smooth=0.3,
          Color1=rgba(p["colors"][0]), Color2=rgba(p["colors"][1]), Mortar=rgba(p["joint"]))
    return t.outputs["Color"], n("Math", {"operation": "SUBTRACT"}, _0=1.0, _1=t.outputs[1]).outputs[0]


PATTERNS = {"noise": noise, "grain": grain, "wave": wave, "brick": lambda n, at, p: courses(n, at, p, True, 0.5),
            "tile": lambda n, at, p: courses(n, at, p, False, 0)}


def soil(n, at):
    """Các lớp đất theo độ sâu, ranh giới gợn, lẫn sỏi nhỏ."""
    layers = LOOK["soil"]
    low = layers[0][0]
    rough = n("TexNoise", Vector=at, Scale=7, Detail=10, Roughness=0.65).outputs[0]
    wavy = n("TexNoise", Vector=at, Scale=0.9, Detail=3).outputs[0]
    z = n("SeparateXYZ", Vector=at).outputs["Z"]
    waved = n("Math", {"operation": "MULTIPLY_ADD"}, _0=n("Math", {"operation": "SUBTRACT"}, _0=wavy, _1=0.5).outputs[0],
              _1=n("Math", {"operation": "MULTIPLY"}, _0=z, _1=-0.6).outputs[0], _2=z).outputs[0]      # mặt đất phẳng, càng sâu càng gợn
    fac = n("MapRange", Value=waved, From_Min=low, From_Max=0.0).outputs[0]
    base = n.ramp(fac, [(1 - z_ / low, c) for z_, c in layers])
    shade = n.ramp(rough, [(0.3, "#8c8c8c"), (0.7, "#ffffff")])
    return n("Mix", {"data_type": "RGBA", "blend_type": "MULTIPLY"}, _0=1.0, _6=base, _7=shade).outputs[2], rough

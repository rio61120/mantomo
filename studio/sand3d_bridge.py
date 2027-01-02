"""Sand3d-backed structural primitives for Mantomo scenes.

Sand3d stays behind this small bridge so scenes keep one coordinate convention
and still have a legacy fallback on machines where the optional package is not
installed yet.
"""
from types import SimpleNamespace

from look import mat
from shapes import box as legacy_box

try:
    import sand3d as _s3d
except Exception as exc:  # pragma: no cover - optional dependency
    _s3d = None
    _IMPORT_ERROR = str(exc)
else:
    _IMPORT_ERROR = ""


def available():
    """Whether the Blender Python running this scene can import Sand3d."""
    return _s3d is not None


def status():
    """Short diagnostic used by setup and render logs."""
    return "sand3d 1.8+" if available() else f"fallback ({_IMPORT_ERROR or 'not installed'})"


def _material(o, name):
    if name and hasattr(o.data, "materials"):
        o.data.materials.clear()
        o.data.materials.append(mat(name))


def sand_box(name, size, at, material=None, edge=0.0):
    """Create a deterministic box whose *at* is its centre, in Mantomo metres."""
    if not available():
        o = legacy_box(size, at, material, edge=edge)
        o.name = name
        return o

    _s3d.units("m")
    w, d, h = (float(v) for v in size)
    o = _s3d.box(name, w, d, h)
    _s3d.at(o, x=float(at[0]), y=float(at[1]), z=float(at[2]) - h / 2)
    if edge:
        o = _s3d.fillet(o, float(edge))
    _material(o, material)
    o.name = name
    o["mantomo_backend"] = "sand3d"
    return o


def structural_slice(
    name="S3D structural slice",
    *,
    at=(0.0, 0.0, 0.0),
    wall=(0.78, 0.86, 2.56),
    foundation=(0.84, 0.84, 0.13),
    soil=(1.14, 0.94, 0.58),
    materials=("brick", "concrete", "dark_earth"),
    edges=(0.005, 0.006, 0.003),
):
    """Build a wall, footing, and continuous soil with one shared ground plane.

    ``at`` is the wall's bottom centre.  The wall bottom, foundation top, and
    soil top all meet at that z plane, preventing floating cutaway structures.
    """
    x, y, z = (float(v) for v in at)
    ww, wd, wh = (float(v) for v in wall)
    fw, fd, fh = (float(v) for v in foundation)
    sw, sd, sh = (float(v) for v in soil)
    wall_o = sand_box(f"{name} wall", (ww, wd, wh), (x, y, z + wh / 2), materials[0], edges[0])
    foundation_o = sand_box(f"{name} foundation", (fw, fd, fh), (x, y, z - fh / 2), materials[1], edges[1])
    soil_o = sand_box(f"{name} soil", (sw, sd, sh), (x, y, z - sh / 2), materials[2], edges[2])
    for role, obj in (("wall", wall_o), ("foundation", foundation_o), ("soil", soil_o)):
        obj["mantomo_structural_role"] = role
        obj["mantomo_ground_z"] = z
    return SimpleNamespace(wall=wall_o, foundation=foundation_o, soil=soil_o, ground_z=z)

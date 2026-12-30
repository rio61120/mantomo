"""Blender chạy file này: blender -b --factory-startup -P studio/build.py -- PHIM RA CHẾ_ĐỘ (stills | render) GIÂY (dựng tới đâu).
Dựng scene.py của phim theo mốc giọng đọc, rồi xuất khung hình, danh sách cảnh quay và tiếng động vào thư mục RA."""
import json
import runpy
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy

import look
import stage

# NHÁP: DRAFT = {"percent": 34, "samples": 8}


def main(film, out, mode, seconds):
    stage.begin(film / "voice" / "timing.json")
    look.dress(film)
    look.start(stage.timing["seconds"])
    runpy.run_path(str(film / "scene.py"))
    scene = bpy.context.scene
    scene.frame_end = round(seconds * stage.FPS)
    notes = [(0, note) for note in look.clashes(film)] + stage.film_shots()
    # NHÁP: if mode == "draft":
    # NHÁP:     scene.render.resolution_percentage, scene.eevee.taa_render_samples = DRAFT["percent"], DRAFT["samples"]
    out.mkdir(parents=True, exist_ok=True)
    stills = [round(a + (b - a) * 0.7) for a, b in (s["frames"] for s in stage.shots)]
    (out / "film.json").write_text(json.dumps({"sounds": stage.sounds, "hushes": stage.hushes, "stills": stills}), encoding="utf-8")
    for t, note in notes:
        if t < seconds:
            print("LƯU Ý", note)
    scene.render.filepath = str(out / "####")
    if mode == "stills":
        for f in stills:
            scene.frame_set(f)
            scene.render.filepath = str(out / f"{f:04d}")
            bpy.ops.render.render(write_still=True)
        return
    scene.render.use_overwrite = False      # dừng giữa chừng thì chạy tiếp được
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    try:
        main(Path(a[0]), Path(a[1]), a[2], float(a[3]))
    except Exception:
        traceback.print_exc()
        sys.exit(1)

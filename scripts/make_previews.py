"""Render every model in models/ to previews/*.png (needs: pip install pyvista)."""
import sys
from concurrent.futures import ProcessPoolExecutor
from math import radians
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "projects")]

# preview name: list of (stl, colour, offset, rotation about X, rotation about Z)
BLUE, ORANGE, WHITE, DARK, TEAL = "#3B82C4", "#F59E0B", "#F1F5F9", "#334155", "#0F9D8A"
SCENES = {
    "p01": [("p01_calibration_cube", BLUE)], "p02": [("p02_nameplate", BLUE)],
    "p03": [("p03_keychain", ORANGE)], "p04": [("p04_cable_organizer", TEAL)],
    "p05": [("p05_phone_stand", BLUE, (0, 0, 0), 90)], "p06": [("p06_storage_tray", TEAL)],
    "p07": [("p07_enclosure_base", BLUE), ("p07_enclosure_lid", ORANGE, (0, -68, 0))],
    "p08": [("p08_cardputer_stand", TEAL)],
    "p09": [("p09_bracket_wall", BLUE), ("p09_bracket_arm", ORANGE, (85, 0, 0))],
    "p10": [("p10_sign_base", "#1E3A5F"), ("p10_sign_border", "#F97316"), ("p10_sign_text", WHITE)],
    "p11": [("p11_bin_2x1", TEAL)], "p12": [("p12_gridfinity_bin", BLUE)],
    "p13": [("p13_tool_holder", ORANGE)],
    "p14": [("p14_gear_24t", BLUE), ("p14_gear_12t", ORANGE, (44, 0, 0))],
    "p15": [("p15_jar", BLUE), ("p15_lid", ORANGE, (66, 0, 0))],
    "p16": [("p16_vented_base", TEAL), ("p16_vented_lid", ORANGE, (0, -85, 0))],
    "p17": [("p17_art_base", "#111827"), ("p17_art_deep", "#0F766E"),
            ("p17_art_bright", "#F59E0B"), ("p17_art_light", "#F8FAFC")],
    "p18": [("p18_cardputer_case", TEAL)],
    "p19": [("p19_hinged_base", BLUE), ("p19_hinged_lid", ORANGE, (0, -70, 0))],
    "p20": [("p20_snap_base", BLUE), ("p20_snap_lid", ORANGE, (0, -56, 0))],
    "p21": [("p21_rack_module", TEAL)], "p22": [("p22_twisted_sculpture", ORANGE)],
    "p23": [("p23_replacement_knob", BLUE)],
    "p24": [("p24_base", DARK), ("p24_gear_big", BLUE, (0, 0, 5.3)),
            ("p24_gear_small", ORANGE, (45.2, 0, 5.3), 0, 195)],
    "p25": [("p25_qr_plate", WHITE), ("p25_qr_code", "#111111")],
}


def render(item):
    import pyvista as pv
    import trimesh
    from PIL import Image, ImageChops
    name, parts = item
    p = pv.Plotter(off_screen=True, window_size=(1100, 820), lighting="three lights")
    p.set_background("white")
    for part in parts:
        stl, colour, offset, rot, spin = (*part, *((0, 0, 0), 0, 0)[len(part) - 2:])
        m = trimesh.load(ROOT / "models" / f"{stl}.stl", force="mesh")
        for angle, axis in ((rot, (1, 0, 0)), (spin, (0, 0, 1))):
            m.apply_transform(trimesh.transformations.rotation_matrix(radians(angle), axis))
        m.apply_translation(offset)
        mesh = pv.wrap(m)
        p.add_mesh(mesh, color=colour, smooth_shading=False, ambient=0.25, diffuse=0.75, specular=.1)
        p.add_mesh(mesh.extract_feature_edges(35), color="#0B1220", line_width=1.4)
    p.camera_position = [(1.1, -1.7, 1.25), (0, 0, 0), (0, 0, 1)]
    p.enable_anti_aliasing("ssaa")
    p.reset_camera()
    p.camera.zoom(0.95)
    image = Image.fromarray(p.screenshot(return_img=True))
    blank = Image.new("RGB", image.size, "white")
    left, top, right, bottom = ImageChops.difference(image, blank).getbbox()   # trim margins
    image.crop((left - 12, top - 12, right + 12, bottom + 12)).save(
        ROOT / "previews" / f"{name}.png", optimize=True)
    return name


if __name__ == "__main__":
    wanted = {k: v for k, v in SCENES.items() if len(sys.argv) == 1 or k in sys.argv[1:]}
    (ROOT / "previews").mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        for done in pool.map(render, wanted.items()):
            print("rendered", done)

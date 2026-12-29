"""
Minimal runnable example demonstrating `stylized_engine.py` (Mario Kart World x Zelda OoT Switch 2).
Creates one charming Riviera flower-shop cottage and renders a preview PNG!

Run:
  blender --background --python p2play-open-assets/skill/p2play-stylized-blender/scripts/example_create_asset.py
"""
import os
import sys
import bpy
from mathutils import Matrix

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, THIS_DIR)

from stylized_engine import (
    AssetMesh,
    add_arched_door,
    add_awning,
    add_banner,
    add_barrel,
    add_botanical_cluster,
    add_camera,
    add_corbels,
    add_ground,
    add_half_timbering,
    add_hanging_lantern,
    add_palm_tree,
    add_plinth_and_quoins,
    add_shingled_curved_roof,
    add_turret,
    add_window,
    build_master_palette,
    render_to,
    setup_biome_studio,
)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_biome_studio("azur", samples=24, res_x=1280, res_y=720)
    pal = build_master_palette()
    add_ground(pal, "cobble", size=80.0, z=0.0)

    col = bpy.data.collections.new("Example_RivieraFlowerShop")
    bpy.context.scene.collection.children.link(col)
    ab = AssetMesh("RivieraFlowerShop", pal, col, seed=42)
    wm = Matrix.Identity(4)

    # Ground floor + stone plinth + door + glowing shop window
    ab.box("pl_peach", wm, (0, 0, 1.6), (7.6, 6.2, 3.2), bevel=0.07, taper_bot=1.04)
    add_plinth_and_quoins(ab, wm, 7.6, 6.2, 1.45)
    add_arched_door(ab, wm, (-1.5, -3.1, 0.0), w=1.75, h=2.55)
    add_window(ab, wm, (1.8, -3.1, 1.95), shutter_mk="sh_teal", flowers=True)
    add_awning(ab, wm, (-1.2, -3.15, 2.7), w=4.2, proj=1.65, drop=0.72, stripe_mk="stripe_azure")

    # Cantilevered jettied upper floor with half-timbering & balcony
    add_corbels(ab, wm, 7.6, 6.2, 3.2)
    ab.box("pl_cream", wm, (0, 0, 4.58), (8.2, 6.8, 2.75), bevel=0.06, taper_top=1.03)
    add_half_timbering(ab, wm, 8.2, 6.8, 3.2, 2.75, diag=True)
    for wx in (-2.0, 2.0):
        add_window(ab, wm, (wx, -3.46, 4.65), shutter_mk="sh_teal", balcony=(wx > 0), flowers=True)

    # Curved 3D-shingled roof + side turret + props
    add_shingled_curved_roof(ab, wm, 8.2, 6.8, 5.95, rise=3.0, overhang=0.95, roof_mk="rf_terracotta", with_shingles=True)
    add_turret(ab, wm, (-3.8, -2.9, 0.0), radius=1.25, z0=0.0, h=7.4, wall_mk="stone_light", roof_mk="rf_azure")
    add_hanging_lantern(ab, wm, (3.4, -3.18, 2.8))
    add_banner(ab, wm, (3.9, -3.55, 0.6), banner_mk="banner_royal", h=3.2)
    add_barrel(ab, wm, (4.3, -2.2, 0.0), 0.9)
    add_botanical_cluster(ab, "leaf", ("fl_pink", "fl_gold", "fl_purple"), wm, (-2.8, -3.8, 0.15), radius=0.95)
    add_palm_tree(ab, wm, (6.4, -1.2, 0.0), h=6.8, lean=1.2)
    ab.finish()

    out_png = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(THIS_DIR)))), "v2", "renders", "_skill_example_preview.png")
    # Save example preview cleanly inside /tmp if called standalone
    if not os.path.isdir(os.path.dirname(out_png)):
        out_png = "/tmp/p2play_skill_example.png"
    render_to(add_camera("CamEx", (1.2, -20.5, 5.6), (0.2, 0.0, 4.8), lens=32.0), out_png)


if __name__ == "__main__":
    main()

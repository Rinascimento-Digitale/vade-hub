"""Solid 3D CAD model of Vade Hub (open charging cradle, lid, and loaded 4-wearable assembly).

Exports:
- hub-A.step:                   full assembly with lower cradle, contiguous L-PCB, battery, and all 4 wearables
- print-hub-cradle-A.stl:       3D-printable sculpted lower cradle with lens bay, 2 clip wells, ring post, USB-C & nano-SIM slots
- print-hub-lid-A.stl:          3D-printable clamshell lid
- print-hub-loaded-A.stl:       high-res loaded dock STL
- preview-hub-loaded-A.stl:     watertight coarse-tessellated preview mesh for view.html & vade-site
- preview-hub-cradle-A.stl:     watertight coarse-tessellated cradle mesh for view.html
"""
from build123d import (
    Axis,
    Box,
    Compound,
    Cylinder,
    Ellipse,
    Pos,
    Rot,
    Sphere,
    Torus,
    export_step,
    export_stl,
    extrude,
    fillet,
)

from . import stack as S
from .params import ADOPTED, ENVELOPES


def _rounded_pebble(w: float, d: float, h: float, r_xy: float, r_edge: float):
    b = Box(w, d, h)
    b = fillet(b.edges().filter_by(Axis.Z), r_xy)
    b = fillet(b.edges(), r_edge)
    return b


def build_hub(key: str = ADOPTED):
    """Return (full_step_compound, printable_cradle, printable_lid, loaded_preview_mesh)."""
    env = ENVELOPES[key]

    base_h = env.case_z - 4.0   # 20.5 mm (Z in [-12.25, +8.25])
    lid_h = 4.0                 # 4.0 mm  (Z in [+8.25, +12.25])

    base_raw = Pos(0, 0, -2.0) * _rounded_pebble(env.case_x, env.case_y, base_h, env.corner_r, 2.4)
    top_trim = Pos(0, 0, 8.25 + 5.0) * Box(env.case_x + 4, env.case_y + 4, 10.0)
    cradle = base_raw - top_trim
    deck_z = 8.25

    # 1. Rear Upper Bay cutout for Vade lens (106.0 x 39.5 mm)
    # Centered at Y = +16.85 -> spans Y in [-2.90, +36.60] (2.40 mm rear outer wall)
    lens_cy = env.case_y / 2 - env.wall_xy - env.lens_slot_y / 2 - 0.6
    lens_cut_depth = 6.8
    lens_cut = Pos(0, lens_cy, deck_z - lens_cut_depth / 2 + 0.1) * fillet(
        Box(env.lens_slot_x, env.lens_slot_y, lens_cut_depth + 0.2).edges().filter_by(Axis.Z),
        8.0,
    )
    cradle = cradle - lens_cut

    # 2. Front Left & Right deep wells for Manent clip (29.0 x 23.5 mm)
    # Centered at Y = -20.85 -> ring well (Ø31.5) spans Y in [-36.60, -5.10], leaving a solid
    # 2.20 mm structural dividing wall between ring_well (-5.10) and lens_cut (-2.90)!
    front_cy = -env.case_y / 2 + env.wall_xy + env.ring_well_d / 2 + 0.6
    clip_depth = 18.4
    for side in (-1, 1):
        well = Pos(side * env.clip_center_x, front_cy, deck_z - clip_depth / 2 + 0.1) * fillet(
            Box(env.clip_well_x, env.clip_well_y, clip_depth + 0.2).edges().filter_by(Axis.Z),
            7.5,
        )
        cradle = cradle - well

    # 3. Front Center well + Ø17.63 mm US 8 core magnetic post for Manent ring
    ring_depth = 9.7
    ring_well = Pos(0, front_cy, deck_z - ring_depth / 2 + 0.1) * Cylinder(env.ring_well_d / 2, ring_depth + 0.2)
    cradle = cradle - ring_well
    post_floor_z = deck_z - ring_depth
    ring_post = Pos(0, front_cy, post_floor_z + env.ring_post_h / 2) * Cylinder(env.ring_post_d_core / 2, env.ring_post_h)
    cradle = cradle + ring_post

    # 4. Exterior front-edge cutouts under the ring post: USB-C receptacle + push-push nano-SIM slot
    usbc_cut = Pos(+9.5, -env.case_y / 2, -6.4) * Box(9.4, 4.5, 3.5)
    sim_cut = Pos(-8.0, -env.case_y / 2, -8.8) * Box(13.6, 4.5, 1.8)
    cradle = cradle - usbc_cut - sim_cut
    cradle.label = f"vade_hub_cradle_{key}"

    # Clamshell lid
    lid_outer = Pos(0, 0, deck_z + lid_h / 2) * _rounded_pebble(env.case_x, env.case_y, lid_h, env.corner_r, 1.6)
    lid_recess = Pos(0, 0, deck_z + 1.0) * fillet(
        Box(env.case_x - 2 * env.wall_xy - 1.2, env.case_y - 2 * env.wall_xy - 1.2, 2.2).edges().filter_by(Axis.Z),
        10.0,
    )
    lid = lid_outer - lid_recess
    lid.label = f"vade_hub_lid_{key}"

    # Docked wearables
    lens_z = deck_z - lens_cut_depth + 3.8
    lens_l = Pos(-27.2, lens_cy - 1.0, lens_z) * extrude(Ellipse(21.5, 16.5), amount=0.9, both=True)
    lens_r = Pos(+27.2, lens_cy - 1.0, lens_z) * extrude(Ellipse(21.5, 16.5), amount=0.9, both=True)
    pod_l = Pos(-25.0, lens_cy + 14.5, lens_z) * fillet(Box(28.0, 8.0, 7.2).edges(), 2.4)
    pod_r = Pos(+25.0, lens_cy + 14.5, lens_z) * fillet(Box(28.0, 8.0, 7.2).edges(), 2.4)
    bridge = Pos(0, lens_cy + 8.0, lens_z) * Box(18.0, 3.2, 3.2)
    docked_lens = lens_l + lens_r + pod_l + pod_r + bridge
    docked_lens.label = "docked_vade_lens"

    ring_z = post_floor_z + 4.2
    docked_ring = Pos(0, front_cy, ring_z) * (Cylinder(12.8, 8.0) - Cylinder(9.9, 8.4))
    docked_ring.label = "docked_manent_ring"

    clip_z = deck_z - clip_depth + 10.2
    clips = []
    for side, tag in ((-1, "L"), (+1, "R")):
        cx = side * env.clip_center_x
        bean = Pos(cx - side * 5.8, front_cy, clip_z) * fillet(Box(9.0, 14.0, 18.8).edges(), 3.4)
        ball = Pos(cx + side * 6.8, front_cy, clip_z - 1.5) * Sphere(6.1)
        arch = Pos(cx + side * 0.5, front_cy + 6.5, clip_z + 2.5) * Rot(0, 90, 0) * Torus(6.2, 1.4)
        bud = bean + ball + arch
        bud.label = f"docked_manent_clip_{tag}"
        clips.append(bud)

    # Internal battery (X in [-52.5, +3.5]) & contiguous L-shaped 4-layer PCB (rear X in [+5.5, +50.5] + neck + front X in [-16, +16])
    # Clear 2.0 mm gap between battery right edge (+3.5) and rear PCB left edge (+5.5)!
    pcb_z = -12.25 + env.floor_z + env.pcb_bottom_standoff + env.pcb_t / 2   # -8.15 mm
    bat = Pos(-24.5, lens_cy, -5.2) * Box(56.0, 36.0, 6.8)
    bat.label = "cell_3500mAh"

    pcb_rear = Pos(+28.0, lens_cy, pcb_z) * Box(env.pcb_rear_x, env.pcb_rear_y, env.pcb_t)
    pcb_front = Pos(0.0, front_cy + 1.0, pcb_z) * Box(env.pcb_front_x, env.pcb_front_y, env.pcb_t)
    pcb_neck = Pos(+10.5, -4.0, pcb_z) * Box(11.0, 8.0, env.pcb_t)
    pcb = pcb_rear + pcb_front + pcb_neck
    pcb.label = "main_pcb_4layer"

    loaded_preview = cradle + docked_lens + docked_ring + clips[0] + clips[1]
    loaded_preview.label = f"vade_hub_loaded_{key}"

    asm = Compound(
        label=f"vade-hub-{key}",
        children=[cradle, lid, bat, pcb, docked_lens, docked_ring, clips[0], clips[1]],
    )
    return asm, cradle, lid, loaded_preview


if __name__ == "__main__":
    out = S.ROOT / "mechanical" / "out"
    out.mkdir(parents=True, exist_ok=True)
    asm, cradle, lid, loaded = build_hub(ADOPTED)
    export_step(asm, str(out / f"hub-{ADOPTED}.step"))
    export_stl(cradle, str(out / f"print-hub-cradle-{ADOPTED}.stl"))
    export_stl(lid, str(out / f"print-hub-lid-{ADOPTED}.stl"))
    export_stl(loaded, str(out / f"print-hub-loaded-{ADOPTED}.stl"))
    bb = asm.bounding_box().size
    print(f"hub-{ADOPTED}.step + STLs written: closed envelope {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} mm")

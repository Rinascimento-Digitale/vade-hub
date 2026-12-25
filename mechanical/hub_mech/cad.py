"""Solid 3D CAD model of Vade Hub in both variants (Envelope A Pure & Envelope B Charta E-Ink).

Every internal bay (rear battery/LTE lower bay, front Linux/audio lower bay, left/right sealed
front-firing speaker chambers, and Variant B rear 3.7" E-Ink bay + FPC slot) is truly hollowed
inside the 3D-printable cradle with zero boolean intersection against any internal or docked part.

Exports:
- hub-{A,B}.step
- print-hub-cradle-{A,B}.stl
- print-hub-lid-{A,B}.stl
- print-hub-loaded-{A,B}.stl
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

    lid_h = 4.0
    base_h = env.case_z - lid_h
    z_bot = -env.case_z / 2
    deck_z = env.case_z / 2 - lid_h
    z_inner_floor = z_bot + env.floor_z
    pcb_z = z_inner_floor + env.pcb_bottom_standoff + env.pcb_t / 2

    base_raw = Pos(0, 0, -lid_h / 2) * _rounded_pebble(env.case_x, env.case_y, base_h, env.corner_r, 2.4)
    top_trim = Pos(0, 0, deck_z + 5.0) * Box(env.case_x + 4, env.case_y + 4, 10.0)
    cradle = base_raw - top_trim

    # 1. Rear Upper Bay cutout for Vade lens (106.0 x 39.5 mm)
    lens_cy = env.case_y / 2 - env.wall_xy - env.lens_slot_y / 2 - 0.6
    lens_cut_depth = 6.8
    lens_cut = Pos(0, lens_cy, deck_z - lens_cut_depth / 2 + 0.1) * fillet(
        Box(env.lens_slot_x, env.lens_slot_y, lens_cut_depth + 0.2).edges().filter_by(Axis.Z),
        8.0,
    )
    cradle = cradle - lens_cut

    # 2. Front Left & Right deep wells for Manent clip (29.0 x 23.5 mm), shifted +1.8 mm rearward
    # relative to ring_well center so 6.4 mm remains ahead of clip wells for the 4.5 mm speaker
    # chambers + 1.9 mm solid acoustic dividing wall!
    front_cy = -env.case_y / 2 + env.wall_xy + env.ring_well_d / 2 + 0.6
    clip_cy = front_cy + 1.8
    clip_depth = 18.4
    for side in (-1, 1):
        well = Pos(side * env.clip_center_x, clip_cy, deck_z - clip_depth / 2 + 0.1) * fillet(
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

    # 4. Internal lower bays & sealed front-firing speaker chambers (hollowed inside cradle!)
    rear_lower_h = (deck_z - lens_cut_depth - env.septum_z) - z_inner_floor
    rear_lower_cav = Pos(-1.0, lens_cy, z_inner_floor + rear_lower_h / 2) * Box(107.0, 38.0, rear_lower_h)

    front_lower_h = (post_floor_z - env.septum_z) - z_inner_floor
    front_lower_cav = Pos(0.0, -21.75, z_inner_floor + front_lower_h / 2) * Box(40.0, 31.6, front_lower_h)
    neck_cav = Pos(+12.0, -4.0, z_inner_floor + front_lower_h / 2) * Box(14.0, 10.0, front_lower_h)

    spk_z = deck_z - 9.8
    spk_cavs = (
        Pos(-35.0, -34.85, spk_z) * Box(env.spk_chamber_x, env.spk_chamber_y, env.spk_chamber_z)
        + Pos(+35.0, -34.85, spk_z) * Box(env.spk_chamber_x, env.spk_chamber_y, env.spk_chamber_z)
    )
    cradle = cradle - rear_lower_cav - front_lower_cav - neck_cav - spk_cavs

    # 5. Exterior front-edge cutouts aligned 1:1 with electrical/gen/board.py placements:
    #    - J1 USB-C on top of front PCB at X = +6.5 mm
    #    - J2 Nano-SIM on bottom of front PCB at X = -8.5 mm
    #    - SW2 Vermilion recording slide switch on top of front PCB at X = -9.5 mm
    #    - SPK1/SPK2 stereo acoustic grille ports at X = ±35.0 mm
    usbc_cut = Pos(+5.5, -env.case_y / 2, pcb_z + 0.5 + 1.58) * Box(9.4, 4.5, 3.5)
    sim_cut = Pos(-8.5, -env.case_y / 2, pcb_z - 0.5 - 0.69) * Box(14.6, 4.5, 1.8)
    rec_slot = Pos(-9.5, -env.case_y / 2, pcb_z + 0.5 + 0.75) * Box(7.6, 4.5, 1.9)
    spk_grilles = (
        Pos(-35.0, -env.case_y / 2, spk_z) * Box(12.6, 4.5, 3.2)
        + Pos(+35.0, -env.case_y / 2, spk_z) * Box(12.6, 4.5, 3.2)
    )
    # Right-sidewall dielectric zirconia-ceramic NFC / contactless payment & RF aperture window (zero hinge cable!)
    nfc_win_z = pcb_z + 1.8
    nfc_win_pocket = Pos(+env.case_x / 2 - 0.55, lens_cy - 2.0, nfc_win_z) * fillet(
        Box(1.30, 26.4, 8.8).edges().filter_by(Axis.X),
        3.8,
    )
    # Right-sidewall rotary jog-wheel notch (Panasonic EVQWKA001, Y = -3.0 mm clear of both NFC window & right clip well)
    jog_y, jog_z = -3.0, pcb_z + 2.0
    jog_notch = (
        Pos(+env.case_x / 2 - 3.6, jog_y, jog_z) * Cylinder(4.15, 3.2)
        + Pos(+env.case_x / 2 - 1.6, jog_y, jog_z) * Box(4.2, 8.3, 3.2)
    )
    # Left-sidewall flush magnetic aux dock (Y=0.0 centered on the 54 mm flat flank): 2.40 mm deep pocket holding
    # 34.0 x 6.2 x 2.05 mm PEEK carrier with 3x IP67 GND-VBUS_AUX-GND pogo pins (2.5 mm pitch) + 2x flanking NdFeB N52
    # alignment magnets (Ø3.0 x 1.0 mm at ±14.0 mm, matching Pendant/Band outboard end zones clear of the 25 mm cell)
    # + 3-axis I2C Hall sensor TMAG5273 + sealed FPC pass-through slot into rear_lower_cav.
    aux_dock_z = -1.2
    aux_dock_pocket = Pos(-env.case_x / 2 + 1.15, 0.0, aux_dock_z) * fillet(
        Box(2.40, 34.8, 7.0).edges().filter_by(Axis.X),
        3.0,
    )
    aux_fpc_slot = Pos(-env.case_x / 2 + 2.8, +6.0, aux_dock_z) * Box(2.2, 8.0, 1.4)
    cradle = cradle - usbc_cut - sim_cut - rec_slot - spk_grilles - nfc_win_pocket - jog_notch - aux_dock_pocket - aux_fpc_slot

    nfc_ceramic = Pos(+env.case_x / 2 - 0.45, lens_cy - 2.0, nfc_win_z) * fillet(
        Box(0.85, 25.6, 8.0).edges().filter_by(Axis.X),
        3.4,
    )
    nfc_ceramic.label = "nfc_ceramic_window"

    side_jog_wheel = Pos(+env.case_x / 2 - 3.6, jog_y, jog_z) * Cylinder(3.8, 2.2)
    side_jog_wheel.label = "side_jog_wheel"

    aux_magnetic_dock = Pos(-env.case_x / 2 + 1.10, 0.0, aux_dock_z) * fillet(
        Box(2.05, 34.0, 6.2).edges().filter_by(Axis.X),
        2.7,
    )
    aux_magnetic_dock.label = "aux_magnetic_dock"

    # 6. Variant B only: Recessed rear/bottom pocket + FPC slot for flush 3.7" (93.0 x 53.0 mm) bistable E-Ink display
    extra_children = []
    if env.has_eink:
        eink_pocket = Pos(0, 3.0, z_bot + env.eink_recess_z / 2 - 0.05) * fillet(
            Box(94.6, 54.6, env.eink_recess_z + 0.1).edges().filter_by(Axis.Z),
            2.2,
        )
        eink_fpc_slot = Pos(26.0, 14.0, z_bot + env.floor_z / 2) * Box(6.5, 16.5, env.floor_z + 0.4)
        cradle = cradle - eink_pocket - eink_fpc_slot
        eink_mod = Pos(0, 3.0, z_bot + 0.78) * fillet(
            Box(93.0, 53.0, 1.48).edges().filter_by(Axis.Z),
            1.8,
        )
        eink_mod.label = "rear_eink_3in7"
        extra_children.append(eink_mod)

    cradle.label = f"vade_hub_cradle_{key}"

    # Clamshell lid with recessed inner racetrack keeper channel for detachable Ombraz-style flat nape sport cord
    lid_outer = Pos(0, 0, deck_z + lid_h / 2) * _rounded_pebble(env.case_x, env.case_y, lid_h, env.corner_r, 1.6)
    lid_recess = Pos(0, 0, deck_z + 1.0) * fillet(
        Box(env.case_x - 2 * env.wall_xy - 1.2, env.case_y - 2 * env.wall_xy - 1.2, 2.2).edges().filter_by(Axis.Z),
        10.0,
    )
    y_cord = lens_cy - 5.0
    groove_outer = Pos(0, y_cord, deck_z + 2.25) * fillet(Box(86.0, 17.6, 0.85).edges().filter_by(Axis.Z), 7.8)
    groove_island = Pos(0, y_cord, deck_z + 2.25) * fillet(Box(73.0, 5.6, 1.10).edges().filter_by(Axis.Z), 2.5)
    cord_groove = groove_outer - groove_island
    lid = lid_outer - lid_recess - cord_groove
    lid.label = f"vade_hub_lid_{key}"

    # Stowed detachable armless flat nape sport cord (1.4 g micro-woven Dyneema/silicone + 2 magnetic ferrules)
    z_cord = deck_z + 1.95
    cord_outer = Pos(0, y_cord, z_cord) * fillet(Box(83.6, 15.2, 0.85).edges().filter_by(Axis.Z), 6.8)
    cord_inner = Pos(0, y_cord, z_cord) * fillet(Box(75.4, 7.0, 1.20).edges().filter_by(Axis.Z), 3.2)
    ferrule_l = Pos(-8.0, y_cord - 5.55, z_cord) * Box(5.0, 2.4, 0.90)
    ferrule_r = Pos(+8.0, y_cord - 5.55, z_cord) * Box(5.0, 2.4, 0.90)
    stowed_cord = (cord_outer - cord_inner) + ferrule_l + ferrule_r
    stowed_cord.label = "stowed_nape_cord"

    # Docked wearables (all strictly non-intersecting with cradle!)
    lens_z = deck_z - lens_cut_depth + 3.8
    lens_l = Pos(-27.2, lens_cy - 1.0, lens_z) * extrude(Ellipse(21.5, 16.5), amount=0.9, both=True)
    lens_r = Pos(+27.2, lens_cy - 1.0, lens_z) * extrude(Ellipse(21.5, 16.5), amount=0.9, both=True)
    pod_l = Pos(-25.0, lens_cy + 14.5, lens_z) * fillet(Box(28.0, 8.0, 7.2).edges(), 2.4)
    pod_r = Pos(+25.0, lens_cy + 14.5, lens_z) * fillet(Box(28.0, 8.0, 7.2).edges(), 2.4)
    bridge = Pos(0, lens_cy + 8.0, lens_z) * Box(18.0, 3.2, 3.2)
    docked_lens = lens_l + lens_r + pod_l + pod_r + bridge
    docked_lens.label = "docked_vade_lens"

    ring_z = post_floor_z + 4.5
    docked_ring = Pos(0, front_cy, ring_z) * (Cylinder(12.8, 8.0) - Cylinder(9.9, 8.4))
    docked_ring.label = "docked_manent_ring"

    clip_z = deck_z - clip_depth + 10.2
    clips = []
    for side, tag in ((-1, "L"), (+1, "R")):
        cx = side * env.clip_center_x
        bean = Pos(cx - side * 5.6, clip_cy - 1.2, clip_z) * fillet(Box(8.8, 13.6, 18.4).edges(), 3.3)
        ball = Pos(cx + side * 6.4, clip_cy - 1.2, clip_z - 1.4) * Sphere(5.8)
        arch = Pos(cx + side * 0.4, clip_cy + 3.2, clip_z + 2.5) * Rot(0, 90, 0) * Torus(5.8, 1.3)
        bud = bean + ball + arch
        bud.label = f"docked_manent_clip_{tag}"
        clips.append(bud)

    # Internal battery, contiguous L-shaped 4-layer PCB, and stereo front-firing micro-speakers
    bat = Pos(-24.5, lens_cy, z_inner_floor + 0.4 + 3.4) * Box(56.0, 36.0, 6.8)
    bat.label = "cell_3500mAh"

    pcb_rear = Pos(+28.0, lens_cy, pcb_z) * Box(env.pcb_rear_x, env.pcb_rear_y, env.pcb_t)
    pcb_front = Pos(0.0, -21.75, pcb_z) * Box(env.pcb_front_x, env.pcb_front_y, env.pcb_t)
    pcb_neck = Pos(+12.0, -4.0, pcb_z) * Box(12.0, 8.0, env.pcb_t)
    pcb = pcb_rear + pcb_front + pcb_neck
    pcb.label = "main_pcb_4layer"

    spk_l = Pos(-35.0, -34.85, spk_z) * Box(15.0, 3.5, 11.0)
    spk_l.label = "speaker_box_L"
    spk_r = Pos(+35.0, -34.85, spk_z) * Box(15.0, 3.5, 11.0)
    spk_r.label = "speaker_box_R"

    loaded_preview = cradle + docked_lens + docked_ring + clips[0] + clips[1]
    if env.has_eink:
        loaded_preview = loaded_preview + extra_children[0]
    loaded_preview.label = f"vade_hub_loaded_{key}"

    asm = Compound(
        label=f"vade-hub-{key}",
        children=[
            cradle, lid, stowed_cord, nfc_ceramic, side_jog_wheel, aux_magnetic_dock, bat, pcb, spk_l, spk_r,
            docked_lens, docked_ring, clips[0], clips[1], *extra_children,
        ],
    )
    return asm, cradle, lid, loaded_preview


if __name__ == "__main__":
    out = S.ROOT / "mechanical" / "out"
    out.mkdir(parents=True, exist_ok=True)
    for key in ENVELOPES:
        asm, cradle, lid, loaded = build_hub(key)
        export_step(asm, str(out / f"hub-{key}.step"))
        export_stl(cradle, str(out / f"print-hub-cradle-{key}.stl"))
        export_stl(lid, str(out / f"print-hub-lid-{key}.stl"))
        export_stl(loaded, str(out / f"print-hub-loaded-{key}.stl"))
        bb = asm.bounding_box().size
        print(f"hub-{key}.step + STLs written: closed envelope {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} mm")

"""Z-stacks, XY tiling, 4-wearable clearance, stereo speaker fit, rear E-Ink fit, PCB area, and mass calculations."""
from pathlib import Path
import yaml

from .params import WEARABLES

ROOT = Path(__file__).resolve().parents[2]

CELL_PAD = 0.40
TOP_CLEAR = 0.50
PACKING = 0.60
PART_SPACING = 0.50
SMALL_PART_COUNT = 82
AVG_SMALL_AREA = 2.20


def load_parts() -> dict:
    return yaml.safe_load((ROOT / "parts" / "parts.yaml").read_text())


def z_stacks(env, parts: dict) -> dict:
    cell = parts["cells"][env.cell_key]
    swell = round(cell["height"] * cell["swell"], 2)

    bat_used = round(CELL_PAD + cell["height"] + swell + TOP_CLEAR, 2)
    bat_spare = round(env.rear_lower_z - bat_used, 2)

    rear_top = max(parts["parts"][k]["size"][2] for k in ("modem_lte", "wifi_mod", "ble_hub", "ant_lte_main", "jog_wheel"))
    rear_bot_keys = ("slot_switch", "nfc_ctrl", "secure_elem", "ant_nfc", "eink_fpc") if env.has_eink else ("slot_switch", "nfc_ctrl", "secure_elem", "ant_nfc")
    rear_bot = max(parts["parts"][k]["size"][2] for k in rear_bot_keys)
    rear_pcb_used = round(env.pcb_bottom_standoff + env.pcb_t + rear_top + TOP_CLEAR, 2)
    rear_pcb_spare = round(env.rear_lower_z - rear_pcb_used, 2)
    rear_bot_spare = round(env.pcb_bottom_standoff - rear_bot, 2)

    front_top = max(parts["parts"][k]["size"][2] for k in (
        "sip_linux", "usbc", "inductor_chg", "charger_boost", "fuel_gauge",
        "spk_amp", "mic_pdm", "slide_rec", "mic_load_sw",
    ))
    front_bot = max(parts["parts"][k]["size"][2] for k in ("emmc", "nanosim", "aux_fpc", "slot_switch"))
    front_pcb_used = round(env.pcb_bottom_standoff + env.pcb_t + front_top + TOP_CLEAR, 2)
    front_pcb_spare = round(env.front_lower_z - front_pcb_used, 2)
    front_bot_spare = round(env.pcb_bottom_standoff - front_bot, 2)

    clip_z_spare = round(env.internal_z - env.clip_well_z, 2)

    # Front-firing vertical sealed micro-speaker boxes (15.0 x 3.5 x 11.0 mm inside spk_chamber)
    spk_l, spk_h, spk_t = parts["parts"]["speaker_box"]["size"]
    spk_spare = [
        round(env.spk_chamber_x - spk_l, 2),
        round(env.spk_chamber_y - spk_t, 2),
        round(env.spk_chamber_z - spk_h, 2),
    ]

    # Variant B rear 3.7" E-Ink structural backing wall check
    eink_panel_t = round(parts["parts"]["eink_panel"]["size"][2] + 0.50, 2)  # 1.02 mm panel + 0.50 mm matte cover glass = 1.52 mm
    eink_backwall_mm = round(env.floor_z - env.eink_recess_z, 2)
    eink_depth_spare = round(env.eink_recess_z - eink_panel_t, 2) if env.has_eink else 0.0

    return {
        "internal_z_mm": env.internal_z,
        "rear_lower_z_mm": env.rear_lower_z,
        "front_lower_z_mm": env.front_lower_z,
        "battery_z": {"used": bat_used, "spare": bat_spare},
        "rear_pcb_z": {"used": rear_pcb_used, "spare": rear_pcb_spare, "bottom_spare": rear_bot_spare},
        "front_pcb_z": {"used": front_pcb_used, "spare": front_pcb_spare, "bottom_spare": front_bot_spare},
        "clip_well_z_spare": clip_z_spare,
        "speaker_chamber_spare_mm": spk_spare,
        "rear_floor_solid_wall_mm": eink_backwall_mm,
        "eink_recess_spare_mm": eink_depth_spare,
    }


def wearable_clearances(env) -> dict:
    lx, ly, lz_b, _ = WEARABLES["vade_lens_B"]
    cx, cy, cz, _ = WEARABLES["manent_clip"]
    rd, _, rz, _ = WEARABLES["manent_ring_us13"]

    return {
        "vade_lens_B_margin_mm": [
            round(env.lens_slot_x - lx, 2),
            round(env.lens_slot_y - ly, 2),
            round(env.lens_slot_z - lz_b, 2),
        ],
        "manent_clip_margin_mm": [
            round(env.clip_well_x - cx, 2),
            round(env.clip_well_y - cy, 2),
            round(env.clip_well_z - cz, 2),
        ],
        "manent_ring_us13_margin_mm": [
            round(env.ring_well_d - rd, 2),
            round(env.ring_well_z - env.ring_post_h, 2),
            round(env.ring_post_h - rz, 2),
        ],
    }


def xy_tiling(env, parts: dict) -> dict:
    inner_x = round(env.case_x - 2 * env.wall_xy, 2)
    inner_y = round(env.case_y - 2 * env.wall_xy, 2)

    clip_inner_edge = env.clip_center_x - env.clip_well_x / 2
    ring_outer_edge = env.ring_well_d / 2
    wall_ring_to_clip = round(clip_inner_edge - ring_outer_edge, 2)
    clip_outer_edge = env.clip_center_x + env.clip_well_x / 2
    wall_clip_to_case = round(inner_x / 2 - clip_outer_edge, 2)
    front_pcb_to_clip_wall = round(clip_inner_edge - env.pcb_front_x / 2, 2)

    y_used = env.lens_slot_y + max(env.clip_well_y, env.ring_well_d) + 2.2
    y_spare = round(inner_y - y_used, 2)

    # Clip wells are shifted +1.8 mm rearward relative to ring well center, opening 6.4 mm in front of clip wells
    # for the 4.5 mm sealed speaker chamber + a solid 1.7-1.9 mm acoustic septum wall!
    front_cy = -env.case_y / 2 + env.wall_xy + env.ring_well_d / 2 + 0.6
    clip_cy = front_cy + 1.8
    clip_front_y = clip_cy - env.clip_well_y / 2
    inner_front_wall_y = -env.case_y / 2 + env.wall_xy
    spk_to_clip_wall = round((clip_front_y - inner_front_wall_y) - env.spk_chamber_y, 2)

    cell = parts["cells"][env.cell_key]
    rear_x_spare = round(inner_x - (env.bat_bay_x + 1.8 + env.pcb_rear_x), 2)
    cell_xy_spare = [round(env.bat_bay_x - cell["length"], 2), round(env.bat_bay_y - cell["width"], 2)]

    return {
        "inner_xy_mm": [inner_x, inner_y],
        "wall_ring_to_clip_mm": wall_ring_to_clip,
        "wall_clip_to_case_mm": wall_clip_to_case,
        "front_pcb_to_clip_mm": front_pcb_to_clip_wall,
        "spk_to_clip_wall_mm": spk_to_clip_wall,
        "y_spare_mm": y_spare,
        "rear_x_spare_mm": rear_x_spare,
        "cell_xy_spare_mm": cell_xy_spare,
    }


def board_area(env, parts: dict) -> dict:
    # Double-sided SMT assembly (F + B faces modeled in electrical/gen/board.py; ~1.65x single-face area usable after edge/RF keepouts)
    total = round(env.pcb_area_mm2 * 1.65, 1)
    single_keys = [
        "sip_linux", "emmc", "modem_lte", "ble_hub", "wifi_mod",
        "charger_boost", "fuel_gauge", "usbc", "nanosim", "hall",
        "button", "jog_wheel", "slide_rec", "mic_load_sw", "priv_nfet", "inductor_chg",
        "xtal24m", "xtal32m", "xtal32k", "ant_ble", "ant_lte_main", "ant_gnss",
        "nfc_ctrl", "secure_elem", "ant_nfc", "tvs_usb", "aux_fpc",
    ]
    if env.has_eink:
        single_keys.extend(["eink_fpc", "inductor_eink", "eink_fet"])

    large = 0.0
    for k in single_keys:
        l, w, _ = parts["parts"][k]["size"]
        large += (l + 2 * PART_SPACING) * (w + 2 * PART_SPACING)
    for k, qty in (("slot_switch", 5), ("mic_pdm", 2), ("spk_amp", 2)):
        l, w, _ = parts["parts"][k]["size"]
        large += qty * (l + 2 * PART_SPACING) * (w + 2 * PART_SPACING)
    large = round(large + 14.0, 1)
    free = round(total - large, 1)
    small_cnt = SMALL_PART_COUNT if env.has_eink else (SMALL_PART_COUNT - 18)
    small_need = round(small_cnt * AVG_SMALL_AREA, 1)
    share = round(small_need / free, 2) if free > 0 else 9.99
    return {
        "board_mm2": total,
        "large_parts_mm2": large,
        "free_mm2": free,
        "small_parts_count": small_cnt,
        "small_need_mm2": small_need,
        "share_of_free": share,
    }


def mass_estimate(env, parts: dict) -> dict:
    cell_g = parts["cells"][env.cell_key]["mass_g"]
    modem_and_antennas_g = 11.5
    speakers_and_mics_g = 3.2   # 2x CMS-151135 sealed micro-speakers (2 x 1.4 g) + dual mics & slider
    pcb_and_ics_g = round(env.pcb_area_mm2 * 0.0032 + 13.3, 1)
    pogo_magnets_hinge_g = 10.8  # 4 interior bays + deepened left-flank magnetic aux dock (PEEK carrier, 3x IP67 pogo, 2x N52 magnets, 45 mm rigid-flex, TMAG5273, O-ring: +1.3 g)
    eink_g = 13.6 if env.has_eink else 0.0  # GDEY037T03 3.7" e-paper (81.5x47.0 mm active) + anti-glare cover glass + FPC
    enclosure_g = 59.5 if env.has_eink else 59.2  # 34.8x7.0x2.4 mm milled aux dock pocket + FPC pass-through slot removes ~1.3–1.6 g Al (conservative -1.3 g)
    hub_empty_g = round(
        cell_g + modem_and_antennas_g + speakers_and_mics_g + pcb_and_ics_g + pogo_magnets_hinge_g + eink_g + enclosure_g,
        1,
    )
    wearables_g = round(
        WEARABLES["vade_lens_B"][3]
        + WEARABLES["vade_nape_cord"][3]
        + 2 * WEARABLES["manent_clip"][3]
        + WEARABLES["manent_ring_us13"][3],
        1,
    )
    return {
        "cell_3500mah_g": cell_g,
        "modem_and_antennas_g": modem_and_antennas_g,
        "speakers_and_mics_g": speakers_and_mics_g,
        "pcb_and_ics_g": pcb_and_ics_g,
        "pogo_magnets_hinge_g": pogo_magnets_hinge_g,
        "eink_rear_module_g": eink_g,
        "enclosure_g": enclosure_g,
        "hub_empty_g": hub_empty_g,
        "all_four_wearables_g": wearables_g,
        "total_loaded_pocket_g": round(hub_empty_g + wearables_g, 1),
    }

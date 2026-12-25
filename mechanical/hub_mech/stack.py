"""Z-stacks, XY tiling, 4-wearable clearance, PCB area, and mass calculations for Vade Hub."""
from pathlib import Path
import yaml

from .params import WEARABLES

ROOT = Path(__file__).resolve().parents[2]

CELL_PAD = 0.40
TOP_CLEAR = 0.50
PACKING = 0.60
PART_SPACING = 0.50
SMALL_PART_COUNT = 58
AVG_SMALL_AREA = 2.40


def load_parts() -> dict:
    return yaml.safe_load((ROOT / "parts" / "parts.yaml").read_text())


def z_stacks(env, parts: dict) -> dict:
    cell = parts["cells"][env.cell_key]
    swell = round(cell["height"] * cell["swell"], 2)

    bat_used = round(CELL_PAD + cell["height"] + swell + TOP_CLEAR, 2)
    bat_spare = round(env.rear_lower_z - bat_used, 2)

    rear_top = max(parts["parts"][k]["size"][2] for k in ("modem_lte", "wifi_mod", "ble_hub", "ant_lte_main"))
    rear_bot = parts["parts"]["slot_switch"]["size"][2]
    rear_pcb_used = round(env.pcb_bottom_standoff + env.pcb_t + rear_top + TOP_CLEAR, 2)
    rear_pcb_spare = round(env.rear_lower_z - rear_pcb_used, 2)
    rear_bot_spare = round(env.pcb_bottom_standoff - rear_bot, 2)

    front_top = max(parts["parts"][k]["size"][2] for k in ("sip_linux", "usbc", "inductor_chg", "charger_boost", "fuel_gauge"))
    front_bot = max(parts["parts"][k]["size"][2] for k in ("emmc", "nanosim"))
    front_pcb_used = round(env.pcb_bottom_standoff + env.pcb_t + front_top + TOP_CLEAR, 2)
    front_pcb_spare = round(env.front_lower_z - front_pcb_used, 2)
    front_bot_spare = round(env.pcb_bottom_standoff - front_bot, 2)

    clip_z_spare = round(env.internal_z - env.clip_well_z, 2)

    return {
        "internal_z_mm": env.internal_z,
        "rear_lower_z_mm": env.rear_lower_z,
        "front_lower_z_mm": env.front_lower_z,
        "battery_z": {"used": bat_used, "spare": bat_spare},
        "rear_pcb_z": {"used": rear_pcb_used, "spare": rear_pcb_spare, "bottom_spare": rear_bot_spare},
        "front_pcb_z": {"used": front_pcb_used, "spare": front_pcb_spare, "bottom_spare": front_bot_spare},
        "clip_well_z_spare": clip_z_spare,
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

    # True Y span uses max(clip_well_y, ring_well_d) + dividing rib (2.2 mm)
    y_used = env.lens_slot_y + max(env.clip_well_y, env.ring_well_d) + 2.2
    y_spare = round(inner_y - y_used, 2)

    cell = parts["cells"][env.cell_key]
    rear_x_spare = round(inner_x - (env.bat_bay_x + 1.8 + env.pcb_rear_x), 2)
    cell_xy_spare = [round(env.bat_bay_x - cell["length"], 2), round(env.bat_bay_y - cell["width"], 2)]

    return {
        "inner_xy_mm": [inner_x, inner_y],
        "wall_ring_to_clip_mm": wall_ring_to_clip,
        "wall_clip_to_case_mm": wall_clip_to_case,
        "y_spare_mm": y_spare,
        "rear_x_spare_mm": rear_x_spare,
        "cell_xy_spare_mm": cell_xy_spare,
    }


def board_area(env, parts: dict) -> dict:
    total = env.pcb_area_mm2
    large_keys = (
        "sip_linux", "emmc", "modem_lte", "ble_hub", "wifi_mod",
        "charger_boost", "fuel_gauge", "usbc", "nanosim", "hall",
        "button", "inductor_chg", "xtal24m", "xtal32m", "xtal32k",
        "ant_ble", "ant_lte_main", "ant_gnss", "tvs_usb",
    )
    large = 0.0
    for k in large_keys:
        l, w, _ = parts["parts"][k]["size"]
        large += (l + 2 * PART_SPACING) * (w + 2 * PART_SPACING)
    sl, sw, _ = parts["parts"]["slot_switch"]["size"]
    large += 4 * (sl + 2 * PART_SPACING) * (sw + 2 * PART_SPACING) + 14.0
    large = round(large, 1)
    free = round(total - large, 1)
    small_need = round(SMALL_PART_COUNT * AVG_SMALL_AREA, 1)
    share = round(small_need / free, 2) if free > 0 else 9.99
    return {
        "board_mm2": total,
        "large_parts_mm2": large,
        "free_mm2": free,
        "small_parts_count": SMALL_PART_COUNT,
        "small_need_mm2": small_need,
        "share_of_free": share,
    }


def mass_estimate(env, parts: dict) -> dict:
    cell_g = parts["cells"][env.cell_key]["mass_g"]
    modem_and_antennas_g = 11.5
    pcb_and_ics_g = round(env.pcb_area_mm2 * 0.0032 + 12.5, 1)
    pogo_magnets_hinge_g = 9.5
    enclosure_g = 60.5
    hub_empty_g = round(cell_g + modem_and_antennas_g + pcb_and_ics_g + pogo_magnets_hinge_g + enclosure_g, 1)
    wearables_g = round(
        WEARABLES["vade_lens_B"][3] + 2 * WEARABLES["manent_clip"][3] + WEARABLES["manent_ring_us13"][3],
        1,
    )
    return {
        "cell_3500mah_g": cell_g,
        "modem_and_antennas_g": modem_and_antennas_g,
        "pcb_and_ics_g": pcb_and_ics_g,
        "pogo_magnets_hinge_g": pogo_magnets_hinge_g,
        "enclosure_g": enclosure_g,
        "hub_empty_g": hub_empty_g,
        "all_four_wearables_g": wearables_g,
        "total_loaded_pocket_g": round(hub_empty_g + wearables_g, 1),
    }

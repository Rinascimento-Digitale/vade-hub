"""Fit, 4-wearable docking clearance, stereo speaker & rear E-Ink fit, XY/Z non-collision, and mass checks."""
import json

from . import stack as S
from .params import ADOPTED, ENVELOPES


def envelope_report(key: str) -> dict:
    env = ENVELOPES[key]
    parts = S.load_parts()
    z = S.z_stacks(env, parts)
    wc = S.wearable_clearances(env)
    xy = S.xy_tiling(env, parts)
    area = S.board_area(env, parts)
    mass = S.mass_estimate(env, parts)

    problems = []
    if z["battery_z"]["spare"] < 0.5:
        problems.append(f"battery Z spare {z['battery_z']['spare']} mm < 0.5 mm")
    if z["rear_pcb_z"]["spare"] < 0.5 or z["rear_pcb_z"]["bottom_spare"] < 0.3:
        problems.append(f"rear PCB Z spare {z['rear_pcb_z']} too tight")
    if z["front_pcb_z"]["spare"] < 0.5 or z["front_pcb_z"]["bottom_spare"] < 0.3:
        problems.append(f"front PCB Z spare {z['front_pcb_z']} too tight")
    if z["clip_well_z_spare"] < 0.2:
        problems.append(f"clip well Z spare {z['clip_well_z_spare']} mm < 0.2 mm")
    if any(s < 0.8 for s in z["speaker_chamber_spare_mm"]):
        problems.append(f"speaker chamber clearance < 0.8 mm: {z['speaker_chamber_spare_mm']}")
    if z["rear_floor_solid_wall_mm"] < 1.4:
        problems.append(f"solid floor wall behind rear E-Ink {z['rear_floor_solid_wall_mm']} mm < 1.4 mm")
    if env.has_eink and z["eink_recess_spare_mm"] < 0.0:
        problems.append(f"rear E-Ink protrudes outside backplate ({z['eink_recess_spare_mm']} mm)")

    for wname, margins in wc.items():
        if any(m < 0.5 for m in margins):
            problems.append(f"{wname} docking clearance < 0.5 mm: {margins}")

    if xy["wall_ring_to_clip_mm"] < 2.0:
        problems.append(f"wall between ring well and clip wells {xy['wall_ring_to_clip_mm']} mm < 2.0 mm")
    if xy["wall_clip_to_case_mm"] < 3.0:
        problems.append(f"outer corner margin around clip well {xy['wall_clip_to_case_mm']} mm < 3.0 mm")
    if xy["front_pcb_to_clip_mm"] < 1.5:
        problems.append(f"front PCB to clip well clearance {xy['front_pcb_to_clip_mm']} mm < 1.5 mm")
    if xy["spk_to_clip_wall_mm"] < 1.5:
        problems.append(f"speaker chamber to clip well wall {xy['spk_to_clip_wall_mm']} mm < 1.5 mm")
    if xy["y_spare_mm"] < 1.0:
        problems.append(f"Y tiling spare {xy['y_spare_mm']} mm < 1.0 mm")
    if xy["rear_x_spare_mm"] < 1.0:
        problems.append(f"rear lower X spare {xy['rear_x_spare_mm']} mm < 1.0 mm")
    if any(m < 0.8 for m in xy["cell_xy_spare_mm"]):
        problems.append(f"battery XY clearance < 0.8 mm: {xy['cell_xy_spare_mm']}")

    if area["free_mm2"] <= 0 or area["share_of_free"] > S.PACKING:
        problems.append(f"4-layer PCB overpacked ({area['share_of_free']:.0%} > {S.PACKING:.0%})")

    if mass["total_loaded_pocket_g"] > 200.0:
        problems.append(f"loaded pocket mass {mass['total_loaded_pocket_g']} g exceeds 200 g smartphone benchmark")

    return {
        "envelope": key,
        "variant": env.variant,
        "has_eink": env.has_eink,
        "ok": not problems,
        "problems": problems,
        "case_mm": [env.case_x, env.case_y, env.case_z],
        "z_stacks": z,
        "wearable_clearances": wc,
        "xy_tiling": xy,
        "area": area,
        "mass": mass,
    }


def full_report() -> dict:
    return {
        "adopted": ADOPTED,
        "envelopes": {k: envelope_report(k) for k in ENVELOPES},
    }


if __name__ == "__main__":
    rep = full_report()
    out = S.ROOT / "mechanical" / "out" / "fit-report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=2))
    for k, e in rep["envelopes"].items():
        status = "OK" if e["ok"] else "FAIL: " + "; ".join(e["problems"])
        print(f"Envelope {k} ({e['variant']}): {status} | {e['case_mm'][0]}x{e['case_mm'][1]}x{e['case_mm'][2]} mm | "
              f"hub {e['mass']['hub_empty_g']} g (loaded {e['mass']['total_loaded_pocket_g']} g) | "
              f"PCB {e['area']['share_of_free']:.0%} full")
    if not all(e["ok"] for e in rep["envelopes"].values()):
        raise SystemExit(1)

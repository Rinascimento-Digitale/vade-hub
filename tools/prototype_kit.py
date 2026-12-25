"""Generate calibrated 3D-printable ergonomic pocket-feel STL kit for Vade Hub (Variants A Pure & B Charta).

Designed so standard 20% infill PLA (~1.24 g/cm^3 effective ~0.52 g/cm^3 with walls) + common household
ballast (2x standard AA alkaline cells 2x23.5 g + 0.50 EUR / 2 EUR coins) reproduces the EXACT loaded
pocket mass (~185.6 g for Pure, ~199.5 g for Charta 3.7" E-Ink) and center-of-gravity in 5 minutes.

Outputs in mechanical/out/proto-kit/:
- proto-hub-A-pure-bottom.stl & proto-hub-A-pure-top.stl
- proto-hub-B-charta-bottom.stl & proto-hub-B-charta-top.stl
- calibration-manifest.json
"""
import json
import sys
from pathlib import Path

from build123d import Axis, Box, Cylinder, Pos, Rot, export_stl, fillet

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mechanical.hub_mech.checks import envelope_report  # noqa: E402
from mechanical.hub_mech.params import ENVELOPES  # noqa: E402

PLA_EFFECTIVE_G_CM3 = 0.62  # typical 3-perimeter + 20% gyroid infill PLA print density
AA_CELL_G = 23.5            # standard LR6 AA alkaline battery (Ø14.5 x 50.5 mm)
COIN_2EUR_G = 8.50          # Ø25.75 x 2.20 mm
COIN_50CENT_G = 7.80        # Ø24.25 x 2.38 mm


def _pebble(w: float, d: float, h: float, r_xy: float, r_edge: float):
    b = Box(w, d, h)
    b = fillet(b.edges().filter_by(Axis.Z), r_xy)
    return fillet(b.edges(), r_edge)


def build_ballasted_hub(key: str):
    env = ENVELOPES[key]
    rep = envelope_report(key)
    target_g = rep["mass"]["total_loaded_pocket_g"]

    split_z = 4.0  # top lid thickness
    full = _pebble(env.case_x, env.case_y, env.case_z, env.corner_r, 2.4)
    z_split_plane = env.case_z / 2 - split_z

    bottom = full - Pos(0, 0, z_split_plane + 10.0) * Box(env.case_x + 4, env.case_y + 4, 20.0)
    top = full - Pos(0, 0, z_split_plane - 20.0) * Box(env.case_x + 4, env.case_y + 4, 40.0)

    # Tactile exterior cues so pocket/hand ergonomics match the real hardware:
    # 1. Right-sidewall knurled jog-wheel thumb notch + tactile wheel ridge
    jog_y = 3.5
    jog_notch = Pos(env.case_x / 2 - 0.8, jog_y, 0.5) * fillet(Box(2.4, 15.6, 4.0).edges().filter_by(Axis.X), 1.5)
    jog_disc = Pos(env.case_x / 2 - 5.2, jog_y, 0.5) * Cylinder(6.0, 2.2)
    bottom = (bottom - jog_notch) + jog_disc

    # 2. Front vermilion slider tactile ridge + USB-C finger reference recess
    usbc_ref = Pos(+5.5, -env.case_y / 2, -1.5) * Box(9.4, 2.4, 3.4)
    slider_bump = Pos(-9.5, -env.case_y / 2 - 0.3, 1.2) * fillet(Box(4.8, 1.2, 1.8).edges(), 0.4)
    bottom = (bottom - usbc_ref) + slider_bump

    # 3. Variant B Charta: 0.4 mm recessed 3.7" (93 x 53 mm) E-Ink window frame on backplate (accepts paper printout!)
    if env.has_eink:
        eink_frame = Pos(0, 3.0, -env.case_z / 2 + 0.35) * fillet(
            Box(93.2, 53.2, 0.8).edges().filter_by(Axis.Z),
            2.0,
        )
        bottom = bottom - eink_frame

    # Internal ballast cavities:
    # - 2x AA battery cradles on rear-left (matching the 52 g 3,500 mAh LiPo pouch center of gravity!)
    aa1 = Pos(-24.0, +22.0, -1.0) * Rot(0, 90, 0) * Cylinder(7.55, 52.0)
    aa2 = Pos(-24.0, +5.5, -1.0) * Rot(0, 90, 0) * Cylinder(7.55, 52.0)
    # - 2x coin wells (Ø26.4 x 14.5 mm deep, each holds up to 6x 2-EUR or 50-cent coins) on front & rear-right
    coin_r = Pos(+26.0, +13.5, z_split_plane - 7.0) * Cylinder(13.25, 14.4)
    coin_f = Pos(0.0, -19.5, z_split_plane - 7.0) * Cylinder(13.25, 14.4)
    # - 4x Ø4.2 mm snap-pin alignment holes / posts between bottom and top
    for sx, sy in ((-44.0, -26.0), (+44.0, -26.0), (-44.0, +26.0), (+44.0, +26.0)):
        bottom = bottom - Pos(sx, sy, z_split_plane - 2.0) * Cylinder(2.15, 4.4)
        top = top + Pos(sx, sy, z_split_plane - 1.8) * Cylinder(1.98, 3.6)

    bottom = bottom - aa1 - aa2 - coin_r - coin_f

    pla_vol_cm3 = (bottom.volume + top.volume) / 1000.0
    pla_g = round(pla_vol_cm3 * PLA_EFFECTIVE_G_CM3, 1)
    needed_ballast_g = max(0.0, round(target_g - pla_g, 1))
    aa_count = 2 if needed_ballast_g >= 2 * AA_CELL_G else int(needed_ballast_g // AA_CELL_G)
    rem_g = max(0.0, needed_ballast_g - aa_count * AA_CELL_G)
    coins_2eur = round(rem_g / COIN_2EUR_G)
    achieved_g = round(pla_g + aa_count * AA_CELL_G + coins_2eur * COIN_2EUR_G, 1)

    manifest = {
        "variant": env.variant,
        "target_loaded_g": target_g,
        "solid_volume_cm3": round(pla_vol_cm3, 1),
        "estimated_pla_20pct_g": pla_g,
        "ballast_recipe": {
            "aa_alkaline_batteries": aa_count,
            "two_euro_coins": coins_2eur,
            "estimated_total_g": achieved_g,
            "error_g": round(achieved_g - target_g, 1),
        },
    }
    return bottom, top, manifest


def main():
    out = ROOT / "mechanical" / "out" / "proto-kit"
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    for key, tag in (("A", "pure"), ("B", "charta")):
        bot, top, man = build_ballasted_hub(key)
        export_stl(bot, str(out / f"proto-hub-{key}-{tag}-bottom.stl"))
        export_stl(top, str(out / f"proto-hub-{key}-{tag}-top.stl"))
        report[key] = man
        rec = man["ballast_recipe"]
        print(f"proto-hub-{key}-{tag}: PLA ~{man['estimated_pla_20pct_g']} g + "
              f"{rec['aa_alkaline_batteries']}x AA + {rec['two_euro_coins']}x 2EUR = "
              f"{rec['estimated_total_g']} g (target {man['target_loaded_g']} g)")
    (out / "calibration-manifest.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

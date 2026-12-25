"""4-layer FR4 L-shaped mainboard floorplan and collision check for Vade Hub.

Two connected rectangular regions that clear the full-depth Left and Right Manent clip wells
and the front-firing stereo micro-speaker chambers:
- Rear-Right Wing (45.0 x 37.0 mm, under Vade lens bay): Quectel EG25-G LTE modem + Wi-Fi + nRF5340 LE Audio + E-Ink FPC (B)
- Front-Center Stem (38.0 x 27.0 mm, under Manent ring post): OSD32MP157C SiP + eMMC + BQ25895 + stereo MAX98357A + mics + slider + USB-C + SIM
"""
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from mechanical.hub_mech.params import ADOPTED, ENVELOPES

ROOT = Path(__file__).resolve().parents[2]
CLEARANCE = 0.50


@dataclass(frozen=True)
class Placed:
    ref: str
    label: str
    zone: str            # "rear" | "front"
    side: str            # "F" | "B"
    x: float
    y: float
    w: float
    h: float
    kind: str


def floorplan(key: str = ADOPTED) -> dict:
    env = ENVELOPES[key]
    rx, ry = env.pcb_rear_x, env.pcb_rear_y    # 45.0 x 37.0 mm
    fx, fy = env.pcb_front_x, env.pcb_front_y  # 38.0 x 27.0 mm

    items = [
        # Rear-Right Wing (45 x 37 mm): Cellular + Side Jog-Wheel + LE Audio + Wi-Fi (Top F) & Slot switches + NFC + E-Ink FPC (Bottom B)
        Placed("U11", "Quectel EG25-G LTE", "rear", "F", 17.5, 16.0, 32.0, 29.0, "rf"),
        Placed("ENC1", "EVQWKA001 Jog", "rear", "F", 39.6, 9.0, 9.6, 15.5, "ui"),
        Placed("U12", "nRF5340 LE Audio", "rear", "F", 38.5, 22.0, 7.0, 7.0, "ble"),
        Placed("AE4", "BLE Ant", "rear", "F", 43.4, 22.0, 1.6, 0.8, "ble"),
        Placed("U10", "Wi-Fi 1DX", "rear", "F", 38.5, 32.5, 8.1, 4.6, "rf"),
        Placed("AE1", "Wi-Fi Ant", "rear", "F", 29.5, 33.6, 1.6, 0.8, "rf"),
        Placed("AE2", "LTE U.FL", "rear", "F", 6.0, 33.6, 2.6, 2.6, "rf"),
        Placed("AE3", "GNSS U.FL", "rear", "F", 12.0, 33.6, 2.6, 2.6, "rf"),
        # Rear bottom face: 4x interior per-slot 5V switches + Variant B 24-pin E-Ink ZIF FPC connector
        Placed("U4", "SW_RING", "rear", "B", 8.0, 33.0, 2.9, 2.8, "power"),
        Placed("U5", "SW_CLIPL", "rear", "B", 14.0, 33.0, 2.9, 2.8, "power"),
        Placed("U6", "SW_CLIPR", "rear", "B", 20.0, 33.0, 2.9, 2.8, "power"),
        Placed("U7", "SW_LENS", "rear", "B", 26.0, 33.0, 2.9, 2.8, "power"),
        Placed("J3", "E-Ink FPC24 (Env B)", "rear", "B", 16.0, 14.0, 14.9, 3.5, "ui"),
        Placed("U17", "PN7160 NFC", "rear", "B", 36.5, 14.0, 5.0, 5.0, "rf"),
        Placed("U18", "SE050 Pay SE", "rear", "B", 36.5, 21.5, 2.6, 2.6, "ic"),
        Placed("AE5", "NFC 13.56M", "rear", "B", 42.2, 14.0, 2.5, 2.0, "rf"),

        # Front-Center Stem (38 x 30.5 mm, front edge y=30.5 at Y_cad=-37.0 mm right behind front case wall):
        Placed("U8", "OSD32MP157C SiP", "front", "F", 9.8, 9.8, 18.0, 18.0, "ic"),
        Placed("U3", "BQ25895", "front", "F", 23.0, 4.5, 4.0, 4.0, "power"),
        Placed("L1", "2.2uH Chg", "front", "F", 23.0, 9.5, 2.5, 2.0, "power"),
        Placed("U2", "BQ27441", "front", "F", 23.0, 14.0, 4.0, 2.5, "power"),
        Placed("U14", "TPS22919 VMIC", "front", "F", 29.5, 4.5, 2.0, 2.1, "audio"),
        Placed("U15", "MAX98357A L", "front", "F", 34.5, 5.0, 3.0, 3.0, "audio"),
        Placed("U16", "MAX98357A R", "front", "F", 34.5, 10.5, 3.0, 3.0, "audio"),
        Placed("MK1", "Mic L T5838", "front", "F", 2.8, 28.2, 3.5, 2.65, "audio"),
        Placed("SW2", "Rec Slider", "front", "F", 9.5, 28.5, 6.7, 2.6, "ui"),
        Placed("J1", "USB-C", "front", "F", 24.5, 26.2, 8.94, 7.30, "ui"),
        Placed("SW1", "Action Btn", "front", "F", 31.0, 28.8, 2.6, 1.6, "ui"),
        Placed("MK2", "Mic R T5838", "front", "F", 35.3, 28.2, 3.5, 2.65, "audio"),
        # Bottom face of Front-Center Stem: push-push nano-SIM at front-left (X=-8.5), 8 GB eMMC at right-rear,
        # and left-sidewall magnetic aux dock FPC header J4 + switch U19 near the left edge (~45 mm route to X=-58 mm)
        Placed("J4", "Aux Dock FPC6", "front", "B", 6.0, 5.0, 5.9, 3.5, "power"),
        Placed("U19", "SW_AUX", "front", "B", 13.0, 5.0, 2.9, 2.8, "power"),
        Placed("J2", "Nano-SIM", "front", "B", 10.5, 23.2, 14.3, 13.1, "rf"),
        Placed("U9", "8GB eMMC", "front", "B", 26.0, 10.0, 13.0, 11.5, "ic"),
    ]
    return {
        "envelope": key,
        "rear_mm": [rx, ry],
        "front_mm": [fx, fy],
        "items": [asdict(i) for i in items],
    }


def check_floorplan(fp: dict) -> list[str]:
    problems = []
    bounds = {"rear": tuple(fp["rear_mm"]), "front": tuple(fp["front_mm"])}
    items = fp["items"]
    for it in items:
        L, W = bounds[it["zone"]]
        x0, x1 = it["x"] - it["w"] / 2, it["x"] + it["w"] / 2
        y0, y1 = it["y"] - it["h"] / 2, it["y"] + it["h"] / 2
        if x0 < 0.4 or x1 > L - 0.4 or y0 < 0.4 or y1 > W - 0.4:
            problems.append(f"{it['ref']} ({it['zone']}) outside board margin: [{x0:.2f}..{x1:.2f}, {y0:.2f}..{y1:.2f}] in {L}x{W}")
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if a["zone"] != b["zone"] or a["side"] != b["side"]:
                continue
            dx = abs(a["x"] - b["x"]) - (a["w"] + b["w"]) / 2
            dy = abs(a["y"] - b["y"]) - (a["h"] + b["h"]) / 2
            if dx < CLEARANCE and dy < CLEARANCE:
                problems.append(f"overlap between {a['ref']} and {b['ref']} on {a['zone']}:{a['side']}")
    return problems


def render_svg(fp: dict) -> str:
    s = 7.0
    rx, ry = fp["rear_mm"]
    fx, fy = fp["front_mm"]
    pad = 26
    rox, roy = pad + 18 * s, pad + 16
    fox, foy = pad, roy + ry * s
    w = int(rox + rx * s + pad)
    h = int(foy + fy * s + 38)

    colors = {
        "ic": ("#1e3a5f", "#dbeafe"),
        "rf": ("#7c2d12", "#ffedd5"),
        "ble": ("#14532d", "#dcfce7"),
        "power": ("#713f12", "#fef9c3"),
        "audio": ("#991b1b", "#fee2e2"),
        "ui": ("#4c1d95", "#ede9fe"),
    }
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="18" y="22" font-family="sans-serif" font-size="13" font-weight="bold">Vade hub — 4-layer FR4 L-shaped PCB floorplan (standard 1.0 mm FR4, zero microvias)</text>',
        f'<rect x="{rox:.1f}" y="{roy:.1f}" width="{rx * s:.1f}" height="{ry * s:.1f}" rx="6" fill="#0f5132" fill-opacity="0.12" stroke="#0f5132" stroke-width="2"/>',
        f'<rect x="{fox:.1f}" y="{foy:.1f}" width="{fx * s:.1f}" height="{fy * s:.1f}" rx="6" fill="#0f5132" fill-opacity="0.12" stroke="#0f5132" stroke-width="2"/>',
    ]
    for it in fp["items"]:
        ox, oy = (rox, roy) if it["zone"] == "rear" else (fox, foy)
        x = ox + (it["x"] - it["w"] / 2) * s
        y = oy + (it["y"] - it["h"] / 2) * s
        iw, ih = it["w"] * s, it["h"] * s
        stroke, fill = colors[it["kind"]]
        dash = ' stroke-dasharray="4,3"' if it["side"] == "B" else ""
        op = ' fill-opacity="0.45"' if it["side"] == "B" else ""
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{iw:.1f}" height="{ih:.1f}" rx="3" fill="{fill}"{op} stroke="{stroke}" stroke-width="1.4"{dash}/>')
        out.append(f'<text x="{x + iw / 2:.1f}" y="{y + ih / 2 + 3:.1f}" text-anchor="middle" font-family="sans-serif" font-size="7.8" fill="#111">{it["label"]}</text>')

    out.append(f'<text x="18" y="{h - 10}" font-family="sans-serif" font-size="10" fill="#555">Rear wing ({rx}×{ry} mm, under lens bay) + Front stem ({fx}×{fy} mm, under ring post). Dashed = bottom face.</text>')
    out.append('</svg>')
    return "\n".join(out)


if __name__ == "__main__":
    fp = floorplan(ADOPTED)
    problems = check_floorplan(fp)
    out = ROOT / "electrical" / "out"
    out.mkdir(parents=True, exist_ok=True)
    (out / "board.json").write_text(json.dumps(fp, indent=2))
    (out / "board-plan.svg").write_text(render_svg(fp))
    if problems:
        for p in problems:
            print("FAIL:", p)
        raise SystemExit(1)
    print(f"board floorplan OK ({len(fp['items'])} items) -> electrical/out/board-plan.svg")

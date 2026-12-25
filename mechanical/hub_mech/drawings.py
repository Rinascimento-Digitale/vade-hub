"""Annotated SVG top-plan and cross-section drawings of Vade Hub with all 4 docked wearables."""
from . import stack as S
from .checks import envelope_report
from .params import ADOPTED, ENVELOPES


def draw_layout(key: str = ADOPTED) -> str:
    env = ENVELOPES[key]
    rep = envelope_report(key)
    s = 4.2  # px per mm
    w, h = 640, 460
    cx, top_cy = 320, 185

    cw, ch = env.case_x * s, env.case_y * s
    x0, y0 = cx - cw / 2, top_cy - ch / 2

    # Rear lens slot (top half in plan view)
    ls_w, ls_h = env.lens_slot_x * s, env.lens_slot_y * s
    ls_x, ls_y = cx - ls_w / 2, y0 + 2.6 * s

    # Front wells (bottom half in plan view): Clip L, Ring Post, Clip R
    cl_w, cl_h = env.clip_well_x * s, env.clip_well_y * s
    fy_center = y0 + ch - 2.6 * s - env.ring_well_d * s / 2 + 1.5 * s
    cl_y = fy_center - cl_h / 2
    cl_lx = cx - env.clip_center_x * s - cl_w / 2
    cl_rx = cx + env.clip_center_x * s - cl_w / 2

    rw_r = (env.ring_well_d / 2) * s
    rp_r = (env.ring_post_d_core / 2) * s

    # Cross-section below (Y-Z section showing 2-tier rear + full-depth front)
    sec_y0 = 365
    sec_w, sec_h = env.case_y * s * 1.4, env.case_z * s * 1.4
    sx0 = cx - sec_w / 2

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="20" y="24" font-family="sans-serif" font-size="13" font-weight="bold">'
        f'Vade hub — Open cradle plan &amp; section ({env.case_x}×{env.case_y}×{env.case_z} mm · {rep["mass"]["hub_empty_g"]} g empty / {rep["mass"]["total_loaded_pocket_g"]} g loaded)</text>',

        # Outer pebble case
        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="{env.corner_r * s:.1f}" fill="#f1f5f9" stroke="#0f172a" stroke-width="2.5"/>',

        # Rear Upper Bay: Vade lens pince-nez
        f'<rect x="{ls_x:.1f}" y="{ls_y:.1f}" width="{ls_w:.1f}" height="{ls_h:.1f}" rx="18" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.8"/>',
        # Ghost outline of Vade lens seated inside
        f'<ellipse cx="{cx - 98:.1f}" cy="{ls_y + ls_h / 2 + 4:.1f}" rx="82" ry="58" fill="#bae6fd" fill-opacity="0.55" stroke="#0369a1" stroke-width="1.4"/>',
        f'<ellipse cx="{cx + 98:.1f}" cy="{ls_y + ls_h / 2 + 4:.1f}" rx="82" ry="58" fill="#bae6fd" fill-opacity="0.55" stroke="#0369a1" stroke-width="1.4"/>',
        f'<path d="M {cx - 24:.1f} {ls_y + 38:.1f} Q {cx:.1f} {ls_y + 18:.1f} {cx + 24:.1f} {ls_y + 38:.1f}" fill="none" stroke="#0f172a" stroke-width="4" stroke-linecap="round"/>',
        # 3 pogo pins for Vade lens
        f'<circle cx="{cx - 98 - 11:.1f}" cy="{ls_y + 22:.1f}" r="3" fill="#eab308" stroke="#713f12"/>',
        f'<circle cx="{cx - 98:.1f}" cy="{ls_y + 22:.1f}" r="3" fill="#eab308" stroke="#713f12"/>',
        f'<circle cx="{cx - 98 + 11:.1f}" cy="{ls_y + 22:.1f}" r="3" fill="#eab308" stroke="#713f12"/>',
        f'<text x="{cx:.1f}" y="{ls_y + ls_h - 10:.1f}" text-anchor="middle" font-family="sans-serif" font-size="10.5" font-weight="bold" fill="#0c4a6e">'
        f'Vade lens bay (106×39.5×8.6 mm · underneath: 3,500 mAh LiPo + Quectel EG25-G LTE)</text>',

        # Left Manent clip well
        f'<rect x="{cl_lx:.1f}" y="{cl_y:.1f}" width="{cl_w:.1f}" height="{cl_h:.1f}" rx="18" fill="#dcfce7" stroke="#15803d" stroke-width="1.8"/>',
        f'<text x="{cl_lx + cl_w / 2:.1f}" y="{cl_y + cl_h / 2 - 2:.1f}" text-anchor="middle" font-family="sans-serif" font-size="10" font-weight="bold" fill="#14532d">Manent clip L</text>',
        f'<text x="{cl_lx + cl_w / 2:.1f}" y="{cl_y + cl_h / 2 + 12:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9" fill="#166534">29×23.5×20.4 mm</text>',
        f'<circle cx="{cl_lx + cl_w / 2 - 10:.1f}" cy="{cl_y + cl_h - 12:.1f}" r="2.8" fill="#eab308" stroke="#713f12"/>',
        f'<circle cx="{cl_lx + cl_w / 2:.1f}" cy="{cl_y + cl_h - 12:.1f}" r="2.8" fill="#eab308" stroke="#713f12"/>',
        f'<circle cx="{cl_lx + cl_w / 2 + 10:.1f}" cy="{cl_y + cl_h - 12:.1f}" r="2.8" fill="#eab308" stroke="#713f12"/>',

        # Center Manent ring magnetic post well
        f'<circle cx="{cx:.1f}" cy="{fy_center:.1f}" r="{rw_r:.1f}" fill="#fef3c7" stroke="#b45309" stroke-width="1.8"/>',
        f'<circle cx="{cx:.1f}" cy="{fy_center:.1f}" r="{(rw_r + rp_r) / 2:.1f}" fill="none" stroke="#92400e" stroke-width="10" stroke-opacity="0.35"/>',
        f'<circle cx="{cx:.1f}" cy="{fy_center:.1f}" r="{rp_r:.1f}" fill="#e2e8f0" stroke="#334155" stroke-width="1.8"/>',
        f'<rect x="{cx - 4:.1f}" y="{fy_center - rp_r - 2:.1f}" width="8" height="6" rx="1.5" fill="#eab308" stroke="#713f12"/>',
        f'<text x="{cx:.1f}" y="{fy_center + 3:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" font-weight="bold" fill="#78350f">Manent ring</text>',
        f'<text x="{cx:.1f}" y="{fy_center + 15:.1f}" text-anchor="middle" font-family="sans-serif" font-size="8.5" fill="#92400e">3-bar post</text>',

        # Right Manent clip well
        f'<rect x="{cl_rx:.1f}" y="{cl_y:.1f}" width="{cl_w:.1f}" height="{cl_h:.1f}" rx="18" fill="#dcfce7" stroke="#15803d" stroke-width="1.8"/>',
        f'<text x="{cl_rx + cl_w / 2:.1f}" y="{cl_y + cl_h / 2 - 2:.1f}" text-anchor="middle" font-family="sans-serif" font-size="10" font-weight="bold" fill="#14532d">Manent clip R</text>',
        f'<text x="{cl_rx + cl_w / 2:.1f}" y="{cl_y + cl_h / 2 + 12:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9" fill="#166534">29×23.5×20.4 mm</text>',
        f'<circle cx="{cl_rx + cl_w / 2 - 10:.1f}" cy="{cl_y + cl_h - 12:.1f}" r="2.8" fill="#eab308" stroke="#713f12"/>',
        f'<circle cx="{cl_rx + cl_w / 2:.1f}" cy="{cl_y + cl_h - 12:.1f}" r="2.8" fill="#eab308" stroke="#713f12"/>',
        f'<circle cx="{cl_rx + cl_w / 2 + 10:.1f}" cy="{cl_y + cl_h - 12:.1f}" r="2.8" fill="#eab308" stroke="#713f12"/>',

        # Front USB-C & nano-SIM annotations
        f'<rect x="{cx - 19:.1f}" y="{y0 + ch - 4:.1f}" width="38" height="6" rx="2" fill="#334155"/>',
        f'<text x="{cx:.1f}" y="{y0 + ch + 14:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#334155">USB-C + nano-SIM + pinhole LED (under ring post)</text>',

        # Side cross-section schematic (Y-Z)
        f'<text x="20" y="348" font-family="sans-serif" font-size="11.5" font-weight="bold">Y–Z Cross-section (24.5 mm total height: 2-tier rear, full-depth front)</text>',
        f'<rect x="{sx0:.1f}" y="{sec_y0:.1f}" width="{sec_w:.1f}" height="{sec_h:.1f}" rx="14" fill="#f1f5f9" stroke="#0f172a" stroke-width="2"/>',
        f'<rect x="{sx0 + 10:.1f}" y="{sec_y0 + 8:.1f}" width="{sec_w * 0.54:.1f}" height="34" rx="5" fill="#bae6fd" stroke="#0284c7"/>',
        f'<text x="{sx0 + 10 + sec_w * 0.27:.1f}" y="{sec_y0 + 28:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#0c4a6e">Vade lens (8.6 mm Z)</text>',
        f'<rect x="{sx0 + 10:.1f}" y="{sec_y0 + 48:.1f}" width="{sec_w * 0.54:.1f}" height="42" rx="5" fill="#fde68a" stroke="#b45309"/>',
        f'<text x="{sx0 + 10 + sec_w * 0.27:.1f}" y="{sec_y0 + 73:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#78350f">3500 mAh + LTE + Linux (11.1 mm Z)</text>',
        f'<rect x="{sx0 + sec_w * 0.58:.1f}" y="{sec_y0 + 8:.1f}" width="{sec_w * 0.39:.1f}" height="82" rx="8" fill="#dcfce7" stroke="#15803d"/>',
        f'<text x="{sx0 + sec_w * 0.775:.1f}" y="{sec_y0 + 52:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#14532d">Clips (20.4 mm Z) &amp; Ring</text>',
        '</svg>',
    ]
    return "\n".join(svg)


if __name__ == "__main__":
    out = S.ROOT / "mechanical" / "out"
    out.mkdir(parents=True, exist_ok=True)
    p = out / "hub-layout.svg"
    p.write_text(draw_layout(ADOPTED))
    print(f"wrote {p.relative_to(S.ROOT)}")

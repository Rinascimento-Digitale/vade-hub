"""Annotated SVG top-plan and cross-section drawings of Vade Hub (Envelope A Pure & Envelope B Charta E-Ink)."""
from . import stack as S
from .checks import envelope_report
from .params import ADOPTED, ENVELOPES


def draw_layout(key: str = ADOPTED) -> str:
    env = ENVELOPES[key]
    rep = envelope_report(key)
    rep_b = envelope_report("B")
    s = 4.2
    w, h = 640, 470
    cx, top_cy = 320, 185

    cw, ch = env.case_x * s, env.case_y * s
    x0, y0 = cx - cw / 2, top_cy - ch / 2

    ls_w, ls_h = env.lens_slot_x * s, env.lens_slot_y * s
    ls_x, ls_y = cx - ls_w / 2, y0 + 2.6 * s

    cl_w, cl_h = env.clip_well_x * s, env.clip_well_y * s
    fy_center = y0 + ch - 2.6 * s - env.ring_well_d * s / 2 + 1.5 * s
    cl_y = fy_center - cl_h / 2
    cl_lx = cx - env.clip_center_x * s - cl_w / 2
    cl_rx = cx + env.clip_center_x * s - cl_w / 2

    rw_r = (env.ring_well_d / 2) * s
    rp_r = (env.ring_post_d_core / 2) * s

    sec_y0 = 368
    sec_w, sec_h = env.case_y * s * 1.4, env.case_z * s * 1.4
    sx0 = cx - sec_w / 2

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="20" y="24" font-family="sans-serif" font-size="12.5" font-weight="bold">'
        f'Vade hub — A Pure ({env.case_x}×{env.case_y}×{env.case_z} mm, {rep["mass"]["total_loaded_pocket_g"]} g) '
        f'&amp; B Charta E-Ink (25.8 mm, {rep_b["mass"]["total_loaded_pocket_g"]} g)</text>',

        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="{env.corner_r * s:.1f}" fill="#f1f5f9" stroke="#0f172a" stroke-width="2.5"/>',
        # Right-sidewall flush zirconia-ceramic NFC / contactless payment & RF window
        f'<rect x="{x0 + cw - 4.5:.1f}" y="{ls_y + 28:.1f}" width="6.5" height="{25.6 * s:.1f}" rx="3" fill="#1e293b" stroke="#dab87e" stroke-width="1.4"/>',
        f'<text x="{x0 + cw - 11:.1f}" y="{ls_y + 28 + 12.8 * s:.1f}" text-anchor="end" font-family="sans-serif" font-size="8.2" font-weight="bold" fill="#334155">NFC Pay</text>',
        # Left-sidewall flush magnetic aux dock (34.0 mm: GND-VBUS_AUX-GND 2.5 mm pitch + 2x N52 magnets at ±14.0 mm)
        f'<rect x="{x0 - 2.0:.1f}" y="{top_cy - 17.0 * s:.1f}" width="6.5" height="{34.0 * s:.1f}" rx="3" fill="#1e293b" stroke="#eab308" stroke-width="1.4"/>',
        f'<circle cx="{x0 + 1.2:.1f}" cy="{top_cy - 14.0 * s:.1f}" r="2.6" fill="#94a3b8" stroke="#475569" stroke-width="0.9"/>',
        f'<circle cx="{x0 + 1.2:.1f}" cy="{top_cy - 2.5 * s:.1f}" r="2.2" fill="#eab308"/>',
        f'<circle cx="{x0 + 1.2:.1f}" cy="{top_cy:.1f}" r="2.2" fill="#eab308"/>',
        f'<circle cx="{x0 + 1.2:.1f}" cy="{top_cy + 2.5 * s:.1f}" r="2.2" fill="#eab308"/>',
        f'<circle cx="{x0 + 1.2:.1f}" cy="{top_cy + 14.0 * s:.1f}" r="2.6" fill="#94a3b8" stroke="#475569" stroke-width="0.9"/>',

        # Dashed outline of Variant B rear 3.7" (93.0 x 53.0 mm) E-Ink window on backplate
        f'<rect x="{cx - 93.0 * s / 2:.1f}" y="{top_cy - 3 * s - 53.0 * s / 2:.1f}" width="{93.0 * s:.1f}" height="{53.0 * s:.1f}" rx="11" fill="none" stroke="#64748b" stroke-width="1.3" stroke-dasharray="6,4"/>',

        # Rear Upper Bay: Vade lens pince-nez
        f'<rect x="{ls_x:.1f}" y="{ls_y:.1f}" width="{ls_w:.1f}" height="{ls_h:.1f}" rx="18" fill="#e0f2fe" fill-opacity="0.88" stroke="#0284c7" stroke-width="1.8"/>',
        f'<ellipse cx="{cx - 98:.1f}" cy="{ls_y + ls_h / 2 + 4:.1f}" rx="82" ry="58" fill="#bae6fd" fill-opacity="0.55" stroke="#0369a1" stroke-width="1.4"/>',
        f'<ellipse cx="{cx + 98:.1f}" cy="{ls_y + ls_h / 2 + 4:.1f}" rx="82" ry="58" fill="#bae6fd" fill-opacity="0.55" stroke="#0369a1" stroke-width="1.4"/>',
        f'<path d="M {cx - 24:.1f} {ls_y + 38:.1f} Q {cx:.1f} {ls_y + 18:.1f} {cx + 24:.1f} {ls_y + 38:.1f}" fill="none" stroke="#0f172a" stroke-width="4" stroke-linecap="round"/>',
        f'<circle cx="{cx - 98 - 11:.1f}" cy="{ls_y + 22:.1f}" r="3" fill="#eab308" stroke="#713f12"/>',
        f'<circle cx="{cx - 98:.1f}" cy="{ls_y + 22:.1f}" r="3" fill="#eab308" stroke="#713f12"/>',
        f'<circle cx="{cx - 98 + 11:.1f}" cy="{ls_y + 22:.1f}" r="3" fill="#eab308" stroke="#713f12"/>',
        f'<text x="{cx:.1f}" y="{ls_y + ls_h - 10:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.8" font-weight="bold" fill="#0c4a6e">'
        f'Vade lens bay (106×39.5×8.6 mm + lid stowage groove for magnetic Ombraz nape sport cord)</text>',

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

        # Exterior rotated label for Left-sidewall Magnetic Aux Dock (zero overlap with interior bays)
        f'<text x="{x0 - 10:.1f}" y="{top_cy:.1f}" text-anchor="middle" font-family="sans-serif" font-size="8.4" font-weight="bold" fill="#713f12" transform="rotate(-90 {x0 - 10:.1f} {top_cy:.1f})">Mag Dock (Pendant / Band · ±14 mm)</text>',

        # Front stereo speakers (15x11x3.5 mm), stereo mics, vermilion recording slider, USB-C & nano-SIM
        f'<rect x="{cx - 35 * s - 31.5:.1f}" y="{y0 + ch - 18:.1f}" width="63" height="14" rx="3" fill="#fee2e2" stroke="#991b1b" stroke-width="1.4"/>',
        f'<text x="{cx - 35 * s:.1f}" y="{y0 + ch - 8:.1f}" text-anchor="middle" font-family="sans-serif" font-size="8.2" font-weight="bold" fill="#991b1b">SPK L 15×11</text>',
        f'<rect x="{cx + 35 * s - 31.5:.1f}" y="{y0 + ch - 18:.1f}" width="63" height="14" rx="3" fill="#fee2e2" stroke="#991b1b" stroke-width="1.4"/>',
        f'<text x="{cx + 35 * s:.1f}" y="{y0 + ch - 8:.1f}" text-anchor="middle" font-family="sans-serif" font-size="8.2" font-weight="bold" fill="#991b1b">SPK R 15×11</text>',
        f'<rect x="{cx - 56:.1f}" y="{y0 + ch - 5:.1f}" width="24" height="6" rx="2" fill="#dc2626"/>',
        f'<rect x="{cx + 16:.1f}" y="{y0 + ch - 5:.1f}" width="34" height="6" rx="2" fill="#334155"/>',
        f'<text x="{cx:.1f}" y="{y0 + ch + 14:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#334155">'
        f'Front edge: Stereo Speakers (L/R) · 2× T5838 Mics · Vermilion Rec Slider + HW Privacy LED · SIM · USB-C</text>',

        # Side cross-section schematic (Y-Z)
        f'<text x="20" y="352" font-family="sans-serif" font-size="11.2" font-weight="bold">Y–Z Cross-section (24.5 mm Env A / 25.8 mm Env B with flush rear 3.7" 416×240 bistable E-Ink)</text>',
        f'<rect x="{sx0:.1f}" y="{sec_y0:.1f}" width="{sec_w:.1f}" height="{sec_h:.1f}" rx="14" fill="#f1f5f9" stroke="#0f172a" stroke-width="2"/>',
        f'<rect x="{sx0 + 10:.1f}" y="{sec_y0 + 8:.1f}" width="{sec_w * 0.54:.1f}" height="34" rx="5" fill="#bae6fd" stroke="#0284c7"/>',
        f'<text x="{sx0 + 10 + sec_w * 0.27:.1f}" y="{sec_y0 + 28:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#0c4a6e">Vade lens (8.6 mm Z)</text>',
        f'<rect x="{sx0 + 10:.1f}" y="{sec_y0 + 48:.1f}" width="{sec_w * 0.54:.1f}" height="40" rx="5" fill="#fde68a" stroke="#b45309"/>',
        f'<text x="{sx0 + 10 + sec_w * 0.27:.1f}" y="{sec_y0 + 71:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#78350f">3500 mAh + LTE + Linux (11.1 mm Z)</text>',
        f'<rect x="{sx0 + 18:.1f}" y="{sec_y0 + sec_h - 6:.1f}" width="{sec_w * 0.68:.1f}" height="5" rx="2" fill="#e2e8f0" stroke="#475569" stroke-dasharray="3,2"/>',
        f'<rect x="{sx0 + sec_w * 0.58:.1f}" y="{sec_y0 + 8:.1f}" width="{sec_w * 0.39:.1f}" height="80" rx="8" fill="#dcfce7" stroke="#15803d"/>',
        f'<text x="{sx0 + sec_w * 0.775:.1f}" y="{sec_y0 + 46:.1f}" text-anchor="middle" font-family="sans-serif" font-size="9.2" fill="#14532d">Clips, Ring &amp; Front</text>',
        f'<text x="{sx0 + sec_w * 0.775:.1f}" y="{sec_y0 + 59:.1f}" text-anchor="middle" font-family="sans-serif" font-size="8.8" fill="#991b1b">Stereo Speakers/Mics</text>',
        '</svg>',
    ]
    return "\n".join(svg)


if __name__ == "__main__":
    out = S.ROOT / "mechanical" / "out"
    out.mkdir(parents=True, exist_ok=True)
    p = out / "hub-layout.svg"
    p.write_text(draw_layout(ADOPTED))
    print(f"wrote {p.relative_to(S.ROOT)}")

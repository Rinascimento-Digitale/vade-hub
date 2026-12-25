# Vade hub: design

Status: first parametric design on paper, verified against the mechanical envelopes of
`manent-ring`, `manent-clip`, and `vade-lens` (both HUD and Vision variants).

## Single-lid, two-zone mechanical architecture

Opening the clamshell lid exposes all four wearables on a single plane — no stacked trays to lift:

- **Rear Zone (`106 × 39.5 mm`):**
  - **Upper bay (`8.6 mm` clear Z):** flat padded cradle for `vade-lens` (`7.4 mm` HUD-only or
    `7.8 mm` HUD+Camera) with magnetic bridge alignment and 3 spring pogo pins (`GND-VBUS_LENS-GND`).
  - **Lower bay (`11.1 mm` clear Z underneath `1.2 mm` septum):** `3,500 mAh` LiPo pouch cell on
    the left (`56 × 36 × 6.8 mm` + 8% swell) and the 4-layer RF wing (`Quectel EG25-G` LTE +
    `nRF5340-QKAA` LE Audio + `LBEE5KL1DX` Wi-Fi) on the right.
- **Front Zone:**
  - **Left & Right full-depth wells (`29.0 × 23.5 × 20.4 mm`):** sculpted cradles for Left and
    Right `manent-clip` earbuds (`26.2 × 19.9 × 19.8 mm`), dictating the `24.5 mm` closed case height.
  - **Center magnetic ring post (`Ø 31.5 × 11.5 mm` top well):** reuses the 3-bar magnetic post
    from `manent-ring/docs/charging.md` (with interchangeable size collar for US 8–13).
  - **Underneath the ring post (`8.2 mm` clear Z):** front stem of the L-shaped 4-layer PCB
    carrying `OSD32MP157C-512M` Linux SiP, 8 GB eMMC, `BQ25895` charger/boost, USB-C, and nano-SIM.

## Audio, cellular & Genius dataflow

1. **Zero-Linux-wake VoLTE calls:** `EG25-G` asserts `LTE_RI_WAKE` on incoming call and routes
   digital VoLTE audio over `PCM` directly into `nRF5340-QKAA`, which streams stereo **Bluetooth
   LE Audio (LC3 / CIS)** to `manent-clip` L/R while sending caller ID to `vade-lens`.
2. **Automatic ring/clip mic handoff:** `nRF5340-QKAA` acts as central BLE coordinator; whenever
   `manent-ring` is worn, it commands `manent-clip` to cut `VMIC` (`LSOUT1` off), and captures
   push-to-talk voice straight from the ring.
3. **Genius Personal OS bridge:** at home `LBEE5KL1DX` Wi-Fi talks directly to `Genius` (`:8770`)
   and Home Assistant (`Limen`); outdoors `EG25-G` keeps a lightweight WireGuard/Tailscale tunnel.

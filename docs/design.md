# Vade hub: design

Status: first parametric design on paper, verified against the mechanical envelopes of
`manent-ring`, `manent-clip`, and `vade-lens` across both Hub variants (**A Pure** and **B Charta E-Ink**).

## Single-lid, two-zone mechanical architecture + standalone front acoustics

Opening the clamshell lid exposes all four wearables on a single plane — no stacked trays to lift:

- **Rear Zone (`106 × 39.5 mm`):**
  - **Upper bay (`8.6 mm` clear Z) + Lid sport-cord keeper:** flat padded cradle for `vade-lens`
    (`7.4 mm` HUD-only or `7.8 mm` HUD+Camera) with magnetic bridge alignment and 3 spring pogo
    pins (`GND-VBUS_LENS-GND`), while the inner face of the clamshell lid features a **recessed
    racetrack keeper groove** stowing the `1.4 g` detachable magnetic *Ombraz*-style flat nape
    sport cord (`0.9 mm` thick woven ribbon + 2 titanium magnetic ferrules, zero contact with the
    lenses below).
  - **Lower bay (`11.1 mm` clear Z underneath `1.2 mm` septum):** `3,500 mAh` LiPo pouch cell on
    the left (`56 × 36 × 6.8 mm` + 8% swell) and the 4-layer RF wing (`Quectel EG25-G` LTE +
    `nRF5340-QKAA` LE Audio + `LBEE5KL1DX` Wi-Fi + `NXP PN7160B1HN` 13.56 MHz NFC + `SE050C1HQ1`
    EAL6+ Payment Secure Element + `J3` E-Ink FPC) on the right, paired with a **flush `25.6 × 8.0 mm`
    dark zirconia-ceramic dielectric window** on the right sidewall (`X = +58.0 mm`) that serves both
    as the contactless POS / transit / Limen tap zone and as a low-loss RF aperture for internal antennas.
- **Front Zone:**
  - **Left & Right full-depth wells (`29.0 × 23.5 × 20.4 mm`):** sculpted cradles for Left and
    Right `manent-clip` earbuds (`26.2 × 19.9 × 19.8 mm`).
  - **Front-Left & Front-Right acoustic chambers (`18.0 × 4.5 × 14.0 mm` ahead of the clip wells):**
    house two vertically mounted `CUI CMS-151135-078SP-67` (`15.0 × 11.0 × 3.5 mm`) IP67 sealed
    micro-speakers firing through twin micro-perforated front grilles, paired with two far-field
    1.8 V `TDK T5838` PDM MEMS microphones (`32.5 mm` baseline), the **vermilion recording slide switch
    (`Alps SSSS811101`)**, and its **hardware-wired privacy LED**.
  - **Center magnetic ring post (`Ø 31.5 × 11.5 mm` top well):** reuses the 3-bar magnetic post
    from `manent-ring/docs/charging.md` (core `Ø 17.63 mm` for US 8 + snap-on sleeves for US 9–13).
  - **Underneath the ring post (`8.2 mm` clear Z):** front `38 × 30.5 mm` stem of the L-shaped 4-layer
    PCB carrying `OSD32MP157C-512M` Linux SiP, 8 GB eMMC, `BQ25895` charger/boost, `2× MAX98357A`
    speakerphone amplifiers, `TPS22919` mic load switch, USB-C, and exterior nano-SIM.

## Standalone Plaud / Manent-Card tabletop mode & speakerphone

Laying the closed Vade Hub on a meeting table or desk replaces a separate **Manent Card / Plaud Note**:
- Sliding `SW2` ON (or answering a ringing call on hands-free speakerphone via `SW1`) enables
  `TPS22919` (`U14`) through hardware Schottky-OR `D3`, powering `VMIC_HUB` (`1.8 V`) for stereo
  `MK1`/`MK2` (`T5838`) capture directly to the 8 GB eMMC.
- Front privacy LED `D2` (`Rohm SML-P11UT`, fed from `VSYS` via `R16 = 2.2 kΩ`) has its cathode
  switched to `GND` by dedicated N-MOSFET `Q2` (`PMZB290UNE2`, `Vgs(th) < 0.95 V`) whose gate is
  hard-wired directly to `VMIC_HUB` (`1.8 V`) with zero GPIO in series: **neither physical slider
  nor firmware speakerphone mode can power the hub microphones without lighting the recording LED**.

## Variant B (*Charta*): Flush rear 3.7-inch (`416×240`) bistable E-Ink (`+1.3 mm`)

- Mounts a `Good Display GDEY037T03` (`3.7"`, `416×240 px`, `UC8253`, 4-grayscale + `0.3 s` fast
  partial refresh, `81.54 × 47.04 mm` active area, `93.0 × 53.0 × 1.02 mm` module, **0 mW static hold**)
  + `0.50 mm` matte anti-glare cover glass flush inside a `1.6 mm` exterior pocket on the **solid
  rear/bottom backplate** (`floor_z = 3.1 mm`, keeping `1.5 mm` solid structural aluminum behind the
  panel and `11.5 mm` solid bezel inside the `R12` corners).
- Covering **3.4× more active surface** than a `2.13"` badge without adding a single tenth of a
  millimetre in thickness, the `3.7"` e-paper sheet comfortably displays live Plaud meeting bullet
  points, daily calendar agenda, full messages, boarding QR passes, and 4-wearable charge bars while
  remaining completely reflective, feed-free, and zero-hinge-ribbon.

# Vade hub: design

Status: first parametric design on paper, verified against the mechanical envelopes of
`manent-ring`, `manent-clip`, and `vade-lens` across both Hub variants (**A Pure** and **B Charta E-Ink**).

## Single-lid, two-zone mechanical architecture + standalone front acoustics

Opening the clamshell lid exposes all four wearables on a single plane — no stacked trays to lift:

- **Rear Zone (`106 × 39.5 mm`):**
  - **Upper bay (`8.6 mm` clear Z) + Lid sport-cord keeper:** flat padded cradle for `vade-lens`
    (`7.4 mm` HUD-only or `7.8 mm` HUD+Camera) with magnetic bridge alignment and 3 spring pogo
    pins (`GND-VBUS_LENS-GND`), while the inner face of the clamshell lid features a **recessed
    racetrack keeper groove** stowing the `1.4 g` detachable magnetic *Ombraz*-style micro-elastic flat nape
    sport cord (`3.0 × 0.45 mm` nylon-elastane ribbon, `420–550 mm` adjustable with a flat titanium cinch slider,
    folded in a `0.90 mm`-thick double loop + 2 titanium magnetic ferrules, zero contact with the
    lenses below).
  - **Lower bay (`11.1 mm` clear Z underneath `1.2 mm` septum):** `3,500 mAh` LiPo pouch cell on
    the left (`56 × 36 × 6.8 mm` + 8% swell) and the 4-layer RF wing (`Quectel EG25-G` LTE +
    `nRF5340-QKAA` LE Audio + `LBEE5KL1DX` Wi-Fi + `NXP PN7160B1HN` 13.56 MHz NFC + `SE050C1HQ1`
    EAL6+ Payment Secure Element + `Panasonic EVQWKA001` 15-detent mechanical quadrature edge
    jog-wheel + `J3` E-Ink FPC) on the right, paired on the right sidewall (`X = +58.0 mm`) with a
    **flush `25.6 × 8.0 mm` dark zirconia-ceramic dielectric NFC/RF window** and a **recessed knurled
    jog-wheel thumb slot** (`Y = -3.0 mm`, **0 mW** static standby: scrolls 3.7" E-Ink pages/notes &
    selects items with one click on *Charta*, and adjusts speakerphone/call volume tactilely on *Pure*).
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

- **Left Sidewall (`X = -58.0 mm`, `Y = 0.0 mm`, flush `34.0 × 6.2 × 2.05 mm` magnetic aux dock):**
  - Centered on the `54 mm` dead-flat section of the left anodized sidewall (`24.5–25.8 mm` tall)
    inside a `2.40 mm` deep pocket (`1.15 mm` solid aluminum backing wall + sealed `2.2 × 8.0 × 1.4 mm`
    FPC pass-through slot into `rear_lower_cav`), with zero protrusion beyond the `116.0 mm` pocket
    envelope and zero hinge flex cable.
  - Houses **3× IP67 sealed low-profile spring pogo pins (`GND — VBUS_AUX — GND`, `2.5 mm` pitch)**
    flanked by **2× `NdFeB N52` (`Ø 3.0 × 1.0 mm`) antisymmetric `N`/`S` alignment magnets at `±14.0 mm`**
    (matching the outboard empty end zones clear of the centered `25 mm` LiPo cell in `Vade Manent`)
    and a **3-axis I2C linear Hall sensor (`TI TMAG5273A1QDBVR`, `U20`, 1.8 V `I2C1`)**
    mounted on the side-dock rigid-flex right behind the center pogo pin (routed ~45 mm to 6-pin FPC
    connector `J4` + 5th switch `U19` on the front PCB stem).
  - **Overnight & travel ergonomics for optional `Vade Manent` (`40 × 26 mm` unified pendant/wristband capsule with internal 6-axis IMU for chest posture, resting respiration & double-tap stone bookmarks):**
    snaps horizontally onto the left flank for **single-cable USB-C** overnight charging of Vade
    Hub + all 5 wearables (while **Vade Ring** remains on the finger overnight to record sleep,
    HRV, skin temperature, and SpO₂ locally onto Vade Hub with zero cloud lock-in, topping up on
    the center magnetic post in ~35–45 minutes while showering).
  - **Pocket safety (`0 V` at rest):** `VBUS_AUX` is switched by a dedicated 5th `STMPS2151STR` (`U19`)
    with a `100 kΩ` pull-down (`R32`) on `EN_AUX` and bidirectional ESD TVS `D7` (`ESD230-B1-W0201`)
    placed directly on the side-dock rigid-flex at `J_AUX_2`: `U20` subtracts the Hub's static `B_0`
    baseline (`~0.6 mT` at `Y = 0` from the `±14.0 mm` magnets) and gates `EN_AUX` strictly on the
    calibrated paired-dipole `ΔB_y` signature (`B_x ≈ 0`, rejecting pocket keys), keeping the exposed
    sidewall contacts at `0 V` / high-Z whenever undocked.

## Standalone tabletop meeting recorder & speakerphone

Laying the closed Vade Hub on a meeting table or desk acts as a standalone stereo meeting recorder (retiring any separate recorder card):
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
  millimetre in thickness, the `3.7"` e-paper sheet comfortably displays live meeting summary bullet
  points, daily calendar agenda, full messages, boarding QR passes, and 4-wearable charge bars while
  remaining completely reflective, feed-free, and zero-hinge-ribbon.

# Vade hub: cellular pocket phone, 4-wearable dock & standalone Plaud/Manent-Card recorder

Hardware design of **Vade hub**: a `116 × 78 × 24.5–25.8 mm` pocket cellular core and multi-device
charging case that connects to the 4G LTE / VoLTE network, doubles as a **standalone tabletop
voice recorder (Manent Card / Plaud Note replacement) and stereo speakerphone**, and coordinates
four docked wearables:

1. **`manent-ring`** (`Ø 24.2–28.2 × 8.0 mm`, docked on the central 3-bar magnetic post)
2. **2× `manent-clip`** (`26.2 × 19.9 × 19.8 mm` open-ear LE Audio ear-cuffs, docked in left & right wells)
3. **`vade-lens` (*Vide*)** (`104 × 38 × 7.4–7.8 mm` pince-nez micro-HUD eyewear, docked flat in the upper bay — compatible with both Variant A HUD-only and Variant B HUD+Camera — plus a **recessed lid stowage groove** for its `1.4 g` detachable magnetic *Ombraz*-style flat nape sport cord)

## Two variants on one shared 4-layer FR4 mainboard

- **Envelope A (`pure`, adopted, `116.0 × 78.0 × 24.5 mm`, ~185.6 g loaded):** pure screenless anodized pebble.
- **Envelope B (`eink` / *Charta*, `116.0 × 78.0 × 25.8 mm`, ~199.5 g loaded):** adds a generous flush rear **3.7-inch `416×240` 4-grayscale bistable E-Ink window** (`Good Display GDEY037T03` / `UC8253`, `81.5 × 47.0 mm` active e-paper, `0.3 s` partial refresh, **0 mW static hold**) + 2 tactile buttons on the solid backplate (zero hinge flex cable!) for meeting summary & recording timer, daily agenda, full messages, boarding QR codes, and 4-wearable battery status.

Both variants include **2× `TDK T5838` stereo far-field 1.8V PDM microphones** (`32.5 mm` front baseline),
the **physical vermilion slide switch (`Alps SSSS811101`) + hardware-wired recording privacy LED**
(`PMZB290UNE2` gate tied straight to `1.8V VMIC_HUB`), **2× `MAX98357A` Class-D I2S amplifiers** driving
**2× `CUI CMS-151135` sealed micro-speakers**, and **13.56 MHz contactless NFC + EAL6+ Payment Secure
Element** (`NXP PN7160B1HN` + `SE050C1HQ1` behind a flush right-sidewall zirconia-ceramic dielectric
window for POS payments, transit passes, Limen locks, and passive tag reading/provisioning).

All four docked devices share the symmetric **3-contact `GND-VBUS-GND` 5 V charging interface**
(isolated per bay via `STMPS2151STR` switches), and every IC in the BOM is a **public, off-the-shelf
part with no NDA**.

Nothing here has been built or measured on a bench yet. This is a first engineering design on
paper, checked by parametric scripts.

| What | Where |
| --- | --- |
| Design document: single-lid layout, standalone audio/Plaud mode, Variant B rear E-Ink | [docs/design.md](docs/design.md) |
| Space & mass budget (Variants A & B, < 196 g loaded with all 4 wearables) | [docs/space-budget.md](docs/space-budget.md) |
| Power & multi-day autonomy budget (~4.3 days mixed use, 0 mW static E-Ink hold) | [docs/power-budget.md](docs/power-budget.md) |
| Open engineering questions | [docs/open-questions.md](docs/open-questions.md) |
| Public off-the-shelf BOM & 3,500 mAh cell | [parts/parts.yaml](parts/parts.yaml) |
| Circuit as data | [electrical/gen/design.py](electrical/gen/design.py) |
| Interactive 3D preview (Variants A, B, and printable cradle) | [view.html](view.html) |

## Build

```
make all        # schematic, electrical lint, floorplan, pytest, fit, drawings, STEP + STLs, view.html
make test       # pytest suite
```

## Licences

Hardware under CERN-OHL-S v2 (`LICENSE`), documents under CC BY-SA 4.0 (`LICENSE-docs`).

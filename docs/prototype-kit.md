# Ergonomic pocket-feel prototype kit (`proto-kit`)

Before spinning PCBs, print the calibrated two-piece shells in `mechanical/out/proto-kit/` (`make proto`) to test real pocket ergonomics, single-hand side jog-wheel reach, and exact loaded weight (`185.6 g` Pure / `199.5 g` Charta 3.7" E-Ink) for a full weekend.

## Files generated (`mechanical/out/proto-kit/`)

- `proto-hub-A-pure-bottom.stl` + `proto-hub-A-pure-top.stl` (`116.0 × 78.0 × 24.5 mm`)
- `proto-hub-B-charta-bottom.stl` + `proto-hub-B-charta-top.stl` (`116.0 × 78.0 × 25.8 mm`, includes a `0.4 mm` recessed `93 × 53 mm` backplate frame so you can tape in a 1:1 laser-printed `81.5 × 47 mm` paper mockup of the 3.7" `416×240` E-Ink UI!)
- `calibration-manifest.json` (exact ballast recipe computed from solid volume)

## Print & household ballast instructions (no custom weights required)

1. **Print settings:** standard PLA, `0.20 mm` layers, **3 perimeters**, **20% gyroid infill**, no supports needed (print bottom shell flat on its floor, top lid upside-down).
2. **Drop-in ballast (reproduces both total mass and battery-left / RF-right center of gravity):**
   - **Rear-left dual cylindrical cradles:** drop in **2× standard AA alkaline batteries** (`2 × 23.5 g = 47.0 g`, matching the `52 g` `3,500 mAh` LiPo pouch location) with a strip of tape so they do not rattle.
   - **Front & rear-right Ø26.5 mm coin wells:** drop in the number of **2 € coins** (`8.5 g` each, or 0.50 € coins at `7.8 g`) listed in `calibration-manifest.json` (weigh on a kitchen scale and add/remove one coin to hit `186 g` for Pure or `200 g` for Charta within `±2 g`).
3. **Snap shut:** press the four alignment pins of `top.stl` into `bottom.stl`. Test front-pocket jeans carry, tabletop stability, and thumb/index reach on the right-sidewall jog-wheel notch.

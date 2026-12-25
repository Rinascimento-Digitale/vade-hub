# Vade hub: screenless cellular pocket phone & 4-wearable charging dock

Hardware design of **Vade hub**: a screenless `116 × 78 × 24.5 mm` pocket phone and multi-device
charging case that connects to the 4G LTE / VoLTE cellular network and acts as the central compute
and Bluetooth LE Audio hub for:

1. **`manent-ring`** (`Ø 24.2–28.2 × 8.0 mm`, docked on the central 3-bar magnetic post)
2. **2× `manent-clip`** (`26.2 × 19.9 × 19.8 mm` open-ear LE Audio ear-cuffs, docked in left & right wells)
3. **`vade-lens` (*Vide*)** (`104 × 38 × 7.4–7.8 mm` pince-nez micro-HUD eyewear, docked flat in the upper bay — compatible with both Variant A HUD-only and Variant B HUD+Camera)

All four devices share the exact same **3-contact symmetric `GND-VBUS-GND` 5 V charging interface**
(isolated per bay via `STMPS2151STR` current-limited switches) and every IC in the bill of
materials is a **public, off-the-shelf part with no NDA** (`Octavo OSD32MP157C-512M` Linux SiP +
`Quectel EG25-G` LTE/VoLTE/GNSS + `Nordic nRF5340-QKAA` LE Audio CIS master + `Murata LBEE5KL1DX`
Wi-Fi + `TI BQ25895` charger/boost) routable on a standard 4-layer FR4 PCB without laser microvias.

Nothing here has been built or measured on a bench yet. This is a first engineering design on
paper, checked by parametric scripts.

| What | Where |
| --- | --- |
| Design document: single-lid layout, cellular/LE Audio bridge, Genius integration | [docs/design.md](docs/design.md) |
| Space & mass budget (116 × 78 × 24.5 mm, ~180 g loaded with all 4 wearables) | [docs/space-budget.md](docs/space-budget.md) |
| Power & multi-day autonomy budget (~4.6 days without a smartphone screen) | [docs/power-budget.md](docs/power-budget.md) |
| Open engineering questions | [docs/open-questions.md](docs/open-questions.md) |
| Public off-the-shelf BOM & 3,500 mAh cell | [parts/parts.yaml](parts/parts.yaml) |
| Circuit as data | [electrical/gen/design.py](electrical/gen/design.py) |
| Interactive 3D preview (open dock with all 4 wearables vs printable cradle) | [view.html](view.html) |

## Build

```
make all        # schematic, electrical lint, floorplan, pytest, fit, drawings, STEP + STLs, view.html
make test       # pytest suite
```

## Licences

Hardware under CERN-OHL-S v2 (`LICENSE`), documents under CC BY-SA 4.0 (`LICENSE-docs`).

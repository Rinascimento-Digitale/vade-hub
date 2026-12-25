# Open questions

1. **Cellular SAR & internal FPC antenna detuning:** measure `Taoglas FXUB63` return loss along the
   side/rear wall with the `3,500 mAh` cell, docked wearables, and Variant B's rear E-Ink panel in
   place, and verify specific absorption rate (SAR) compliance for in-pocket VoLTE calls.
2. **Full-duplex acoustic echo cancellation (AEC) on tabletop speakerphone:** tune WebRTC / SpeexDSP
   AEC between the front `CMS-151135` stereo micro-speakers (`±35 mm`) and the `T5838` stereo PDM
   microphones (`±16.25 mm`, `32.5 mm` baseline), and verify silicone boot sealing around the speaker gasket ports so
   internal case vibration does not couple directly into `MK1`/`MK2`.
3. **Interchangeable ring-post sleeve:** `manent-ring` bore ranges from `18.13 mm` (US 8) to
   `22.20 mm` (US 13); validate snap-fit polycarbonate sleeves around the `17.63 mm` core post.
4. **Dock full-charge auto-shutoff:** read per-wearable SoC over BLE so `OSD32MP157C` disables
   `BQ25895` `OTG` 5.1 V boost (`DOCK_BOOST_EN=0`) once all docked wearables reach 100%.
5. **Rear 3.7" E-Ink cover lens impact resistance (Variant B):** test `0.50–0.55 mm` chemically
   strengthened anti-glare aluminosilicate glass over `GDEY037T03` (`93.0 × 53.0 mm`) against pocket keys and coins.
6. **Left-sidewall magnetic aux dock (`AUX`) 3-axis Hall calibration & IP67 seal:** characterize
   `TMAG5273A1` (`U20`) baseline subtraction (`B_0 ≈ 0.6 mT` from the Hub's own `±14.0 mm` `Ø 3 × 1 mm`
   `NdFeB N52` magnets) and the `ΔB_y` / `B_x ≈ 0` acceptance window for docked `manent-pendant` and
   `manent-band` so pocket keys never assert `EN_AUX`, and verify IP67 O-ring sealing around the 3
   low-profile spring pogo pins and the FPC pass-through slot.

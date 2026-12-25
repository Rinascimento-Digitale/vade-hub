# Open questions

1. **Cellular SAR & internal FPC antenna detuning:** measure `Taoglas FXUB63` return loss along the
   polycarbonate side/rear wall with the `3,500 mAh` cell and docked wearables in place, and verify
   specific absorption rate (SAR) compliance for in-pocket VoLTE calls.
2. **Interchangeable ring-post sleeve:** `manent-ring` bore ranges from `18.13 mm` (US 8) to
   `22.20 mm` (US 13); design a snap-fit slip-over polycarbonate collar around a common `17.6 mm`
   core post + extended spring shoe stroke so one hub SKU fits all ring sizes.
3. **Dock full-charge auto-shutoff:** read per-wearable SoC over BLE (or sense < 3 mA tail current)
   so `OSD32MP157C` disables `BQ25895` `OTG` 5.1 V boost once all docked wearables reach 100%,
   avoiding continuous boost quiescent current in the pocket.
4. **Thermal dissipation during USB-C fast charge:** limit `BQ25895` input current to 1.5 A inside
   the closed polycarbonate shell until internal NTC rise under simultaneous LTE + charging is measured.

"""Parametric mechanical envelope for Vade Hub: screenless pocket cellular hub & 4-wearable charger.

All dimensions in millimetres. Single-lid two-zone layout (zero removable trays):
- Rear Zone:
    * Upper flat bay (8.6 mm clear Z): Vade lens pince-nez (both Variant A 7.4 mm & Variant B 7.8 mm)
    * Mid-floor septum (1.2 mm)
    * Lower bay (11.1 mm clear Z): Left = 3500 mAh LiPo pouch cell; Right = 4-layer LTE/Wi-Fi/BLE wing
- Front Zone (separated from Rear Zone by a solid 2.6 mm structural rib):
    * Left full-depth well (20.4 mm clear Z): Left Manent clip (26.2 x 19.9 x 19.8 mm)
    * Center upper post bay (11.5 mm clear Z): Manent ring (US 8..13) on Ø17.63 mm core 3-bar magnetic post
    * Center lower bay under ring floor (8.2 mm clear Z): Linux SiP + eMMC + charger/boost + USB-C + nano-SIM
    * Right full-depth well (20.4 mm clear Z): Right Manent clip (26.2 x 19.9 x 19.8 mm)
"""
from dataclasses import dataclass

WEARABLES = {
    "vade_lens_A": (104.0, 37.5, 7.4, 10.8),
    "vade_lens_B": (104.0, 38.0, 7.8, 12.16),
    "manent_clip": (26.2, 19.9, 19.8, 5.07),
    "manent_ring_us13": (28.2, 28.2, 8.0, 3.60),
}


@dataclass(frozen=True)
class HubEnvelope:
    key: str
    cell_key: str
    case_x: float
    case_y: float
    case_z: float
    wall_xy: float
    floor_z: float
    lid_wall_z: float
    septum_z: float
    corner_r: float
    lens_slot_x: float
    lens_slot_y: float
    lens_slot_z: float
    clip_well_x: float
    clip_well_y: float
    clip_well_z: float
    clip_center_x: float
    ring_well_d: float
    ring_well_z: float
    ring_post_d_core: float
    ring_post_h: float
    pcb_t: float
    pcb_bottom_standoff: float
    pcb_rear_x: float
    pcb_rear_y: float
    pcb_front_x: float
    pcb_front_y: float
    bat_bay_x: float
    bat_bay_y: float

    @property
    def internal_z(self) -> float:
        return round(self.case_z - self.floor_z - self.lid_wall_z, 2)

    @property
    def rear_lower_z(self) -> float:
        return round(self.internal_z - self.lens_slot_z - self.septum_z, 2)

    @property
    def front_lower_z(self) -> float:
        return round(self.internal_z - self.ring_well_z - self.septum_z, 2)

    @property
    def pcb_area_mm2(self) -> float:
        return round(self.pcb_rear_x * self.pcb_rear_y + self.pcb_front_x * self.pcb_front_y, 1)


ENVELOPES = {
    "A": HubEnvelope(
        key="A",
        cell_key="lipo_3500",
        case_x=116.0,
        case_y=78.0,
        case_z=24.5,
        wall_xy=1.8,
        floor_z=1.8,
        lid_wall_z=1.8,
        septum_z=1.2,
        corner_r=12.0,
        lens_slot_x=106.0,
        lens_slot_y=39.5,
        lens_slot_z=8.6,
        clip_well_x=29.0,
        clip_well_y=23.5,
        clip_well_z=20.4,
        clip_center_x=36.5,
        ring_well_d=31.5,
        ring_well_z=11.5,
        ring_post_d_core=17.63,   # US 8 bore (18.13) - 0.50 mm play; snap-on sleeves expand to US 9..13
        ring_post_h=10.5,
        pcb_t=1.0,
        pcb_bottom_standoff=1.8,  # clears 1.38 mm bottom nano-SIM and 1.0 mm eMMC with >= 0.42 mm floor air gap
        pcb_rear_x=45.0,
        pcb_rear_y=37.0,
        pcb_front_x=32.0,
        pcb_front_y=27.0,
        bat_bay_x=58.0,
        bat_bay_y=37.0,
    ),
}

ADOPTED = "A"

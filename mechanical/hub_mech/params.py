"""Parametric mechanical envelopes for Vade Hub: cellular pocket hub, 4+1 wearable dock,
standalone tabletop meeting & voice recorder, and stereo speakerphone.

Two variants share the exact same internal docking bays and 4-layer L-shaped FR4 mainboard:
- Envelope A (`pure`, adopted): 116.0 x 78.0 x 24.5 mm, zero exterior screen.
- Envelope B (`eink` / *Charta*): 116.0 x 78.0 x 25.8 mm (+1.3 mm rear backplate bay housing a flush
  3.7-inch 416x240 monochrome 4-grayscale bistable E-Ink display + 2 tactile buttons, 0 mW static power).

Both envelopes integrate:
- Front-left and front-right sealed acoustic chambers for 2x 15.0 x 11.0 x 3.5 mm micro-speakers
- 32.5 mm front-edge stereo far-field 1.8V T5838 PDM microphone baseline + physical vermilion recording slide
  switch (Alps SSSS811101) + hardware-wired recording privacy LED
- Single-lid two-zone layout for Vade Vide pince-nez, Manent Ring, and 2x Manent Clip earbuds.
"""
from dataclasses import dataclass

WEARABLES = {
    "vade_lens_A": (104.0, 37.5, 7.4, 10.10),
    "vade_lens_B": (104.0, 38.0, 7.8, 11.46),
    "vade_nape_cord": (83.6, 15.2, 0.9, 1.40),
    "manent_clip": (26.2, 19.9, 19.8, 5.07),
    "manent_ring_us13": (28.2, 28.2, 8.0, 3.60),
}


@dataclass(frozen=True)
class HubEnvelope:
    key: str
    variant: str
    has_eink: bool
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
    spk_chamber_x: float
    spk_chamber_y: float
    spk_chamber_z: float
    eink_recess_z: float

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


_COMMON = dict(
    cell_key="lipo_3500",
    case_x=116.0,
    case_y=78.0,
    wall_xy=1.8,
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
    ring_post_d_core=17.63,
    ring_post_h=10.5,
    pcb_t=1.0,
    pcb_bottom_standoff=1.8,
    pcb_rear_x=45.0,
    pcb_rear_y=37.0,
    pcb_front_x=38.0,
    pcb_front_y=30.5,
    bat_bay_x=58.0,
    bat_bay_y=37.0,
    spk_chamber_x=18.0,
    spk_chamber_y=4.5,
    spk_chamber_z=14.0,
)

ENVELOPES = {
    "A": HubEnvelope(
        key="A",
        variant="pure",
        has_eink=False,
        case_z=24.5,
        floor_z=1.8,
        eink_recess_z=0.0,
        **_COMMON,
    ),
    "B": HubEnvelope(
        key="B",
        variant="eink",
        has_eink=True,
        case_z=25.8,
        floor_z=3.1,      # 1.5 mm solid structural aluminum floor + 1.6 mm flush rear E-Ink bay
        eink_recess_z=1.6,
        **_COMMON,
    ),
}

ADOPTED = "A"

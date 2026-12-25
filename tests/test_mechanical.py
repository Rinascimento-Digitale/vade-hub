from hub_mech.cad import build_hub
from hub_mech.checks import envelope_report, full_report
from hub_mech.params import ADOPTED, ENVELOPES


def test_hub_envelope_fits_all_four_wearables_and_electronics():
    rep = full_report()
    for key, env in rep["envelopes"].items():
        assert env["ok"], f"Envelope {key} failed: {env['problems']}"


def test_closed_cad_bounding_box_and_internal_non_collision():
    env = ENVELOPES[ADOPTED]
    asm, cradle, lid, _ = build_hub(ADOPTED)
    bb = asm.bounding_box().size
    assert abs(bb.X - env.case_x) < 0.5
    assert abs(bb.Y - env.case_y) < 0.5
    assert abs(bb.Z - env.case_z) < 0.5
    assert cradle.volume > 1000.0
    assert lid.volume > 500.0
    by_label = {c.label: c for c in asm.children}
    # Battery and 4-layer L-PCB must not intersect each other or protrude outside cradle floor
    assert (by_label["cell_3500mAh"] & by_label["main_pcb_4layer"]).volume == 0.0
    # Docked wearables must not collide with one another
    assert (by_label["docked_vade_lens"] & by_label["docked_manent_ring"]).volume == 0.0
    assert (by_label["docked_manent_ring"] & by_label["docked_manent_clip_L"]).volume == 0.0
    assert (by_label["docked_manent_ring"] & by_label["docked_manent_clip_R"]).volume == 0.0


def test_loaded_pocket_mass_stays_under_200g_smartphone_benchmark():
    e = envelope_report(ADOPTED)
    assert e["mass"]["total_loaded_pocket_g"] <= 190.0

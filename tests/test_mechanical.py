from hub_mech.cad import build_hub
from hub_mech.checks import envelope_report, full_report
from hub_mech.params import ENVELOPES


def test_both_hub_envelopes_fit_all_wearables_speakers_and_electronics():
    rep = full_report()
    assert set(rep["envelopes"].keys()) == {"A", "B"}
    for key, env in rep["envelopes"].items():
        assert env["ok"], f"Envelope {key} failed: {env['problems']}"


def test_closed_cad_bounding_box_and_strict_zero_intersection_for_both_variants():
    for key, env in ENVELOPES.items():
        asm, cradle, lid, _ = build_hub(key)
        bb = asm.bounding_box().size
        assert abs(bb.X - env.case_x) < 0.5
        assert abs(bb.Y - env.case_y) < 0.5
        assert abs(bb.Z - env.case_z) < 0.5
        assert cradle.volume > 1000.0
        assert lid.volume > 500.0
        by_label = {c.label: c for c in asm.children}
        # Every internal module and every docked wearable must have zero 3D interference with the sculpted cradle
        for child_lbl in (
            "cell_3500mAh",
            "main_pcb_4layer",
            "speaker_box_L",
            "speaker_box_R",
            "docked_vade_lens",
            "docked_manent_ring",
            "docked_manent_clip_L",
            "docked_manent_clip_R",
            "stowed_nape_cord",
            "nfc_ceramic_window",
            "side_jog_wheel",
            "aux_magnetic_dock",
        ):
            vol = (cradle & by_label[child_lbl]).volume
            assert vol < 1e-3, f"Envelope {key}: cradle intersects {child_lbl} ({vol:.3f} mm^3)"
        assert (by_label["aux_magnetic_dock"] & by_label["cell_3500mAh"]).volume == 0.0
        assert (by_label["aux_magnetic_dock"] & by_label["docked_manent_clip_L"]).volume == 0.0
        assert (by_label["aux_magnetic_dock"] & by_label["docked_vade_lens"]).volume == 0.0
        assert (lid & by_label["stowed_nape_cord"]).volume < 1e-3
        assert (by_label["docked_vade_lens"] & by_label["stowed_nape_cord"]).volume == 0.0
        assert (by_label["cell_3500mAh"] & by_label["main_pcb_4layer"]).volume == 0.0
        assert (by_label["speaker_box_L"] & by_label["docked_manent_clip_L"]).volume == 0.0
        assert (by_label["speaker_box_R"] & by_label["docked_manent_clip_R"]).volume == 0.0
        assert (by_label["speaker_box_L"] & by_label["main_pcb_4layer"]).volume == 0.0
        assert (by_label["speaker_box_R"] & by_label["main_pcb_4layer"]).volume == 0.0
        assert (by_label["docked_vade_lens"] & by_label["docked_manent_ring"]).volume == 0.0
        assert (by_label["docked_manent_ring"] & by_label["docked_manent_clip_L"]).volume == 0.0
        assert (by_label["docked_manent_ring"] & by_label["docked_manent_clip_R"]).volume == 0.0
        if env.has_eink:
            assert (cradle & by_label["rear_eink_3in7"]).volume < 1e-3
            assert (by_label["rear_eink_3in7"] & by_label["cell_3500mAh"]).volume == 0.0
            assert (by_label["rear_eink_3in7"] & by_label["main_pcb_4layer"]).volume == 0.0


def test_loaded_pocket_mass_stays_under_200g_smartphone_benchmark():
    assert envelope_report("A")["mass"]["total_loaded_pocket_g"] <= 190.0
    assert envelope_report("B")["mass"]["total_loaded_pocket_g"] <= 200.0


def test_calibrated_pocket_prototype_kit_matches_loaded_masses():
    import json
    from pathlib import Path
    import subprocess
    import sys

    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, str(root / "tools" / "prototype_kit.py")], check=True)
    kit = root / "mechanical" / "out" / "proto-kit"
    for fn in (
        "proto-hub-A-pure-bottom.stl",
        "proto-hub-A-pure-top.stl",
        "proto-hub-B-charta-bottom.stl",
        "proto-hub-B-charta-top.stl",
    ):
        assert (kit / fn).stat().st_size > 1000
    man = json.loads((kit / "calibration-manifest.json").read_text())
    assert abs(man["A"]["ballast_recipe"]["estimated_total_g"] - man["A"]["target_loaded_g"]) <= 5.0
    assert abs(man["B"]["ballast_recipe"]["estimated_total_g"] - man["B"]["target_loaded_g"]) <= 5.0

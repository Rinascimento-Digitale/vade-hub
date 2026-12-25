from gen import checks
from gen.board import check_floorplan, floorplan
from gen.design import DOCK_BAYS, build, netlist


def test_circuit_rules_hold_across_both_variants():
    assert checks.lint() == []


def test_five_isolated_symmetric_gnd_vbus_gnd_charging_docks():
    comps = build("A")
    assert DOCK_BAYS == ("RING", "CLIPL", "CLIPR", "LENS", "AUX")
    for bay in DOCK_BAYS:
        pads = [c for c in comps if c.ref.startswith(f"J_{bay}_")]
        assert [c.nets["1"] for c in pads] == ["GND", f"VBUS_{bay}", "GND"]
    by_ref = {c.ref: c for c in comps}
    assert by_ref["U19"].value == "STMPS2151STR" and by_ref["U19"].nets["1"] == "VBUS_AUX" and by_ref["U19"].nets["5"] == "V5V_DOCK"
    assert by_ref["U13"].nets == {"1": "V3V3", "2": "LID_OPEN", "3": "GND"}
    assert by_ref["U20"].value == "TMAG5273A1" and by_ref["U20"].nets["3"] == "AUX_DOCK_DET" and by_ref["U20"].nets["4"] == "V1V8"
    assert by_ref["D7"].sym.name == "TVS_BI" and by_ref["D7"].nets == {"1": "VBUS_AUX", "2": "GND"}
    assert by_ref["R32"].nets == {"1": "EN_AUX", "2": "GND"}
    assert by_ref["J4"].nets["1"] == "VBUS_AUX"


def test_volte_pcm_bridges_directly_to_nrf5340_le_audio_hub():
    nets = netlist()
    for sig in ("PCM_CLK", "PCM_SYNC", "PCM_MODEM_OUT", "PCM_MODEM_IN"):
        refs = {r for r, _ in nets[sig]}
        assert {"U11", "U12"} <= refs


def test_standalone_meeting_recorder_mics_have_hardware_wired_privacy_led_and_stereo_speakers():
    for variant in ("A", "B"):
        by_ref = {c.ref: c for c in build(variant)}
        assert by_ref["U14"].nets["1"] == "V1V8"
        assert by_ref["U14"].nets["5"] == "VMIC_QOD"
        assert by_ref["U14"].nets["6"] == "VMIC_HUB"
        assert by_ref["MK1"].nets["7"] == "VMIC_HUB"
        assert by_ref["MK2"].nets["7"] == "VMIC_HUB"
        assert by_ref["Q2"].nets == {"1": "VMIC_HUB", "2": "GND", "3": "REC_LED_K"}
        assert by_ref["D2"].nets == {"1": "REC_LED_K", "2": "REC_LED_A"}
        assert set(by_ref["R16"].nets.values()) == {"VSYS", "REC_LED_A"}
        assert not by_ref["SPK1"].dnp and not by_ref["SPK2"].dnp


def test_no_backlit_video_screen_and_rear_eink_dnp_on_variant_a():
    nets = netlist()
    assert not any(tok in n for n in nets for tok in ("LCD", "MIPI", "DSI", "OLED", "HDMI"))
    by_a = {c.ref: c for c in build("A")}
    by_b = {c.ref: c for c in build("B")}
    assert by_a["J3"].dnp and by_a["Q1"].dnp and by_a["L4"].dnp
    assert not by_b["J3"].dnp and not by_b["Q1"].dnp and not by_b["L4"].dnp
    assert not by_a["ENC1"].dnp and not by_b["ENC1"].dnp


def test_four_layer_l_shaped_floorplan_has_no_collisions():
    assert check_floorplan(floorplan("A")) == []
    assert check_floorplan(floorplan("B")) == []


def test_contactless_nfc_controller_and_payment_secure_element_fitted_on_both_variants():
    for variant in ("A", "B"):
        by_ref = {c.ref: c for c in build(variant)}
        assert not by_ref["U17"].dnp and by_ref["U17"].value == "PN7160B1HN"
        assert not by_ref["U18"].dnp and by_ref["U18"].value == "SE050C1HQ1"
        assert not by_ref["AE5"].dnp
        assert by_ref["U17"].nets["2"] == "V1V8"
        assert by_ref["U18"].nets["1"] == "V1V8"

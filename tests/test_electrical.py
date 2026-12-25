from gen import checks
from gen.board import check_floorplan, floorplan
from gen.design import DOCK_BAYS, build, netlist


def test_circuit_rules_hold():
    assert checks.lint() == []


def test_four_isolated_symmetric_gnd_vbus_gnd_charging_bays():
    comps = build()
    assert DOCK_BAYS == ("RING", "CLIPL", "CLIPR", "LENS")
    for bay in DOCK_BAYS:
        pads = [c for c in comps if c.ref.startswith(f"J_{bay}_")]
        assert [c.nets["1"] for c in pads] == ["GND", f"VBUS_{bay}", "GND"]


def test_volte_pcm_bridges_directly_to_nrf5340_le_audio_hub():
    nets = netlist()
    for sig in ("PCM_CLK", "PCM_SYNC", "PCM_MODEM_OUT", "PCM_MODEM_IN"):
        refs = {r for r, _ in nets[sig]}
        assert {"U11", "U12"} <= refs  # Quectel EG25-G <-> Nordic nRF5340-QKAA


def test_hub_is_strictly_screenless():
    nets = netlist()
    assert not any("LCD" in n or "MIPI" in n or "DSI" in n for n in nets)


def test_four_layer_l_shaped_floorplan_has_no_collisions():
    assert check_floorplan(floorplan()) == []

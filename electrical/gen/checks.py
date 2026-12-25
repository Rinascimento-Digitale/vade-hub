"""Electrical checks, hardware recording privacy-LED enforcement check, variant A/B DNP check, and BOM generator."""
import csv
import xml.etree.ElementTree as ET
from pathlib import Path

from .design import DOCK_BAYS, build, netlist

ROOT = Path(__file__).resolve().parents[2]


def kicad_netlist(path: Path) -> dict[str, set[tuple[str, str]]]:
    nets = {}
    for net in ET.parse(path).getroot().iter("net"):
        name = net.get("name").lstrip("/")
        if not name.startswith("unconnected-"):
            nets[name] = {(n.get("ref"), n.get("pin")) for n in net.iter("node")}
    return nets


def compare(path: Path) -> list[str]:
    ours, theirs = netlist(), kicad_netlist(path)
    ours = {k: {(r, p) for r, p in v if not r.startswith("#")} for k, v in ours.items()}
    theirs = {k: {(r, p) for r, p in v if not r.startswith("#")} for k, v in theirs.items()}
    out = [f"net {n} missing in KiCad" for n in ours.keys() - theirs.keys()]
    out += [f"net {n} only in KiCad" for n in theirs.keys() - ours.keys()]
    out += [f"net {n} differs: {sorted(ours[n] ^ theirs[n])}" for n in ours.keys() & theirs.keys() if ours[n] != theirs[n]]
    return out


def check_erc_pin_matrix(comps, tag: str) -> list[str]:
    pin_types: dict[str, list[tuple[str, str, str]]] = {}
    for c in comps:
        if c.dnp:
            continue
        pmap = {p.number: p for p in c.sym.pins}
        for pnum, net in c.nets.items():
            if net is not None:
                p = pmap[pnum]
                pin_types.setdefault(net, []).append((c.ref, p.name, p.etype))
    errs = []
    for net, plist in pin_types.items():
        etypes = [e for _, _, e in plist]
        po = [r for r, _, e in plist if e == "power_out"]
        out_pp = [r for r, _, e in plist if e == "output"]
        if len(po) > 1:
            errs.append(f"[{tag}] net {net} shorts multiple power_out drivers: {po}")
        if "power_in" in etypes and len(po) == 0:
            errs.append(f"[{tag}] power_in net {net} has no power_out or PWR_FLAG driver")
        if len(out_pp) > 1:
            errs.append(f"[{tag}] net {net} shorts multiple push-pull outputs: {out_pp}")
        if len(out_pp) >= 1 and len(po) >= 1:
            errs.append(f"[{tag}] net {net} shorts push-pull output {out_pp} to power_out {po}")
    return errs


def lint() -> list[str]:
    out = []
    for variant in ("A", "B"):
        comps = build(variant=variant)
        nets = netlist(comps)
        out += [f"[{variant}] net {n} has a single pin" for n, pins in nets.items() if len(pins) < 2]
        refs = [c.ref for c in comps]
        out += [f"[{variant}] duplicate reference {r}" for r in set(refs) if refs.count(r) > 1]
        out += check_erc_pin_matrix(comps, variant)

        with_cap = {c.nets["1"] for c in comps if c.sym.name == "C" and c.nets["2"] == "GND" and not c.dnp}
        for c in comps:
            if c.dnp:
                continue
            if c.sym.prefix in ("U", "J", "MK"):
                for p in c.sym.pins:
                    net = c.nets.get(p.number)
                    if p.etype == "power_in" and net not in ("GND", None) and net not in with_cap:
                        out.append(f"[{variant}] {c.ref} pin {p.name} ({net}) has no decoupling capacitor")

        # Verify all 5 wearable charging docks (4 interior + 1 left-sidewall magnetic aux) expose symmetric GND - VBUS_<BAY> - GND
        for bay in DOCK_BAYS:
            contacts = [c for c in comps if c.ref.startswith(f"J_{bay}_")]
            expected = ["GND", f"VBUS_{bay}", "GND"]
            if [c.nets["1"] for c in contacts] != expected:
                out.append(f"[{variant}] bay {bay} contacts do not match symmetric {expected}")
            switches = [c for c in comps if c.value == "STMPS2151STR" and c.nets.get("1") == f"VBUS_{bay}"]
            if len(switches) != 1 or switches[0].nets.get("5") != "V5V_DOCK" or switches[0].nets.get("4") != f"EN_{bay}":
                out.append(f"[{variant}] bay {bay} lacks dedicated STMPS2151STR (1=OUT, 4=EN, 5=IN) on V5V_DOCK")

        # Verify DRV5032 lid Hall sensor pinout (SOT-23 DBZ: 1=VCC, 2=OUT, 3=GND)
        by_ref = {c.ref: c for c in comps}
        if by_ref["U13"].nets != {"1": "V3V3", "2": "LID_OPEN", "3": "GND"}:
            out.append(f"[{variant}] Lid Hall sensor U13 (DRV5032) must match DBZ pinout 1=VCC, 2=OUT, 3=GND")

        # Verify left-sidewall magnetic aux dock (Manent Pendant / Band): 3-axis I2C Hall TMAG5273, FPC header, bidirectional TVS & 0 V pull-down
        if (by_ref["U20"].value != "TMAG5273A1"
                or by_ref["U20"].nets.get("3") != "AUX_DOCK_DET"
                or by_ref["U20"].nets.get("4") != "V1V8"):
            out.append(f"[{variant}] Side aux dock lacks 3-axis I2C Hall sensor U20 (TMAG5273A1 on 1.8V I2C1 -> AUX_DOCK_DET)")
        if (by_ref["D7"].sym.name != "TVS_BI"
                or by_ref["D7"].nets != {"1": "VBUS_AUX", "2": "GND"}
                or by_ref["R32"].nets != {"1": "EN_AUX", "2": "GND"}
                or by_ref["J4"].nets.get("1") != "VBUS_AUX"):
            out.append(f"[{variant}] Side aux dock must include FPC header J4, bidirectional TVS_BI D7 on VBUS_AUX, and 100k pull-down R32 on EN_AUX")

        # Verify LE Audio CIS 32.768 kHz master crystal is fitted
        if not any(c.value == "32.768 kHz" and not c.dnp for c in comps):
            out.append(f"[{variant}] 32.768 kHz crystal must be fitted for nRF5340 LE Audio CIS master timing")

        # Verify standalone tabletop meeting recorder 1.8V stereo mics + hardware-enforced privacy LED + stereo speakerphone
        if by_ref["U14"].nets["1"] != "V1V8" or by_ref["U14"].nets["6"] != "VMIC_HUB" or by_ref["U14"].nets["5"] != "VMIC_QOD":
            out.append(f"[{variant}] TPS22919 U14 must switch 1.8V V1V8 -> VMIC_HUB with QOD on Pin 5")
        if by_ref["MK1"].nets["7"] != "VMIC_HUB" or by_ref["MK2"].nets["7"] != "VMIC_HUB":
            out.append(f"[{variant}] Stereo T5838 microphones MK1/MK2 must be powered solely from 1.8V VMIC_HUB")
        if by_ref["MK1"].nets["2"] == by_ref["MK2"].nets["2"]:
            out.append(f"[{variant}] MK1 and MK2 SELECT pins must be opposite (GND vs VMIC_HUB) for stereo PDM")
        if (by_ref["Q2"].nets != {"1": "VMIC_HUB", "2": "GND", "3": "REC_LED_K"}
                or by_ref["D2"].nets != {"1": "REC_LED_K", "2": "REC_LED_A"}
                or set(by_ref["R16"].nets.values()) != {"VSYS", "REC_LED_A"}):
            out.append(f"[{variant}] Recording privacy LED D2 must be hard-wired to VMIC_HUB via Q2 gate -> D2 -> R16 -> VSYS")
        if by_ref["SPK1"].dnp or by_ref["SPK2"].dnp or by_ref["U15"].dnp or by_ref["U16"].dnp:
            out.append(f"[{variant}] Stereo MAX98357A speakerphone amps and speakers must be fitted on all variants")
        if by_ref["J3"].nets.get("8") != "GND":
            out.append(f"[{variant}] GDEY037T03 Pin 8 (BS1) must be strapped to GND for 4-wire SPI")
        if by_ref["U17"].dnp or by_ref["U18"].dnp or by_ref["AE5"].dnp:
            out.append(f"[{variant}] Contactless NFC controller U17 (PN7160), Secure Element U18 (SE050), and AE5 loop must be fitted on all variants")
        if by_ref["U17"].nets.get("2") != "V1V8" or by_ref["U18"].nets.get("1") != "V1V8":
            out.append(f"[{variant}] PN7160 VDD_PAD and SE050 VDD must match 1.8V I2C1 bus voltage")

        if by_ref["ENC1"].dnp:
            out.append(f"[{variant}] Side rotary jog-wheel encoder ENC1 (EVQWKA001) must be fitted on all variants")

        # Verify zero backlit video display interfaces exist, and rear bistable E-Ink is DNP on Variant A and fitted on B
        if any(tok in n for n in nets for tok in ("MIPI", "DSI", "LCD", "OLED", "HDMI")):
            out.append(f"[{variant}] No backlit LCD/OLED/MIPI-DSI video screen nets allowed")
        eink_parts = [by_ref["J3"], by_ref["Q1"], by_ref["L4"]]
        if variant == "A" and not all(p.dnp for p in eink_parts):
            out.append("[A] Variant A (Pure) must mark rear E-Ink connector and boost DNP")
        if variant == "B" and any(p.dnp for p in eink_parts):
            out.append("[B] Variant B (Charta) must populate rear E-Ink connector and boost")

        out += [f"[{variant}] {c.ref} has no package" for c in comps if not c.sym.virtual and c.sym.name != "PAD"
                and not c.fields.get("Package") and not c.fields.get("MPN")]
    return out


def write_bom(path: Path, variant: str = "B"):
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = {}
    for c in build(variant=variant):
        if c.sym.virtual or c.sym.name == "PAD":
            continue
        key = (c.sym.name, c.value, c.fields.get("MPN", ""), c.fields.get("Package", ""), c.dnp)
        row = rows.setdefault(key, {"refs": [], "notes": []})
        row["refs"].append(c.ref)
        if c.fields.get("Note") and c.fields["Note"] not in row["notes"]:
            row["notes"].append(c.fields["Note"])
        row["mfr"] = c.fields.get("Manufacturer", "")
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["References", "Quantity", "Value", "Manufacturer", "Part number", "Package", "Fitted", "Notes"])
        for (sym, value, mpn, pkg, dnp), row in rows.items():
            w.writerow([" ".join(row["refs"]), len(row["refs"]), value, row["mfr"], mpn, pkg,
                        "no" if dnp else "yes", " | ".join(row["notes"])])
    return sum(len(r["refs"]) for r in rows.values()), len(rows)


if __name__ == "__main__":
    problems = lint()
    xml = ROOT / "electrical" / "out" / "netlist.xml"
    if xml.exists():
        problems += compare(xml)
    n, lines = write_bom(ROOT / "electrical" / "out" / "bom.csv", variant="B")
    print(f"BOM: {n} parts on {lines} lines -> electrical/out/bom.csv")
    if problems:
        for p in problems:
            print("FAIL:", p)
        raise SystemExit(1)
    print("electrical lint OK")

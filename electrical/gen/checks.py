"""Electrical checks and BOM generator for Vade Hub."""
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


def check_erc_pin_matrix(comps) -> list[str]:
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
            errs.append(f"net {net} shorts multiple power_out drivers: {po}")
        if "power_in" in etypes and len(po) == 0:
            errs.append(f"power_in net {net} has no power_out or PWR_FLAG driver")
        if len(out_pp) > 1:
            errs.append(f"net {net} shorts multiple push-pull outputs: {out_pp}")
        if len(out_pp) >= 1 and len(po) >= 1:
            errs.append(f"net {net} shorts push-pull output {out_pp} to power_out {po}")
    return errs


def lint() -> list[str]:
    comps = build()
    nets = netlist(comps)
    out = [f"net {n} has a single pin" for n, pins in nets.items() if len(pins) < 2]
    refs = [c.ref for c in comps]
    out += [f"duplicate reference {r}" for r in set(refs) if refs.count(r) > 1]
    out += check_erc_pin_matrix(comps)

    with_cap = {c.nets["1"] for c in comps if c.sym.name == "C" and c.nets["2"] == "GND" and not c.dnp}
    for c in comps:
        if c.sym.prefix in ("U", "J"):
            for p in c.sym.pins:
                net = c.nets.get(p.number)
                if p.etype == "power_in" and net not in ("GND", None) and net not in with_cap:
                    out.append(f"{c.ref} pin {p.name} ({net}) has no decoupling capacitor")

    # Verify all 4 wearable charging bays expose symmetric GND - VBUS_<BAY> - GND through individual current-limit switches
    for bay in DOCK_BAYS:
        contacts = [c for c in comps if c.ref.startswith(f"J_{bay}_")]
        expected = ["GND", f"VBUS_{bay}", "GND"]
        if [c.nets["1"] for c in contacts] != expected:
            out.append(f"bay {bay} contacts do not match symmetric {expected}")
        switches = [c for c in comps if c.value == "STMPS2151STR" and c.nets.get("5") == f"VBUS_{bay}"]
        if len(switches) != 1 or switches[0].nets.get("1") != "V5V_DOCK":
            out.append(f"bay {bay} lacks dedicated STMPS2151STR switch on V5V_DOCK")

    # Verify LE Audio CIS 32.768 kHz master crystal is fitted
    if not any(c.value == "32.768 kHz" and not c.dnp for c in comps):
        out.append("32.768 kHz crystal must be fitted for nRF5340 LE Audio CIS master timing")

    # Verify zero display connectors exist (screenless phone principle!)
    if any("MIPI" in n or "DSI" in n or "LCD" in n for n in nets):
        out.append("Vade Hub must remain strictly screenless (no LCD/DSI nets)")

    out += [f"{c.ref} has no package" for c in comps if not c.sym.virtual and c.sym.name != "PAD"
            and not c.fields.get("Package") and not c.fields.get("MPN")]
    return out


def write_bom(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = {}
    for c in build():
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
    n, lines = write_bom(ROOT / "electrical" / "out" / "bom.csv")
    print(f"BOM: {n} parts on {lines} lines -> electrical/out/bom.csv")
    if problems:
        for p in problems:
            print("FAIL:", p)
        raise SystemExit(1)
    print("electrical lint OK")

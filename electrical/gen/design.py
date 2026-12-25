"""The Vade Hub circuit as data: cellular pocket hub, 4-device dock, Plaud/Manent-Card recorder & speakerphone.

Supports both mechanical/electrical variants on one shared 4-layer L-shaped FR4 PCB:
- Variant A (`pure`, adopted): zero exterior screen.
- Variant B (`eink` / *Charta*): adds a rear 3.7-inch 416x240 monochrome 4-grayscale bistable E-Ink display
  (Good Display GDEY037T03 / UC8253, 0.3 s fast partial refresh, 0 mW static hold) + 2 flush rear tactile buttons (DNP on Variant A).

Both variants include:
1. Power & USB-C: 3500 mAh LiPo + high-side 10 mOhm shunt (SRP/SRN) for BQ27441-G1 gauge + TI BQ25895 charger/boost.
2. Five isolated 5 V charging docks (STMPS2151 active-high switches -> symmetric GND-VBUS-GND contacts): four interior
   clamshell bays (Ring, Clip L, Clip R, Lens) plus one Hall-gated, ESD-protected left-sidewall magnetic aux dock
   (`AUX`, strictly 0 V in pocket) for overnight/travel charging of optional `manent-pendant` or `manent-band`.
3. Headless Linux Compute: Octavo OSD32MP157C-512M-BAA SiP + 8 GB eMMC + Murata LBEE5KL1DX SDIO Wi-Fi.
4. Cellular & GNSS: Quectel EG25-G (4G LTE Cat 4 + VoLTE + GPS/Galileo) + nano-SIM + wake-on-ring.
5. BLE 5.4 & LE Audio CIS Hub: Nordic nRF5340-QKAA bridging VoLTE PCM and Linux SAI to wearable CIS streams.
6. Contactless NFC Payments, Transit, Access & Tag Reader: NXP PN7160B1HN NCI 2.0 controller + NXP SE050C1HQ1
   EAL6+ Secure Element + 13.56 MHz ferrite-backed FPC loop behind a flush zirconia-ceramic sidewall window.
7. Standalone Tabletop Recorder & Speakerphone (replaces Manent Card / Plaud Note):
   - 2x TDK InvenSense T5838 stereo far-field PDM MEMS microphones + physical vermilion slide switch (Alps SSSS811101)
   - Hardware-wired recording privacy LED (D2) across VMIC_HUB (impossible to power mics without lighting D2)
   - 2x Analog Devices MAX98357A Class-D I2S amplifiers driving 2x CUI CMS-151135-078SP-67 sealed micro-speakers.
"""
from collections import defaultdict

from .emit import Component, Pin, SymDef, two_pin

SHEETS = [
    ("power_usb", "USB-C, 3500 mAh battery, high-side BQ27441 gauge and BQ25895 charger/boost"),
    ("dock_bays", "Five current-limited 5V GND-VBUS-GND wearable docks (4 interior + 1 Hall-gated side aux)"),
    ("linux_wifi", "OSD32MP157C Linux SiP, 8 GB eMMC and SDIO Wi-Fi"),
    ("cellular", "Quectel EG25-G LTE/VoLTE/GNSS modem and nano-SIM"),
    ("ble_audio_ui", "nRF5340 LE Audio CIS hub controller, PN7160/SE050 NFC payment & Hall UI"),
    ("recorder_eink", "Plaud/Manent-Card stereo mics, MAX98357A speakerphone and optional rear E-Ink"),
]

TYPES = {"pi": "power_in", "po": "power_out", "p": "passive", "i": "input", "o": "output",
         "b": "bidirectional", "t": "tri_state", "oc": "open_collector", "nc": "no_connect"}


def ic(name, prefix, spec, width=33.02):
    pins = tuple(Pin(n, nm, TYPES[t], s) for n, nm, t, s in (line.split() for line in spec.strip().splitlines()))
    return SymDef(name, prefix, pins, width)


R, C, L = (two_pin(n, p) for n, p in (("R", "R"), ("C", "C"), ("L", "L")))
LED = two_pin("LED", "D")
TVS_BI = two_pin("TVS_BI", "D")
DIODE = ic("DIODE", "D", "1 K p L\n2 A p R", width=10.16)
XTAL = two_pin("XTAL", "Y")
XTAL4 = ic("XTAL4", "Y", "1 X1 p L\n3 X2 p R\n2 CASE p L\n4 CASE p R", width=10.16)
SW = two_pin("SW", "SW")
SPEAKER = two_pin("SPEAKER", "SPK")
CELL = two_pin("CELL", "BT")
NFET = ic("NFET", "Q", "1 G i L\n2 S p R\n3 D p R", width=12.70)
DUAL_OR_DIODE = ic("BAT54C", "D", "1 AN1 p L\n2 AN2 p L\n3 CAT p R", width=12.70)
PAD = SymDef("PAD", "TP", (Pin("1", "~", "passive", "L"),), width=5.08)
CONTACT = SymDef("CONTACT", "J", (Pin("1", "~", "passive", "L"),), width=5.08)
ANT = SymDef("ANTENNA", "AE", (Pin("1", "FEED", "passive", "L"),), width=10.16)
FLAG = SymDef("PWR_FLAG", "#FLG", (Pin("1", "pwr", "power_out", "L"),), width=5.08, virtual=True)

USBC = ic("USB4105-GF-A", "J", """
1 VBUS po R
2 GND pi L
3 CC1 b R
4 CC2 b R
5 DP b R
6 DM b R
7 SHIELD p L
""", width=20.32)

TVS_USB = ic("USBLC6-2SC6", "U", """
1 IO1 b L
2 GND pi L
3 IO2 b L
4 IO2_OUT b R
5 VBUS pi R
6 IO1_OUT b R
""", width=17.78)

CHARGER = ic("BQ25895RTWR", "U", """
1 VBUS pi L
2 PMID po R
3 SW p R
4 SYS po R
5 BAT p R
6 GND pi L
7 REGN po L
8 BTST p R
9 SDA b L
10 SCL i L
11 INT_N oc L
12 OTG i L
13 CE_N i L
14 TS i L
""", width=27.94)

GAUGE = ic("BQ27441-G1", "U", """
1 VDD pi L
2 VSS pi L
3 BAT i L
4 SRN i R
5 SRP i R
6 SDA b L
7 SCL i L
8 GPOUT oc L
""", width=20.32)

SLOT_SW = ic("STMPS2151STR", "U", """
1 OUT po R
2 GND pi L
3 FAULT_N oc R
4 EN i L
5 IN pi L
""", width=17.78)

LOAD_SW = ic("TPS22919DCKR", "U", """
1 IN pi L
2 GND pi L
3 ON i L
4 NC nc R
5 QOD p R
6 VOUT po R
""", width=17.78)

MIC_PDM = ic("T5838", "MK", """
7 VDD pi L
3 GND pi L
2 SELECT i L
6 CLK i R
1 DATA t R
5 THSEL i L
4 WAKE o R
""", width=17.78)

SPK_AMP = ic("MAX98357A", "U", """
7 VDD pi L
8 VDD2 pi L
3 GND pi L
11 GND2 pi L
15 GND3 pi L
17 EP pi L
4 SD_MODE_N i L
2 GAIN i L
16 BCLK i L
14 LRCLK i L
1 DIN i L
9 OUTP o R
10 OUTN o R
""", width=22.86)

EINK_FPC = ic("GDEY037T03_FPC24", "J", """
1 NC1 nc L
2 GDR o R
3 RESE i R
4 NC4 nc L
5 VSH2 nc R
6 TSCL nc L
7 TSDA nc L
8 BS1 i L
9 BUSY o L
10 RES_N i L
11 DC i L
12 CS_N i L
13 D0_SCK i L
14 D1_MOSI i L
15 VDDIO pi L
16 VCI pi L
17 VSS pi L
18 VDDD po R
19 VPP nc R
20 VSH1 p R
21 PREVGH p R
22 VSL p R
23 PREVGL p R
24 VCOM p R
""", width=25.40)

SIP = ic("OSD32MP157C-512M", "U", """
1 VIN pi L
2 VDD3V3 po R
3 VDD1V8 po R
4 VSS pi L
5 HSE_IN i L
6 HSE_OUT o L
7 PWR_ON i L
8 NRST b L
9 USB1_DP b R
10 USB1_DM b R
11 USB2_DP b R
12 USB2_DM b R
13 I2C1_SDA b L
14 I2C1_SCL b L
15 PMIC_IRQ i L
16 EMMC_CLK o R
17 EMMC_CMD b R
18 EMMC_D0 b R
19 EMMC_D1 b R
20 EMMC_D2 b R
21 EMMC_D3 b R
22 WIFI_SD_CLK o R
23 WIFI_SD_CMD b R
24 WIFI_SD_D0 b R
25 WIFI_SD_D1 b R
26 WIFI_SD_D2 b R
27 WIFI_SD_D3 b R
28 WIFI_REG_ON o R
29 WIFI_WAKE i R
30 SAI_SCK b R
31 SAI_FS b R
32 SAI_SD_A o R
33 SAI_SD_B i R
34 BLE_SPI_SCK o R
35 BLE_SPI_MOSI o R
36 BLE_SPI_MISO i R
37 BLE_SPI_CS o R
38 BLE_WAKE i R
39 LTE_PWRKEY oc R
40 LTE_RESET oc R
41 LTE_RI_WAKE i R
42 EN_RING o L
43 EN_CLIPL o L
44 EN_CLIPR o L
45 EN_LENS o L
46 FAULT_DOCK i L
47 LID_OPEN i L
48 UART_DBG_TX o L
49 UART_DBG_RX i L
50 DOCK_BOOST_EN o L
51 SAI2_SD_SPK o R
52 SPK_AMP_EN o L
53 SPKPHONE_MIC_EN o L
54 REC_SLIDE_IN i L
55 PDM_HUB_CLK o R
56 PDM_HUB_DIN i R
57 EINK_SPI_SCK o R
58 EINK_SPI_MOSI o R
59 EINK_CS_N o R
60 EINK_DC o R
61 EINK_RST_N o R
62 EINK_BUSY i R
63 JOG_PHA_N i L
64 JOG_PHB_N i L
65 NFC_IRQ i L
66 NFC_VEN o L
67 EN_AUX o L
68 AUX_DOCK_DET i L
69 JOG_PUSH_N i L
""", width=38.10)

EMMC = ic("THGBMDG6C1LBAIL", "U", """
1 VCC pi L
2 VCCQ pi L
3 VSS pi L
4 CLK i L
5 CMD b L
6 DAT0 b R
7 DAT1 b R
8 DAT2 b R
9 DAT3 b R
10 RST_N i L
""", width=22.86)

WIFI = ic("LBEE5KL1DX", "U", """
1 VBAT pi L
2 VIO pi L
3 GND pi L
4 SD_CLK i L
5 SD_CMD b L
6 SD_D0 b R
7 SD_D1 b R
8 SD_D2 b R
9 SD_D3 b R
10 WL_REG_ON i L
11 WL_HOST_WAKE o R
12 ANT p R
""", width=22.86)

MODEM = ic("Quectel_EG25-G", "U", """
1 VBAT_BB pi L
2 VBAT_RF pi L
3 VDD_EXT po L
4 GND pi L
5 PWRKEY i L
6 RESET_N i L
7 RI_WAKE o L
8 USB_DP b L
9 USB_DM b L
10 USIM_VDD po R
11 USIM_DATA b R
12 USIM_CLK o R
13 USIM_RST o R
14 USIM_PRES i R
15 PCM_CLK b R
16 PCM_SYNC b R
17 PCM_DOUT o R
18 PCM_DIN i R
19 ANT_MAIN p R
20 ANT_GNSS p R
""", width=30.48)

SIM = ic("NANO_SIM", "J", """
1 VCC pi L
2 GND pi L
3 RST i L
4 CLK i L
5 IO b R
6 DET o R
""", width=17.78)

BLE = ic("nRF5340-QKAA", "U", """
1 VDD pi L
2 VDDH pi L
3 VSS pi L
4 ANT p R
5 XC1 p L
6 XC2 p L
7 XL1 p L
8 XL2 p L
9 DCC p L
10 DECD p L
11 SWDIO b L
12 SWDCLK i L
13 I2S_SCK b R
14 I2S_LRCK b R
15 I2S_SDIN i R
16 I2S_SDOUT o R
17 P1_PCM_CLK b R
18 P1_PCM_SYNC b R
19 P1_PCM_DIN i R
20 P1_PCM_DOUT o R
21 SPI_SCK i R
22 SPI_MOSI i R
23 SPI_MISO o R
24 SPI_CSN i R
25 HOST_WAKE o R
26 LED_STATUS o L
""", width=27.94)

HALL = ic("DRV5032", "U", "1 VCC pi L\n2 OUT o R\n3 GND pi L", width=15.24)

HALL_3D = ic("TMAG5273A1", "U", """
1 SCL i L
2 GND pi L
3 INT oc R
4 VCC pi L
5 GND2 pi L
6 SDA b L
""", width=17.78)

AUX_FPC = ic("AUX_DOCK_FPC6", "J", """
1 VBUS_AUX p R
2 GND p L
3 V1V8 p L
4 I2C1_SDA p L
5 I2C1_SCL p L
6 AUX_DOCK_DET p R
""", width=20.32)

NFC_CTRL = ic("PN7160B1HN", "U", """
1 VBAT pi L
2 VDD_PAD pi L
3 VSS pi L
4 VDD_MID po R
5 VDD_TX po R
6 SDA b L
7 SCL i L
8 IRQ o L
9 VEN i L
10 DWL_REQ i L
11 WKUP_REQ i L
12 TX1 p R
13 TX2 p R
14 RXP i R
15 RXN i R
""", width=22.86)

SECURE_ELEM = ic("SE050C1HQ1", "U", """
1 VDD pi L
2 VSS pi L
3 SDA b L
4 SCL i L
5 ENA i L
""", width=17.78)

NFC_COIL = two_pin("NFC_LOOP_13M56", "AE")

JOG_ENCODER = ic("EVQWKA001", "ENC", """
1 A p R
2 B p R
3 COM pi L
4 SW1 p R
5 SW2 pi L
6 SHIELD pi L
""", width=17.78)

DOCK_BAYS = ("RING", "CLIPL", "CLIPR", "LENS", "AUX")
_DOCK_REFS = (
    ("RING", "U4", "C8", "Pogo/Bar"),
    ("CLIPL", "U5", "C9", "Pogo/Bar"),
    ("CLIPR", "U6", "C10", "Pogo/Bar"),
    ("LENS", "U7", "C11", "Pogo/Bar"),
    ("AUX", "U19", "C60", "IP67 Side Pogo"),
)


def build(variant: str = "B") -> list[Component]:
    comps: list[Component] = []
    eink_dnp = (variant == "A")

    def add(ref, sym, val, sheet, nets, mpn="", mfr="", pkg="", note="", dnp=False):
        fields = {}
        if mfr:
            fields["Manufacturer"] = mfr
        if mpn:
            fields["MPN"] = mpn
        if pkg:
            fields["Package"] = pkg
        if note:
            fields["Note"] = note
        comps.append(Component(ref, sym, val, sheet, nets, fields, dnp))

    # --- Sheet 1: USB-C, 3500 mAh cell, high-side BQ27441 gauge, BQ25895 charger/boost ---
    add("#FLG1", FLAG, "PWR_FLAG", "power_usb", {"1": "GND"})

    add("J1", USBC, "USB4105-GF-A", "power_usb", {
        "1": "VBUS_USB", "2": "GND", "3": "USB_CC1", "4": "USB_CC2",
        "5": "USB_C_DP", "6": "USB_C_DM", "7": "GND",
    }, mpn="USB4105-GF-A", mfr="GCT", pkg="USB-C-16P", note="Charging + USB Ethernet local access")
    add("R1", R, "5.1k", "power_usb", {"1": "USB_CC1", "2": "GND"}, pkg="0402", note="USB-C sink Rd")
    add("R2", R, "5.1k", "power_usb", {"1": "USB_CC2", "2": "GND"}, pkg="0402", note="USB-C sink Rd")
    add("U1", TVS_USB, "USBLC6-2SC6", "power_usb", {
        "1": "USB_C_DP", "2": "GND", "3": "USB_C_DM",
        "4": "USB_OTG_DM", "5": "VBUS_USB", "6": "USB_OTG_DP",
    }, mpn="USBLC6-2SC6", mfr="STMicroelectronics", pkg="SOT23-6", note="USB-C ESD array")
    add("C1", C, "4.7uF", "power_usb", {"1": "VBUS_USB", "2": "GND"}, pkg="0603", note="VBUS input decoupling")

    add("BT1", CELL, "3500 mAh LiPo", "power_usb", {"1": "VBAT_CELL", "2": "GND"},
        mpn="GRP683656-3500", mfr="Grepow", pkg="Pouch 56x36x6.8 mm", note="12.95 Wh primary pocket cell")
    add("R3", R, "10mR", "power_usb", {"1": "VBAT_CELL", "2": "VBAT"}, pkg="0603",
        note="High-side Kelvin sense resistor (SRP=VBAT_CELL, SRN=VBAT) per BQ27441-G1 datasheet")

    add("U2", GAUGE, "BQ27441-G1", "power_usb", {
        "1": "V1V8", "2": "GND", "3": "VBAT_CELL", "4": "VBAT", "5": "VBAT_CELL",
        "6": "I2C1_SDA", "7": "I2C1_SCL", "8": "PMIC_IRQ",
    }, mpn="BQ27441DRZR-G1A", mfr="Texas Instruments", pkg="SON-12", note="High-side Impedance Track fuel gauge")
    add("C2", C, "1uF", "power_usb", {"1": "V1V8", "2": "GND"}, pkg="0402", note="Gauge decoupling")

    add("U3", CHARGER, "BQ25895", "power_usb", {
        "1": "VBUS_USB", "2": "V5V_DOCK", "3": "CHG_SW", "4": "VSYS", "5": "VBAT", "6": "GND",
        "7": "CHG_REGN", "8": "CHG_BTST", "9": "I2C1_SDA", "10": "I2C1_SCL",
        "11": "PMIC_IRQ", "12": "DOCK_BOOST_EN", "13": "GND", "14": "CHG_TS",
    }, mpn="BQ25895RTWR", mfr="Texas Instruments", pkg="WQFN-24",
        note="OTG pin driven by DOCK_BOOST_EN GPIO so 5.1 V PMID boost shuts down once wearables finish charging")
    add("R12", R, "100k", "power_usb", {"1": "DOCK_BOOST_EN", "2": "GND"}, pkg="0402",
        note="Keeps 5.1 V OTG boost off during cold reset")
    add("R13", R, "10k", "power_usb", {"1": "PMIC_IRQ", "2": "V1V8"}, pkg="0402",
        note="Open-drain interrupt pull-up shared by BQ25895 INT_N and BQ27441 GPOUT")
    add("L1", L, "2.2uH", "power_usb", {"1": "CHG_SW", "2": "VSYS"},
        mpn="DFE252012F-2R2M", mfr="Murata", pkg="2520", note="Charger/boost inductor")
    add("C3", C, "47nF", "power_usb", {"1": "CHG_BTST", "2": "CHG_SW"}, pkg="0402", note="Bootstrap cap")
    add("C4", C, "4.7uF", "power_usb", {"1": "CHG_REGN", "2": "GND"}, pkg="0402", note="REGN LDO cap")
    add("C5", C, "22uF", "power_usb", {"1": "V5V_DOCK", "2": "GND"}, pkg="0603", note="5.1 V dock rail bulk cap")
    add("C6", C, "22uF", "power_usb", {"1": "VSYS", "2": "GND"}, pkg="0603", note="VSYS bulk cap")
    add("C7", C, "10uF", "power_usb", {"1": "VBAT", "2": "GND"}, pkg="0603", note="VBAT bulk cap")
    add("R4", R, "10k NTC", "power_usb", {"1": "CHG_TS", "2": "GND"}, pkg="0402", note="Battery pack NTC")
    add("R5", R, "10k", "power_usb", {"1": "CHG_REGN", "2": "CHG_TS"}, pkg="0402", note="TS bias divider")

    # --- Sheet 2: Five isolated 5 V GND-VBUS-GND wearable charging docks (4 interior + 1 Hall-gated side aux) ---
    add("R6", R, "10k", "dock_bays", {"1": "FAULT_DOCK", "2": "V3V3"}, pkg="0402", note="Open-drain dock fault pull-up")
    for bay, sw_ref, cap_ref, contact_pkg in _DOCK_REFS:
        vout = f"VBUS_{bay}"
        add(sw_ref, SLOT_SW, "STMPS2151STR", "dock_bays", {
            "1": vout, "2": "GND", "3": "FAULT_DOCK", "4": f"EN_{bay}", "5": "V5V_DOCK",
        }, mpn="STMPS2151STR", mfr="STMicroelectronics", pkg="SOT23-5L",
            note=f"Active-high 500 mA current-limited switch for {bay} (SOT23-5L: 1=OUT, 2=GND, 3=FAULT#, 4=EN, 5=IN)")
        add(cap_ref, C, "10uF", "dock_bays", {"1": vout, "2": "GND"}, pkg="0603",
            note=f"{bay} dock output cap (>=10 uF per STMPS2151 datasheet)")
        add(f"J_{bay}_1", CONTACT, f"{bay}_GND_A", "dock_bays", {"1": "GND"}, pkg=contact_pkg, note=f"{bay} outer GND")
        add(f"J_{bay}_2", CONTACT, f"{bay}_VBUS", "dock_bays", {"1": vout}, pkg=contact_pkg, note=f"{bay} center 5V")
        add(f"J_{bay}_3", CONTACT, f"{bay}_GND_B", "dock_bays", {"1": "GND"}, pkg=contact_pkg, note=f"{bay} outer GND")

    # Left-sidewall magnetic aux dock (Manent Pendant / Manent Band): 6-pin FPC bridge to side rigid-flex,
    # 3-axis I2C Hall sensor TMAG5273 (subtracts static Hub magnet baseline B0), cold-boot pull-down & bidirectional ESD TVS
    add("J4", AUX_FPC, "Molex 505110-0691", "dock_bays", {
        "1": "VBUS_AUX", "2": "GND", "3": "V1V8",
        "4": "I2C1_SDA", "5": "I2C1_SCL", "6": "AUX_DOCK_DET",
    }, mpn="505110-0691", mfr="Molex", pkg="FPC-6 0.5mm",
        note="Mainboard 6-pin FPC connector to left-sidewall magnetic aux dock rigid-flex (~45 mm route)")
    add("R32", R, "100k", "dock_bays", {"1": "EN_AUX", "2": "GND"}, pkg="0402",
        note="Holds exterior side aux contacts strictly at 0 V during reset and pocket carry")
    add("R33", R, "10k", "dock_bays", {"1": "AUX_DOCK_DET", "2": "V1V8"}, pkg="0402",
        note="Open-drain INT pull-up for TMAG5273 3-axis Hall sensor")
    add("D7", TVS_BI, "ESD230-B1-W0201", "dock_bays", {"1": "VBUS_AUX", "2": "GND"},
        mpn="ESD230-B1-W0201", mfr="Infineon", pkg="0201",
        note="Bidirectional 5.5 V ESD TVS placed on side-dock rigid-flex right at J_AUX_2")
    add("U20", HALL_3D, "TMAG5273A1", "dock_bays", {
        "1": "I2C1_SCL", "2": "GND", "3": "AUX_DOCK_DET", "4": "V1V8", "5": "GND", "6": "I2C1_SDA",
    }, mpn="TMAG5273A1QDBVR", mfr="Texas Instruments", pkg="SOT-23-6",
        note="3-axis I2C Hall sensor on side-dock rigid-flex (1.8 V I2C1): subtracts Hub magnet baseline B0 and gates EN_AUX on calibrated delta-B")
    add("C61", C, "100nF", "dock_bays", {"1": "V1V8", "2": "GND"}, pkg="0402", note="TMAG5273 decoupling on side-dock flex")

    # --- Sheet 3: Headless Linux SiP (OSD32MP157C), 8 GB eMMC & SDIO Wi-Fi ---
    add("U8", SIP, "OSD32MP157C-512M", "linux_wifi", {
        "1": "VSYS", "2": "V3V3", "3": "V1V8", "4": "GND",
        "5": "HSE_IN", "6": "HSE_OUT", "7": "PWR_BTN_N", "8": "SYS_NRST",
        "9": "USB_LTE_DP", "10": "USB_LTE_DM", "11": "USB_OTG_DP", "12": "USB_OTG_DM",
        "13": "I2C1_SDA", "14": "I2C1_SCL", "15": "PMIC_IRQ",
        "16": "EMMC_CLK", "17": "EMMC_CMD", "18": "EMMC_D0", "19": "EMMC_D1", "20": "EMMC_D2", "21": "EMMC_D3",
        "22": "WIFI_CLK", "23": "WIFI_CMD", "24": "WIFI_D0", "25": "WIFI_D1", "26": "WIFI_D2", "27": "WIFI_D3",
        "28": "WIFI_REG_ON", "29": "WIFI_WAKE",
        "30": "I2S_SCK", "31": "I2S_LRCK", "32": "I2S_LINUX_TO_BLE", "33": "I2S_BLE_TO_LINUX",
        "34": "BLE_SPI_SCK", "35": "BLE_SPI_MOSI", "36": "BLE_SPI_MISO", "37": "BLE_SPI_CS", "38": "BLE_WAKE",
        "39": "LTE_PWRKEY", "40": "LTE_RESET", "41": "LTE_RI_WAKE",
        "42": "EN_RING", "43": "EN_CLIPL", "44": "EN_CLIPR", "45": "EN_LENS",
        "46": "FAULT_DOCK", "47": "LID_OPEN",
        "48": "UART_DBG_TX", "49": "UART_DBG_RX", "50": "DOCK_BOOST_EN",
        "51": "I2S_SPK_DOUT", "52": "SPK_AMP_EN", "53": "SPKPHONE_MIC_EN", "54": "REC_SLIDE",
        "55": "PDM_HUB_CLK", "56": "PDM_HUB_DIN",
        "57": "EINK_SPI_SCK", "58": "EINK_SPI_MOSI", "59": "EINK_CS_N",
        "60": "EINK_DC", "61": "EINK_RST_N", "62": "EINK_BUSY",
        "63": "JOG_PHA_N", "64": "JOG_PHB_N",
        "65": "NFC_IRQ", "66": "NFC_VEN",
        "67": "EN_AUX", "68": "AUX_DOCK_DET", "69": "JOG_PUSH_N",
    }, mpn="OSD32MP157C-512M-BAA", mfr="Octavo Systems", pkg="BGA-400 18x18",
        note="Dual Cortex-A7 Linux SiP (3.3V IO bank for BLE/dock/speaker amps/E-Ink; 1.8V IO bank for eMMC/Wi-Fi/T5838 PDM mics)")
    add("C12", C, "10uF", "linux_wifi", {"1": "VSYS", "2": "GND"}, pkg="0603", note="SiP VIN bulk cap")
    add("C13", C, "4.7uF", "linux_wifi", {"1": "V3V3", "2": "GND"}, pkg="0402", note="VDD3V3 cap")
    add("C14", C, "4.7uF", "linux_wifi", {"1": "V1V8", "2": "GND"}, pkg="0402", note="VDD1V8 cap")
    add("R7", R, "4.7k", "linux_wifi", {"1": "I2C1_SDA", "2": "V1V8"}, pkg="0402", note="I2C1 pull-up")
    add("R8", R, "4.7k", "linux_wifi", {"1": "I2C1_SCL", "2": "V1V8"}, pkg="0402", note="I2C1 pull-up")
    add("R9", R, "10k", "linux_wifi", {"1": "SYS_NRST", "2": "V3V3"}, pkg="0402", note="Reset pull-up")

    add("Y1", XTAL4, "24 MHz", "linux_wifi", {"1": "HSE_IN", "3": "HSE_OUT", "2": "GND", "4": "GND"},
        mpn="CX2016DB24000D0WZRC1", mfr="Kyocera", pkg="2016", note="SiP 24 MHz HSE crystal")
    add("C15", C, "12pF", "linux_wifi", {"1": "HSE_IN", "2": "GND"}, pkg="0402", note="HSE load cap")
    add("C16", C, "12pF", "linux_wifi", {"1": "HSE_OUT", "2": "GND"}, pkg="0402", note="HSE load cap")

    add("U9", EMMC, "8GB eMMC", "linux_wifi", {
        "1": "V3V3", "2": "V1V8", "3": "GND",
        "4": "EMMC_CLK", "5": "EMMC_CMD",
        "6": "EMMC_D0", "7": "EMMC_D1", "8": "EMMC_D2", "9": "EMMC_D3",
        "10": "SYS_NRST",
    }, mpn="THGBMDG6C1LBAIL", mfr="Kioxia", pkg="WFBGA-153", note="Linux OS & offline Plaud/Manent recordings")
    add("C17", C, "1uF", "linux_wifi", {"1": "V3V3", "2": "GND"}, pkg="0402", note="eMMC VCC cap")
    add("C18", C, "100nF", "linux_wifi", {"1": "V1V8", "2": "GND"}, pkg="0402", note="eMMC VCCQ cap")

    add("U10", WIFI, "LBEE5KL1DX", "linux_wifi", {
        "1": "VSYS", "2": "V1V8", "3": "GND",
        "4": "WIFI_CLK", "5": "WIFI_CMD",
        "6": "WIFI_D0", "7": "WIFI_D1", "8": "WIFI_D2", "9": "WIFI_D3",
        "10": "WIFI_REG_ON", "11": "WIFI_WAKE", "12": "WIFI_ANT",
    }, mpn="LBEE5KL1DX-883", mfr="Murata", pkg="LGA 8.1x4.6", note="Home Wi-Fi fast-path to Genius & Limen")
    add("C19", C, "2.2uF", "linux_wifi", {"1": "VSYS", "2": "GND"}, pkg="0402", note="Wi-Fi VBAT cap")
    add("C32", C, "100nF", "linux_wifi", {"1": "V1V8", "2": "GND"}, pkg="0402", note="Wi-Fi VIO cap")
    add("AE1", ANT, "Wi-Fi 2.4G", "linux_wifi", {"1": "WIFI_ANT"},
        mpn="ANT1608LL14R2400A", mfr="Yageo", pkg="1608", note="Dedicated Wi-Fi chip antenna")

    # --- Sheet 4: Quectel EG25-G LTE Cat 4 + VoLTE + GNSS & nano-SIM ---
    add("U11", MODEM, "EG25-G", "cellular", {
        "1": "VSYS", "2": "VSYS", "3": "LTE_VDD_EXT", "4": "GND",
        "5": "LTE_PWRKEY", "6": "LTE_RESET", "7": "LTE_RI_WAKE",
        "8": "USB_LTE_DP", "9": "USB_LTE_DM",
        "10": "USIM_VDD", "11": "USIM_DATA", "12": "USIM_CLK", "13": "USIM_RST", "14": "USIM_PRES",
        "15": "PCM_CLK", "16": "PCM_SYNC", "17": "PCM_MODEM_OUT", "18": "PCM_MODEM_IN",
        "19": "LTE_ANT_MAIN", "20": "GNSS_ANT",
    }, mpn="EG25-G", mfr="Quectel", pkg="LGA-144 29x32",
        note="Open-drain LTE_PWRKEY/LTE_RESET driven safely without external pull-ups per EG25-G hardware guide")
    add("C20", C, "100uF", "cellular", {"1": "VSYS", "2": "GND"}, pkg="1206", note="Modem RF burst reservoir")
    add("C21", C, "100nF", "cellular", {"1": "LTE_VDD_EXT", "2": "GND"}, pkg="0402", note="VDD_EXT cap")
    add("C22", C, "100nF", "cellular", {"1": "USIM_VDD", "2": "GND"}, pkg="0402", note="USIM decoupling")

    add("J2", SIM, "Molex 105450", "cellular", {
        "1": "USIM_VDD", "2": "GND", "3": "USIM_RST", "4": "USIM_CLK", "5": "USIM_DATA", "6": "USIM_PRES",
    }, mpn="105450-0101", mfr="Molex", pkg="Nano-SIM push-push", note="Exterior accessible nano-SIM slot")
    add("AE2", ANT, "LTE 698-2700MHz", "cellular", {"1": "LTE_ANT_MAIN"},
        mpn="FXUB63.07.0150C", mfr="Taoglas", pkg="U.FL + internal FPC", note="Side-wall wideband cellular FPC antenna")
    add("AE3", ANT, "GNSS Patch", "cellular", {"1": "GNSS_ANT"},
        mpn="FXP611", mfr="Taoglas", pkg="U.FL + internal FPC", note="Internal GPS/Galileo antenna")

    # --- Sheet 5: nRF5340-QKAA LE Audio CIS Hub (Normal Voltage 3.3V: VDD=VDDH=V3V3), Hall lid sensor & UI ---
    add("U12", BLE, "nRF5340-QKAA", "ble_audio_ui", {
        "1": "V3V3", "2": "V3V3", "3": "GND", "4": "BLE_RF_ANT",
        "5": "BLE_XC1", "6": "BLE_XC2", "7": "BLE_XL1", "8": "BLE_XL2",
        "9": "BLE_DCC", "10": "BLE_DECD", "11": "BLE_SWDIO", "12": "BLE_SWDCLK",
        "13": "I2S_SCK", "14": "I2S_LRCK", "15": "I2S_LINUX_TO_BLE", "16": "I2S_BLE_TO_LINUX",
        "17": "PCM_CLK", "18": "PCM_SYNC", "19": "PCM_MODEM_OUT", "20": "PCM_MODEM_IN",
        "21": "BLE_SPI_SCK", "22": "BLE_SPI_MOSI", "23": "BLE_SPI_MISO", "24": "BLE_SPI_CS",
        "25": "BLE_WAKE", "26": "HUB_LED_A",
    }, mpn="nRF5340-QKAA", mfr="Nordic Semiconductor", pkg="aQFN-94 7x7",
        note="Normal Voltage 3.3V mode (VDD=VDDH=V3V3); bridges Linux SAI and EG25-G PCM to LE Audio CIS")
    add("C23", C, "4.7uF", "ble_audio_ui", {"1": "V3V3", "2": "GND"}, pkg="0402", note="nRF5340 VDD bulk cap")
    add("C24", C, "100nF", "ble_audio_ui", {"1": "V3V3", "2": "GND"}, pkg="0402", note="nRF5340 VDDH high-freq cap")
    add("L2", L, "10uH", "ble_audio_ui", {"1": "BLE_DCC", "2": "BLE_DECD"}, pkg="0603", mpn="LQM18PN100MFR",
        mfr="Murata", note="nRF5340 DC/DC inductor")
    add("C25", C, "100nF", "ble_audio_ui", {"1": "BLE_DECD", "2": "GND"}, pkg="0402", note="nRF5340 DECD cap")

    add("Y2", XTAL4, "32 MHz", "ble_audio_ui", {"1": "BLE_XC1", "3": "BLE_XC2", "2": "GND", "4": "GND"},
        mpn="CX2016DB32000D0FLJCC", mfr="Kyocera", pkg="2016", note="BLE HFCLK")
    add("C26", C, "12pF", "ble_audio_ui", {"1": "BLE_XC1", "2": "GND"}, pkg="0402", note="32 MHz load cap")
    add("C27", C, "12pF", "ble_audio_ui", {"1": "BLE_XC2", "2": "GND"}, pkg="0402", note="32 MHz load cap")
    add("Y3", XTAL, "32.768 kHz", "ble_audio_ui", {"1": "BLE_XL1", "2": "BLE_XL2"},
        mpn="9HT11-32.768KDZC-T", mfr="TXC", pkg="2012", note="Mandatory for LE Audio CIS master timing")
    add("C28", C, "12pF", "ble_audio_ui", {"1": "BLE_XL1", "2": "GND"}, pkg="0402", note="32.768 kHz load cap")
    add("C29", C, "12pF", "ble_audio_ui", {"1": "BLE_XL2", "2": "GND"}, pkg="0402", note="32.768 kHz load cap")
    add("L3", L, "3.3nH", "ble_audio_ui", {"1": "BLE_RF_ANT", "2": "BLE_ANT_MATCH"}, pkg="0402", note="BLE RF match")
    add("C30", C, "1.0pF", "ble_audio_ui", {"1": "BLE_RF_ANT", "2": "GND"}, pkg="0402", note="BLE RF shunt")
    add("AE4", ANT, "BLE 2.4G", "ble_audio_ui", {"1": "BLE_ANT_MATCH"},
        mpn="ANT1608LL14R2400A", mfr="Yageo", pkg="1608", note="Dedicated LE Audio CIS antenna")

    add("U13", HALL, "DRV5032", "ble_audio_ui", {"1": "V3V3", "2": "LID_OPEN", "3": "GND"},
        mpn="DRV5032FAEDBZR", mfr="Texas Instruments", pkg="SOT-23",
        note="Lid open/close wake sensor (SOT-23 DBZ: 1=VCC, 2=OUT, 3=GND)")
    add("C31", C, "100nF", "ble_audio_ui", {"1": "V3V3", "2": "GND"}, pkg="0402", note="Hall sensor decoupling")

    add("SW1", SW, "EVP-BB", "ble_audio_ui", {"1": "PWR_BTN_N", "2": "GND"},
        mpn="EVPBB2A9B000", mfr="Panasonic", pkg="SMD 2.6x1.6",
        note="Exterior action button (answer speakerphone call, drop recording bookmark, hold power)")
    add("C33", C, "100nF", "ble_audio_ui", {"1": "PWR_BTN_N", "2": "GND"}, pkg="0402", note="Button ESD/debounce")
    add("R11", R, "1.5k", "ble_audio_ui", {"1": "HUB_LED_A", "2": "HUB_LED_R"}, pkg="0402",
        note="Status pinhole LED resistor (~1.0 mA)")
    add("D1", LED, "SML-P11VT", "ble_audio_ui", {"1": "GND", "2": "HUB_LED_R"},
        mpn="SML-P11VT", mfr="Rohm", pkg="0402", note="Status / charge pinhole LED")

    for idx, net in enumerate(("BLE_SWDIO", "BLE_SWDCLK", "UART_DBG_TX", "UART_DBG_RX", "V3V3", "GND"), start=1):
        add(f"TP{idx}", PAD, net, "ble_audio_ui", {"1": net}, pkg="Pad 1.0 mm", note="Debug / SWD pad")

    # 5B. Contactless 13.56 MHz NFC Reader/Writer + Card Emulation (NXP PN7160) & EAL6+ Payment Secure Element (SE050)
    add("U17", NFC_CTRL, "PN7160B1HN", "ble_audio_ui", {
        "1": "VSYS", "2": "V1V8", "3": "GND",
        "4": "NFC_VMID", "5": "NFC_VTX",
        "6": "I2C1_SDA", "7": "I2C1_SCL", "8": "NFC_IRQ", "9": "NFC_VEN",
        "10": "NFC_DWL", "11": "GND",
        "12": "NFC_TX1", "13": "NFC_TX2", "14": "NFC_RXP", "15": "NFC_RXN",
    }, mpn="PN7160B1HN/C100Y", mfr="NXP Semiconductors", pkg="HVQFN-32 5x5",
        note="13.56 MHz NCI 2.0 NFC Reader/Writer & Card-Emulation (1.8V VDD_PAD matches I2C1; mainline Linux nxp-nci_i2c)")
    add("C51", C, "4.7uF", "ble_audio_ui", {"1": "VSYS", "2": "GND"}, pkg="0402", note="PN7160 VBAT RF LDO input cap")
    add("C52", C, "100nF", "ble_audio_ui", {"1": "V1V8", "2": "GND"}, pkg="0402", note="PN7160 VDD_PAD 1.8V IO cap")
    add("C53", C, "1uF", "ble_audio_ui", {"1": "NFC_VMID", "2": "GND"}, pkg="0402", note="PN7160 internal VMID cap")
    add("C54", C, "2.2uF", "ble_audio_ui", {"1": "NFC_VTX", "2": "GND"}, pkg="0402", note="PN7160 RF TX regulator cap")
    add("R28", R, "100k", "ble_audio_ui", {"1": "NFC_VEN", "2": "GND"}, pkg="0402", note="Holds PN7160 in hard shutdown during cold reset")
    add("R29", R, "10k", "ble_audio_ui", {"1": "NFC_DWL", "2": "GND"}, pkg="0402", note="Normal NCI boot mode (firmware download off)")
    add("L5", L, "160nH", "ble_audio_ui", {"1": "NFC_TX1", "2": "NFC_ANT_P"}, pkg="0603", note="13.56 MHz EMC filter inductor")
    add("L6", L, "160nH", "ble_audio_ui", {"1": "NFC_TX2", "2": "NFC_ANT_N"}, pkg="0603", note="13.56 MHz EMC filter inductor")
    add("C55", C, "56pF", "ble_audio_ui", {"1": "NFC_ANT_P", "2": "GND"}, pkg="0402", note="NFC parallel resonance cap")
    add("C56", C, "56pF", "ble_audio_ui", {"1": "NFC_ANT_N", "2": "GND"}, pkg="0402", note="NFC parallel resonance cap")
    add("C57", C, "1nF", "ble_audio_ui", {"1": "NFC_ANT_P", "2": "NFC_RXP_C"}, pkg="0402", note="NFC RX AC coupling")
    add("R30", R, "1.5k", "ble_audio_ui", {"1": "NFC_RXP_C", "2": "NFC_RXP"}, pkg="0402", note="NFC RX attenuator")
    add("C58", C, "1nF", "ble_audio_ui", {"1": "NFC_ANT_N", "2": "NFC_RXN_C"}, pkg="0402", note="NFC RX AC coupling")
    add("R31", R, "1.5k", "ble_audio_ui", {"1": "NFC_RXN_C", "2": "NFC_RXN"}, pkg="0402", note="NFC RX attenuator")
    add("AE5", NFC_COIL, "13.56MHz Loop", "ble_audio_ui", {"1": "NFC_ANT_P", "2": "NFC_ANT_N"},
        mpn="146236-0001", mfr="Molex", pkg="Ferrite FPC 25x11",
        note="13.56 MHz ferrite-backed loop behind right-sidewall zirconia-ceramic dielectric tap window")

    add("U18", SECURE_ELEM, "SE050C1HQ1", "ble_audio_ui", {
        "1": "V1V8", "2": "GND", "3": "I2C1_SDA", "4": "I2C1_SCL", "5": "V1V8",
    }, mpn="SE050C1HQ1/Z01SCZ", mfr="NXP Semiconductors", pkg="HXSON-8 2.6x2.6",
        note="CC EAL6+ hardware Secure Element for contactless payment tokens, transit passes & Limen cryptographic keys")
    add("C59", C, "100nF", "ble_audio_ui", {"1": "V1V8", "2": "GND"}, pkg="0402", note="SE050 local decoupling")

    # --- Sheet 6: Tabletop Plaud/Manent-Card stereo mics, MAX98357A speakerphone & optional rear E-Ink ---
    # 6A. Physical vermilion slide switch (SW2) OR speakerphone GPIO -> TPS22919 load switch (U14) -> VMIC_HUB
    add("SW2", SW, "SSSS811101", "recorder_eink", {"1": "V3V3", "2": "REC_SLIDE"},
        mpn="SSSS811101", mfr="Alps Alpine", pkg="SMD slide 6.7x2.6",
        note="Physical vermilion slide switch for instant Plaud / Manent-Card tabletop meeting recording")
    add("R14", R, "100k", "recorder_eink", {"1": "REC_SLIDE", "2": "GND"}, pkg="0402",
        note="Pulls REC_SLIDE low when physical recording slider is off")
    add("C40", C, "100nF", "recorder_eink", {"1": "REC_SLIDE", "2": "GND"}, pkg="0402",
        note="Slide switch ESD/debounce cap")
    add("R21", R, "100k", "recorder_eink", {"1": "SPKPHONE_MIC_EN", "2": "GND"}, pkg="0402",
        note="Keeps speakerphone mic enable low during cold boot")
    add("D3", DUAL_OR_DIODE, "BAT54C", "recorder_eink", {
        "1": "REC_SLIDE", "2": "SPKPHONE_MIC_EN", "3": "HUB_MIC_EN",
    }, mpn="BAT54C,215", mfr="Nexperia", pkg="SOT-23",
        note="Hardware OR: powers VMIC_HUB (and privacy LED D2) on either physical slider SW2 or speakerphone call")
    add("R15", R, "100k", "recorder_eink", {"1": "HUB_MIC_EN", "2": "GND"}, pkg="0402",
        note="Ensures TPS22919 stays off when both SW2 and SPKPHONE_MIC_EN are off")

    add("U14", LOAD_SW, "TPS22919DCKR", "recorder_eink", {
        "1": "V1V8", "2": "GND", "3": "HUB_MIC_EN", "4": None, "5": "VMIC_QOD", "6": "VMIC_HUB",
    }, mpn="TPS22919DCKR", mfr="Texas Instruments", pkg="SC70-6",
        note="Switches 1.8V V1V8 onto VMIC_HUB (T5838 VDD max is 1.98V); Pin 5 QOD discharges rail when off")
    add("R22", R, "100R", "recorder_eink", {"1": "VMIC_HUB", "2": "VMIC_QOD"}, pkg="0402",
        note="Quick-output-discharge resistor on Pin 5 QOD so VMIC_HUB and Q2 gate drop to 0 V immediately")
    add("C34", C, "1uF", "recorder_eink", {"1": "VMIC_HUB", "2": "GND"}, pkg="0402",
        note="VMIC_HUB 1.8V bulk decoupling")
    add("C35", C, "100nF", "recorder_eink", {"1": "VMIC_HUB", "2": "GND"}, pkg="0402",
        note="VMIC_HUB 1.8V high-frequency decoupling")

    # Hardware-enforced recording privacy LED (exact Manent-Card topology):
    # Q2 gate is hard-wired to 1.8V VMIC_HUB (PMZB290UNE2 Vgs(th) < 0.95 V), sinking current from VSYS (3.0-4.2 V)
    # through R16 + D2 (Vf=1.8 V). Physically impossible to power MK1/MK2 without lighting D2!
    add("R16", R, "2.2k", "recorder_eink", {"1": "VSYS", "2": "REC_LED_A"}, pkg="0402",
        note="Supplies recording privacy LED D2 from VSYS (0.55-1.1 mA across full LiPo range)")
    add("D2", LED, "SML-P11UT", "recorder_eink", {"1": "REC_LED_K", "2": "REC_LED_A"},
        mpn="SML-P11UT", mfr="Rohm", pkg="0402",
        note="Hardware-enforced recording privacy LED (Vf=1.8 V): cathode switched solely by VMIC_HUB via Q2")
    add("Q2", NFET, "PMZB290UNE2", "recorder_eink", {"1": "VMIC_HUB", "2": "GND", "3": "REC_LED_K"},
        mpn="PMZB290UNE2", mfr="Nexperia", pkg="DFN1006B-3",
        note="Gate tied directly to 1.8V VMIC_HUB (Vgs(th)<0.95V): zero GPIO override possible")

    # Stereo far-field 1.8V PDM MEMS microphones (32.5 mm front-edge acoustic baseline)
    add("MK1", MIC_PDM, "T5838", "recorder_eink", {
        "7": "VMIC_HUB", "3": "GND", "2": "GND",
        "6": "PDM_HUB_CLK", "1": "PDM_HUB_DIN", "5": "GND", "4": None,
    }, mpn="MMICT5838-00-012", mfr="TDK InvenSense", pkg="LGA 3.5x2.65",
        note="Left far-field 1.8V PDM mic (SELECT=GND -> Left slot; WAKE unused, push-pull left open)")
    add("MK2", MIC_PDM, "T5838", "recorder_eink", {
        "7": "VMIC_HUB", "3": "GND", "2": "VMIC_HUB",
        "6": "PDM_HUB_CLK", "1": "PDM_HUB_DIN", "5": "GND", "4": None,
    }, mpn="MMICT5838-00-012", mfr="TDK InvenSense", pkg="LGA 3.5x2.65",
        note="Right far-field 1.8V PDM mic (SELECT=VMIC_HUB -> Right slot; WAKE unused, push-pull left open)")

    # 6B. Stereo Class-D I2S speakerphone & ringtone amplifiers + sealed 15x11x3.5 mm micro-speakers
    add("R17", R, "100k", "recorder_eink", {"1": "SPK_AMP_EN", "2": "GND"}, pkg="0402",
        note="Holds MAX98357A stereo amps in < 1 uA shutdown during standby")
    add("R18", R, "20k", "recorder_eink", {"1": "SPK_AMP_EN", "2": "SPK_R_SD"}, pkg="0402",
        note="20k upper leg with 10k || 100k(internal) = 9.09k centers Right SD_MODE at 1.031 V inside 0.825-1.245 V window")
    add("R19", R, "10k", "recorder_eink", {"1": "SPK_R_SD", "2": "GND"}, pkg="0402",
        note="10k lower leg of Right-channel SD_MODE divider on U16")

    add("U15", SPK_AMP, "MAX98357A", "recorder_eink", {
        "7": "VSYS", "8": "VSYS", "3": "GND", "11": "GND", "15": "GND", "17": "GND",
        "4": "SPK_AMP_EN", "2": "VSYS",
        "16": "I2S_SCK", "14": "I2S_LRCK", "1": "I2S_SPK_DOUT",
        "9": "SPK_L_P", "10": "SPK_L_N",
    }, mpn="MAX98357AETE+T", mfr="Analog Devices", pkg="TQFN-16 3x3",
        note="Left speakerphone amp (SD_MODE=3.3V -> Left; GAIN=VSYS -> +6 dB, ~0.5 W safe for 0.7 W 8-ohm speaker)")
    add("C36", C, "10uF", "recorder_eink", {"1": "VSYS", "2": "GND"}, pkg="0603", note="Left speaker amp bulk cap")
    add("C37", C, "100nF", "recorder_eink", {"1": "VSYS", "2": "GND"}, pkg="0402", note="Left speaker amp HF cap")
    add("SPK1", SPEAKER, "CMS-151135", "recorder_eink", {"1": "SPK_L_P", "2": "SPK_L_N"},
        mpn="CMS-151135-078SP-67", mfr="CUI Devices", pkg="Box 15x11x3.5 mm",
        note="Left front-firing IP67 sealed 8-ohm 0.7 W RMS micro-speaker box")

    add("U16", SPK_AMP, "MAX98357A", "recorder_eink", {
        "7": "VSYS", "8": "VSYS", "3": "GND", "11": "GND", "15": "GND", "17": "GND",
        "4": "SPK_R_SD", "2": "VSYS",
        "16": "I2S_SCK", "14": "I2S_LRCK", "1": "I2S_SPK_DOUT",
        "9": "SPK_R_P", "10": "SPK_R_N",
    }, mpn="MAX98357AETE+T", mfr="Analog Devices", pkg="TQFN-16 3x3",
        note="Right speakerphone amp (SD_MODE=1.03V -> Right; GAIN=VSYS -> +6 dB, ~0.5 W safe for 0.7 W 8-ohm speaker)")
    add("C38", C, "10uF", "recorder_eink", {"1": "VSYS", "2": "GND"}, pkg="0603", note="Right speaker amp bulk cap")
    add("C39", C, "100nF", "recorder_eink", {"1": "VSYS", "2": "GND"}, pkg="0402", note="Right speaker amp HF cap")
    add("SPK2", SPEAKER, "CMS-151135", "recorder_eink", {"1": "SPK_R_P", "2": "SPK_R_N"},
        mpn="CMS-151135-078SP-67", mfr="CUI Devices", pkg="Box 15x11x3.5 mm",
        note="Right front-firing IP67 sealed 8-ohm 0.7 W RMS micro-speaker box")

    # 6C. Variant B only (DNP on Variant A): Official 24-pin GDEY037T03 / UC8253 3.7" (416x240) bistable E-Ink + 30V boost
    add("J3", EINK_FPC, "GDEY037T03", "recorder_eink", {
        "1": None, "2": "EINK_GDR", "3": "EINK_RESE", "4": None, "5": None, "6": None, "7": None,
        "8": "GND", "9": "EINK_BUSY", "10": "EINK_RST_N", "11": "EINK_DC", "12": "EINK_CS_N",
        "13": "EINK_SPI_SCK", "14": "EINK_SPI_MOSI", "15": "V3V3", "16": "V3V3", "17": "GND",
        "18": "EINK_VDDD", "19": None, "20": "EINK_VSH", "21": "EINK_VGH",
        "22": "EINK_VSL", "23": "EINK_VGL", "24": "EINK_VCOM",
    }, mpn="505110-2491", mfr="Molex", pkg="FPC-24 0.5mm", dnp=eink_dnp,
        note="Official GDEY037T03 3.7-inch 416x240 24-pin FPC (Pin 8 BS1=GND selects 4-wire SPI; DNP on Variant A Pure)")
    add("R24", R, "10k", "recorder_eink", {"1": "EINK_CS_N", "2": "V3V3"}, pkg="0402", dnp=eink_dnp,
        note="E-Ink SPI CS pull-up")
    add("C41", C, "1uF", "recorder_eink", {"1": "V3V3", "2": "GND"}, pkg="0402", dnp=eink_dnp,
        note="E-Ink VCI/VDDIO decoupling")
    add("C42", C, "1uF", "recorder_eink", {"1": "EINK_VDDD", "2": "GND"}, pkg="0402", dnp=eink_dnp,
        note="UC8253 internal VDDD LDO cap")
    add("L4", L, "10uH", "recorder_eink", {"1": "V3V3", "2": "EINK_SW"},
        mpn="VLS201610HBX-100M-1", mfr="TDK", pkg="0806", dnp=eink_dnp,
        note="UC8253 10 uH 0.54 A boost inductor per Good Display DESPI-C02 reference")
    add("Q1", NFET, "Si1308EDL", "recorder_eink", {"1": "EINK_GDR", "2": "EINK_RESE", "3": "EINK_SW"},
        mpn="Si1308EDL-T1-GE3", mfr="Vishay", pkg="SOT-323", dnp=eink_dnp,
        note="30 V Vds N-MOSFET for +-20 V UC8253 boost switching")
    add("R27", R, "10k", "recorder_eink", {"1": "EINK_GDR", "2": "GND"}, pkg="0402", dnp=eink_dnp,
        note="Keeps E-Ink boost FET off in deep sleep")
    add("R20", R, "2.2R", "recorder_eink", {"1": "EINK_RESE", "2": "GND"}, pkg="0402", dnp=eink_dnp,
        note="UC8253 boost current-sense resistor (DESPI-C02 UltraChip RESE setting)")
    add("D4", DIODE, "MBR0530", "recorder_eink", {"1": "EINK_VGH", "2": "EINK_SW"},
        mpn="MBR0530", mfr="onsemi", pkg="SOD-123", dnp=eink_dnp, note="Positive +20 V PREVGH rectifier (1=K, 2=A)")
    add("C43", C, "1uF/50V", "recorder_eink", {"1": "EINK_VGH", "2": "GND"}, pkg="0603", dnp=eink_dnp,
        note="50 V X7R 0603 PREVGH reservoir cap")
    add("C49", C, "1uF/50V", "recorder_eink", {"1": "EINK_SW", "2": "EINK_NEG_PUMP"}, pkg="0603", dnp=eink_dnp,
        note="50 V X7R 0603 inverting charge-pump flying cap for PREVGL")
    add("D5", DIODE, "MBR0530", "recorder_eink", {"1": "GND", "2": "EINK_NEG_PUMP"},
        mpn="MBR0530", mfr="onsemi", pkg="SOD-123", dnp=eink_dnp, note="Negative pump clamp (1=K=GND, 2=A)")
    add("D6", DIODE, "MBR0530", "recorder_eink", {"1": "EINK_NEG_PUMP", "2": "EINK_VGL"},
        mpn="MBR0530", mfr="onsemi", pkg="SOD-123", dnp=eink_dnp, note="Negative -20 V PREVGL rectifier (1=K, 2=A)")
    add("C44", C, "1uF/50V", "recorder_eink", {"1": "EINK_VGL", "2": "GND"}, pkg="0603", dnp=eink_dnp,
        note="50 V X7R 0603 PREVGL reservoir cap")
    add("C45", C, "1uF/50V", "recorder_eink", {"1": "EINK_VSH", "2": "GND"}, pkg="0603", dnp=eink_dnp,
        note="50 V X7R 0603 VSH1 cap")
    add("C46", C, "1uF/50V", "recorder_eink", {"1": "EINK_VSL", "2": "GND"}, pkg="0603", dnp=eink_dnp,
        note="50 V X7R 0603 VSL cap")
    add("C50", C, "1uF/50V", "recorder_eink", {"1": "EINK_VCOM", "2": "GND"}, pkg="0603", dnp=eink_dnp,
        note="50 V X7R 0603 VCOM cap")

    # 6D. Side-edge knurled rotary jog-wheel + push switch (Panasonic EVQWKA001, 0 mW static standby, fitted on A & B)
    add("ENC1", JOG_ENCODER, "EVQWKA001", "recorder_eink", {
        "1": "JOG_PHA_N", "2": "JOG_PHB_N", "3": "GND",
        "4": "JOG_PUSH_N", "5": "GND", "6": "GND",
    }, mpn="EVQWKA001", mfr="Panasonic", pkg="SMD Edge Wheel 15.5x9.6",
        note="15-detent mechanical quadrature side jog-wheel + push click (0 mW standby: scrolls 3.7-in E-Ink & controls volume)")
    add("R25", R, "10k", "recorder_eink", {"1": "JOG_PHA_N", "2": "V3V3"}, pkg="0402", note="Jog phase A pull-up")
    add("C47", C, "10nF", "recorder_eink", {"1": "JOG_PHA_N", "2": "GND"}, pkg="0402", note="Jog phase A debounce")
    add("R26", R, "10k", "recorder_eink", {"1": "JOG_PHB_N", "2": "V3V3"}, pkg="0402", note="Jog phase B pull-up")
    add("C48", C, "10nF", "recorder_eink", {"1": "JOG_PHB_N", "2": "GND"}, pkg="0402", note="Jog phase B debounce")
    add("R34", R, "10k", "recorder_eink", {"1": "JOG_PUSH_N", "2": "V3V3"}, pkg="0402", note="Jog push-click pull-up")
    add("C62", C, "100nF", "recorder_eink", {"1": "JOG_PUSH_N", "2": "GND"}, pkg="0402", note="Jog push-click debounce")

    return comps


def netlist(comps: list[Component] | None = None) -> dict[str, set[tuple[str, str]]]:
    nets: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for c in build(variant="B") if comps is None else comps:
        for pnum, net in c.nets.items():
            if net is not None:
                nets[net].add((c.ref, pnum))
    return dict(nets)

"""The Vade Hub circuit as data: screenless cellular pocket phone & 4-device dock.

Datasheet-verified power & audio topology:
1. Power & USB-C: 3500 mAh LiPo + high-side 10 mOhm shunt (SRP/SRN) for BQ27441-G1 Impedance Track gauge +
   TI BQ25895 (3.9 A charger + GPIO-controlled DOCK_BOOST_EN 5.1 V PMID OTG boost).
2. Four isolated 5 V charging bays (STMPS2151 active-high current-limited switches -> GND-VBUS-GND contacts):
   RING, CLIPL, CLIPR, LENS.
3. Headless Linux Compute: Octavo OSD32MP157C-512M-BAA SiP + 8 GB eMMC + Murata LBEE5KL1DX SDIO Wi-Fi.
4. Cellular & GNSS: Quectel EG25-G (4G LTE Cat 4 + VoLTE + GPS/Galileo) + nano-SIM + wake-on-ring.
5. BLE 5.4 & LE Audio CIS Hub: Nordic nRF5340-QKAA (VDD=VDDH=3.3V Normal Voltage mode) with two separate
   digital audio ports (I2S0 to Linux SAI, PDM/I2S1 PCM bridge to EG25-G VoLTE).
"""
from collections import defaultdict

from .emit import Component, Pin, SymDef, two_pin

SHEETS = [
    ("power_usb", "USB-C, 3500 mAh battery, high-side BQ27441 gauge and BQ25895 charger/boost"),
    ("dock_bays", "Four current-limited 5V GND-VBUS-GND wearable charging bays"),
    ("linux_wifi", "OSD32MP157C Linux SiP, 8 GB eMMC and SDIO Wi-Fi"),
    ("cellular", "Quectel EG25-G LTE/VoLTE/GNSS modem and nano-SIM"),
    ("ble_audio_ui", "nRF5340 LE Audio CIS hub controller, Hall lid sensor and UI"),
]

TYPES = {"pi": "power_in", "po": "power_out", "p": "passive", "i": "input", "o": "output",
         "b": "bidirectional", "t": "tri_state", "oc": "open_collector", "nc": "no_connect"}


def ic(name, prefix, spec, width=33.02):
    pins = tuple(Pin(n, nm, TYPES[t], s) for n, nm, t, s in (line.split() for line in spec.strip().splitlines()))
    return SymDef(name, prefix, pins, width)


R, C, L = (two_pin(n, p) for n, p in (("R", "R"), ("C", "C"), ("L", "L")))
LED = two_pin("LED", "D")
XTAL = two_pin("XTAL", "Y")
XTAL4 = ic("XTAL4", "Y", "1 X1 p L\n3 X2 p R\n2 CASE p L\n4 CASE p R", width=10.16)
SW = two_pin("SW", "SW")
CELL = two_pin("CELL", "BT")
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
1 IN pi L
2 GND pi L
3 EN i L
4 FAULT_N oc R
5 OUT po R
""", width=17.78)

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

HALL = ic("DRV5032", "U", "1 VCC pi L\n2 GND pi L\n3 OUT o R", width=15.24)

DOCK_BAYS = ("RING", "CLIPL", "CLIPR", "LENS")


def build() -> list[Component]:
    comps: list[Component] = []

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
    # Only passive/battery rails get PWR_FLAG; VBUS_USB, VSYS, V5V_DOCK, V3V3, V1V8 already have power_out drivers!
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

    # High-side 10 mOhm current sense between battery pack positive (VBAT_CELL) and charger BAT node (VBAT)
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

    # --- Sheet 2: Four isolated 5 V GND-VBUS-GND wearable charging bays ---
    add("R6", R, "10k", "dock_bays", {"1": "FAULT_DOCK", "2": "V3V3"}, pkg="0402", note="Open-drain dock fault pull-up")
    for idx, bay in enumerate(DOCK_BAYS, start=1):
        sw_ref = f"U{3 + idx}"
        vout = f"VBUS_{bay}"
        add(sw_ref, SLOT_SW, "STMPS2151STR", "dock_bays", {
            "1": "V5V_DOCK", "2": "GND", "3": f"EN_{bay}", "4": "FAULT_DOCK", "5": vout,
        }, mpn="STMPS2151STR", mfr="STMicroelectronics", pkg="SOT23-5",
            note=f"Active-high 500 mA current-limited switch for {bay}")
        add(f"C{7 + idx}", C, "1uF", "dock_bays", {"1": vout, "2": "GND"}, pkg="0402", note=f"{bay} dock output cap")
        add(f"J_{bay}_1", CONTACT, f"{bay}_GND_A", "dock_bays", {"1": "GND"}, pkg="Pogo/Bar", note=f"{bay} outer GND")
        add(f"J_{bay}_2", CONTACT, f"{bay}_VBUS", "dock_bays", {"1": vout}, pkg="Pogo/Bar", note=f"{bay} center 5V")
        add(f"J_{bay}_3", CONTACT, f"{bay}_GND_B", "dock_bays", {"1": "GND"}, pkg="Pogo/Bar", note=f"{bay} outer GND")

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
    }, mpn="OSD32MP157C-512M-BAA", mfr="Octavo Systems", pkg="BGA-400 18x18",
        note="Dual Cortex-A7 Linux SiP (3.3V VDD IO bank for BLE/dock control; 1.8V rail for eMMC/Wi-Fi IO)")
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
    }, mpn="THGBMDG6C1LBAIL", mfr="Kioxia", pkg="WFBGA-153", note="Linux OS & offline voice buffer")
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
        note="Normal Voltage 3.3V mode (VDD=VDDH=V3V3); bridges Linux SAI and EG25-G PCM (via SPIM/I2S bridge) to LE Audio CIS")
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

    add("U13", HALL, "DRV5032", "ble_audio_ui", {"1": "V3V3", "2": "GND", "3": "LID_OPEN"},
        mpn="DRV5032FAEDBZR", mfr="Texas Instruments", pkg="SOT-23", note="Lid open/close wake sensor")
    add("C31", C, "100nF", "ble_audio_ui", {"1": "V3V3", "2": "GND"}, pkg="0402", note="Hall sensor decoupling")

    # STPMIC1A PONKEYn has an internal pull-up to VBAT/VIN; no external V3V3 pull-up so cold boot works cleanly
    add("SW1", SW, "EVP-BB", "ble_audio_ui", {"1": "PWR_BTN_N", "2": "GND"},
        mpn="EVPBB2A9B000", mfr="Panasonic", pkg="SMD 2.6x1.6", note="Exterior pocket button to STPMIC1A PONKEYn")
    add("C33", C, "100nF", "ble_audio_ui", {"1": "PWR_BTN_N", "2": "GND"}, pkg="0402", note="Button ESD/debounce")
    add("R11", R, "1.5k", "ble_audio_ui", {"1": "HUB_LED_A", "2": "HUB_LED_R"}, pkg="0402",
        note="Pinhole LED resistor (~1.0 mA from 3.3V GPIO into 1.8V Vf red LED)")
    add("D1", LED, "SML-P11VT", "ble_audio_ui", {"1": "GND", "2": "HUB_LED_R"},
        mpn="SML-P11VT", mfr="Rohm", pkg="0402", note="Single discreet pinhole LED (zero screen)")

    for idx, net in enumerate(("BLE_SWDIO", "BLE_SWDCLK", "UART_DBG_TX", "UART_DBG_RX", "V3V3", "GND"), start=1):
        add(f"TP{idx}", PAD, net, "ble_audio_ui", {"1": net}, pkg="Pad 1.0 mm", note="Debug / SWD pad")

    return comps


def netlist(comps: list[Component] | None = None) -> dict[str, set[tuple[str, str]]]:
    nets: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for c in build() if comps is None else comps:
        for pnum, net in c.nets.items():
            if net is not None:
                nets[net].add((c.ref, pnum))
    return dict(nets)

# QNAP TS-1685: component-level hardware report

Generated 2026-12-03 on gh-dt. Scope: the 16-bay desktop/tower TS-1685 (announced CES 2017, hardware manual dated 2018-03-28), firmware family **TS-X85** (QTS 5.2.11.3683 analysed).

**Big correction first.** The TS-1685 is **not** an LGA2011-3 Xeon E5 / C612 "Grantley" machine. It uses a **soldered Intel Xeon D-1521 or D-1531 SoC** (Broadwell-DE, FCBGA-1667), which has the PCH built into the package. So there is **no discrete chipset**. `Platform = X86_GRANTLEY` is QNAP's internal kernel-config bucket name for this build. The same firmware also covers the Xeon D-1600 based TS-886/TS-686 (marketed as TS-h886/TS-h686). See §3.

Citation keys: `[M p.N]` = local hardware manual PDF, printed page N. `[FW:file]` = file inside the decrypted firmware tree. `[GPL:path]` = file inside QNAP's GPL kernel tarball, downloaded and verified locally. `[Sn]` = web source, listed at the end. Local roots:

- Manual: `/mnt/data/qnap-ts-1685/documents/TS-1685-QNAP_Turbo_NAS_Hardware_Manual_EN_FINAL_20180328.pdf` (= `[M]`)
- Firmware: `/mnt/data/qnap-ts-1685/analysis/extract/qts-5.2.11.3683/` (`initrd/etc/...`, `fw/...`)
- GPL: `/mnt/data/qnap-ts-1685/gpl/` (tarballs, `listing.txt`, extracted `x/GPL_QTS/...`)

Every claim below that is an **inference** is labelled *(inferred)*. Anything I could not source is labelled **[unverified]**.

---

## 1. Official specification

### 1.1 Summary table

| Item | Value | Source |
|---|---|---|
| CPU | Intel Xeon **D-1521**: 4C/8T, 2.4 GHz base, 2.7 GHz turbo. Intel Xeon **D-1531**: 6C/12T, 2.2 GHz base, 2.7 GHz turbo. A Xeon D-1548 (8C, 2.0 GHz) was announced but only sold with a minimum order quantity. | [M p.9–11], [S1], [S3], [S4] |
| CPU package | BGA SoC, "CPU replaceable: No". FCBGA-1667, 45 W TDP, Broadwell-DE, V2 stepping. D-1521 S-spec SR2DF; D-1531 S-spec SR2DG. | [M p.9], [S12], [S13], [S14] |
| Chipset | **None discrete.** The SoC's on-package PCH provides 8 PCIe 2.0 root ports, 6 SATA 6 Gb/s AHCI ports and an xHCI controller with up to 4 USB 3.0 ports. | [S15], [S13] |
| CPU PCIe | 24 lanes PCIe 3.0 (x16/x8/x4 configurations) plus 8 lanes PCIe 2.0 from the PCH | [S13] |
| Integrated Ethernet | D-1521, D-1531 and D-1548 each list "2 x 10 GbE" integrated Intel Ethernet | [S16] |
| RAM | DDR4-2133, 4 long-DIMM slots, 2 channels. **UDIMM** (non-ECC, as shipped) up to 64 GB (4×16 GB). **RDIMM ECC** up to 128 GB (4×32 GB). RDIMM and UDIMM must not be mixed. | [M p.9], [S1], [S2], [S5] |
| RAM SKUs | Preinstalled 8/16/32/64 GB non-ECC UDIMM, or 64/128 GB ECC RDIMM | [M p.10–11], [S3] |
| Flash / boot | 512 MB USB DOM, described as "DOM for dual OS". The recovery guide shows it as `/dev/sdb`, 492 MB. | [M p.9], [S1], [S18] |
| 3.5" bays | 12 × SATA 6 Gb/s (3.5" HDD, 2.5" HDD/SSD), hot-swap | [M p.9], [S1] |
| 2.5" bays | 4 × SATA 6 Gb/s (2.5" SSD), hot-swap | [M p.9], [S1] |
| M.2 | 6 × M.2 2242/2260/2280/22110 **SATA** 6 Gb/s, internal, **not** hot-swappable. Heatsink kits are included. | [M p.9, p.27–28], [S1], [S5] |
| U.2 / NVMe onboard | None. NVMe is only possible through a PCIe card. | [S1], [S3] |
| PCIe slots | 3 slots. Slot 1: Gen3 x8, full height. Slot 2: Gen2 x4, low profile. Slot 3: Gen3 x8, low profile. | [M p.10, p.13, p.25], [S5] |
| Card length | The dual-blower fan unit limits the two outer slots to 150 mm cards. | [S7] |
| 10GbE | 2 × 10GBASE-T (RJ45) | [M p.10], [S1], [S5] |
| 1GbE | 4 × RJ45 | [M p.10], [S5] |
| USB | 3 × USB 3.0 (USB 3.2 Gen 1): 1 front (One-Touch-Copy), 2 rear | [M p.9–10], [S5] |
| Console | Rear console port. The model has no HDMI or VGA output, so recovery uses QNAP's `*_console` Clonezilla image. | [M p.13], [S18] |
| Display / UI | Mono backlit LCD with Enter and Select buttons | [M p.10, p.37–39] |
| Other I/O | IR sensor for QNAP RM-IR004 remote (MCE), built-in speaker plus 3.5 mm line-out (only one works at a time), Kensington slot, reset button | [M p.10, p.13] |
| LEDs | Status, USB One Touch Copy, HDD 1–12, SSD 1–4, M.2 SSD 1–6, adjustable-brightness power LED, LAN | [M p.10, p.12, p.17–18] |
| Buzzer | Yes. Beep codes are documented. | [M p.19], [S5] |
| PSU | Single internal PSU, **250 W or 550 W** depending on SKU, 100–240 V~, 3–1.5 A. No redundancy is listed for any SKU. | [M p.10–11], [S5] |
| Fans | 3 × 92 mm 12 V system fans at the rear, plus 2 × 90 mm "CPU fans" (a dual-blower module over the board and M.2 area) | [M p.10, p.13–14, p.28], [S5], [S7] |
| Form factor | Tower/desktop, 303.84 × 369.89 × 319.8 mm (H×W×D), 13.39 kg net, 15.96 kg gross. Same chassis as the TS-1635. | [S5], [S2], [S6] |
| Power draw | 61.36 W with disks in standby, 127 W typical in operation | [S5] |
| Environment | 0–40 °C, 5–95 % RH non-condensing | [M p.8], [S5] |
| Launch | Shown at CES in January 2017; press release dated March 1, 2017. The Xeon D-1521/D-1531 themselves launched in November 2015. | [S2], [S6], [S3], [S12] |

### 1.2 Storage controllers: what is actually on the board

QNAP's spec sheets never name the SATA controller. The firmware's per-board model file pins it down. `initrd/etc/model_QY380_QY390_10_11.conf` has `MODEL = TS-1685` [FW:model_QY380_QY390_10_11.conf]:

| Bays | PCI location (from model conf) | Controller | Evidence |
|---|---|---|---|
| Disk 1–12 (3.5"), SSD 1–4 (2.5") | **All 16 on `B00:D01:F0`**, port indices 0–15. `DISK_DRV_TYPE = ATA`, `PD_SATA_SAS_6G`. | **Marvell 88SE1475** *(inferred, high confidence)*. It is a PCIe 3.0 x8 controller with 16 SATA 6 Gb/s ports. | Single function with 16 ports [FW]. The 88SE1475 datasheet describes exactly a 16-port 6 Gb/s SATA, PCIe 3.0 x8 controller [S8]. `mv14xx.ko` 6.0.0.1009N ("Marvell SAS hba driver") claims `1b4b:1475/1485/1495/1480/1580` and is insmod'ed unconditionally by `init_check.sh` [FW:initrd/lib/modules/5.10.60-qnap/mv14xx.ko, FW:initrd/etc/init.d/init_check.sh L1102–1107]. `libuLinux_hal.so` carries the PCI ID string `1b4b:1475` in its ATA-link controller table [FW:initrd/lib/libuLinux_hal.so]. The kernel platform fragment enables `CONFIG_QND_SAS_MV=m` (version "6.0.0.1009N") [GPL:src/linux-5.10/QNAP/X86_GRANTLEY.cfg]. |
| M.2 SSD 1–6 | `B00:D31:F2`, ports 5…0. `PD_FORM_M_2_SATA`. | The SoC's integrated PCH AHCI controller, which has 6 ports | [FW], [S15] |
| SAS expansion | Optional, via add-in card | `mpt3sas` (Broadcom/LSI) is shipped and loaded. QNAP's datasheet advertises "SAS Storage Expansion Ready". | [FW:init_check.sh L1071–1074], [S2] |

Bay ↔ port mapping on `D01:F0` [FW]:

- Disk 1–8 → ports 7…0
- Disk 9–12 → ports 8–11
- SSD 1–4 → ports 12–15

That is consistent with two 8-port PHY groups on the 88SE1475 (the datasheet's block diagram shows two "SATA PHY x8" blocks) [S8] *(inferred)*.

**Backplane.** The backplane board code is **QY390**. QNAP reads its VPD through the EC (`VPD_BP = EC`) [FW], and the community qnap8528 driver table lists TS-1685 as MB `QY380` / BP `QY390` [S9]. The 88SE1475 provides 16 native ports for 16 bays, so **no SAS expander or port multiplier is needed**, and none appears in any source *(inferred)*. No ASMedia, JMicron or LSI chip is referenced for this model. Per-bay fail and locate LEDs are EC-driven (`ERR_LED = EC:1…22`) [FW].

### 1.3 Networking

| Ports | PCI location | Chip | Status |
|---|---|---|---|
| 4 × 1GbE (LAN 1–4) | `B00:D28:F6`, `D28:F7`, `D28:F4`, `D28:F5`: four separate PCH PCIe 2.0 root ports, one NIC each, `DEV_PORT 0` [FW] | Four **single-port** controllers driven by `igb`, which `init_check.sh` loads at boot [FW L1125]. One chip per root port points to the Intel **I210/I211 family** rather than the multi-port I350. | Chip SKU **[unverified]**. The igb build covers I210 (`1533`), I211 (`1539`) and I350 (`1521`) [FW modinfo]. |
| 2 × 10GBASE-T | Not listed under `[System Network]`. Probably sits at `B00:D02:F2`, which the conf labels "PCIE SLOT 1" while declaring `PHY_RESERVED_PCIE_SLOT = 1` *(inferred)*. | Xeon D integrated **X552 MAC** plus an external **Intel X557-AT2** dual 10GBASE-T PHY *(inferred)* | Every TS-1685 CPU option has 2×10 GbE integrated [S16]. Intel's Xeon D LAN datasheet names the X557-AT2 as the 10GBASE-T PHY for this MAC [S17]. Reference boards expose X552/X557 at `0000:00:02.2 → 03:00.0` (ixgbe) [S19]. QNAP's ixgbe carries the X552 IDs `15AB/15AC/15AD/15AE` [FW modinfo]. **No TS-1685 `lspci` or photo seen**, so the PHY part stays unverified. |

There are no SFP+ ports on the base unit. 10GbE SFP+ and 40GbE come only through PCIe cards [S4], [S7].

### 1.4 PCIe topology (reconstructed)

The model conf declares `MAX_PCIE_SLOT = 4` and `PHY_RESERVED_PCIE_SLOT = 1` [FW]:

| Conf slot | Bus | Interpretation *(inferred)* |
|---|---|---|
| 1 | `B00:D02:F2` | Reserved: onboard X552 10GbE (matches the reference-board location [S19]) |
| 2 | `B00:D03:F0` | Physical **Slot 1**, Gen3 x8 (full height) |
| 3 | `B00:D28:F0` | Physical **Slot 2**, Gen2 x4: a PCH root port, which explains the Gen2 rating [S15] |
| 4 | `B00:D03:F2` | Physical **Slot 3**, Gen3 x8 |

Two things support this mapping:

- USB ports 4–9 (for USB add-in cards) hang off exactly `D03:F0`, `D28:F0` and `D03:F2` [FW].
- The TS-886/686 conf uses `D01:F0` + `D01:F1` as two x4 NVMe links and `D03:F0`/`D03:F2` as its two Gen3 x8 slots [FW:model_Q05S*], [S21].

That gives a CPU lane budget of `D01` x8 → 88SE1475, plus `D03` x16 bifurcated x8/x8 → slots 1 and 3, which is 24 Gen3 lanes. That is exactly the SoC's limit [S13] *(inferred)*.

---

## 2. Teardown / community evidence

No public teardown photos or chip-level owner reports were found for the TS-1685. I searched ServeTheHome, Reddit r/qnap, NASCompares, the QNAP forum/community and general web. Reviews only restate the spec [S6], [S7], [S10], [S11]. What exists:

- **Board IDs.** Mainboard **QY380**, backplane **QY390**. The firmware ships `model_QY380_QY390_10_11.conf` (TS-1685) and `model_QY380_QY390_10_20.conf` (`MODEL = TES-1685-SAS`) [FW]. The independent qnap8528 project lists "TS-1685 | QY380 | QY390 | 22/22 disk LEDs" [S9]. Its FAQ explains that MB/BP codes are read from VPD, and that the longer VPD strings carry a revision number (here `_10_11` / `_10_20`) [S9].
- **Owner telemetry.** One owner posted a TS-1685 (D-1521, 64 GB, QTS 5.0.1) showing 22 block devices: 6 M.2 SSDs, then the HDDs, then the 2.5" SSDs [S10]. That matches the 6 + 12 + 4 slot model [FW].
- **Thermals/noise.** PC Pro measured 36.7 dB(A) at 1 m [S7]. A Reddit owner with the 550 W PSU calls the unit very loud and asked about swapping the PSU [S22]. A retailer lists the 550 W part as "PWR-PSU-550W-FS01" [S23]. That part number comes from the shop page title only, and the PSU maker is **[unverified]**.

### 2.1 Boot DOM

- **512 MB USB DOM** per the spec [M p.9]. The recovery guide shows it as `/dev/sdb` with 492 MB under "All other models", and groups the TS-1685 with the TES-1885U/TES-3085U for the console-only Clonezilla procedure [S18].
- The firmware conf defines **one** boot disk: `[Boot Enclosure] MAX_DISK_NUM = 1`, `[Boot Disk 1] DEV_BUS = B00:D20:F0, DEV_PORT_NS = 3`. That is a USB 2.0 port on the SoC xHCI [FW].
- Root port 1 shows up only as an internal USB hub: `Usb Port 3: IN_HUB_NS=1, HUB_PORT_NS=1` [FW].
- **This contradicts the earlier "two DOMs on ports 3 and 1" note.** The conf supports one DOM plus a hub. "DOM for dual OS" most likely means QNAP's two firmware image copies on a single DOM *(inferred)*.

### 2.2 Embedded controller (EC), CPLD and the "UUEC" firmware

- **Chip.** `SIO_DEVICE = IT8528`, i.e. the ITE IT8528 [FW]. The qnap8528 driver targets exactly this EC on QNAP boards [S9]. The GPL kernel config enables `CONFIG_IR_ITE_CIR=y` for the IR receiver [GPL:QNAP/X86_GRANTLEY.cfg].
- **EC firmware.**
  - `fw/QY38ED10.BIN` is 64 KiB. Its strings include `UUEC-V12.4`, `QY38ED10`, `EC000014`.
  - The sibling board image is `fw/Q05SE011.BIN` (128 KiB).
  - `update_ec.conf` lists `TS_EC_MODEL_LIST=QY38,Q05S`, `TS_EC_VER_LIST=ED10,E011`.
  - `update_ec.sh` flashes through `hal_app --update_ec_fw` and installs `ec_force_boot`. It parses the reported version as model (4 chars) + command-set char + version [FW:fw/update_ec.sh].
  - "UUEC" appears to be QNAP's EC firmware family tag **[unverified]**.
- **What the EC owns** (every `= EC` entry in the TS-1685 conf [FW]):
  - All 5 fans: system `FAN_1..3 = I1..I3`, CPU `FAN_1..2 = I7..I8`, with `FAN_UNIT = EC` and `SMART_FAN_METHOD = TFAN:EC`
  - System and environment temperature. CPU temperature comes from on-die DTS (`CPU_TEMP_UNIT=DTS:4`).
  - AC power-recovery mode and EuP mode
  - Reset and USB-copy buttons
  - Status green/red, locate and front-USB LEDs, plus LED brightness (`LED_BV_CTRL = PWM`, `LED_BV_INTERFACE = EC`)
  - Audio mute
  - All 22 slot LEDs
  - VPD for mainboard and backplane, which is where the board serial comes from (`BOARD_SN_DEVICE = VPD`)
  - qnap8528's feature list confirms the same set: EC/CPLD version, AC recovery, EuP, fans/temps, buttons, system and disk LEDs, VPD [S9].
- **EC host interface.** QNAP's GPL `drivers/qnap/ecbuzzer.c` talks to the EC over legacy LPC I/O ports **0x6C/0x68** (cmd/status, data) and **0x66/0x62** ("iWDD"), with the buzzer at EC register `0x0249` [GPL:src/linux-5.10/drivers/qnap/ecbuzzer.c]. `CONFIG_QND_EC_BUZZER_SUPPORT` is **not set** for TS-X85 [GPL:kernel_cfg/TS-X85/linux-5.10-x86_64.config], so on this model the buzzer goes through userspace `hal_app` *(inferred)*.
- **CPLD.** `CPLD_DEVICE = MachXO2` (Lattice). It is JTAG-programmed by bit-banging PCH GPIOs: `PCI:B0:D31:F0:R0xC`, bits 14/18/9/8/10 for TCK/TMS/TDI/EN/TDO [FW]. The TES-1685-SAS conf has no CPLD entry [FW].
- **Power sequencing.** No source states what the EC or CPLD does for rail sequencing. **[unverified]**

### 2.3 Thermal design (from `hal_util_QY380_QY390_10_11.conf` [FW])

- **Two fan regions** (`MAX_REGION_NUM = 2`).
  - Region SYS (3 rear fans) is driven by system temperature and HDD temperature. Its disk monitor bitmap is `0x7fff80`, i.e. the 16 front bays.
  - Region CPU (2 blowers) is driven by CPU temperature and M.2 temperature (bitmap `0x7e`, the 6 M.2 slots), plus PCIe-slot monitor bits `0x18`.
- **TFAN curves.**
  - SYS normal / quiet / performance: 40:45:50 / 45:50:55 / 35:40:45 °C
  - CPU: 55:65:70 °C
  - Disk: 47:52 °C
  - Duty range 30–100 %
- **Limits.** CPU warm 70 °C, critical 75 °C, forced shutdown at 80 °C.
- **M.2 sensors.** Each M.2 slot has its own sensor (`ENV_TEMP_ID 1–6`). This matches the manual's "orange temperature sensor near the M.2 SSD socket" [M p.28].
- **Mechanics.** The dual-blower module must be removed to reach the M.2 slots [M p.28], [S7]. Memory sits in 2 channels × 2 DIMMs. SPD is read over the IMC SMBus at `B255:D19:F0`, addresses 0x50–0x53 [FW]. That uses `i2c-imc.ko`, whose aliases include `8086:6FA8` [FW modinfo].

---

## 3. Platform: what "X86_GRANTLEY" really means here

- **Intel "Grantley"** is the Xeon E5-2600 v3/v4 + C610 ("Wellsburg") platform on LGA2011-3 [S24], [S25]. **The TS-1685 is not that platform.** Its CPU is a Broadwell-DE Xeon D-1500 SoC. WikiChip lists that platform as "Grangeville" [S12] and the package as FCBGA-1667 [S13]. The manual and the ordering table only ever list D-15xx SKUs [M p.9–11].
- **QNAP's `X86_GRANTLEY` label.** `platform.conf` reads `Platform = X86_GRANTLEY` [FW]. QNAP's kernel tree carries a per-platform fragment, `QNAP/X86_GRANTLEY.cfg`, in both the linux-4.14 and linux-5.10 trees [GPL]. The fragment enables:
  - `QND_I2C_IMC` (IMC SMBus for SPD)
  - `QND_SAS_MV` (Marvell 88SE14xx)
  - `QND_QAT_DH895xCC`
  - IPMI SI
  - `IR_ITE_CIR`
  - `X86_INTEL_PSTATE`
  - a base `CMDLINE` with `intel_iommu=on iommu=pt pcie_aspm=off` plus a ramoops region
  - (all from [GPL:src/linux-5.10/QNAP/X86_GRANTLEY.cfg])

  Inside this one firmware the label covers Xeon D-1500 (TS-1685) and Xeon D-1600 "Hewitt Lake" (TS-886/686) boards [FW:model_*], [S20], [S21]. The name is QNAP's internal bucket for Broadwell-generation server-uncore x86, not Intel's platform name *(inferred)*. The Broadwell-EP/DE server-uncore lineage would explain the shared IMC SMBus driver **[unverified]**.
- **Memory.** Xeon D-1500 has 2 DDR4 channels, ECC capable, up to 128 GB, DDR4-2133 on the D-1521/1531 [S12], [S13], [S16]. QNAP supports either ECC RDIMM or non-ECC UDIMM, never both [S1]. ECC **UDIMM** is not listed by QNAP for the TS-1685 **[unverified whether it works]**. The siblings ship ECC UDIMM [S20], [S21].
- **Lane budget.**
  - 24 × Gen3: `D01` x8 → 88SE1475, and `D03` x8+x8 → slots 1/3 *(inferred)*.
  - 8 × Gen2 from the PCH: `D28:F0` x4 → slot 2, and `D28:F4–F7` x1 each → 4 × GbE.
  - The X552 10GbE sits on an internal port (`D02:F2`).
  - The PCH also provides 6 × SATA (M.2) and xHCI (3 external USB 3.0 + the DOM) [FW], [S13], [S15].
- **Kernel cmdline.** It is identical in the shipped firmware and the GPL `kernel_cfg/TS-X85/linux-5.10.cfg`: `console=ttyS0,115200n8 … intel_iommu=on iommu=pt pcie_aspm=off memmap=2M$0x8000000 ramoops.* intel_idle.max_cstate=1`. Verified by string match in `kernel/vmlinux` [FW], [GPL]. The serial console is ttyS0 at 115200.

### 3.1 TS-X85 family (one firmware image)

The firmware ships one `model_*.conf` per board combination [FW]:

| Conf file | MB / BP code | MODEL | CPU | Bays | Fast storage | Slots | NIC | Fans (sys/CPU) | Notes |
|---|---|---|---|---|---|---|---|---|---|
| `model_QY380_QY390_10_11` | QY380 / QY390 | **TS-1685** | Xeon D-1521 / D-1531 | 12 × 3.5" + 4 × 2.5" on 88SE1475 *(inferred)* | 6 × M.2 SATA (PCH) | 3 (+1 reserved) | 4 × 1GbE + 2 × 10GBASE-T | 3 / 2 | CPLD MachXO2, IT8528 EC |
| `model_QY380_QY390_10_20` | QY380 / QY390 rev 20 | **TES-1685-SAS** | same board | 16 on `D01:F0` as an **internal SAS HBA**, 12 Gb/s | same | same | same | 3 / 2 | CPU temp via EC, no CPLD. Never found as a retail product. **[unverified]** |
| `model_Q05S0/1_Q0650_10_10` | Q05S0 or Q05S1 / Q0650 | TS-886 (sold as **TS-h886**) | Xeon D-1622 / D-1602 | 6 × 3.5" + 2 × 2.5". 6 ports on PCH AHCI `D31:F2`; disks 5–6 on a controller at `D28:F0`. | 2 × M.2 NVMe Gen3 x4 (`D01:F0`, `D01:F1`) | 2 (conf `D03:F0`/`D03:F2`; Gen3 x8 widths sourced for h686 only) | 4 × 2.5GbE | 2 / 1 | 5 GB flash |
| `model_Q05S0/1_Q0660_10_10` | Q05S0 or Q05S1 / Q0660 | TS-686 (sold as **TS-h686**) | Xeon D-1602 | 4 × 3.5" + 2 × 2.5", all on PCH AHCI | 2 × M.2 NVMe | 2 × Gen3 x8 | 4 × 2.5GbE | 1 / 1 | 225 × 224.9 × 319.8 mm, 250 W PSU |

Sources for the table:

- Sibling specs: [S20] (TS-h886) and [S21] (TS-h686: D-1602, 4+2 bays, 2 × M.2 NVMe Gen3 x4, 4 × 2.5GbE, 2 × Gen3 x8 slots, 1 + 1 fans, 250 W).
- MB/BP codes: [FW] and [S9].
- The TS-886 disk 5/6 controller chip is not identified in any source **[unverified]**.
- `MODEL = TS-886/TS-686` in the conf versus marketing names TS-h886/TS-h686 is an observed naming difference only.

Common to all four:

- Same IT8528 EC and MachXO2 CPLD JTAG lines (TES variant excepted)
- Same USB DOM on xHCI port 3
- Same IMC SMBus SPD layout
- Same NIC root ports `D28:F4–F7` [FW]

---

## 4. GPL / source material

- **Where it lives.** QNAP's FAQ points to SourceForge project `qosgpl` [S26]. The folder listing shows QTS 5.2.3 (2025-03-12) as the newest QTS kernel drop. There is also QuTS hero 6.0.0 (2026-11-02), and no 5.2.11 drop [S27].
- **Files fetched and verified locally** (folder `QNAP NAS GPL Source/QTS 5.2.3/`):

  | File | Bytes | sha256 |
  |---|---|---|
  | `QTS_Kernel_5.2.3.20250218.0.tar.gz` | 418,381,824 | `9b980d20545a6cd936f39a1da5f445e648c0abd8a9f9de8e29699911265e788e` |
  | `QTS_Kernel_5.2.3.20250218.1.tar.gz` | 399,316,913 | `078a7c53a77fa3fd0541ca4420d94a1caa6460777eca0b8c8ebc989dd8f4d484` |

  - These are **split parts**: concatenate them before running `tar xz`, as noted on the SourceForge discussion thread [S28].
  - Direct URLs: `https://downloads.sourceforge.net/project/qosgpl/QNAP%20NAS%20GPL%20Source/QTS%205.2.3/QTS_Kernel_5.2.3.20250218.{0,1}.tar.gz`. The gigenet mirror is fast; the default mirror stalled.
  - Saved to `/mnt/data/qnap-ts-1685/gpl/`, with the full listing in `listing.txt` (246,472 entries).
- **What the tarball contains (verified):**
  - `GPL_QTS/src/linux-4.2`, `linux-4.14`, `linux-5.10`. The 5.10 Makefile reads 5.10.**60**, matching the firmware's `5.10.60-qnap` [GPL], [FW].
  - `GPL_QTS/kernel_cfg/TS-X85/`:
    - `linux-4.14.cfg`
    - `linux-5.10.cfg`: a fragment containing the CMDLINE, `QND_ETH_TEHUTI_VERSION="0.3.6.16.1"`, `INTEL_IDLE=y`
    - `linux-5.10-x86_64.config`: the full config, 167,407 B
  - A sibling `kernel_cfg/TS-X85U/` (TES-x85U rackmounts) differs only by dropping `pcie_aspm=off` from the cmdline.
  - `GPL_QTS/src/linux-5.10/QNAP/X86_GRANTLEY.cfg`, the platform fragment described in §3.
- **QNAP-specific symbols in the TS-X85 config:**
  - `QNAP_NASDRIVER`
  - `QND_HAL=m` (→ `hal_netlink.ko`)
  - `QND_QM2=m` (→ `qm2-i2c.ko`)
  - `QND_SAS_MV=m` 6.0.0.1009N (→ `mv14xx.ko`)
  - `QND_SAS_MPT3=m` 33.00.00.00
  - `QND_I2C_IMC=m`
  - `QND_QAT` / `QAT_C62X` / `QAT_DH895xCC`
  - `QND_ETH_TEHUTI`, `QND_ETH_I40E`, `QND_ETH_ICE`, `QND_ETH_BNXT_*`, `QND_ETH_MELLANOX_MLX`, `QND_ETH_AQUANTIA_*`
  - `QND_HAILO`, `QND_UFSD`, `QND_FLASHCACHE`, `QND_FBDISK`, `QND_KSMBD`, `QND_QNAP_LSM`
  - (all from [GPL:kernel_cfg/TS-X85/linux-5.10-x86_64.config])
- **Source actually shipped** for QNAP drivers:
  - `drivers/qnap/`: `hal_event.c`, `ecbuzzer.c`, `lpc_workaround.c` (Braswell/Apollo Lake only), `rtc-rx8900.c`
  - `drivers/scsi/qnap/`: `qnap_sd.c`, `qnap_sg.c`, `qnap_virtual_disk.c`, `qnap_virtual_jbod.c`, `qnap_libiscsi.c`
  - `drivers/md/qnap_hal_event.c`, plus `drivers/target/qnap`, `fs/nfsd/qnap`, `include/qnap/hal/da_template_def.h`
  - (all from [GPL listing])
- **Not shipped as source:** `hal_netlink`, `qm2-i2c`, `mv14xx` and the Mustang drivers. Only their Kconfig symbols and the generated `include/config/qnd/{hal,qm2,mustang}.h` headers are present. **No "qsignature" source exists** (0 matches in the listing) [GPL listing].
- **Mustang.** `kernel_cfg/Mustang-200/` is a separate kernel config for the Mustang-200 accelerator card. The TS-X85 firmware only carries host-side scripts (`mustang100_kernel_drv.sh`, `mustang200_host.sh`) [FW], [GPL listing].
- **Gap.** The firmware is 5.2.11.3683 while the newest kernel drop is 5.2.3. The kernel version string matches (5.10.60), but per-build patches after 5.2.3 are not covered [S27].

---

## 5. Hardware vulnerabilities / errata (only where sourced)

| Item | Relevance to TS-1685 | Source |
|---|---|---|
| QNAP NAS-201801-08: Meltdown/Spectre (CVE-2017-5715/5753/5754) | **TS-1685 explicitly listed** as affected (16-bay enterprise list). Status "Resolved" via firmware. | [S29] |
| QNAP NAS-201807-20: Spectre v3a/v4 (CVE-2018-3639/3640) | Affects "several QNAP NAS models". TS-1685 was not visible in the portion of the table I retrieved. **[unverified for this model]** | [S30] |
| QNAP NAS-201905-17: Intel CSME/SPS/TXE + MDS | Scope is "QNAP NAS devices with Intel CPU". Xeon D platforms run Intel ME/SPS firmware, but whether it is SPS or ME here is **[unverified]**. | [S31] |
| Intel X552/X557 10GbE intermittent link-down on Xeon D-1500 | Reported on **12-core and larger** Xeon D. "This issue never affected" the 8-core D-1541. Fix is X557 firmware SDV23A. Probably **not relevant** to D-1521/D-1531, but it is the known errata class for this PHY if the TS-1685 really uses an X557. | [S32] |
| Xeon D-1500 / Broadwell-DE silicon errata (spec update) | Not retrieved. Intel's spec-update document was not found in this pass. | **[unverified]** |

---

## Unverified / open questions

1. **SATA HBA identity.** Marvell 88SE1475 is inferred from 6 independent firmware/GPL artifacts, but there is no board photo or TS-1685 `lspci`. Confirm with `lspci -nn | grep 1b4b` on a live unit, or with a photo of the chip under the heatsink.
2. **10GbE PHY.** X552 + X557-AT2 is inferred from Intel's reference design and the TS-1685 CPU options. QNAP never names it. Confirm with `lspci -nn` (expect `8086:15ad`) and `ethtool -i`.
3. **GbE chips.** Four single-port igb devices on PCH x1 ports point to the I210/I211 family. The exact SKU (I210-AT vs I211-AT) is unknown.
4. **TS-886 extra SATA controller** at `D28:F0` (disks 5–6): chip unknown. Candidates from the libuLinux_hal table are ASM1164 and JMB585, but nothing ties either to this board.
5. **TES-1685-SAS.** Exists only in firmware config (internal 12 Gb/s SAS HBA on `D01:F0`). Retail existence, HBA chip (88SE1485/1495 vs LSI) and backplane are unknown.
6. **"DOM for dual OS"** and the earlier "two DOMs on xHCI ports 3 and 1" note. The firmware conf shows **one** boot disk (port 3) and a USB hub on port 1. Physical DOM count and vendor still need a board photo.
7. **EC role in power sequencing / PSU_ON.** Undocumented. The "UUEC-V12.4" tag's meaning and the IT8528 vs IT8528E variant are unknown.
8. **PSU.** OEM and model for both 250 W and 550 W are unknown. "PWR-PSU-550W-FS01" comes from a retailer page. Form factor (ATX vs proprietary) is unverified.
9. **ECC UDIMM support** with Xeon D: not listed by QNAP for this model.
10. **Physical slot ↔ conf slot mapping** (§1.4) and the D01/D03 lane widths are reconstructed, not documented.
11. **LCD controller interface.** QTS uses `lcd_tool` and ttyS1 at 19200 for its front-panel MCU messages [FW:init_check.sh L1456–1576]. Whether the TS-1685's LCD sits on ttyS1 is unverified.
12. **Audio path** (speaker plus line-out). Possibly a USB codec behind the internal hub. Unknown.
13. **Intel Xeon D-1500 specification update (errata)** not retrieved. **NAS-201807-20** applicability not confirmed.

---

## Sources

Local:
- [M] TS-1685 Hardware User Manual, 2018-03-28 (local PDF, printed page numbers cited)
- [FW] Decrypted QTS 5.2.11.3683 TS-X85 firmware:
  - `initrd/etc/{platform.conf, model_QY380_QY390_10_11.conf, model_QY380_QY390_10_20.conf, model_Q05S*.conf, hal_util_QY380_QY390_10_11.conf, init.d/init_check.sh}`
  - `initrd/lib/libuLinux_hal.so`
  - `initrd/lib/modules/5.10.60-qnap/{mv14xx,ixgbe,igb,i2c-imc}.ko` (via modinfo)
  - `fw/{QY38ED10.BIN, Q05SE011.BIN, update_ec.conf, update_ec.sh}`
  - `kernel/vmlinux`
- [GPL] `QTS_Kernel_5.2.3.20250218.{0,1}.tar.gz` (sha256 above), `/mnt/data/qnap-ts-1685/gpl/listing.txt`, extracted `x/GPL_QTS/...`

Web:
- [S1] https://www.qnap.com/en-us/product/ts-1685/specs/hardware
- [S2] https://files.qnap.com/news/pressresource/datasheet/TS-1685_CES_(EN)_web.pdf
- [S3] https://www.qnap.com/en/news/2017/qnap-introduces-robust-ts-1685-the-16-bay-xeon-d-super-nas-supporting-pcie-expandability-and-m-2-ssd-caching (date "March 1, 2017" taken from the search-result snippet)
- [S4] https://www.qnap.com/en/product/ts-1685
- [S5] https://qnap.com/en/product/ts-1685/specs/hardware/TS-1685-D1531-64GR.pdf
- [S6] https://nascompares.com/2017/01/09/the-qnap-ts-1685-16-bay-power-nas-walkthrough-and-preview/
- [S7] https://www.itpro.com/nas/29458/qnap-ts-1685-review
- [S8] https://www.marvell.com/content/dam/marvell/en/public-collateral/storage/marvell-storage-88se1475-datasheet.pdf (also product brief: https://www.marvell.com/content/dam/marvell/en/public-collateral/storage/marvell-storage-88se14xx-product-brief-2016-03.pdf)
- [S9] https://github.com/0xGiddi/qnap8528 (README, supported-models table and FAQ)
- [S10] https://www.reddit.com/r/qnap/comments/z5i2xa/help_ts1685_rebuild_need_layout_suggestions/
- [S11] https://www.storagereview.com/review/qnap-ts-1685-nas-review ; https://www.serverwatch.com/storage/qnaps-ts-1685-blurs-the-lines-between-storage-and-server/
- [S12] https://chipswiki.org/Intel/xeon_d/d-1531
- [S13] https://en.wikichip.org/wiki/intel/xeon_d/d-1521
- [S14] https://en.wikipedia.org/wiki/List_of_Intel_Xeon_processors_(Broadwell-based)
- [S15] https://cdrdv2-public.intel.com/332050/Intel_Xeon_D1500_DS_Vol1_332050_Rev003.pdf
- [S16] https://www.intel.com/content/dam/www/public/us/en/documents/product-briefs/xeon-d-1500-1600-processors-brief.pdf
- [S17] https://cdrdv2-public.intel.com/332053/xeon-d-1500-datasheet-vol-4.pdf
- [S18] https://www.qnap.com/en/how-to/faq/article/nas-recovery-guide-for-x86-based-nas
- [S19] https://github.com/systemd/systemd/issues/1390
- [S20] https://qnap.com/en/product/ts-h886/specs/hardware
- [S21] https://www.qnap.com/en/product/ts-h686/specs/hardware/TS-h686-D1602-8G.pdf
- [S22] https://www.reddit.com/r/qnap/comments/14wg4ke/ts1685_psu_replacement_recommendation/
- [S23] https://cavadepot.com/product/qnap-pwr-psu-550w-fs01-550w-power-supply-unit/
- [S24] https://www.intel.com/content/dam/www/public/us/en/documents/platform-briefs/xeon-e5-2600-v3-c612-chipset-brief.pdf
- [S25] https://en.wikipedia.org/wiki/Broadwell_(microarchitecture)
- [S26] https://www.qnap.com/en/how-to/faq/article/where-can-i-obtain-the-kernel-source-code-of-the-qnap-nas-system-under-the-gpl-agreement
- [S27] https://sourceforge.net/projects/qosgpl/files/QNAP%20NAS%20GPL%20Source
- [S28] https://sourceforge.net/p/qosgpl/discussion/general/thread/52de6ef2b6
- [S29] https://www.qnap.com/en/security-advisory/nas-201801-08
- [S30] https://www.qnap.com/en/security-advisory/nas-201807-20
- [S31] https://www.qnap.com/en/security-advisory/nas-201905-17
- [S32] https://tinkertry.com/how-to-work-around-intermittent-intel-x557-network-outages-on-12-core-xeon-d

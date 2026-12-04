# TS-1685 Hardware Test Plan

**No items are marked passed.** Research, VM checks, and QEMU register-model checks do not count as physical hardware validation. Use one disposable test disk per storage test; keep all user data disconnected until the owner approves a cutover.

## Preconditions (must pass before any install)

- [ ] Physical unit confirmed as TS-1685; CPU variant and QTS build recorded.
- [ ] Serial console works at 115200 8N1 and logs are captured.
- [ ] BIOS setup and one-time USB boot menu are accessible.
- [ ] Original DOM fully backed up to separate storage; SHA-256 and read verification recorded.
- [ ] QNAP recovery image/media obtained and rollback instructions reviewed.
- [ ] NAS data/config backup verified by the owner.
- [ ] All data drives removed, labeled, and stored; only a spare candidate boot target is connected.
- [ ] Ubuntu and kernel package versions, driver source revision, and module hash recorded.

If any precondition is missing, stop. Do not begin installation or destructive storage work.

## Acceptance matrix

| ID | Subsystem | Test | Pass evidence | State |
|---|---|---|---|---|
| B-01 | BIOS/boot | Cold boot and one-time USB boot; inspect live DOM GRUB separately | Serial/BIOS capture; exact boot entry and firmware behavior | Pending |
| B-02 | Recovery | Restore/boot original QTS path after candidate install tests | Successful QTS boot or verified restoration record | Pending |
| B-03 | Serial | Installer, kernel, and shutdown logs remain readable | Captured 115200 8N1 logs across cold/warm boot | Pending |
| S-01 | Marvell HBA | Confirm PCI ID and driver binding with all data drives removed | `lspci -nn -d 1b4b:`; `lspci -k`; `modinfo`; `dmesg` | Pending |
| S-02 | 16 drive bays | Map each bay using one disposable disk at a time | Per-bay PCI/SCSI path map; link up/down evidence | Pending |
| S-03 | 16 drive bays | Enumerate all 16 bays using disposable drives | `lsscsi`, `lsblk`, sysfs host/port counts and kernel logs | Pending |
| S-04 | Storage I/O | Read/write test data, reset, error recovery, and hot-plug with disposable drives | SMART, checksum, I/O logs; no panic or unintended assembly | Pending |
| S-05 | Array safety | Confirm old QNAP md/LVM signatures are not auto-assembled | Read-only `mdadm --examine`/`pvs` baseline; `AUTO -all`; no writes | Pending |
| M-01 | M.2 SATA | Check each populated M.2 slot and SATA link | Slot-to-device mapping, model, negotiated link, read/write check on test media | Pending |
| N-01 | 1GbE | Validate all four ports, link negotiation, traffic, and naming stability | `lspci`, `ip -br link`, negotiated speed and packet test per port | Pending |
| N-02 | 10GbE | Validate both 10GbE links and sustained traffic | PCI ID/driver, link speed, error counters and controlled traffic test | Pending |
| EC-01 | IT8528 EC | Read temperatures, fan RPM, EC/CPLD versions without writes | Multiple samples at idle/load; plausible sensor/RPM values | Pending |
| EC-02 | Fan policy | Verify automatic mode and safe response during monitored load | RPM/temperature trace; no fan stalls or uncontrolled temperature rise | Pending |
| EC-03 | Fan override | Only after source review: test one fan output and restore automatic mode | Exact register/module path, recovery on reboot, safe RPM and temperature | Pending |
| EC-04 | Thermal protection | Verify policy limits and fail-safe behavior under supervised test | Instrumented temperature trace and documented safe shutdown path | Pending |
| IO-01 | LEDs | Test status, identify, and each bay LED mapping | Per-bay mapping and video/photo evidence without serial/MAC disclosure | Pending |
| IO-02 | Buttons | Test power and USB-copy/reset behavior without destructive media actions | ACPI/input events; controlled shutdown; no unexpected storage action | Pending |
| IO-03 | Buzzer | Test beep output and mute behavior | Command, result, and reboot persistence | Pending |
| IO-04 | LCD | Identify UART, baud, protocol; display status text | Port/baud evidence and tested display/LED behavior | Pending |
| SYS-01 | Power | Cold boot, warm reboot, clean shutdown, AC recovery behavior | Repeated cycle logs; BIOS/EC setting recorded | Pending |
| SYS-02 | Watchdog | Confirm intended watchdog driver and safe timeout | `/dev/watchdog`, controlled test, no accidental reset | Pending |
| SYS-03 | ECC | Confirm EDAC reporting if ECC memory is fitted | Memory type and EDAC counters/status | Pending |
| SYS-04 | Stability | Extended supervised mixed workload with cooling and all test devices | Duration, temperature/RPM, I/O/network logs, no panic or errors | Pending |

### Must-pass before any user data is reconnected

- B-02, B-03, S-01, S-02, S-03, S-04, S-05, EC-01, EC-02, EC-04, SYS-01, SYS-04.
- No storage path may be marked passed based only on `modinfo` or a successful compile.
- Fan and temperature safety must be demonstrated on the physical chassis, not inferred from another QNAP model or the QEMU emulator.
- Any feature intentionally not implemented must be explicitly accepted as a limitation by the owner before cutover.

## Result record template

```text
Date/time and operator:
Physical model / CPU / RAM:
QTS build and BIOS version:
Ubuntu image and SHA-256:
Kernel package version and uname -r:
Driver source URL / pinned commit / license basis:
Source archive MD5 + SHA-256:
Module SHA-256 / modinfo alias:
Boot target (spare M.2 or USB):
Data drives disconnected? (must be yes for bring-up):
Test IDs executed:
Per-test result and evidence file:
Kernel panic / dmesg warnings / unexpected md assembly:
Fan/temp readings and test conditions:
Rollback demonstrated?:
Unresolved items / owner decision needed:
Classification: VM-tested / emulator-tested / TS-1685-hardware-tested
```

Redact serial numbers, MAC addresses, passwords, keys, and unrelated host details from committed logs. Keep raw evidence in owner-controlled storage if redaction would destroy its diagnostic value.

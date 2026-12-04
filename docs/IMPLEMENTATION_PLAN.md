# Implementation Plan: QTS Replacement Candidate

**Goal:** Produce and hardware-validate a recoverable Linux install for the QNAP TS-1685 without risking the original DOM or user data.

**Current status:** Research only. Driver source provenance was checked; a successful build against Ubuntu 22.04/5.15 and every physical-device test are still pending. Follow this sequence; do not skip gates.

## Phase 0 — Confirm target and create a recovery baseline

1. Read the chassis label and confirm the exact model is TS-1685. Record CPU variant, RAM, board/backplane IDs if available, QTS version, BIOS version, and serial-console access. If model differs, stop and re-scope.
2. Attach a serial console (QNAP 3.5 mm console connection, 115200 8N1) and confirm reliable capture through boot and shutdown. Confirm BIOS setup/one-time boot menu access using a keyboard.
3. Capture read-only QTS inventory: `lspci -nn`, `lsblk`, `ip -br link`, `cat /etc/platform.conf`, the relevant model configuration, EC/CPLD versions, fan RPMs, and temperatures. Redact serials, MACs, credentials, and unrelated identifiers before committing logs.
4. Identify the DOM by model/size and topology twice. Back up the entire DOM to separate storage with a read-only source operation; calculate SHA-256 and verify the image can be read and its partition table inspected. Record the exact device identity and backup location outside this repository. Do not write to the DOM.
5. Download the official TS-X85 recovery image from the recorded QNAP URL and verify it. Make recovery media and confirm the operator knows how to restore QTS. Back up NAS data and configuration separately; verify the backup.
6. Check the live DOM’s GRUB configuration/modules for signature enforcement. The factory recovery image is not a substitute for checking a field-updated DOM.

**Gate 0:** Exact model, verified DOM backup, verified recovery media, verified data backup, working serial capture, and a written rollback procedure. No installation before this gate.

## Phase 1 — Establish a reproducible 5.15 build environment

1. Create a disposable x86-64 VM running Ubuntu Server 22.04. Record image checksum, package repository state, `uname -r`, exact `linux-image` and `linux-headers` package versions, compiler version, and VM snapshot ID.
2. Keep the GA 5.15 kernel; do not install HWE packages. Pin the exact kernel/header ABI used for the build. A future kernel update must be treated as a new build/test candidate.
3. Obtain the QNAP 2022 QXP-1600eS driver archive from the official catalog/download URL in `docs/EVIDENCE_AND_PROVENANCE.md`. Verify the catalog MD5 and recorded SHA-256 before extraction.
4. Establish the source license basis before copying source or patches into this repository or distributing build artifacts. The inspected Marvell headers contain alternative licensing options and the archive has no standalone license file identified in the filename audit; record the resolution.
5. Fetch the community repository at pinned commit `c86a27e1d4936460fb17970e0ca970d5fc9f5923` only as a comparison source. Verify that the exact tree matches the documented 237/239 file comparison; inspect every changed file and every build/install script. Do not fetch `master` as the reproducibility reference.
6. Before using any build system, inspect its complete command path and side effects. Reproduce only reviewed compiler/build commands in the disposable VM; do not run `patch.sh`, `mv14xx.sh`, or install scripts blindly. Save the diff, compiler output, module hash, `modinfo` output, and the exact source revision.
7. Confirm module metadata advertises the expected PCI ID `1b4b:1475`. This checks identification only, not runtime correctness.
8. Package the candidate as DKMS or an equivalently reproducible package. Record what happens on kernel upgrade and how to roll back the module. Do not load the module on the NAS yet.

**Gate 1:** A clean build from pinned inputs, matching module metadata, complete logs, license status recorded, and a reproducible package install/uninstall in the VM. A compile failure returns to source/API analysis; it does not justify testing an unreviewed binary.

## Phase 2 — Offline software checks

1. Install the candidate package in a disposable VM with the same Ubuntu/kernel ABI. Verify package install, module load/unload, clean reboot, and rollback.
2. Use QEMU `qemu-qnap-it8528` only for mailbox/register-interface tests. Label all its results `emulator-tested`; its custom RE model and static fan/temperature values do not reproduce the QNAP EC firmware or physical cooling.
3. Review and separately pin the `qnap8528` source. Confirm its reported TS-1685 model configuration, current PR #30 status, and any subsequent changes before considering it. Start physical testing with read-only sensor/RPM checks; no EC writes in this phase.
4. Verify serial-console installer media boots in a VM or test harness as appropriate. Do not run an installer configuration that wipes discovered disks.

**Gate 2:** VM install/boot/rollback succeeds; serial recovery path is documented; all simulated checks are clearly separated from hardware claims.

## Phase 3 — Live boot and candidate install on the empty NAS

1. Remove all HDD/SSD data drives and label/store them safely. Preserve the original DOM. The NAS should contain no user data during bring-up.
2. Boot a live Ubuntu installer from USB using the BIOS one-time boot menu. Keep serial logging enabled. Confirm the hardware identity and boot devices before installing.
3. Install only to a spare M.2 SATA SSD or external USB SSD. Do not install over the original DOM and do not use a front/back drive bay as a target unless the owner explicitly approves sacrificing that bay.
4. Use a manually reviewed storage layout. Disable automatic QNAP-array assembly (`AUTO -all` in the appropriate mdadm configuration) before any old data disk is reintroduced. Do not use broad auto-wipe loops. Do not run `mdadm --zero-superblock`, `wipefs`, `pvremove`, or `sgdisk --zap-all` on existing disks without device-by-device approval and verified backups.
5. Confirm cold boot, warm reboot, shutdown, and recovery to the original QTS DOM. Keep BIOS settings and original DOM state recorded.

**Gate 3:** Candidate boots repeatedly from the spare target; QTS rollback has been demonstrated; no data-bearing disk has been touched.

## Phase 4 — Driver and device validation with disposable devices

Use the detailed test matrix in `docs/HARDWARE_TEST_PLAN.md`. Run in this order:

1. Mainline devices and resource inventory: 6 M.2 SATA ports (where populated), 4×1GbE, 2×10GbE, serial console, CPU/board sensors, watchdog and ECC reporting.
2. Marvell driver binding with no data drives connected. Then insert one known disposable test disk in one bay at a time to establish the port-to-bay map. Only after this passes, test multiple and then all 16 bays with disposable drives.
3. Storage I/O, reset/recovery, hot-plug and error handling with test data only. Verify no unexpected md/LVM assembly. Capture kernel logs for every operation.
4. EC read-only sensors/fan RPM and baseline behavior. Confirm safe automatic behavior before any manual fan control. Test fans/LEDs/buttons/buzzer only with an operator physically present and a documented recovery action.
5. LCD serial port/baud/protocol discovery. Do not assume the inferred A78/ICP A106 mapping.
6. Extended thermal, reboot, load, and power-interruption tests only after every earlier gate passes. Do not run an unattended temperature test.

**Gate 4:** Every must-pass item has a repeatable pass record; all untested features remain marked unverified. Any kernel panic, uncertain disk identity, automatic assembly, fan-policy ambiguity, or boot/rollback failure stops the test.

## Phase 5 — Review and optional cutover

1. Produce a hardware test report using the template in `docs/HARDWARE_TEST_PLAN.md`; include exact kernel/driver hashes, commands, serial logs, per-bay mapping, pass/fail evidence, and unresolved issues.
2. Recheck source licensing and redistribution permissions before publishing any source patch or binary artifact.
3. Present the evidence and remaining risks to the owner. The owner decides whether to reconnect data disks or cut over. Do not perform a production migration automatically.

## Rollback

Power down, remove the candidate SSD/USB target, restore the original BIOS boot order/settings if changed, and boot the preserved original DOM. If QTS does not boot, restore from the verified DOM image/recovery media using the documented QNAP procedure. Do not attempt ad-hoc writes to the DOM while diagnosing.

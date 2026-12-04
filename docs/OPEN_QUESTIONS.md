# Open Questions and Required Verifications

These questions remain open at handoff. Do not silently substitute assumptions.

1. **Exact target identity:** Is the physical unit a TS-1685? Confirm chassis label, CPU, and board/backplane IDs before using this plan.
2. **Current DOM state:** What does the field unit’s live DOM GRUB partition contain? Factory recovery media showed legacy GRUB without signature modules, but an updated unit was not inspected.
3. **Driver build:** Does the pinned 5.15 community port build against the exact Ubuntu 22.04 GA header package? No such build was completed in this research.
4. **Driver runtime:** Does `mv14xx` safely enumerate and operate the physical TS-1685 16-bay controller under that kernel? No physical test has been done; a sibling-model panic has been reported.
5. **Driver licensing:** Which alternative license was elected for the Marvell source, if any, and what is the applicable license for the community fork? No conclusion is recorded; no code is redistributed here.
6. **Controller identity:** The 88SE1475 / PCI ID `1b4b:1475` conclusion is strongly supported by firmware and QTS module metadata, but must be checked with `lspci -nn` on the actual unit.
7. **QNAP kernel support conflict:** The 2022 QNAP driver release note says Linux kernel 5.13; a QNAP hardware-spec page says Ubuntu kernel 4.18 or older. The reason for the discrepancy is unresolved.
8. **EC and fan behavior:** Does the TS-1685 EC operate safely without QTS, and does `qnap8528` read the correct fans/temperatures? The source has a TS-1685 entry, but it is not hardware-tested. Verify EC automatic mode and the CPU-temperature feedback requirement before host control.
9. **Fan-control bug:** Recheck the current `qnap8528` source and PR #30 before any PWM write; the research documents a closed, unmerged report about a 100% override. Current behavior may have changed.
10. **LCD:** Which UART, baud, and protocol are used by the physical A78 panel? `ttyS1`/1200 baud is inferred, not measured.
11. **Boot path:** Does the BIOS boot from M.2 SATA directly? If not, use BIOS USB boot or a reviewed DOM GRUB path; never overwrite the original DOM during initial tests.
12. **User data and rollback:** The implementer must obtain verified data backups and prove QTS rollback before any destructive change. This repository cannot verify those operator-side prerequisites.
13. **Feature completeness:** Confirm exact NIC controllers, ECC memory type/reporting, watchdog behavior, power recovery, LEDs/buttons/buzzer, and all 16 bay mappings on the hardware.

# QNAP TS-1685 Linux Port — Research and Hardware-Test Handoff

**Status: research packaged; no TS-1685 Linux install, driver build, or hardware test has been verified.** This repository is a private engineering handoff for an implementer with access to the physical NAS. It is not a ready-to-flash image and must not be treated as proof that the hardware works under Linux.

## Objective

Replace QTS on a QNAP TS-1685 with a maintainable Linux system while preserving the 16 front bays, six M.2 SATA slots, network ports, fans and thermal protection, LEDs, buttons, buzzer, LCD, serial console, and safe recovery to QTS.

The research request once named “TS-1865”; the evidence bundle assumes **TS-1685**. Confirm the chassis label/model before touching hardware. Stop and revise this plan if the physical unit is another model.

## Best current test candidate — not a validated recommendation

Start offline with **Ubuntu Server 22.04 LTS, its GA 5.15 kernel, and the kernel package version pinned**. The reason is compatibility: the community `mv14xx` port targets 5.15. Its own repository calls the work experimental, and it has not been built against the exact Ubuntu headers or tested in a TS-1685. QNAP’s 2022 driver notes Linux 5.13, while a QNAP hardware-spec page says Ubuntu kernel 4.18 or older; that vendor evidence is inconsistent. See [the port guide](evidence/port/research-run/report.md) and [open questions](docs/OPEN_QUESTIONS.md).

The 16-bay controller is strongly inferred to be a Marvell 88SE1475; QTS’s shipped `mv14xx.ko` advertises PCI ID `1b4b:1475`. The driver is the main kernel risk. The IT8528 EC path is a separate risk: `qnap8528` lists the TS-1685, but that model entry has not been hardware-validated. A QEMU EC model can exercise software interfaces only; it cannot prove real fans or thermal safety.

## Start here

1. Read [`AGENTS.md`](AGENTS.md), [`docs/IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md), [`docs/HARDWARE_TEST_PLAN.md`](docs/HARDWARE_TEST_PLAN.md), and [`docs/EVIDENCE_AND_PROVENANCE.md`](docs/EVIDENCE_AND_PROVENANCE.md).
2. Treat every research statement as **sourced**, **inferred**, **unverified**, or **hardware-tested**. Nothing is hardware-tested yet.
3. Confirm the unit identity, capture read-only baselines, make and verify a full DOM backup, and establish a tested recovery path before any install attempt.
4. Build and inspect the driver in a disposable Ubuntu 22.04 VM first. Do not run third-party scripts or load a module on a system containing data drives until their contents and commands have been reviewed.
5. For the first physical tests, disconnect all data drives, preserve the original DOM unchanged, and install only to a spare M.2 SATA SSD or external USB SSD. Follow the hardware test gates; do not jump to normal data service.

Clone after GitHub access is granted:

```bash
gh repo clone ghively/qnap-ts-1685-linux-port
```

## Repository map

- `AGENTS.md` — operating rules for a coding agent working from this evidence.
- `docs/IMPLEMENTATION_PLAN.md` — staged build, install, test, and rollback sequence.
- `docs/HARDWARE_TEST_PLAN.md` — per-device acceptance matrix and result template.
- `docs/EVIDENCE_AND_PROVENANCE.md` — source chain, checksums, limits, and omitted binaries.
- `docs/OPEN_QUESTIONS.md` — unresolved facts that must be closed by the implementer.
- `evidence/port/research-run/` — complete Ubuntu-port research run: report, branch notes, claims/sources/evidence ledgers, saved extracts, experiments, and validation artifacts.
- `evidence/firmware/` — firmware and board analysis, original download manifest/catalog, extraction helper, and QTS GPL file listing.
- `evidence/driver/` — prior 7.2.15 build log and its historical compiler output; it is not evidence of a 5.15 build.
- [`evidence/REDACTIONS.md`](evidence/REDACTIONS.md) — shared-copy redactions and rationale; originals remain unchanged locally.

## Scope and provenance

The original local evidence collection was about 24.4 GB across 107,703 files, mostly vendor firmware, extracted firmware trees, utilities, manuals, and GPL archives. This Git repository deliberately contains the research artifacts, structured evidence, logs, catalog data, and hashes rather than bulk firmware/extracted binaries. The source manifests and official acquisition locations are recorded so an implementer can fetch only what is needed and verify it. The Marvell source’s licensing choice is not established, so neither its source archive nor the community fork’s source code is redistributed here.

**Sharing boundary:** the saved research includes private-network example values and local workstation/path provenance. The bundle is intended to remain private and should only be shared with the specifically confirmed collaborator; it has not been cleared for public visibility.

No community Makefile, shell script, or kernel module was executed during the provenance review. A static scan found no obvious prompt-injection phrases or suspicious network/process hooks in the inspected community snapshot; this is not a full security audit. See the provenance document for exact scope.

## Completion criteria

Do not call the port complete until the physical TS-1685 passes every **must-pass** hardware gate in `docs/HARDWARE_TEST_PLAN.md`, the rollback path is demonstrated, and the final report clearly separates hardware results from VM/emulator results. If a device cannot be validated safely, mark it unverified rather than infer success.

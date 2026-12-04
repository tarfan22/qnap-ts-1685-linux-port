# Evidence, provenance, and artifact scope

## Driver provenance re-check (2026-12-04)

- QNAP’s download catalog for the QXP-1600eS (catalog `model_id=402`) lists `QXP-1600eS mv1475_Ubuntu driver_202203.7z`, published 2022-03-01. Published MD5: `3c94d295961d680c2e31117dcfa1205e`.
- The locally downloaded archive matched that MD5. Its SHA-256 was independently recorded as `8b2a3b9fa357bee191e6a62bbdafc8468f87ce92e1a686242d73a9a7e6f911a9`.
- The extracted 2022 driver tree has 69 `.c` and 115 `.h` files. A file-level SHA-256 comparison against the community repository snapshot found 237/239 files byte-identical; only `linux/linux_iface.c` and `linux/linux_main.c` differed.
- Community snapshot: `nagi1999a/QXP-1600eS-driver`, commit `c86a27e1d4936460fb17970e0ca970d5fc9f5923` (`fix: inconsistency with SAM_STAT_CHECK_CONDITION`). It is experimental, has no repository LICENSE/COPYING file, and the pinned tree was statically inspected only.
- The QTS 5.2.11.3683 module advertises PCI alias `1b4b:1475`. The community driver’s source provenance is supported by the file comparison, but neither its build nor TS-1685 hardware behavior is verified.
- Static inspection searched for prompt-injection phrases and suspicious download-to-shell/network/process hooks; none were found in the inspected snapshot. This is a limited scan, not a full security audit. No community build/install script or module was executed during the provenance review.

### License handling

The inspected Marvell source headers present alternative Commercial, GPLv2, and BSD licensing options and instruct distributors to elect one; the package inspection found no standalone `LICENSE`/`COPYING` file. This review did not establish which option applies to the redistributed package or to the community fork. Therefore this repository does **not** include the vendor archive, community source tree, or a derived patch. Before any code is copied, published, or distributed, the implementer must establish and record the applicable license basis. The official QNAP catalog/archive links and hashes are provided for reproducible retrieval.

## Other primary artifacts

- QNAP TS-X85 firmware catalog: `https://www.qnap.com/api/v1/download/files?model_id=267`.
- QNAP QXP-1600eS driver catalog: `https://www.qnap.com/api/v1/download/files?model_id=402`.
- QNAP 2022 driver archive: `https://download.qnap.com/Storage/Utility/QXP-1600eS%20mv1475_Ubuntu%20driver_202203.7z`.
- QNAP TS-X85 GPL source files are listed in `evidence/firmware/qts-gpl-source-file-listing.txt`. QTS 5.2.3 split archive hashes:
  - `QTS_Kernel_5.2.3.20250218.0.tar.gz`: `9b980d20545a6cd936f39a1da5f445e648c0abd8a9f9de8e29699911265e788e`
  - `QTS_Kernel_5.2.3.20250218.1.tar.gz`: `078a7c53a77fa3fd0541ca4420d94a1caa6460777eca0b8c8ebc989dd8f4d484`
  - They are split parts; concatenate before extraction.
- QNAP TS-X85 factory DOM recovery image: `https://download.qnap.com/Storage/tsd/fullimage/F_TS-X85_20170210-1.3.0_512M.img`.
- QEMU EC test model: `https://github.com/0xGiddi/qemu-qnap-it8528` — software-interface tests only, not the QNAP EC firmware or hardware.
- EC module reference: `https://github.com/0xGiddi/qnap8528` — its TS-1685 model entry has not been physically validated in the research.

## What is included and omitted

Included: authored firmware and hardware analyses, port guide, all four port-research branch reports, source/claim/evidence ledgers, saved text extracts, experiment outputs, validation artifacts, QNAP download catalog/plan/results, the QTS GPL file listing, and the prior driver build log.

Not included: downloaded firmware and QPKG binaries, extracted firmware/root filesystems, the split QNAP kernel-source archives, QNAP manuals/PDFs, utility installers, the official Marvell driver archive, or the community driver source. The original local corpus was approximately 24.4 GB across 107,703 files; the large opaque binaries and extracted trees are deliberately omitted to keep this handoff reproducible without bulk redistribution. The supplied catalog/manifests identify the material and provide source URLs/checksums where available. The local evidence tree remains the source of the full downloaded corpus.

The 7.2.15 build log is historical evidence only; it does not show a successful 5.15 build. The Ubuntu 22.04/5.15 path remains a candidate, and no physical TS-1685 test has been performed.

The shared-copy redactions are listed in [`evidence/REDACTIONS.md`](../evidence/REDACTIONS.md); original research artifacts in the local vault were not changed.

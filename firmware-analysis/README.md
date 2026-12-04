# QNAP firmware & driver analysis (TS-X85 / TS-1685 → Ubuntu 24.04)

Reverse-engineering notes for running a QNAP TS-1685 (TS-X85 platform) on
Ubuntu 24.04 Server instead of QTS: what the bundled drivers do, whether they
can be ported, and why most backplane drives are invisible on a stock kernel.

Findings come from static analysis of:

- The App Center QPKG packages shipped alongside the firmware
  (`AdvancedNetDriver`, `NVIDIA driver`, `Mustang` FPGA accelerator)
- The full QTS 6.1 firmware image `TS-X85_20261114-6.1.0.3678.img`
  (decrypted and unpacked: `bzImage` + `initrd.boot`, kernel **Linux
  6.6.129-qnap**, 360 out-of-tree modules in the initrd)

No binaries are redistributed here — only analysis scripts and the report.

## Contents

| Path | Purpose |
|---|---|
| [`scripts/qnap_pc1.py`](scripts/qnap_pc1.py) | QNAP PC1 firmware encryptor/decryptor (based on the well-known public algorithm; works with keys like `QNAPNASVERSION4`/`5`/`6`) |
| [`scripts/qnap_sweep.sh`](scripts/qnap_sweep.sh) | Dump `vermagic` / `depends` / `license` / `srcversion` from `.ko` files |
| [`scripts/qnap_arch.sh`](scripts/qnap_arch.sh) | Check ELF architecture of `.ko` files |

## TL;DR

1. **None of the 15 QPKG kernel modules will load on Ubuntu 24.04.** They are
   all built for `vermagic 5.10.60-qnap`; Ubuntu 24.04 ships a 6.8 kernel and
   modules are version-locked. 14 of 15 can be replaced by stock Ubuntu
   packages; the last (Mustang FPGA `aclpci`) needs a source recompile.
2. **The missing-backplane-drive problem is the Marvell 88SE1475 HBA.**
   The TS-1685 has 22 drive slots but only ~8 SoC SATA ports; the rest hang
   off a Marvell 88SE14xx controller served by QNAP's out-of-tree
   `mv14xx.ko` (PCI `1B4B:1475/1480/1485/1495/1580`). `mv14xx` is **not in
   mainline Linux**, so Ubuntu binds nothing to that controller and every
   drive behind it is invisible.
3. **Practical fix:** add a mainline-supported PCIe SATA controller
   (ASM1166 / JMB585) for the affected bays. Compiling `mv14xx` from QNAP's
   GPL sources is possible but has a documented kernel-panic history on
   non-QNAP kernels.

---

## Part 1 — QPKG driver portability

All 15 QPKG kernel modules are ELF 64-bit x86-64 with
`vermagic=5.10.60-qnap SMP mod_unload`. They cannot be inserted into any
distribution kernel (`-ELF file's modinfo/vermagic mismatch`).

### Module inventory

| Module | Package | License | Depends on | Ubuntu 24.04 replacement |
|---|---|---|---|---|
| `aclpci_hddlf_1150_sg1_drv.ko` | Mustang (FPGA) | GPL | — | Recompile from QNAP GPL source (no stock package) |
| `nvidia.ko` | NVIDIA | NVIDIA | — | `linux-modules-nvidia-…-$(uname -r)` or DKMS |
| `nvidia-drm.ko` | NVIDIA | MIT | nvidia-modeset | same |
| `nvidia-modeset.ko` | NVIDIA | NVIDIA | nvidia | same |
| `nvidia-uvm.ko` | NVIDIA | Dual MIT/GPL | nvidia | same |
| `nvidia-peermem.ko` | NVIDIA | Linux-OpenIB | — | same |
| `ib_uverbs.ko` | AdvancedNetDriver | Dual BSD/GPL | ib_core, mlx_compat | `linux-modules-extra-$(uname -r)` |
| `ib_isert.ko` | AdvancedNetDriver | GPL | iscsi_target_mod, mlx_compat, rdma_cm, ib_core, target_core_mod | same |
| `ib_ucm.ko` | AdvancedNetDriver | Dual BSD/GPL | mlx_compat | same |
| `mlx5_ib.ko` | AdvancedNetDriver | Dual BSD/GPL | mlx5_core, ib_core, mlx_compat, ib_uverbs | same |
| `rpcrdma.ko` | AdvancedNetDriver | Dual BSD/GPL | ib_core, mlx_compat, rdma_cm | same |
| `rdma_ucm.ko` | AdvancedNetDriver | Dual BSD/GPL | rdma_cm, mlx_compat, ib_uverbs, ib_core | same |
| `cdrv.ko` | AdvancedNetDriver | GPL | — | N/A (vendor helper, usually unneeded) |
| `mlx4_ib.ko` | AdvancedNetDriver | Dual BSD/GPL | mlx4_core, ib_core, mlx_compat | same |
| `ib_umad.ko` | AdvancedNetDriver | Dual BSD/GPL | mlx_compat, ib_core | same |

### Assessment

- **RDMA stack (9 modules)**: standard upstream InfiniBand/RoCE modules,
  slightly older copies of what mainline ships. Install
  `linux-modules-extra-$(uname -r)` + `rdma-core` and they are fully
  covered.
- **NVIDIA stack (5 modules)**: the proprietary driver. Use Ubuntu's
  `linux-modules-nvidia-*` package for your kernel, or NVIDIA's DKMS
  package. Do not attempt to load the QNAP-built blobs.
- **Mustang FPGA (`aclpci_hddlf_1150_sg1_drv.ko`)**: GPL-licensed vendor
  driver for the QNAP Mustang FPGA accelerator. No mainline equivalent;
  if the card is used, it must be rebuilt from QNAP's GPL sources against
  the target kernel.
- **`cdrv.ko`**: vendor housekeeping helper, typically not needed outside
  QTS.

**Verdict:** 14/15 modules are replaceable with stock Ubuntu packages; only
the FPGA driver requires real porting work.

---

## Part 2 — Missing backplane drives on Ubuntu 24.04 (TS-1685)

### Symptom

Ubuntu installs and runs, but only ~8 drives appear. The remaining bays are
dead.

### Root cause

The TS-1685 has 22 SATA device slots (12× 3.5", 4× 2.5", 6× M.2) while the
Xeon D SoC exposes only ~8 SATA ports. QTS bridges the rest through a
**Marvell 88SE14xx SAS/SATA HBA**. In the QTS 6.1 firmware initrd this is
served by `mv14xx.ko`:

```
license=GPL
description=Marvell SAS hba driver
alias=pci:v00001B4Bd00001475sv*sd*bc*sc*i*
alias=pci:v00001B4Bd00001480sv*sd*bc*sc*i*
alias=pci:v00001B4Bd00001485sv*sd*bc*sc*i*
alias=pci:v00001B4Bd00001495sv*sd*bc*sc*i*
alias=pci:v00001B4Bd00001580sv*sd*bc*sc*i*
vermagic=6.6.129-qnap SMP preempt mod_unload
```

`1B4B` = Marvell. `0x1475` is the 88SE1475 (PCIe 3.0 x8 → 16-port 6 Gb/s
SAS/SATA controller) — the same chip used in QNAP's QXP-1600eS expansion
card and TL-D1600S JBOD.

**`mv14xx` is not in mainline Linux.** Mainline only carries `mvsas`
(88SE64xx/94xx) and `sata_mv` (older). Ubuntu's 6.8 kernel therefore binds
no driver to `1B4B:14xx`, and every drive behind that controller is
invisible — which is exactly the "some drives work, the rest don't" pattern,
since SoC-attached bays use the built-in `ahci` driver present in both
kernels.

### Confirm on your hardware

```bash
lspci -nn | grep -i 1b4b        # expect: Marvell ... [1b4b:1475] (or 1480/1485)
sudo dmesg | grep -iE '1b4b|marvell|ata'
lsblk                           # count drives actually visible
```

### Fix options

**Option A — compile `mv14xx` from QNAP's GPL sources** (possible, risky)

QNAP publishes kernel/module sources under their
[GPL FAQ](https://www.qnap.com/en/how-to/faq/article/where-can-i-obtain-the-kernel-source-code-of-the-qnap-nas-system-under-the-gpl-agreement)
on [SourceForge (qosgpl)](https://sourceforge.net/projects/qosgpl/); a
community guide covers the
[build setup](https://blog.holms.place/2025/09/07/compiling-qnap-kernel-sources.html).

Precedent: a TrueNAS user on a
[TS-1886XU](https://www.truenas.com/community/threads/attempting-to-use-qnap-ts-1886xu.92815)
compiled `mv14xx` from the QXP-1600eS source against a non-QNAP 6.x kernel —
it loaded but caused kernel panics (iXsystems Jira NAS-110414) and was
abandoned in favor of a separate PCIe controller card. Expect instability;
test before trusting data to it.

**Option B — add a mainline-supported SATA controller (recommended)**

A PCIe card with an ASM1166 (6-port) or JMB585 (5-port) chip works out of
the box with the stock `ahci` driver on Ubuntu. Wire the affected backplane
ports to it and all drives appear as standard `sd*` devices.

---

## Firmware decryption notes

The firmware `.img` is encrypted with the PC1 stream cipher and a
version-dependent key, then unpacked as a tar containing `bzImage`,
`initrd.boot` (LZMA cpio), `rootfs2.bz`, `rootfs_ext.tgz`, `qpkg.tar`, EC
firmware images, and detached checksum/signature files. Known public keys:
`QNAPNASVERSION4` (QTS 4.x), `QNAPNASVERSION5` (QTS 5.x),
`QNAPNASVERSION6` (QTS 6.x).

```bash
python3 scripts/qnap_pc1.py d QNAPNASVERSION6 TS-X85_6.1.0.img fw.tar
tar tvf fw.tar          # inspect payload
```

`bzImage` contains a gzip-compressed `vmlinux` (kernel version banner at
`strings vmlinux | grep "Linux version"`), and `initrd.boot` is an
LZMA-alone cpio containing `/lib/modules/<kernel>/` with the out-of-tree
module set.

## References

- [Marvell 88SE1475 datasheet](https://www.marvell.com/content/dam/marvell/en/public-collateral/storage/marvell-storage-88se1475-datasheet.pdf)
- [Marvell 88SE14xx product brief](https://www.marvell.com/content/dam/marvell/en/public-collateral/storage/marvell-storage-88se14xx-product-brief-2016-03.pdf)
- [Arch Linux forum — QXP-1600eS (1b4b:1475) driver discussion](https://bbs.archlinux.org/viewtopic.php?id=259553)
- [AskUbuntu — TL-D1600S + QXP-1600eS stuck without driver](https://askubuntu.com/questions/1556301/trying-to-use-qnap-tl-d1600s-stuck-at-drivers-for-i-face-card-qxp-1600es)
- [TrueNAS forum — TS-1886XU mv14xx kernel-panic report](https://www.truenas.com/community/threads/attempting-to-use-qnap-ts-1886xu.92815)
- [QNAP GPL kernel source FAQ](https://www.qnap.com/en/how-to/faq/article/where-can-i-obtain-the-kernel-source-code-of-the-qnap-nas-system-under-the-gpl-agreement)
- [QNAP GPL sources on SourceForge (qosgpl)](https://sourceforge.net/projects/qosgpl/)
- [Compiling QNAP kernel sources — guide](https://blog.holms.place/2025/09/07/compiling-qnap-kernel-sources.html)

## Disclaimer

Analysis only; no QNAP firmware, driver binaries, or proprietary code is
redistributed in this repository. The PC1 decryption script implements a
publicly documented algorithm. Kernel-module versioning means nothing here
loads on Ubuntu as-is; follow the replacement guidance above.

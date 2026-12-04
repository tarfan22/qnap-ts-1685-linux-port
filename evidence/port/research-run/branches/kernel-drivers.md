---
title: "L2 kernel and drivers: QNAP TS-1685 to Ubuntu"
type: research-branch
lane: L2
run: qnap-ts-1685-ubuntu-port-2026-12-03
created: 2026-12-03
status: complete
tags: [qnap, ts-1685, kernel, mv14xx, 88se1475, ixgbe, mdadm, ubuntu]
---

# L2: kernel and drivers (QNAP TS-1685 → Ubuntu)

Evidence tiers: **P** = primary (source code, vendor files, firmware binaries, lspci dumps), **S** = secondary (curated write-ups), **T** = tertiary (forum/Reddit). Items marked *(inferred)* are my reasoning, not something a source states.

New local artefacts from this lane:
- `/mnt/data/qnap-ts-1685/mv14xx/`: the three QNAP QXP-1600eS Linux driver packages (md5s match QNAP's catalog) plus their extracted **full mv14xx source**. Also `build-against-7.2.15.log`, a compile attempt against kernel 7.2.
- `/mnt/data/qnap-ts-1685/analysis/extract/qts-6.1.0.3678/`: the QTS 6.1.0 firmware for TS-X85, decrypted (`fw/`, `initrd/`, `vmlinux`). Its kernel is **6.6.129-qnap**.
- `/mnt/data/qnap-ts-1685/gpl/x/GPL_QTS/src/linux-5.10/`: the full tree (minus .o/.ko/.a) and all 56 `kernel_cfg/*` files, extracted from the SourceForge tarballs.

## Q1: Marvell 88SE1475 in mainline Linux; mv14xx source

- **The 88SE1475 identifies as a SCSI storage controller (PCI class 0100), not AHCI (class 010601).** So the generic class match in `ahci` cannot claim it. [P, lspci dump] https://bbs.archlinux.org/viewtopic.php?id=259553: "01:00.0 SCSI storage controller [0100]: Marvell Technology Group Ltd. Device [1b4b:1475] (rev a1) / Subsystem: QNAP Systems, Inc. Device [1baa:1852]". This device is a QXP-1600eS card.
- A second, independent dump shows the same class. [P/T, lspci in AskUbuntu question] https://askubuntu.com/questions/1556301: "c5:00.0 0100: 1b4b:1475 (rev a1) / Subsystem: 1baa:1852" on Ubuntu 24.04, with no driver bound ("Flags: fast devsel, IRQ 255").
- **Mainline `ahci` binds AHCI controllers by class.** Its explicit Marvell IDs are the 91xx/92xx parts only, with no 14xx. [P] torvalds/linux master `drivers/ata/ahci.c:1567-1568`: "/* Generic, PCI class code for AHCI */ PCI_DEVICE_CLASS(PCI_CLASS_STORAGE_SATA_AHCI, 0xffffff)". The `PCI_VENDOR_ID_MARVELL_EXT` entries at lines 1426–1471 are 0x9123…0x9235 only. Checked via `grep "0x14.." | grep -i marvell`, which returned 0 hits.
- **Mainline `mvsas` does not list the 14xx parts either.** [P] torvalds/linux master `drivers/scsi/mvsas/mv_init.c:613-657`. The table covers 0x6320…0x9485 (e.g. "{ PCI_VDEVICE(MARVELL_EXT, 0x9485), chip_9485 }") and has no 0x1475/0x1485/0x1495.
- **No mvsas patch for 88SE14xx was merged.** A patch was posted to linux-scsi: [T, archive title only, page returned 403] https://www.spinics.net/lists/linux-scsi/msg178098.html, "Update mvsas source code to support Marvell SAS 12Gb/s chipset(88SE1485/88SE1495/88SE1475)". The mainline `mv_init.c` above has no such IDs, so it was not merged *(inferred: patch body and review outcome unread)*.
- **QNAP's own GPL kernel drop builds neither mvsas nor sata_mv for TS-X85.** [P] `kernel_cfg/TS-X85/linux-5.10-x86_64.config:2003` "# CONFIG_SCSI_MVSAS is not set"; `:2094` "# CONFIG_SATA_MV is not set"; `:6274-6275` "CONFIG_QND_SAS_MV=m / CONFIG_QND_SAS_MV_VERSION=\"6.0.0.1009N\"".
- **The mv14xx source IS public, from QNAP's download centre, as part of the QXP-1600eS "Marvell Linux driver".** [P] QNAP API `https://www.qnap.com/api/v1/download/files?model_id=402` lists three packages, all version "6.0.0.1009N":
  - `//download.qnap.com/Storage/Utility/QXP-1600eS mv1475_Ubuntu driver_202203.7z` (md5 3c94d295…). Release note: "The expansion card now supports Ubuntu 18.04 and 20.04 LTS (Linux Kernel 5.13)".
  - `UbuntudriverQXP-1600eS_202112.zip` (md5 a32cb2c7…): "(Linux Kernel 5.4)".
  - `LinuxdriverQXP-1600eS.zip` (md5 0ab4df47…, 2020-12-15): "mv-6.0.0.1009N_ubuntu_20200508.tar".
  - The build steps are given as "# tar -zxvf … mv-6.0.0.1009N_ubuntu.tar.gz / # cd mv-6.0.0.1009N_ubuntu/ / # make / # insmod mv14xx.ko".
  - Downloaded on 2026-12-03; md5s matched.
- **The package is full source, GPL-licensed, and has the same version and PCI ID table as the QTS binary.** [P] Local files, all under `mv14xx/x_QXP-1600eS%20mv1475_Ubuntu%20driver_202203/src/mv-6.0.0.1009N_ubuntu/`:
  - It contains 69 .c and 115 .h files and no .o/.a blobs.
  - `linux/linux_main.c:3445-3447`: "MODULE_DESCRIPTION (\"Marvell SAS hba driver\"); … MODULE_LICENSE(\"GPL\");"
  - `linux/linux_main.c:146-152`: "#ifdef ATHENA_PRODUCT / {PCI_DEVICE(VENDOR_ID_EXT,DEVICE_ID_ATHENA_1480)}, … DEVICE_ID_ATHENA_1580 … DEVICE_ID_ATHENA_1475 … DEVICE_ID_ATHENA_1485 … DEVICE_ID_ATHENA_1495".
  - `mv_config_athena.h:71,75-83`: "#define mv_driver_name \"mv14xx\"" … "#define VER_MAJOR 6 … #define VER_BUILD 1009 / #define VER_TEST \"N\"".
  - The file header offers a dual licence: "Marvell Commercial License Option … Marvell GPL License Option" (`linux/linux_main.c:1-22`).
  - The QTS binary matches: `modinfo initrd/lib/modules/5.10.60-qnap/mv14xx.ko` gives "version: 6.0.0.1009N / license: GPL / description: Marvell SAS hba driver", with the same five aliases (1495/1485/1475/1580/1480) and the same module parameters (`mv_int_mode`, `mv_PHY_power_mode_HIPM_timer`, `mv_prot_mask` at `linux_main.c:168,187,3365`).
  - The QNAP-specific bits in the source are debug counters and a TRIM buffer. `core/core/core_internal.h:161` reads "#define QNAP_TRIM_BUFFER_SIZE 0x800", and `include/com_list.c:108` reads "====== QNAP dump_stack() ======". There are no HAL or LED hooks to QTS userspace *(inferred from grep -i qnap: 6 files, no hal_netlink references)*.
- **QNAP has ported mv14xx to kernel 6.6 itself (binary only).** [P] `analysis/extract/qts-6.1.0.3678/initrd/lib/modules/6.6.129-qnap/mv14xx.ko` modinfo: "version: 6.0.0.1009N … vermagic: 6.6.129-qnap SMP preempt mod_unload", srcversion 93C016BBDBF7A7B3CBF4306 (the 5.10 build is 16002FB9E04BB65A8C501AF). The QTS 6.1 `init_check.sh:1151-1155` still runs "/sbin/insmod /lib/modules/misc/mv14xx.ko". So a 6.6-compatible mv14xx source exists inside QNAP. It sits in no public drop I could reach (see Open questions).
- **The public source does NOT build on modern kernels as-is. All errors are in the Linux glue layer.** [P, own build] `mv14xx/build-against-7.2.15.log` (gh-dt, kernel 7.2.15, gcc 16.2.1):
  - First, `EXTRA_CFLAGS` is ignored ("fatal error: mv_config.h: No such file or directory"). The fix is `sed s/EXTRA_CFLAGS/ccflags-y/`.
  - After that fix there are 76 errors, only in `linux/{linux_iface.c,linux_main.c,linux_main.h,mv_os.c,hba_mod.c}`. Removed APIs include "implicit declaration of function ‘scsi_execute_req’", "‘blk_get_request’", "‘scsi_req’", "‘pci_pool_create’", "‘pci_alloc_consistent’", "‘driver_byte’", "‘del_timer’", "‘in_irq’", "‘pci_set_dma_mask’".
  - The core/HAL files (`core/*`, `product/athena/*`, `lib/common/*`) compiled with warnings only.
- **The 202112 → 202203 diff is one kernel-5.12 shim.** [P] diff of `linux/linux_iface.c`: "> #if LINUX_VERSION_CODE >= KERNEL_VERSION(5,12,0) / > blk_execute_rq(NULL, rq, 0);".
- **A community 5.15 port exists.** [P/T] https://github.com/nagi1999a/QXP-1600eS-driver ("Experimental fix for QXP-1600eS on kernel 5.15", 1 star, last push 2022-11-16). Commits: "fix: inconsistency with SAM_STAT_CHECK_CONDITION", "fix: migrate to new iscsi standard". The diff against QNAP's source replaces `DRIVER_SENSE` with `scsi_sense_valid(&sshdr)`, `REQ_OP_SCSI_*` with `REQ_OP_DRV_*`, and `scmd->request` with `scsi_cmd_to_rq(scmd)` (`linux/linux_iface.c:1317-1323,1681`; `linux/linux_main.c:1456,1518,1619,1673`).
- **2026-12-04 provenance and trust re-check:** the official QNAP 2022 package archive in `/mnt/data/qnap-ts-1685/mv14xx/` has MD5 `3c94d295961d680c2e31117dcfa1205e`, matching QNAP’s download API. I cloned community HEAD `c86a27e1d4936460fb17970e0ca970d5fc9f5923` and compared both 239-file source trees: 237 files are byte-identical; only `linux/linux_iface.c` and `linux/linux_main.c` differ. The changes are in the Linux compatibility glue (SCSI status/result handling, block op enums, and `scsi_cmd_to_rq` accessors); the controller core is unchanged from the official package. QTS’s TS-X85 `mv14xx.ko` also advertises PCI alias `1b4b:1475`. However, QNAP’s 2022 release note says kernel 5.13 while its QXP-1600eS hardware-spec page still says Ubuntu kernel 4.18 or older (conflicting vendor documentation). The community README says 5.15 is experimental; its public history has four commits and no CI workflow or release. No 5.15 build, TS-1685 runtime test, or full security audit was performed. The repository was cloned/read and statically scanned only; no Makefile, install script, or kernel module was executed. A narrow scan found no obvious prompt-injection text or common subprocess/network primitives; this is not proof of absence of malicious behavior.
- **A TS-1886XU owner built mv14xx for TrueNAS SCALE and got kernel panics.** [T] https://www.truenas.com/community/threads/attempting-to-use-qnap-ts-1886xu.92815/ #4: "looks like the storage is via a Marvell Technology 88SE1475 … QNap sells a QXP-1600eS card with the same chip and drivers are available". #9 (2021-04-28): "I've build the mv14xx kernel module for the TrueNAS kernel, but it isn't stable and causes kernel panics … I've created a Jira suggestion (NAS-110414)". The thread never names the kernel version. In April 2021 SCALE was 5.10-based *(inferred)*, so the "non-QNAP 6.x kernel" wording in the tarfan22 README (below) is not supported by the thread.
- **Owners of the TS-1685 see only a subset of drives on stock distros.** [T, search snippets only; Reddit blocked this host]
  - https://www.reddit.com/r/unRAID/comments/159ndwy: "when I boot the USB drive I see only the first 6 drives in the unit".
  - https://www.reddit.com/r/truenas/comments/15aetl2: "The TS-1685 as I have it has 12 HHD, 4 SSDs and 6 M2.SSD internal. I only see six ADA drives and two DA drives."
  - This is consistent with the 6 M.2 bays on the PCH AHCI and all 16 front bays behind 88SE1475/mv14xx *(inferred; HARDWARE.md §1.2)*.
- **Third-party analysis repo created today, overlapping with this run.** [S, unknown author] https://github.com/tarfan22/qnap-fw-analysis (created 2026-12-03T16:14Z). It quotes the same QTS 6.1 mv14xx modinfo, "vermagic=6.6.129-qnap SMP preempt mod_unload", and recommends "add a mainline-supported PCIe SATA controller (ASM1166 / JMB585)".
  - It claims "22 drive slots but only ~8 SoC SATA ports". That contradicts the local model conf (16 bays on `B00:D01:F0` + 6 M.2 on PCH `D31:F2`).
  - Treat it as unverified.
- **QNAP's spec page limits official QXP-1600eS Linux support to old kernels.** [T, search snippet of qnap.com spec page] https://www.qnap.com/en-us/product/qxp-1600es/specs/hardware: "Only support Ubuntu version 18.04.2 (Kernel 4.18) or older version with Kernel 3.10 ~ 4.18.0-15 Driver required." The newer download-centre note says 5.13 (above).

## Q2: Ubuntu 22.04/24.04 userland on 5.10.60-qnap; DOM boot packaging

- **glibc's minimum kernel is 3.2.0 by default (2.35 and 2.39).** [P] bminor/glibc `glibc-2.39:sysdeps/unix/sysv/linux/configure.ac:4` "define([LIBC_LINUX_VERSION],[3.2.0])dnl" and `:36` "test -n \"$arch_minimum_kernel\" || arch_minimum_kernel=3.2.0". 2.35 is identical. Ubuntu's own `--enable-kernel` flag was not checked *(open)*.
- **systemd 249 (22.04) needs ≥3.13; systemd 255 (24.04) needs ≥3.15 and recommends ≥4.15.** [P] systemd `v249/README:36` "Linux kernel >= 3.13". `v255/README:31` "Linux kernel ≥ 3.15". `v255/README:45-53`: "⛔ Kernel versions below 3.15 (\"minimum baseline\") are not supported at all … ⚠️ Kernel versions below 4.15 (\"recommended baseline\") have significant gaps". 5.10 clears both baselines.
- **Ubuntu kernel baselines are 5.15 (22.04) and 6.8 (24.04).** [S] https://ubuntu.com/blog/whats-new-in-security-for-ubuntu-24-04-lts: "Linux kernel v5.15 was used as the basis for the Linux kernel in the previous Ubuntu 22.04 LTS release" and "Ubuntu 24.04 LTS includes the v6.8 Linux kernel".
- **The QNAP TS-X85 kernel config breaks several systemd/Ubuntu requirements (5.10.60-qnap as shipped).** [P] `kernel_cfg/TS-X85/linux-5.10-x86_64.config`:
  - `:180-181` "CONFIG_SYSFS_DEPRECATED=y / CONFIG_SYSFS_DEPRECATED_V2=y". systemd v255 README says "udev will fail to work with the legacy sysfs layout: CONFIG_SYSFS_DEPRECATED=n". It can be switched off at runtime: `drivers/base/core.c:35-44` "#ifdef CONFIG_SYSFS_DEPRECATED_V2 / long sysfs_deprecated = 1; … early_param(\"sysfs.deprecated\", sysfs_deprecated_setup);", so `sysfs.deprecated=0` on the cmdline should work *(inferred, untested)*.
  - `:1800` "CONFIG_UEVENT_HELPER_PATH=\"/sbin/hotplug\"". systemd wants "CONFIG_UEVENT_HELPER_PATH=\"\"".
  - `:1812` "CONFIG_FW_LOADER_USER_HELPER=y". systemd wants "=n".
  - `:599` "# CONFIG_DMIID is not set". systemd: "Some udev rules and virtualization detection relies on it".
  - `:228` "# CONFIG_BPF_SYSCALL is not set". There is no CGROUP_BPF line, so it is unset. `:118` "# CONFIG_PSI is not set" (systemd-oomd needs PSI ≥4.20 per the README).
  - `:1094` "# CONFIG_NF_TABLES is not set", but `:1259` "CONFIG_IP_NF_IPTABLES=y". Ubuntu's default nft-backed iptables/ufw would need `update-alternatives` to the legacy backend *(inferred)*.
  - `:5402` "# CONFIG_SQUASHFS is not set" (snapd unusable, *inferred*). `:5387` "# CONFIG_EFIVAR_FS is not set". `:5290/5293` "# CONFIG_XFS_FS is not set / # CONFIG_BTRFS_FS is not set". `:1019` "CONFIG_IPV6=m".
  - Present and OK: `:1801` "CONFIG_DEVTMPFS=y", `:150` "CONFIG_CGROUPS=y", `:5307` "CONFIG_INOTIFY_USER=y", `:216-217` "CONFIG_SIGNALFD=y / CONFIG_TIMERFD=y", `:205` "CONFIG_FHANDLE=y", `:2072` "CONFIG_SATA_AHCI=y", `:2158-2164` "CONFIG_BLK_DEV_MD=y … CONFIG_MD_RAID1=y … CONFIG_MD_RAID456=y".
  - LSM: `:5578-5581` "CONFIG_DEFAULT_SECURITY_QNAP_LSM=y … CONFIG_LSM=\"qlsm,lockdown,yama,loadpin,safesetid,integrity,apparmor,bpf\"".
  - USB xHCI is modular: `:4582` "CONFIG_USB_XHCI_HCD=m". An initrd that mounts a USB root must carry `xhci_pci`/`xhci_hcd` *(inferred)*.
- **The QNAP modules are vermagic-locked, and the kernel does not check signatures.** [P] Firmware `mv14xx.ko` "vermagic: 5.10.60-qnap SMP mod_unload". Config `:776` "# CONFIG_MODULE_SIG is not set", so QNAP-built .ko files load into exactly this kernel with no signing needed. The flip side: Ubuntu's linux-modules packages cannot be used with it *(inferred)*.
- **The QNAP kernel accepts any common initramfs compression.** [P] Config `:183-191` "CONFIG_BLK_DEV_INITRD=y / CONFIG_RD_GZIP=y … CONFIG_RD_XZ=y … CONFIG_RD_ZSTD=y". The stock `initrd.boot` is "LZMA compressed data, streamed" (`file`), made of two concatenated cpio archives (FIRMWARE.md §unpack). Built-in cmdline: `:434-435` "CONFIG_CMDLINE_BOOL=y / # CONFIG_CMDLINE_OVERRIDE is not set". Bootloader args are therefore appended to the built-in string.
- **The DOM boot path is QNAP GRUB with signature enforcement.** [P] `analysis/FIRMWARE.md:110-113`: "GRUB (QNAP.EFI, menu DOM kernel X86 / DOM kernel X86 backup / Recovery Mode …) loads bzImage + initrd.boot, verifying .sig files when check_signatures=enforce". `fw/update_img.sh:1013-1030` refreshes "${FLASH_BOOT_MP}/EFI/BOOT/QNAP.EFI" and "grub/grub.cfg(.sig)". DOM partition map: `FIRMWARE.md:143-149`. The updater formats the slots with `fw/update_img.sh:1080` "/sbin/mke2fs -m0 -F -b 1024 -I 128 -L QTS_BOOT_PART2". A custom kernel dropped into p2/p3 would fail GRUB's signature check unless grub.cfg/GRUB is replaced *(inferred)*.
- **The DOM is small.** [P] `FIRMWARE.md:107` "one 512 MB USB boot DOM on the SoC xHCI B00:D20:F0 port 3". The stock payload per slot is bzImage 9,371,968 + initrd.boot 30,913,512 + rootfs2.bz 51,645,411 + rootfs_ext.tgz 13,615,315 + qpkg.tar 95,016,960 bytes (`ls -la fw/`), about 200 MB. [S] https://forum.qnap.net.pl/llms/storage-layout.md: "2 and 3 = the two firmware image slots (242 MB or 500 MB each, A/B …)". An Ubuntu root would not fit on the DOM; at most kernel+initrd *(inferred)*.
- **The BIOS can boot from USB.** [T] TrueNAS TS-1886XU thread #8: "Delete key is the trick for getting into the BIOS and then you can turn off Quiet mode … I've gotten the QNap to boot from USB to run the installer". The TS-1886XU has no display output: "a simple 1x PCIe video card into one of the expansion bays solves that issue".
- **Someone tried building QNAP's 5.10 on Debian and gave up.** [S/T] https://blog.holms.place/2025/09/07/compiling-qnap-kernel-sources.html (same tarballs, QTS_Kernel_5.2.3.20250218.{0,1}). Final update: "I have failed in using this kernel to do the trick. I have to resort to extracting linux kernal and utilities from working QNAP system." See Q3 for the build obstacles.

## Q3: building QNAP GPL 5.10.60; binary-only parts; QNAP ahci/libahci changes

- **Toolchain: QNAP gcc 4.9.2 / binutils 2.25 / glibc 2.21 (5.10); gcc 13.2.0 (6.6).** [P] GPL tree `include/generated/compile.h:7` "#define LINUX_COMPILER \"x86_64-QNAP-linux-gnu-gcc (toolchain config: [gcc-4.9.2 binutils-2.25 glibc-2.21]) 4.9.2, GNU ld (GNU Binutils) 2.25\"". The shipped 5.2.11 `vmlinux` banner matches: "Linux version 5.10.60-qnap (root@mini-builder-04) (x86_64-QNAP-linux-gnu-gcc (toolchain config: [gcc-4.9.2 binutils-2.25 glibc-2.21]) 4.9.2 …) #1 SMP Sat Nov 14 04:53:16 CST 2026". The QTS 6.1 `vmlinux` reads "Linux version 6.6.129-qnap (root@mini-builder-06) (x86_64-QNAP_gcc13-linux-gnu-gcc (GCC) 13.2.0, GNU ld (GNU Binutils) 2.41)".
- **Build inputs.** [P] `src/linux-5.10/Makefile:2-4` "VERSION = 5 / PATCHLEVEL = 10 / SUBLEVEL = 60". Full per-model configs are in `kernel_cfg/<model>/linux-5.10-x86_64.config` (56 dirs; TS-X85 is the TS-1685 family). Fragments are in `src/linux-5.10/QNAP/*.cfg` (x86_64.cfg + X86_GRANTLEY.cfg). `QNAP/gen_diff_cfg.sh` is a 3-line diff helper: "diff x86_64.cfg $1.org | grep '^>' …". There is no build script; the tree carries stale `.o.cmd` files *(inferred: they are leftovers from QNAP's build host)*.
- **QNAP's own driver tree (QND) is not shipped; Kconfig points at an empty dummy.** [P] `src/linux-5.10/Makefile:529` "export QND_PATH ?= drivers/qnap/dummy". `drivers/qnap/Kconfig:10` 'source "$(QND_PATH)/Kconfig"'. `drivers/qnap/dummy/Kconfig` is 0 bytes. The TS-X85 config still enables QND symbols: `:1572` "CONFIG_QND_QNAP_LSM=m", `:1583` "CONFIG_QND_HAL=m", `:1585` "CONFIG_QND_QM2=m", `:1586-1587` "CONFIG_QND_UFSD=m / CONFIG_QND_UFSD_PKG_NAME=\"x86_64-k5.10\"", `:1683` "CONFIG_QND_QAT=m", `:1702` "CONFIG_QND_HAILO=m", `:6266` "CONFIG_QND_I2C_IMC=m", `:6274` "CONFIG_QND_SAS_MV=m".
- **Binary-only or out-of-tree modules in the firmware, with their licences.** [P] `modinfo initrd/lib/modules/5.10.60-qnap/*`:
  - `mv14xx.ko` "GPL | Marvell SAS hba driver". Source is public via QXP-1600eS (Q1).
  - `hal_netlink.ko` "GPL" and `qm2-i2c.ko` "GPL": no source in the drop.
  - `ufsd.ko` "Commercial product | Paragon ufsd driver".
  - `usdm_drv.ko` "Dual BSD/GPL | User Space DMA-able Memory Driver" and `qat_api.ko` "Dual BSD/GPL | Intel(R) Quickassist Technology Acceleration Driver". These are Intel QAT out-of-tree; "CONFIG_QND_QAT_VERSION=\"1.7.L.4.14.0-00031\"" (`:1684`).
- **The QNAP LSM is source and built in, not binary.** [P] `security/qlsm/qnap-lsm.c` (24,420 bytes); `security/qlsm/Kconfig:1-2` "config SECURITY_QNAP_LSM / bool \"QNAP specific linux security module (QLSM)\""; config `:5573` "CONFIG_SECURITY_QNAP_LSM=y". The separate `CONFIG_QND_QNAP_LSM=m` (`:1572`) belongs to the unshipped QND tree.
- **Known compile blockers in the GPL tree (third-party report, generic x86_64+KABYLAKE config).** [S/T] holms blog:
  - "The build initially failed due to undefined symbols in drivers/scsi/sd.c … #include \"qnap/qnap_sg.h\"".
  - "net/ipv4/ip_input.c:148:72: fatal error: qnap/pic.h: No such file or directory".
  - "undefined reference to qanp_scsi_add_sg' … Just edit .config and set CONFIG_VIRTUAL_JBOD=y".
  - The TS-X85 config has `:2056` "# CONFIG_VIRTUAL_JBOD is not set" *(so the same linker issue may apply; untested)*.
- **QNAP's changes to ahci/libahci, all behind `CONFIG_MACH_QNAPTS`.** Config `:302` "CONFIG_MACH_QNAPTS=y". [P] Local GPL tree, `src/linux-5.10/drivers/ata/`; grep counts: ahci.c 14, libahci.c 43, libata-eh.c 60, libata-core.c 23, libata-scsi.c 21, libata-sata.c 18.
  - `ahci.c:36-39`: "#ifdef CONFIG_MACH_QNAPTS / /* MV9235 JBOD support */ / #include \"mv9235_i2c.h\"". `ahci.c:1923-1929`: "/* Patch by QNAP:Marvell MV_9235 workaround */ … hpriv->flags |= AHCI_HFLAG_YES_MV9235_FIX; / /* MV9235 JBOD support */ / mv9235_i2c_init(pdev, hpriv->mmio);".
  - `ahci.c:79-83,260-268,610-614,623-626`: "/* ENCQ specific */ board_asmedia, board_mv9215" and "{ PCI_DEVICE(PCI_VENDOR_ID_MARVELL_EXT, 0x9215), .driver_data = board_mv9215 }, /* 88se9215 */". This is QNAP "Enhanced NCQ".
  - `ahci.c:1855-1857`: "// bug#100135, turn-off port multiplier support for chip 0x8086:0x5ae3 / // bug#81112 , turn-off port multiplier support for chip 0x8086:0x0f23".
  - `libahci.c:143-153`: "#if defined(CONFIG_MACH_QNAPTS) && defined(QNAP_HAL) / /* QNAP Enhanced NCQ (ENCQ) enabling scheme */ / extern struct device_attribute dev_attr_qnap_ncq;".
  - `libahci.c:198-201`: ".qnap_err_handling = ahci_err_handling, .qnap_mark_ata_port_error = ahci_mark_port_error, .qnap_check_ata_host_status = ahci_check_host_status".
  - **HDD activity LED:** `libahci.c:1057-1058` "// QNAP Patch for hd led blink / mod_timer(&emp->timer, jiffies + msecs_to_jiffies(50));" in the AHCI enclosure-management software-activity path. `libahci.c:59-60,1103-1104` "qnap_ahci_transmit_led_message" is Rockchip-only.
  - **Host-reset-then-reboot policy:** `libahci.c:2535-2543` "qnap_ata_host_list[] = { {PCI_VENDOR_ID_ASMEDIA, 0x0625, 2, JIFFIES_3_SECONDS}, … {PCI_VENDOR_ID_ASMEDIA, 0x1164, 4, JIFFIES_6_SECONDS}". `libahci.c:2821-2825`: "printk(KERN_ALERT \"%s(%d): Reset HBA did not work! Reboot NAS!\\n\" …); qnap_force_reboot = 1; … handle_sysrq('b');".
  - `libahci.c:973-974`: "/* Patch by QNAP:Fix IS-453 booting hang up. */".
  - None of this touches 1b4b:1475. On the TS-1685, the ahci patches affect only the PCH AHCI (M.2 bays) *(inferred)*. Per-bay fail/locate LEDs are EC-driven (`ERR_LED = EC:1…22`, HARDWARE.md:70), not AHCI EM.
- **Which QNAP models use the kernel cmdline quirks.** [P] Across all 56 `kernel_cfg/*` configs:
  - `intel_idle.max_cstate=1` appears only in **TS-X85** and **TS-X85U**.
  - `pcie_aspm=off` appears only in TS-X82, TS-X82U, TS-X85 and TS-X88.
  - The other 53 have neither (own scan of `CONFIG_CMDLINE`).
  - TS-X85: `:6311` "CONFIG_CMDLINE=\"console=ttyS0,115200n8 consoleblank=0 intel_iommu=on iommu=pt pcie_aspm=off memmap=2M$0x8000000 ramoops.mem_address=0x8000000 ramoops.mem_size=0x200000 ramoops.console_size=0x100000 intel_idle.max_cstate=1\"".
  - QTS 6.1 / 6.6 `vmlinux` carries the identical string.

## Q4: ixgbe X552/X557-AT2, igb I210/I211, Xeon D quirks, coretemp

- **The X552/X557-AT 10GBASE-T (8086:15AD) is in mainline ixgbe.** [P] torvalds/linux master `drivers/net/ethernet/intel/ixgbe/ixgbe_type.h:63` "#define IXGBE_DEV_ID_X550EM_X_10G_T 0x15AD". `ixgbe_main.c:126` "{ PCI_VDEVICE(INTEL, IXGBE_DEV_ID_X550EM_X_10G_T), .driver_data = board_X550EM_x }". `ixgbe_type.h:1417` "#define X557_PHY_ID 0x01540240". `ixgbe_x550.c:1907` "* Check that both the MAC and X557 external PHY have link." QNAP uses in-tree ixgbe: config `:2329` "CONFIG_IXGBE=m", `:1618` "# CONFIG_QND_ETH_IXGBE is not set". QNAP `ixgbe.ko` carries "alias: pci:v00008086d000015ADsv*sd*bc*sc*i*".
- **No firmware files are needed.** [P] Mainline `ixgbe_main.c` and `ixgbe_x550.c` have 0 occurrences of `request_firmware`/`MODULE_FIRMWARE`. QNAP `modinfo ixgbe.ko` lists 0 `firmware:` lines. The X557 PHY firmware lives in the board NVM *(inferred from the TinkerTry/Supermicro reflash flow below)*.
- **Link-drop erratum (X557 PHY firmware).** [S] https://tinkertry.com/how-to-work-around-intermittent-intel-x557-network-outages-on-12-core-xeon-d:
  - "This issue never affected the popular Xeon D-1541 systems with 8 cores."
  - "the physical link-layer LEDs go dark at some random time … only one known recovery method. Shut down whatever OS you're running, then remove power".
  - "The firmware was labeled: SDV23A".
  - "Indications so far ar that this appears to be a firmware issue with the X557 itself."
  - Affected list: D-1557/1567/1577/1571/1559. The 4-core D-1521 and 6-core D-1531 are not listed *(applicability to TS-1685 unverified)*.
- **Stock ixgbe binds X552/X557 on Proxmox 6.8; out-of-tree ixgbe can fail on it.** [T] https://forum.proxmox.com/threads/proxmox-8-3-does-not-recognize-the-onboard-10gb-cards-x552-x557-at.158231/ (X10SDV-TLN4F, kernel 6.8.12-4-pve) shows "Ethernet controller: Intel Corporation Ethernet Connection X552/X557-AT 10GBASE-T … Kernel modules: ixgbe". The failure there came from an `updates/` out-of-tree ixgbe: "ixgbe: loading out-of-tree module taints kernel … ixgbe_validate_register_read: register 15f74 read unchanged … HW Init failed: -17". A related X553 ixgbe regression in 6.x was reverted in Ubuntu-6.8.0-43 ([T] https://forum.proxmox.com/threads/intel-x553-sfp-ixgbe-no-go-on-pve8.135129/page-5, snippet: "Ubuntu-6.8.0-43.43 (where ubuntu finally reverts the ixgbe 553 breakage …)"). X553 ≠ X552.
- **I210/I211 are in mainline igb.** [P] torvalds/linux `drivers/net/ethernet/intel/igb/e1000_hw.h:42` "#define E1000_DEV_ID_I210_COPPER 0x1533" and `:48` "#define E1000_DEV_ID_I211_COPPER 0x1539". QNAP config `:2325` "CONFIG_IGB=m", `:1617` "# CONFIG_QND_ETH_IGB is not set" (in-tree driver).
- **coretemp.** [P] QNAP config `:3189` "CONFIG_SENSORS_CORETEMP=m", `:3312` "CONFIG_X86_PKG_TEMP_THERMAL=m"; `coretemp.ko` is in `initrd/lib/modules/5.10.60-qnap/`. Other platform sensors: `i2c-imc.ko` (`CONFIG_QND_I2C_IMC=m`, DIMM SPD/thermal, QND tree, no source); fans and EC go through IT8528 (see L-EC lane / qnap8528).
- **Why QNAP sets `intel_idle.max_cstate=1` and `pcie_aspm=off`: no vendor statement found.** [P] They are set only on Xeon D TS-X85/X85U (C-states) and on four models (ASPM), per the scan above. That QNAP limited them to these platforms deliberately is *(inferred)*. Generic kernel doc [P] https://docs.kernel.org/admin-guide/pm/intel_idle.html: "Setting max_cstate can prevent intel_idle from exposing idle states that are regarded as “too deep” for some reason to the CPUIdle core". No Broadwell-DE C-state erratum was located. The Intel D-1500 spec update PDF returned 403.

## Q5: md9/md13 on the data disks: standard md, how to wipe

- **QNAP creates its system arrays with standard mdadm metadata 1.0 (superblock at the end of the partition).** It also has legacy 0.90 paths. [P] `strings rootfs2/usr/lib/libuLinux_Storage.so.0.0` (QTS 5.2.11):
  - "/sbin/mdadm -CfR %s -e 1.0 --name %d --assume-clean --bitmap=none --level=1 --chunk=512 --raid-devices=2 %s %s"
  - "/sbin/mdadm -CfR %s -e 1.0 --name %d --chunk=%d -l%d -n%d -z %llu"
  - "/sbin/mdadm -CfR %s -e 0.90 --chunk=%d -l%d -n%d -z %llu"
  - "/sbin/mdadm --zero-superblock --force %s 2>>/dev/null"
  - The string "/dev/md9" sits beside "/dev/md13".
  - QNAP ships stock `mdadm` (`initrd/sbin/mdadm`). `CONFIG_MD_AUTODETECT` is off (config `:2159`) and assembly happens in userspace (FIRMWARE.md:119-121).
- **The same metadata appears on real units.** [T] QNAP forum https://forum.qnap.com/viewtopic.php?f=25&t=120081: "md2 : active raid1 sdb2[0] sda2[2] 530128 blocks super 1.0 [2/2] [UU] md13 : active raid1 sdb4[1] sda4[0] 458880 blocks [2/2]". That md13 line shows no "super", meaning 0.90 on that old TS-212 *(inferred)*. Reddit snippet [T] https://reddit.com/r/qnap/comments/145xigs: "mdadm --detail /dev/md9 /dev/md9: Version : 1.0 … Raid Level : raid1 Array Size : 530048 (517.63 MiB 542.77 MB) Raid Devices : 128".
- **Per-disk layout (QTS 4.3.6+).** [S] https://forum.qnap.net.pl/llms/storage-layout.md: "Every data disk carries the SAME five partitions":
  - 1: ~517 MB → md9 /mnt/HDA_ROOT
  - 2: ~517 MB swap → md256
  - 3: data → md1..N → DRBD → LVM thin → cachedev → ext4
  - 4: ~517 MB → md13 /mnt/ext
  - 5: 8 GB → md322 swap
  - It adds: "the system mirrors are declared with **128 slots**; `[128/8]` with 8 U's on an 8-bay unit is healthy" and "md9 : active raid1 sda1[0] sdb1[1] … 530048 blocks super 1.0 [128/8]".
- **Ubuntu's mdadm will auto-assemble them.** [P] mdadm upstream `udev/64-md-raid-assembly.rules.in:19` 'ENV{ID_FS_TYPE}=="linux_raid_member", GOTO="md_inc"' and `:41` 'IMPORT{program}="BINDIR/mdadm --incremental --export $devnode --offroot --udev"'. Expect md9/md13/md256/md322 and the data md to appear as `/dev/md12x` on first Ubuntu boot unless wiped or excluded via `AUTO -all` in mdadm.conf *(inferred)*.
- **Safe wipe procedure (inferred from the above; no vendor doc).**
  1. `mdadm --stop /dev/mdX` for each assembled array.
  2. Run `vgchange -an` / `dmsetup remove` first if the data stack (DRBD/LVM/thin/cachedev) got activated.
  3. `mdadm --zero-superblock /dev/sdXN` on partitions 1–5. QNAP itself uses "--zero-superblock --force".
  4. `wipefs -a` on each partition, then `sgdisk --zap-all` / `wipefs -a /dev/sdX`.
  - The 1.0 superblock lives at the partition END, so `wipefs -a /dev/sdX` on the whole disk alone may miss partition-level signatures. Zero per-partition before zapping the table *(inferred from the 1.0 format)*.

## Sources

| URL | Title | Quality | Accessed |
|---|---|---|---|
| /mnt/data/qnap-ts-1685/mv14xx/x_*/src/mv-6.0.0.1009N_ubuntu/ | QNAP mv14xx 6.0.0.1009N full source (3 packages) | P | 2026-12-03 |
| https://www.qnap.com/api/v1/download/files?model_id=402 | QNAP download API, QXP-1600eS (Marvell Linux driver ×3) | P | 2026-12-03 |
| https://download.qnap.com/Storage/Utility/QXP-1600eS%20mv1475_Ubuntu%20driver_202203.7z | QXP-1600eS mv1475 Ubuntu driver 202203 | P | 2026-12-03 |
| https://download.qnap.com/Storage/Utility/UbuntudriverQXP-1600eS_202112.zip | QXP-1600eS Ubuntu driver 202112 | P | 2026-12-03 |
| https://download.qnap.com/Storage/Utility/LinuxdriverQXP-1600eS.zip | QXP-1600eS Linux driver 2020 | P | 2026-12-03 |
| /mnt/data/qnap-ts-1685/mv14xx/build-against-7.2.15.log | own build of mv14xx vs kernel 7.2.15 | P | 2026-12-03 |
| /mnt/data/qnap-ts-1685/analysis/extract/qts-6.1.0.3678/ | QTS 6.1.0.3678 TS-X85 firmware (6.6.129-qnap) | P | 2026-12-03 |
| /mnt/data/qnap-ts-1685/gpl/x/GPL_QTS/src/linux-5.10/ | QNAP GPL kernel 5.10.60 (QTS 5.2.3 drop) | P | 2026-12-03 |
| /mnt/data/qnap-ts-1685/gpl/x/GPL_QTS/kernel_cfg/ | 56 QNAP model kernel configs | P | 2026-12-03 |
| /mnt/data/qnap-ts-1685/analysis/extract/qts-5.2.11.3683/ | QTS 5.2.11 firmware (initrd, rootfs2, fw/update_img.sh) | P | 2026-12-03 |
| /mnt/data/qnap-ts-1685/analysis/FIRMWARE.md, notes/HARDWARE.md | prior run reports | S | 2026-12-03 |
| https://bbs.archlinux.org/viewtopic.php?id=259553 | Marvell 88SE1475 / QNAP QXP-1600eS driver support | P (lspci) / T | 2026-12-03 |
| https://askubuntu.com/questions/1556301 | Trying to use QNAP TL-D1600S, stuck at drivers for QXP-1600eS | P (lspci) / T | 2026-12-03 |
| https://www.truenas.com/community/threads/attempting-to-use-qnap-ts-1886xu.92815/ | Attempting to use QNap TS-1886XU | T | 2026-12-03 |
| https://github.com/nagi1999a/QXP-1600eS-driver | Experimental fix for QXP-1600eS on kernel 5.15 | P (code) / T | 2026-12-03 |
| https://github.com/tarfan22/qnap-fw-analysis | QNAP TS-X85 firmware & driver analysis | S (unverified) | 2026-12-03 |
| https://raw.githubusercontent.com/torvalds/linux/master/drivers/ata/ahci.c | mainline ahci.c | P | 2026-12-03 |
| https://raw.githubusercontent.com/torvalds/linux/master/drivers/scsi/mvsas/mv_init.c | mainline mvsas mv_init.c | P | 2026-12-03 |
| https://raw.githubusercontent.com/torvalds/linux/master/drivers/net/ethernet/intel/ixgbe/ixgbe_type.h | mainline ixgbe_type.h | P | 2026-12-03 |
| https://raw.githubusercontent.com/torvalds/linux/master/drivers/net/ethernet/intel/ixgbe/ixgbe_main.c | mainline ixgbe_main.c | P | 2026-12-03 |
| https://raw.githubusercontent.com/torvalds/linux/master/drivers/net/ethernet/intel/ixgbe/ixgbe_x550.c | mainline ixgbe_x550.c | P | 2026-12-03 |
| https://raw.githubusercontent.com/torvalds/linux/master/drivers/net/ethernet/intel/igb/e1000_hw.h | mainline igb e1000_hw.h | P | 2026-12-03 |
| https://raw.githubusercontent.com/systemd/systemd/v255/README | systemd v255 README (requirements) | P | 2026-12-03 |
| https://raw.githubusercontent.com/systemd/systemd/v249/README | systemd v249 README (requirements) | P | 2026-12-03 |
| https://raw.githubusercontent.com/bminor/glibc/glibc-2.39/sysdeps/unix/sysv/linux/configure.ac | glibc 2.39 Linux configure (min kernel) | P | 2026-12-03 |
| https://raw.githubusercontent.com/bminor/glibc/glibc-2.35/sysdeps/unix/sysv/linux/configure.ac | glibc 2.35 Linux configure (min kernel) | P | 2026-12-03 |
| https://raw.githubusercontent.com/md-raid-utilities/mdadm/main/udev/64-md-raid-assembly.rules.in | mdadm udev incremental assembly rule | P | 2026-12-03 |
| https://ubuntu.com/blog/whats-new-in-security-for-ubuntu-24-04-lts | What's new in security for Ubuntu 24.04 LTS | S | 2026-12-03 |
| https://docs.kernel.org/admin-guide/pm/intel_idle.html | intel_idle driver doc | P | 2026-12-03 |
| https://tinkertry.com/how-to-work-around-intermittent-intel-x557-network-outages-on-12-core-xeon-d | X552/X557 intermittent link-down on Xeon D-1500 | S | 2026-12-03 |
| https://forum.proxmox.com/threads/proxmox-8-3-does-not-recognize-the-onboard-10gb-cards-x552-x557-at.158231/ | Proxmox 8.3 X552/X557-AT not recognized | T | 2026-12-03 |
| https://forum.proxmox.com/threads/intel-x553-sfp-ixgbe-no-go-on-pve8.135129/page-5 | intel x553 SFP+ ixgbe no go on PVE8 (snippet) | T | 2026-12-03 |
| https://blog.holms.place/2025/09/07/compiling-qnap-kernel-sources.html | Compiling QNAP kernel sources (a dirty way) | S/T | 2026-12-03 |
| https://forum.qnap.net.pl/llms/storage-layout.md | QNAP disk partitions, md arrays, system volumes | S | 2026-12-03 |
| https://forum.qnap.com/viewtopic.php?f=25&t=120081 | TS-212 disk2 in raid 1 won't rebuild (mdstat, snippet) | T | 2026-12-03 |
| https://reddit.com/r/qnap/comments/145xigs | How to run badblocks when disks are inside NAS (snippet) | T | 2026-12-03 |
| https://www.reddit.com/r/unRAID/comments/159ndwy | Trying to use unraid on a QNAP TS-1685 (snippet) | T | 2026-12-03 |
| https://www.reddit.com/r/truenas/comments/15aetl2 | Loading TrueNAS on a QNAP TS-1685 (snippet) | T | 2026-12-03 |
| https://www.spinics.net/lists/linux-scsi/msg178098.html | Update mvsas … 88SE1485/88SE1495/88SE1475 (title only, 403) | T | 2026-12-03 |
| https://www.qnap.com/en-us/product/qxp-1600es/specs/hardware | QXP-1600eS hardware specs (snippet) | P (vendor) via snippet | 2026-12-03 |

## Dead ends searched

- lore.kernel.org search for 88SE1475/1485/mvsas: the Anubis PoW page blocked both curl and the cloud browser ("Access Denied: error code 4d1dbaddfcc0f385"). spinics.net returned 403. The body of the 88SE14xx mvsas patch thread was not read.
- Reddit (old/www, JSON and browser) was blocked ("You've been blocked by network security"). Only search-result snippets were used.
- SourceForge qosgpl folder listings (RSS 403; browser blocked by Cloudflare). Could not enumerate whether the QTS 6.x / QuTS hero h6.0.0 kernel drop (search snippet: "QTS_Kernel_h6.0.0.3500.0.tar.gz | 2026-11-02") contains linux-6.6 or mv14xx.
- `web_extract` (keyless Parallel backend) timed out on every URL; I switched to curl + local HTML stripping.
- GitHub repo search for "mv-6.0.0.1009N" and "mv1475": 0 results. "mv14xx" and "88SE1475" gave only tarfan22. "QXP-1600eS" gave only nagi1999a.
- Intel Xeon D-1500 specification update PDF: 403. No Broadwell-DE C-state erratum was located.
- "Xeon D-1521 freeze C-state" search: the hits were a Proxmox VM-hang thread (5.15 regression, not C-state) and a Dell Optiplex C-state post. Neither is relevant to Xeon D.
- A TS-1685 `lspci -nn` dump posted by an owner: none found. Every 1b4b:1475 dump found is a QXP-1600eS card (subsystem 1baa:1852).

## Open questions

1. What is the **TS-1685 onboard 88SE1475's subsystem ID and class code**? (QXP-1600eS = 1baa:1852, class 0100.) Needs `lspci -nnvv -d 1b4b:` on the unit.
2. Does QNAP's **QTS 6.x / QuTS hero h6.0.0 GPL kernel drop** (kernel 6.6) include the ported mv14xx source, or at least the 6.6 tree, so a 6.6.129-qnap kernel can be rebuilt? It is ~800 MB; download via the GigeNet mirror and run `tar tz | grep -i mv14`.
3. Is the **mv14xx glue layer** portable to 6.8 (Ubuntu 24.04 GA) with bounded effort? The 76 errors are confined to 5 files; nagi1999a covers part of the 5.15 delta. Are the TrueNAS panics a porting bug or a hardware/firmware interaction?
4. Can the **QTS 6.1 6.6.129-qnap kernel + its mv14xx.ko** (vermagic-matched, CONFIG_MODULE_SIG unset in 5.10, 6.6 config not extracted) run Ubuntu 24.04 userland? Needs the 6.6 config (no IKCONFIG; check for /proc/config.gz or extract from the image).
5. QNAP GRUB `check_signatures=enforce`: is UEFI/BIOS boot from an M.2/USB device with Ubuntu's own GRUB possible on the TS-1685 (Del → BIOS, as on TS-1886XU)? That would avoid touching the DOM GRUB.
6. Why exactly `intel_idle.max_cstate=1` and `pcie_aspm=off` on TS-X85: is it a documented Broadwell-DE/88SE1475 interaction? Test idle stability on Ubuntu without them.
7. Does the TS-1685 actually use the **X557-AT2 PHY**, and which PHY NVM version does it carry? Check `ethtool -i` firmware-version against the SDV23A fix.
8. Ubuntu glibc build flag `--enable-kernel` for jammy/noble (upstream default 3.2.0, not confirmed for Ubuntu).

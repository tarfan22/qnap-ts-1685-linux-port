# QNAP TS-1685 — How the Machine Works

Project root: `/mnt/data/qnap-ts-1685/`
`firmware/` all 42 official builds (QTS + QuTS hero, 2023→2026) · `documents/` English manuals ·
`analysis/FIRMWARE.md` package/boot/trust internals · `analysis/notes/HARDWARE.md` component BOM ·
`analysis/extract/qts-5.2.11.3683/` fully unpacked 5.2.11.3683 · `gpl/` QNAP's QTS 5.2.3 kernel
source (split tarballs + extracted configs) · `analysis/qnap_pc1.py` the decryptor.

Analysis date 2026-12-03, offline, from the downloaded firmware and public sources; no unit was on
the LAN. Items marked *(inferred)* come from firmware/GPL evidence without board confirmation.

## 1. What the box is

A 2017 tower NAS built around a **soldered Intel Xeon D-1521 (4C) or D-1531 (6C) SoC**
(Broadwell-DE, 45 W, FCBGA-1667). The SoC carries its own PCH: 6 × SATA 6 Gb/s, 4 × USB 3.0,
8 PCIe 2.0 root ports, and the integrated **X552 2×10GBASE-T** MAC. The CPU exposes 24 PCIe 3.0
lanes, spent as: **x8 → Marvell 88SE1475 16-port SATA controller** *(inferred)* for the 12 × 3.5" +
4 × 2.5" hot-swap bays, and **x8 + x8 → two Gen3 slots** (slot 2 is a PCH Gen2 x4). The 6 M.2
2280/22110 **SATA** cache slots hang off the SoC's own AHCI controller. 4 DDR4-2133 DIMM slots
(64 GB UDIMM / 128 GB ECC RDIMM), 4 × 1GbE (igb, one chip per PCH root port), 1 × 512 MB USB DOM,
a mono LCD + IR remote + speaker, 3 × 92 mm rear fans and a 2 × 90 mm blower over the CPU/M.2
area, one internal 250 W or 550 W PSU. Mainboard code **QY380**, backplane **QY390**.

Everything a user touches — disks, fans, LEDs, buttons, temperatures, PSU-recovery, VPD (board
serial, MACs, model name) — is behind an **ITE IT8528 embedded controller** (EC firmware family
`UUEC`, image `QY38ED10.BIN`) with a **Lattice MachXO2 CPLD** beside it. The EC is what tells the
generic firmware *which* chassis it is in: `hal_app` reads the VPD, picks `model_QY380_QY390_10_11.conf`,
and from then on the whole system is data-driven from that file (which port is which bay, which
EC input is which fan, which LED bit is which slot).

## 2. Power-on to shell

```
SoC firmware (UEFI) ─► GRUB on DOM p1 (QNAP.EFI; GPG .sig on bzImage/initrd/grub.cfg when check_signatures=enforce)
   │  menu: DOM kernel X86 │ DOM kernel X86 backup │ Recovery Mode (grubenv knobs: isolcpus, intel_iommu, qnap_recovery_mode…)
   ▼
bzImage 5.10.60-qnap  +  initrd.boot (LZMA, two concatenated cpio archives)
   │  cmdline: console=ttyS0,115200n8 intel_iommu=on iommu=pt pcie_aspm=off ramoops@0x8000000 intel_idle.max_cstate=1
   ▼
/init: copy initramfs into a 400 MB tmpfs, switch_root → busybox init  ── the root FS now lives in RAM
   ▼
rcS → S20init_check: insmod QNAP/3rd-party drivers (mv14xx, mpt3sas, igb, ixgbe, hal_netlink, qm2-i2c…)
        hal_app --boot: assemble md9/md13 (user space; CONFIG_MD_AUTODETECT=n), page-compare+repair the
        kernel/boot files between DOM p2 and p3, then  cat rootfs2.bz | unlzma | tar -x -C /
   ▼
S30mountall: if rootfs_ext.tgz cksum changed → tar xzf rootfs_ext.tgz -O > /dev/md13  (re-image HDD system partition)
             mount md13 → /mnt/ext (apps), md9 → /mnt/HDA_ROOT (config), unpack qpkg.tar → built-in apps
   ▼
S31 hardware → S35 disks → S40/S45 network → S56 MariaDB → S57 QPKG/LDAP → S59 Qthttpd (8080)
   → S65 thttpd/wfm → S75/S82 stunnel (443→8080) → S98 init_nas → S99 apps/qcloud   (70 daemon_mgr services)
```

Three storage layers make the "operating system" possible:

| layer | where | what |
|---|---|---|
| boot DOM (512 MB USB) | p1 EFI+GRUB, p2 `QTS_BOOT_PART2`, p3 `QTS_BOOT_PART3`, p6 `nasconfig`, p7 GPU/extra QPKG | two identical copies of kernel + initrd + rootfs2 + rootfs_ext; GRUB falls back to the backup entry; `hal_app --boot` repairs bit flips by comparing p2/p3 page by page |
| HDD system partitions (RAID1 on every disk) | `md9` (config, ext4, → `/mnt/HDA_ROOT`), `md13` (ext image → `/mnt/ext`), `md<N>` swap | written by the firmware itself, opaque to the user; `md13` is **re-imaged from the DOM on every firmware change** |
| data | LVM `dm-thin-pool` thin volumes (Storage V2), `dm-tier` (Qtier), `dm-cache` (SSD cache), `qstorman`/`qsnapman*` | the shares, snapshots, LUNs (`vdd_control`) the user actually sees |

Because the root FS is RAM and `md13` is reflashed from the DOM, the firmware is effectively
**stateless**: the HDDs can be moved between units, and a firmware upgrade is "copy files to DOM
partitions, reboot, let `mountall` rebuild `md13`". User configuration is the only thing on disk
that matters (`md9` → `/etc/config/*.conf`, LDAP user DB, MariaDB app metadata).

## 3. The software stack

* **Service supervision**: `daemon_mgr` starts/stops ~70 daemons by name; `hal_daemon` is the
  hardware policy engine (fan curves per *region*: SYS fans follow system + disk temperature,
  CPU blowers follow CPU DTS + M.2 sensors; TFAN curves and 70/75/80 °C CPU limits in
  `hal_util_QY380_QY390_10_11.conf`); `qpkgd` installs/starts apps (`/mnt/ext/opt/<pkg>`).
* **Web**: `Qthttpd` (patched thttpd) + PHP-FPM serve the admin UI on 8080 from
  `/home/httpd/cgi-bin` (70 CGIs, `ajax_obj`), behind **stunnel** on 443 (factory cert until the
  user replaces it). Apache serves the user "Web Server" (80/8081) and WebDAV (5000/5001); a
  reverse-proxy tier (`S99reverse_proxy`, GQ on 8007) was added in 5.2.
* **Identity**: local users in `/etc/config/smbpasswd` and **slapd** (QTS keeps its user/group DB
  in LDAP), AD via Kerberos (`update_krb5_ticket`), sessions via `auth_*_session_ex`.
* **Files**: Samba (`samba4.tbz`), NFS (knfsd), AFP/netatalk, FTP, rsync, iSCSI (`lunportman`,
  `vdd_control`), Kubernetes/VM host bits (KVM modules, `vhost_*`), Hybrid Backup, snapshots.
* **Cloud**: `S99qcloud` (myQNAPcloud agent), `QcloudSSLCertificate`, `ddns`, `upnpd`.

## 4. How firmware updates and trust work

1. `.img` arrives (Live Update or upload). `/sbin/PC1 d QNAPNASVERSION4 img tgz sigfile` strips the
   1 MiB **PC1** obfuscation (fixed public key; the trailing digit is ignored) and lifts the
   detached **CMS** off the end of the package.
2. `cs_daemon`/`cs_qdaemon` verifies that CMS and every per-file `X.sign` — each is a
   **RSA-2048/SHA-256 signature over the SHA-1 of X** — against the trusted fingerprints in
   `nas_sign_fw.db` (signer `CN=fw, O=QNAP`, issuer `QNAP_CA`). Missing/invalid → update aborted
   (101/102/103). GRUB's own `.sig` files are **OpenPGP DSA/SHA-1**.
3. `update_img.sh` reflashes DOM p2 *and* p3 (mke2fs + copy + cksum), updates GRUB files when
   secure boot is supported, flashes the EC if `hal_app --get_ec_version` is older than the
   bundled image, and sets `update_fw_ok`.
4. Next boot `mountall` sees the new `rootfs_ext.tgz` cksum and rebuilds `md13`; the LED/buzzer
   choreography (`hal_app --status_led_set/--se_buzzer`) and the LCD (`lcdmond`/`sg16_mond`) tell
   the operator where it is.

## 5. What is strong, what is weak (facts)

* Strong: A/B boot partitions with page-level repair; RAM rootfs; RAID1 system partitions on
  every disk; signature enforcement on updates and QPKGs; per-model data-driven HAL.
* Weak: the PC1 layer is a 48-bit-state toy; signed digests are SHA-1; GRUB signatures are
  DSA/SHA-1; the kernel has **no module signing, lockdown or strict /dev/mem**; the
  `cs_daemon` check runs in user space from the same RAM rootfs it protects; `admin/admin` and a
  factory TLS key are the defaults. Integrity of the boot path therefore rests on
  `check_signatures=enforce` in the DOM's `grubenv` (not verified here) and on UEFI secure boot.

## 6. Open items (need a live unit or a board photo)

Marvell 88SE1475 and X552/X557 identities (`lspci -nn`), I210 vs I211, exact `mdadm` argv and
per-disk partition sizes, GRUB pubkey ring and default `check_signatures`, EC power-sequencing
role, PSU OEM, ECC-UDIMM support. Full list in `analysis/notes/HARDWARE.md` §"Unverified".

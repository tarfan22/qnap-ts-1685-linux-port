# QNAP TS-1685 — QTS Firmware Internals (TS-X85 5.2.11 build 3683)

Analysis target: `firmware/TS-X85_20261114-5.2.11.3683.zip` → `TS-X85_20261114-5.2.11.3683.img`
(202,361,533 bytes, md5 `f11262e80251e6c6e4ca30c6b1c3bc1d` per QNAP's catalog).
All 42 firmware builds in this archive (4.5.4.2374 from 2023-04 through 6.1.0.3678 beta) share the
format described here; every claim below is from the extracted tree under `analysis/extract/qts-5.2.11.3683/`
(`fw/` = package contents, `initrd/` = unpacked initramfs, `rootfs2/` = unpacked rootfs2 tar,
`kernel/vmlinux` = extracted kernel). Dates are as stamped in the files (built 2026-11-14).

## 1. Executive summary

* **Packaging.** The `.img` is *not* an encrypted image — it is a gzip'd tar whose **first 1 MiB** is
  obfuscated with the weak 1990s **PC1 stream cipher** (key `QNAPNASVERSION4`; the trailing digit is
  ignored because the key is 15 chars and odd-length keys drop the last byte, so `…VERSION4` and
  `…VERSION5` are the same key). A 74-byte plaintext footer `icpnas` closes the file with the model,
  version, build and encrypted length. Everything after the first MiB is plain tar.
* **Contents.** `bzImage` (Linux **5.10.60-qnap**), `initrd.boot` (LZMA cpio ×2), `rootfs2.bz`
  (LZMA GNU tar of `home/ lib/ usr/`), `rootfs_ext.tgz` (gzip of a **raw ext filesystem image** that
  becomes `/dev/md13`), `qpkg.tar` (95 MB of built-in apps), two **embedded-controller firmware
  images** (`Q05SE011.BIN`, `QY38ED10.BIN`, EC family `UUEC-V12.4`), updater scripts and
  `libssl/libcrypto` 3 for signature checks.
* **Boot.** UEFI/GRUB on a USB DOM (`EFI/BOOT/QNAP.EFI` or `BOOTX64.EFI`, menu *DOM kernel X86 /
  backup / Recovery Mode*), GRUB enforces GPG signatures on the kernel, initrd and `grub.cfg` when
  `check_signatures=enforce`. Kernel → tmpfs root → `hal_app --boot` pipes `rootfs2.bz` into `/`
  → `/dev/md13` (HDD RAID1 system partition) is **re-imaged from `rootfs_ext.tgz` on every firmware
  change** and mounted at `/mnt/ext` → 70 supervised daemons. The root filesystem lives in RAM.
* **Trust chain.** Every component carries a **PKCS#7/CMS signature (RSA-2048, SHA-256) whose signed
  content is the 20-byte SHA-1 of the file**, issued by `CN=fw, OU=NAS, O=QNAP` under `CN=QNAP_CA`
  (valid 2024-12-16 → 2027-12-16). `cs_daemon` verifies them against a trusted-fingerprint database;
  GRUB's own signatures are **OpenPGP DSA with SHA-1** (key id `7C197A072F19E41F`). A detached CMS
  over the whole decrypted package (`QNAP_FW_UPDATE_IMAGE_DIGITAL_SIGNATURE`) is extracted by `PC1`.
* **Hardware control plane.** `hal_app`/`hal_daemon` (+ `hal_netlink.ko`) expose ~450 CLI verbs
  (fans, temps, voltages, LEDs, buzzer, power state, secure erase, SED, NIC firmware, PoE, TBT…).
  For the TS-1685 the model file `model_QY380_QY390_10_11.conf` defines: **IT8528 Super-I/O +
  Lattice MachXO2 CPLD** behind an ITE **embedded controller** (EC) that owns VPD, LEDs, buttons,
  fan PWM; 22 disk objects (16-port drive controller at `B00:D01:F0` — Marvell 88SE1475, inferred,
  see `notes/HARDWARE.md` — plus 6 M.2 SATA on the SoC's own AHCI ports 5–0); 3 system + 2 CPU
  fans with 8-step PWM tables; 4 internal GbE ports; 3 physical PCIe slots (1 conf slot reserved
  for the onboard 2×10GBASE-T); 9 USB ports; 4 DIMM slots; voice alert. `Platform = X86_GRANTLEY`
  is QNAP's kernel-config bucket name: the box is a **Xeon D-1521/D-1531 SoC (Broadwell-DE, PCH
  on package)**, not an LGA2011-3 Xeon E5. See `notes/HARDWARE.md` for the component-level BOM.

## 2. Package layout (`fw/`)

| file | size | role |
|---|---|---|
| `bzImage` | 9,371,968 | Linux 5.10.60-qnap x86-64, gzip payload at 0x3BB1 → `kernel/vmlinux` (33.4 MB, stripped, no IKCONFIG) |
| `initrd.boot` | 30,913,512 | LZMA (alone) → 140 MB cpio = two archives: 130.8 MB base rootfs + 9.4 MB busybox-tool overlay (2,468 entries) |
| `rootfs2.bz` | 51,645,411 | LZMA → 192 MB GNU tar (old v7 + `@LongLink`): `home/httpd` (admin UI, 70 CGIs), `lib`, `usr` |
| `rootfs_ext.tgz` | 13,615,315 | gzip stream whose payload is a raw ext image written straight to `/dev/md13` |
| `qpkg.tar` | 95,016,960 | FileStation5, Samba, Python/Python3, mariadb5, ldap_server, ffmpeg, helpdesk, netmgr, QcloudSSLCertificate, LicenseCenter, QuLog, ResourceMonitor, … each with `.sign` |
| `Q05SE011.BIN` / `QY38ED10.BIN` | 128 KB / 64 KB | EC firmware images (`UUEC-V12.4`, models Q05S/QY38, versions E011/ED10) |
| `ec_force_boot` | 673,160 | i386 static ELF: forces EC into boot-loader mode |
| `update_img.sh` | 58 KB | the flash updater (1,564 lines; ARM/PPC/x86 branches) |
| `update_ec.sh` | 3.2 KB | EC updater (`hal_app --update_ec_fw`, `--get_ec_version`) |
| `*.cksum` | 74–85 B | `cksum(1)` CRC32+size with build path `/root/daily_build/52x_02/5.2.x/Model/TS-X85/build/<file>` |
| `*.sig` | 95 B | OpenPGP DSA/SHA-1 signature (GRUB) — only `bzImage`, `initrd.boot` |
| `*.sign` | 2,503 B | S/MIME `signed-data` CMS; embedded content = SHA-1 of the file |
| `check_variable.cfg` | 2,764 B | GRUB snippet: reads `grubenv` files `/grub/{uas,intel_iommu,cpu,sustain_sop}` and appends validated kernel args (`usb-storage.quirks`, `intel_iommu`, `nohz_full`, `isolcpus`, `irqaffinity`, `console=tty0`, `qnap_recovery_mode=1`); uses `load_env --skip-sig` only when signatures are not enforced |
| `libssl.so.3`, `libcrypto.so.3` | 0.7 / 4.7 MB | OpenSSL 3 shipped with the package for the verifier |
| `fw_info`, `fw_info.conf` | — | version 5.2.11, build 20261114, number 3683, Live-Update XML URL `download.qnap.com/Liveupdate/QTS5.2.11/qpkgcenter_%s.xml` |
| `IS_64BITS`, `IS_STORAGE_V2` | 0 B | marker files (64-bit userland; "storage v2" stack) |

Decrypted package tail: after the tar, a 2,503-byte CMS (`QNAP_FW_UPDATE_IMAGE_DIGITAL_SIGNATURE`)
sits immediately before the 74-byte footer; `PC1 d <key> img tgz sigfile` lifts it out.

## 3. Container format and obfuscation

```
offset 0            : PC1-encrypted first 1,048,576 bytes of the gzip stream
0x100000 …          : plain remainder of the gzip stream (tar), then the 2,503-byte CMS
len-74              : "icpnas" | u32 encrypted_len=1048576 | model[16]="TS-X85" | version[16]="5.2.11"
                      | date[16]="20261114" | build[16]="3683"
```
* All TS-X85 images from 2023 to 2026 begin with the same four bytes `F5 7B 47 03`, which is simply
  the keystream XORed over the gzip header `1F 8B 08 00` — unblob uses it as the format signature.
* PC1 is a byte-wise stream cipher with 16-bit LCG state (`0x4E35·x+1`, `0x15A·x`), a 256-entry
  key table and an accumulator that feeds back the *plaintext* byte — see `analysis/qnap_pc1.py`
  (pure Python, decrypts the 1 MiB prefix in 0.5 s; port verified byte-for-byte against the gzip
  header and the full tar extraction).
* The obfuscation has no security value: the key is a fixed public string and the cipher's state is
  48 bits. Its purpose is to defeat casual `binwalk`/`tar` extraction, nothing more.
* Integrity of the *download* is a plain md5 published in QNAP's catalog JSON; authenticity is the
  CMS chain in §4.

## 4. Trust and signing chain (verified on this build)

| layer | mechanism | evidence |
|---|---|---|
| whole package | CMS signed-data (RSA-2048/SHA-256) over the decrypted tar, signer `CN=fw,OU=NAS,O=QNAP`, issuer `CN=QNAP_CA` (`C=TW, ST=Taiwan, L=Taipei, security@qnap.com`), cert validity 2024-12-16 → 2027-12-16 | `openssl pkcs7 -print_certs` on `bzImage.sign`; trailing CMS in package |
| each component | `X.sign` = CMS whose **signed content is the 20-byte SHA-1 of X** — confirmed for `bzImage`, `initrd.boot`, `rootfs2.bz`, `qpkg.tar`, `check_variable.cfg`, and `bzImage.sig.sign` → SHA-1 of `bzImage.sig` | `openssl cms -verify -noverify` content compared with `sha1sum` — all MATCH |
| enforcement at update | `/etc/init.d/update.sh`: `PC1 d QNAPNASVERSION4 img tgz /tmp/cs_fw_signature.sign` → `cs_daemon`/`cs_qdaemon.verify_digital_signature` → exit codes 101 (no sig) / 102 (verify fail) / 103 (daemon missing); `cs_fw_verify.sh verify_fw_code_signing` re-verifies every file in `IMG_FILE_LIST` | `initrd/etc/init.d/update.sh` lines 34–37, 809–848; `cs_fw_verify.sh` |
| trust anchor | fingerprint databases `/etc/default_config/nas_sign_fw.db` and `nas_sign_qpkg.db`; QPKG installs verified by `cs_qpkg_verify.sh` / `cs_qdk_verify.sh` (reads a 100-byte `CS_DS.msg` tail and `CS_INSTALL.data` from the package) | `initrd/sbin/cs_qpkg_verify.sh` |
| boot-time | GRUB `.sig` = OpenPGP **pubkey algo 17 (DSA), digest algo 2 (SHA-1)**, issuer key `7C197A072F19E41F` (fpr `51EBF001D9E017D167FAE8F87C197A072F19E41F`), created 2026-11-13; applied to `bzImage`, `initrd.boot`, `grub.cfg`; `check_variable.cfg` is itself signed | `gpg --list-packets bzImage.sig` |
| secure boot | `hal_app --check_secure_boot_support` → if yes, updater refreshes `QNAP.EFI`/`BOOTX64.EFI` + `grub.cfg(.sig/.cksum)`; GRUB's GPG check is separate from UEFI secure boot | `update_img.sh` 1007–1073 |
| anti-rollback / model | footer model must match, `check_fw_qts_revision` rejects QTS on QuTS-hero-dedicated models (`fw_info.conf: QTS_Rev = QTS_ZFS`), `update_twice_prohibited` blocks re-update until reboot | `update.sh`, `update_img.sh` |

Security note: SHA-1 digests are the signed payload and DSA/SHA-1 OpenPGP signatures guard GRUB;
neither is collision-resistant by 2026 standards, so the chain relies on the RSA-2048 CMS layer and
on key custody. The PC1 layer and the md5 catalog digests add nothing.

## 5. Boot chain (x86, TS-1685 / TS-X85 family)

1. **Platform**: `/etc/platform.conf` → `Platform = X86_GRANTLEY` (a kernel-config bucket name
   shared with the Xeon D-1600 TS-886/TS-686; the TS-1685 itself is a Xeon D-1521/D-1531 SoC).
   Generic platform file says `DISK_DRV_TYPE = USB`, `MAX_DISK_NUM = 2`, but the TS-1685 model
   file overrides to **one 512 MB USB boot DOM** on the SoC xHCI `B00:D20:F0` port 3 — port 1
   is an internal USB hub (`Usb Port 3: IN_HUB_NS=1`), not a second DOM. The model name itself is
   read from the EC's VPD (`[System IO] VPD_MB = EC`, `VPD_BP = EC`; board codes QY380 / QY390).
2. **GRUB** (`QNAP.EFI`, menu *DOM kernel X86* / *DOM kernel X86 backup* / *Recovery Mode*,
   `grubenv` saved entry under `/boot/grub/default`) loads `bzImage` + `initrd.boot`, verifying
   `.sig` files when `check_signatures=enforce`; kernel cmdline is extended by
   `check_variable.cfg` (`q_chk_var` flag injected by `grub_patch.sh`).
3. **Kernel** 5.10.60-qnap (QNAP toolchain gcc 4.9.2/binutils 2.25/glibc 2.21), stock cpio initramfs
   loader. Built-in cmdline (identical in `vmlinux` and the GPL `kernel_cfg/TS-X85` config):
   `console=ttyS0,115200n8 consoleblank=0 intel_iommu=on iommu=pt pcie_aspm=off
   memmap=2M$0x8000000 ramoops.mem_address=0x8000000 ramoops.mem_size=0x200000
   ramoops.console_size=0x100000 intel_idle.max_cstate=1` — serial console at 115200, ramoops
   crash-log region, C-state pinned to 1. `CONFIG_MD_AUTODETECT` is **not** set, so `md9`/`md13`
   are assembled in user space by `hal_app --boot` (it references `/sbin/mdadm`, `/dev/md9`,
   `/dev/md9H`); the same step compares the kernel/boot files on DOM partitions 2 and 3 page by
   page and repairs a differing page from the other partition ("kernel(1) recovery from
   kernel(2)"), then verifies `rootfs2.bz`/`rootfs_ext.tgz`/`qpkg.tar` cksums in the background.
4. **initrd `/init`**: `mount tmpfs 400 MB /new_root` → `tar -cf - . | tar -xf - -C /new_root` →
   `switch_root /new_root /sbin/init` (busybox). Root filesystem = RAM from here on.
5. **`rcS`** (`/etc/inittab`) → `/etc/rcS_init.d/S20init_check` (`init_check.sh`, 2,200+ lines):
   loads QNAP modules from `/lib/modules/{misc,others,nvidia,KVM,VPN_LXC}`, then **`hal_app --boot`**
   which mounts boot partition 1 and runs `cat boot/rootfs2.bz | unlzma -c | tar -xf - -C /`
   (falls back to partition 2 if the cksum fails: `rootfs2(1) recovery from rootfs2(2)`).
6. **`S30mountall`**: mounts the DOM boot partitions at `/flashfs_tmp`; if `rootfs_ext.tgz` cksum is
   new → **`tar xzf rootfs_ext.tgz -O > /dev/md13`** (the HDD system partition is re-imaged from
   flash on every firmware change); unpacks `qpkg.tar` → `/mnt/HDA_ROOT/update_pkg` and installs
   built-in apps (`fw_qpkg -c`, `verify_build_in_tgz`); mounts `/dev/md13` → `/mnt/ext` (ext4,
   `data=ordered,barrier=1,nodelalloc` when "sm_v2"), `/dev/md9` → `/mnt/HDA_ROOT` (config).
7. **`S31init_hardware`** → `S35init_disk` (DOM p6 = `nasconfig` ext2 config partition, p7 = GPU
   drivers / extra QPKG; swap = `md<Disk Drive Number>`; `qwipe`, e2fsck) → `S40/S45` network →
   `S56` MariaDB → `S57init_qpkg` → `S59 Qthttpd` (admin UI) → `S65 thttpd` / `S66 wfm_thttpd` →
   `S75/S82 stunnel` (TLS) → `S98 init_nas` (shares, ACLs, LDAP, qpkg services) → `S99` app tier.
   `rcK.d` mirrors this for shutdown (plus `K85ec_fw_reset` after an EC update).

### DOM (boot disk) partition map, as used by the updater

| part | label / use | notes |
|---|---|---|
| 1 | EFI/boot | `EFI/BOOT/QNAP.EFI` or `BOOTX64.EFI`, `grub/grub.cfg` + `.sig` + `.cksum`, `grub/check_variable.cfg`(+.sig/.cksum), `grubenv` |
| 2 | `QTS_BOOT_PART2` (ext2, 1 KiB blocks, 128-byte inodes, `-m0`, `-E nodiscard`) | `/boot/{bzImage,initrd.boot,rootfs2.bz,rootfs_ext.tgz}` + cksums/sigs (A) |
| 3 | `QTS_BOOT_PART3` | identical copy (B) |
| 6 | `nasconfig` (ext2) | flash config (`DEV_NAS_CONFIG = ${BOOT_DEV}6`) |
| 7 | GPU drivers / `extra_qpkg.tar` | `update_extra_qpkg_tar`, `FLASH_GPU_DRIVERS=${BOOT_DEV}7` |

The updater `img_update()` reflashes **both** partitions with `mke2fs` and copies the files in
("copy files, then .cksum last", `DOM_CRC_check`), sets `/etc/config/update_fw_ok`, and leaves
`set_status_flag 1` for the next boot to detect the new firmware.

## 6. Runtime architecture

* **Root FS** = tmpfs assembled from initrd + rootfs2 (+ `qpkg.tar` overlay into `/mnt/ext/opt`
  and `/usr/local`). Nothing on the HDD is needed to reach a shell except `md13`/`md9`.
* **Persistent state**: `/dev/md9` (RAID1 across every disk, ext4) → `/mnt/HDA_ROOT`; `/etc/config`
  is populated from it (every `*.conf` seen under `initrd/etc/default_config/` is the factory
  default: `uLinux.conf`, `smb.conf`, `stunnel/*`, `apache*`, `php*`, `nas_sign_*.db`, `ups`, …).
* **Extended FS**: `/dev/md13` (RAID1 across disks) holds the **ext image from `rootfs_ext.tgz`**
  mounted at `/mnt/ext`; QPKGs live under `/mnt/ext/opt/<pkg>` and `/mnt/ext/usr/local`.
* **Storage stack**: kernel md RAID (levels 0/1/5/6/10/linear per `qcli_raid` usage), LVM with
  `dm-thin-pool` (thin volumes = "Storage V2"/`IS_STORAGE_V2`), `dm-tier-*` (Qtier) and `dm-cache`
  (SSD cache); `qstorman`/`qsnapman*` manage pools and snapshots; `vdd_control` drives iSCSI
  LUNs/virtual disks; `thin_check`, `lvmetad`, `multipathd` present. Per-disk partition sizes are
  produced by the RAID engine binaries and are *not* declared in this image (unverified here).
* **Web tier**: `Qthttpd` (QNAP's patched thttpd, `_thttpd_`) serves the admin UI on port **8080**
  (PHP via `php-fpm` sockets, 70 CGIs under `home/httpd/cgi-bin`, ajax endpoints);
  **stunnel** terminates TLS on **443 → 127.0.0.1:8080** with a factory certificate
  (`default_config/stunnel/stunnel.pem`, `backup.cert/key`); **Apache** serves the user "Web
  Server" on 80 / 8081 (SSL) and WebDAV on 5000/5001; `GQ` on 8007; inner proxy ports
  58080/48080+. `S99reverse_proxy` adds a reverse-proxy tier in 5.2.
* **Identity**: local users in `/etc/config/smbpasswd` + `slapd` (LDAP is the user backend on
  QTS 4+; `S57ldap`, `ldap_server.tgz`, `check_ldap`), AD via `krb5`/`update_krb5_ticket`,
  `authLogin.cgi` → `auth_add_session_ex`/`device_auth_*` session API. `check_admin_def_pw`
  nags if `admin` still has the factory password.
* **Supervised daemons** (`daemon_mgr`, 70 found): storage (`qstorman qsnapman* qsmartd hda_monitor
  hotswap vdd_control lvmetad multipathd`), fileservices (`smbd nmbd afpd cnid_metad nfs rsync
  utelnetd ftp`), web (`Qthttpd _thttpd_ stunnel`), infra (`hal_daemon gpiod picd hwmond qwatchdogd
  netwatchdog acpid mcelog qsyslogd qLogEngined qNoticeEngined qShield modagent`), network
  (`ntpd ntpdated avahi-daemon mDNSResponderPo upnpd upnpcd noip2 bcclient radiusd`), hardware
  extras (`lcdmond sg16_mond oledmond ptzd`), apps (`qpkgd qsyncmonitord`), HA/UPS (`upsd upsutil
  snmp-ups`), virtualisation (`KVM` modules, `vhost_*`, `zfs-fuse`).

## 7. Hardware control plane (HAL)

* **Processes**: `hal_daemon` (policy), `hal_app` (CLI/`qsh` RPC client), `hal_netlink.ko`
  (kernel channel), `hal_util`/`hal_tool`, `gpiod`, `picd` (legacy PIC), `hwmond`.
  Model files: `/etc/model.conf` → `model_QY380_QY390_10_11.conf` for **TS-1685** (the `_10_20`
  file is the **TES-1685-SAS** sibling with QES boot sectors 34/35 and an internal SAS HBA at
  `B00:D01:F0`); `hal_util_QY380_QY390_*.conf` matches by EC model string.
* **TS-1685 chassis facts from the model file**: 3 system fans (`FAN_1..3 = EC inputs I1..I3`,
  PWM levels 70…250 across 8 steps, heat sources SYS+DISK, monitors disks bitmap `0x7fff80`) and
  2 CPU fans (I7/I8, 50…250, heat sources CPU+DISK); 2 temperature sensors (`SYSTEM_TEMP_UNIT =
  EC`, `CPU_TEMP_UNIT = DTS:4`); SIO **IT8528**, CPLD **MachXO2** (JTAG bit-banged through SoC GPIO
  `B0:D31:F0` offsets 0xC bits 8–18); `CPLD`/EC own reset & USB-copy buttons, status
  green/red LEDs, locate LEDs, front-USB LED, PWM LED brightness, audio mute; **voice alert**
  supported; power recovery via EC; board serial + MACs from EC VPD; 4 internal GbE ports on
  SoC root ports `D28:F4–F7` (max 32 with cards; the 2×10GBASE-T sit on the reserved conf slot
  `D02:F2`); conf declares `MAX_PCIE_SLOT = 4` = 3 physical slots (Gen3 x8 full-height, Gen2 x4
  low-profile, Gen3 x8 low-profile, 150 mm limit on the outer two) + 1 reserved (`PCIE_SMBUS_ENABLE_FUNC
  = FUNC_X85`); 22 disk objects: 6 × M.2 SATA on SoC AHCI `B0:D31:F2` ports 5..0, then **Disk 1–12
  and SSD 1–4 on ports 7,6,5,4,3,2,1,0,8,9,10,11 / 12–15 of a 16-port controller at `B00:D01:F0`**
  (Marvell 88SE1475, inferred from `mv14xx.ko` + `CONFIG_QND_SAS_MV`; 6 Gb/s); 9 USB ports
  (3 external USB3, DOM on port 3); 4 DIMM slots (SPD 0x50–0x53, 2 channels, DDR4-2133);
  `EXT_BIT_1 = PSU,DUAL,RP` and `EXT_BIT_0 = MEM,ECC` are generic capability bits — the manual
  lists a **single internal 250 W or 550 W PSU (no redundancy)** for shipping SKUs; HBA/PCI
  option IDs `1fc9:4024 | 1fc9:4022` (unresolved).
* **Command surface** (from `hal_app` usage text, ~450 verbs): `--se_*` enclosures (buzzer, power
  state S0/S3/S5, JBOD component info, IR control), `--pd_*` disks (slot names, bus type, env
  temp, secure erase 0–3 modes, endurance estimate, SED locking ranges), `--se_sys_*` system
  (temps per region, NIC temps, voltages, fan rpm/pwm/mode/LED, power recovery, quick
  reboot/poweroff, CPU-heating check, EuP, case open, power supplies, buttons, LEDs, buzzer),
  `--nic_*` (count/info/WOL/SR-IOV PF-VF, port modes, MPS tuning, **NIC firmware update**),
  `--tpu_*`/`--tbt_*`/`--qxg_*`/`--hailo_*`/`--qai_*`/`--poe_*` accelerators, `--fc_*` Fibre
  Channel, `--qos_*` device QoS, `--check_*` capability probes, `--get_boot_pd*`,
  `--se_sys_set_isolcpus*` (CPU isolation via grubenv).
* **EC firmware**: images tagged `UUEC-V12.4`; `update_ec.sh` parses `hal_app --get_ec_version`
  (`<model4><cmdset1><ver2>`, e.g. `QY38ED10`), compares against `TS_EC_MODEL_LIST=QY38,Q05S` /
  `TS_EC_VER_LIST=ED10,E011` and flashes via `hal_app --update_ec_fw file=…`; on success it
  installs `/etc/rcK.d/K85ec_fw_reset` (runs `ec_force_boot` + `hal_app --reset_ec_fw` at
  shutdown) and raises notification `A049/M47`.
* **Other firmware tooling in `/sbin`**: `eeupdate64e`/`eeupdate64e_e810` (Intel NIC NVM),
  `sas_updater`, `JMFwUpdate` (JMicron), `nv_kernel_drv.sh`/`mustang100_kernel_drv.sh`/
  `mustang200_host.sh` (GPU kernel drivers: NVIDIA + "Mustang" V100/200 modules from p7),
  `adv_net_drv.sh` (out-of-tree NIC drivers), `qat_setup.sh` (Intel QuickAssist), `sriov_setup.sh`.
* **Shipped kernel drivers** (`/lib/modules/5.10.60-qnap/misc`, 320 modules): storage
  `mpt3sas 33.00.00.00`, `libsas`, `scsi_transport_sas`, `raid_class`, `qla2xxx`, `tcm_qla2xxx`,
  `dm-thin-pool`, `dm-cache(-smq)`, `dm-tier-*`, `dm-bio-prison`, `dm-persistent-data`;
  networking `igb igc e1000e ixgbe ixgb i40e bnxt_en bnxt_re be2net tg3 atlantic mlx4/5 r8125
  tn40xx virtio_net bonding 8021q`; virtualisation `kvm(-intel/-amd) vhost_*`; QNAP
  `hal_netlink.ko`, `qm2-i2c.ko`, `qat_*` (+ `qat_895xcc.bin`, `qat_c62x*.ko`), `x86_pkg_temp_thermal`,
  `ufsd.ko` (Paragon), `exfat.ko`; `nvidia/`, `KVM/`, `VPN_LXC/`, `acccards/vpu.bin`.
  `ahci`, `nvme`, `usb-storage`, `xhci` are built into the kernel (absent from `misc`).

## 8. Update flows

| flow | path |
|---|---|
| Manual (web UI / SSH) | `.img` stored under `/mnt/HDA_ROOT/update` → `/etc/init.d/update.sh` → `PC1 d …` (decrypt + extract package CMS) → `cs_daemon` verify → `update_img.sh` (model/revision checks, `check_tune_config_partition`, `backup_tarball`, `size_check`, `check_sum`, flash DOM A/B, EC update, `fix_config`, `change_pm_cmd`) → reboot → `S30mountall` re-images `md13` from flash → `/etc/config/update_fw_ok` |
| Live Update | `live_update`/`auto_update`/`check_new_firmware` + `QPKG CENTER XML` from `fw_info.conf` |
| New updater (5.2) | `rootfs2/usr/share/updater/update-program/qts/{update,hal_app}` + `update_func` (symlinks `/usr/share/updater/PC1 → /sbin/PC1`) — same PC1/CMS scheme |
| EC | `update_ec.sh` (see §7) |
| NIC / HBA / expander | `hal_app --nic_fw_update`, `eeupdate64e`, `sas_updater`, `JMFwUpdate` |
| Recovery | GRUB *Recovery Mode* (`qnap_recovery_mode=1` via `sustain_sop` grubenv), `BOOT_RECOVERY_MODE`, `shutdown_check.sh` re-verifies `boot/rootfs2.bz` + `rootfs_ext.tgz` cksums on both DOM partitions |

## 9. Security-relevant observations (facts, no judgement)

1. Firmware confidentiality = PC1 with a fixed public key; the 1 MiB cap leaves 99 % of the
   package in the clear.
2. Signed digests are SHA-1 (CMS content) and GRUB signatures are DSA/SHA-1 (OpenPGP).
3. Signature enforcement depends on `cs_daemon`/`cs_qdaemon` and `/etc/init.d/cs_fw_verify.sh`
   existing on the running system (exit 103 otherwise) — a modified rootfs in RAM can bypass it;
   the initrd itself is only protected by GRUB's GPG check when `check_signatures=enforce`.
4. Factory TLS material ships in the image (`default_config/stunnel/stunnel.pem`, `backup.key`);
   `check_admin_def_pw` exists because `admin/admin` is the default.
5. Telnet/SSH ship as `utelnetd`/`sshd` daemons, disabled by default in `uLinux.conf`.
6. `qnap_recovery_mode`, `isolcpus`, `intel_iommu` etc. are toggled through unsigned-by-default
   grubenv files unless `check_signatures=enforce` (then `--skip-sig` is dropped).
7. Kernel hardening per the GPL `TS-X85` config: `CONFIG_MODULE_SIG`, `CONFIG_SECURITY_LOCKDOWN_LSM`,
   `CONFIG_STRICT_DEVMEM` are all **not set** (stack protector strong, strict kernel RWX, kexec
   enabled) — there is no kernel-level module signature enforcement; "code signing" on QTS is
   the user-space `cs_daemon` file check only.

## 10. Tooling produced

* `analysis/qnap_pc1.py` — decryptor (`python3 qnap_pc1.py <img> <out.tgz>`); validates the
  `icpnas` footer, decrypts the prefix, strips the footer.
* Extraction recipe (no binwalk needed): `unzip` → `qnap_pc1.py` → `tar xzf` →
  `python3 -c "import lzma;open('initrd.boot.cpio','wb').write(lzma.open('initrd.boot').read())"`
  → `cpio -idm` (twice for the concatenated archive) → same LZMA step for `rootfs2.bz` then
  `tar xf`; kernel: gzip payload at offset 15281 of `bzImage` → `vmlinux`.
* `firmware/release-notes.md` and `MANIFEST.md` at the project root cover the 42 archived builds.

## 11. Not established from this image (open items)

* Exact per-disk partition table (sizes of the md9/md13/swap/data partitions) — generated by the
  RAID engine at init, not declared in scripts; and the exact `mdadm` argv `hal_app --boot` uses.
* GRUB binary and its GPG public key ring (live on the DOM's EFI partition, not in the image).
* Whether `check_signatures` is `enforce` by default on this model (set by the DOM's `grubenv`).
* QuTS hero build layout (separate `QuTShero/TS-X55` package, not analysed here).

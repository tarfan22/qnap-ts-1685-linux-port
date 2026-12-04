---
title: "L1 — Boot and firmware gates (QNAP TS-1685 → Ubuntu)"
lane: L1
run: qnap-ts-1685-ubuntu-port-2026-12-03
created: 2026-12-03
status: evidence-only (no feasibility verdict)
type: research-branch
---

# L1 — Boot and firmware gates

Scope: UEFI Secure Boot and firmware boot menu, DOM GRUB / `check_signatures`, DOM removal and
replacement, published non-QNAP-OS boots on QNAP x86, kexec/chainload from QTS.
Evidence tiers: **primary** (QNAP docs, QNAP-published images, the firmware), **secondary** (blog or
repo with steps), **tertiary** (forum/Reddit). "Inferred" marks my reasoning, not a source.

> **Headline conflict with the project brief.** The brief assumes "UEFI, GRUB .sig files,
> `check_signatures` default unknown, menu DOM kernel X86 / backup / Recovery Mode". QNAP's own
> TS-1685 DOM recovery image (`F_TS-X85_20170210-1.3.0_512M.img`, downloaded and dissected for
> this lane, see experiments/recovery-image-ts-x85/) has an **MBR** DOM booted by **legacy BIOS
> GRUB 1.98 (i386-pc)**, no EFI system partition, no GRUB signature modules, no `.sig` files and
> **no 'Recovery Mode' entry**. The 'Recovery Mode' tag and `check_signatures` handling come from
> generic QTS 5.2 scripts (`grub_patch.sh`, `check_variable.cfg`) shared by all x86 models. What
> sits on a 2026 field unit's DOM partition 1 has not been observed; see Open questions.

## 1. UEFI Secure Boot and firmware boot menu

### Secure Boot
- QTS 5.2.11 decides "secure boot support" purely from a capability bit in `/etc/model.conf`:
  `se_sys_secure_boot_support` in `libuLinux_hal.so` calls `Ini_Conf_Get_Field_Int("/etc/model.conf",
  "System Enclosure", "CAP_EXT", …)` and returns yes only if bit `0x80000` is set (disassembly of
  `initrd/lib/libuLinux_hal.so` @0x1890df; strings at 0x2ca2b0/0x2ca29f/0x2cac12). — local:
  `/mnt/data/qnap-ts-1685/analysis/extract/qts-5.2.11.3683/initrd/lib/libuLinux_hal.so` —
  `and $0x80000,%eax` … `lea 0x141ae5(%rip),%rdx # 'CAP_EXT'` … `'System Enclosure'` … `'/etc/model.conf'`
- The TS-1685 model file has **no `CAP_EXT` key** in its `[System Enclosure]` section (only
  `CAP=0x1414db1c`); no TS-X85 model file in the 5.2.11 initrd carries `CAP_EXT`. **Inferred:**
  `hal_app --check_secure_boot_support` does not answer `yes` on a TS-1685. — local:
  `initrd/etc/model_QY380_QY390_10_11.conf` — "MODEL = TS-1685\nCAP=0x1414db1c"
- The TS-X85 5.2.11 firmware package ships **no `QNAP.EFI` and no `grub.cfg`**; the updater only
  copies those "if secureboot = yes", otherwise it runs the branch that echoes "Update GRUB without
  secureboot..." and only refreshes `check_variable.cfg`. — local: `fw/` listing and
  `initrd/etc/init.d/update_img.sh` lines 1007–1073 — `echo "Update GRUB without secureboot..."`
- `grub_patch.sh` refuses to run when Secure Boot support is reported. — local:
  `initrd/etc/init.d/grub_patch.sh` l.224–226 — `[[ "x${secureboot}" = "xyes" ]] && LOG_ERR "Should not patch grub.cfg with secure boot enable." && exit $RETURN_ERROR`
- QNAP's first productised Secure Boot (QuTS hero h6.0, 2025–26) is limited to one model; the
  h6.0 beta's applicable-model list includes TS-h886/TS-h1886XU but the Secure Boot line names only
  the TVS-AIh1688ATX. — https://qnap.com/en/release-notes/quts_hero/h6.0.0.3324/20251125 —
  "Added support for Secure Boot to strengthen system protection. This feature ensures that your NAS only runs trusted and signed firmware during the boot process, preventing loading unauthorized or malicious code.Currently this feature is supported on TVS-AIh1688ATX."
- Same statement on the h6.0 product page. — https://qnap.com/en-us/operating-system/quts-hero/6.0.0 —
  "Currently supported only on the TVS-AIh1688ATX, with more new NAS models to be added in the future."
- The QNAP-published TS-1685 DOM image boots via an MBR GRUB (legacy BIOS/CSM). **Inferred:** UEFI
  Secure Boot cannot be gating the stock boot path, because Secure Boot only applies to UEFI-loaded
  images. — local: experiments/recovery-image-ts-x85/README.txt — "Disklabel type: dos" and MBR
  strings "GRUB … Geom … Hard Disk … Read … Error"
- An owner of a TS-473A (Ryzen V1500B, UEFI) notes no Secure Boot was available even after a BIOS
  update (other platform; shows QNAP UEFI builds without Secure Boot exist). —
  https://blog.pcfe.net/hugo/posts/2023-03-12-qnap-ts-473a-firmware-updates — "Still no SecureBoot"

### Firmware setup / boot menu: keys and console
- TS-1685 has **no HDMI/VGA**; the rear panel has a "Console port" (item 12). — local
  `documents/TS-1685-QNAP_Turbo_NAS_Hardware_Manual_EN_FINAL_20180328.pdf` p.12 — "12 Console port"
- QNAP's official procedure for 3.5 mm console-port models: serial at 115200 plus a **USB keyboard
  plugged into the NAS**; BIOS banner appears on the serial line; Ctrl+F1 for advanced settings. —
  https://www.qnap.com/en/how-to/faq/article/how-do-i-enter-bios-and-console-with-3-5mm-console-port —
  "D-SUB 9P female to 3.5mm stereo plug cable" … "**Speed** : 115200" … "Connect USB keyboard to the NAS" … "The BIOS Date and Version should be displayed. This shows the BIOS can startup correctly." … "Press Ctrl+F1 on the external USB keyboard to enter Advanced BIOS settings."
- QNAP's console-port BIOS-update FAQ uses **F7 → boot options → "UEFI: Built-in EFI Shell"**, i.e.
  the firmware has a one-time boot menu and an EFI shell reachable over the console port. —
  https://www.qnap.com/en/how-to/faq/article/how-to-update-nas-bios-through-the-console-port —
  "Repeatedly press F7 in quick succession until the boot options screen appears." … "Select UEFI: Built-in EFI Shell with the up or down arrow key and then press ENTER."
- **TS-1685 is explicitly in QNAP's "NAS Recovery Guide for x86-based NAS"**, which boots a
  third-party Linux (Clonezilla) from USB: Del → Boot tab → Boot Option #1 = USB stick; QNAP pairs
  TS-1685 with the **serial-console Clonezilla ISO** and image `F_TS-X85_20170210-1.3.0_512M.img`
  (table read via browser DOM). — https://qnap.com/en/how-to/faq/article/nas-recovery-guide-for-x86-based-nas —
  "Press the **delete** key to enter the BIOS page when the **enter setup** prompt appears on the monitor connected to the NAS." … "Under **Boot Option Priorities** > **Boot Option #1** , specify your USB flash drive." … "Do not select **USB DISK MODULE** ." … "If your monitor is connected to the NAS via a com port, then select **Clonezilla Live (Serial Console)** ." ; table row: "TS-1685, TES-1885U, TES-3085U … clonezilla-live-2.5.0-25-amd64_console.iso"
- Same guide: the DOM on "all other models" (incl. TS-1685) appears as `/dev/sdb`, 492 MB, and is
  rewritten with `cp dom.img /dev/sdb`. — same URL — "All other models: 492 MB" … "cp dom.img /dev/sdb"
- QNAP Community (TVS-h674, QNAP staff reply): with a **graphics card inserted the BIOS output goes
  to the card**; Ctrl+F1 must be pressed during startup for advanced mode. —
  https://community.qnap.com/t/tvs-h674-cannot-enable-advanced-bios-mode/2430 — "we checked and found that when a graphics card is inserted, the BIOS defaults to displaying on the external monitor." ; "The key is do do CTRL-F1 during startup to enter the BIOS into advanced mode."
- Counter-report on a TS-1685 with an added GPU: owner could not reach BIOS (2018, before the
  console-port FAQ existed). — https://community.spiceworks.com/t/help-with-accessing-bios-on-nas-with-only-small-round-console-port/681635 —
  "the QNAP TS-1685 (and x77 series possibly) has no VGA or HDMI connections" … "Neither amd or Nvidia cards, passed through the vm or not, doesn’t matter; I still cannot reach the qnap mobo bios."
- Serial pin mapping measured on a TS-673 3.5 mm jack; F2/DEL enters setup over serial; boot device
  chosen in "Save & Exit". — https://open-desk.org/posts/linux-on-qnap-ts-673/ — "the shield (the bottom connector) is connected to ground, the ring (the middle connector) is RX (as seen from the NAS) and the tip (the top connector) is TX" … "The levels are typical RS232 levels and the connection settings are 115200-8-N-1." … "the USB stick can be selected for booting in the “Save & Exit” section of the BIOS menu."
- QNAP kernel builds for TS-X85 hard-code the serial console. — local `FIRMWARE.md` §5 —
  "console=ttyS0,115200n8 consoleblank=0 intel_iommu=on iommu=pt pcie_aspm=off"
- Keys reported across models: Del/F2 (setup), F7 (boot menu, UEFI-era), F11 (boot menu, legacy
  guide), Ctrl+F1 (advanced). — https://qnap.com/en/how-to/faq/article/nas-recovery-guide-for-legacy-x86-based-nas — "press the F11 key repeatedly until the NAS displays the BIOS menu." ; https://github.com/vanschelven/qnap-x53 — "On the beep, press F2/Del to get into the BIOS"
- Warning: disabling USB support in BIOS can make the DOM and keyboard disappear (brick-class). —
  https://forum.qnap.net.pl/temat/jak-flashowa%C4%87-bios-po-wy%C5%82%C4%85czeniu-obs%C5%82ugi-usb-na-kt%C3%B3rym-pracuje-dom-disk-on-module.16489 — "if the user enters BIOS and disables USB SUPPORT, the system may not be able bootup NAS from USB DOM and USB keyboard is not working as well." ; https://forum.qnap.com/viewtopic.php?start=120&t=157459 — "NEVER disable USB3 in the BIOS. This will basically brick your QNAP."
- Internal-bay boot limits reported on other QNAP x86 boxes (relevant to where an Ubuntu ESP can
  live): only some SATA ports are boot-visible / bays refuse to boot. —
  https://forums.servethehome.com/index.php?threads%2Finstall-proxmox-ve-7-8-on-qnap-intel-x86-4-bay-nas-box-additional-notes.42911%2F — "Only the UEFI partitions on the drives of the P0 and P1 slots in these SATA slots are able to be found by the QNAP BIOS" ; https://www.forum-nas.fr/threads/tuto-installer-proxmox-sur-un-qnap-sans-sortie-video.22215 (TS-h973AX) — "Parce que le bios ne le permet pas, bizarrement les disque bootable sont bien détecté dans le bios, mais lorsque l'on sort du bios on a un message de ce type" (= bays detected in BIOS but won't boot)

## 2. DOM GRUB, `check_signatures`, file swaps, Recovery Mode

- **QNAP's TS-1685 DOM image grub.cfg (verbatim excerpt)** — two entries only, no signatures, no
  Recovery Mode; GRUB is `1.98+20100804-5ubuntu3` (i386-pc). — local
  experiments/recovery-image-ts-x85/grub.cfg (from https://download.qnap.com/Storage/tsd/fullimage/F_TS-X85_20170210-1.3.0_512M.img, sha256 f20135fd…843c) —
  "menuentry 'DOM kernel X86' --class ubuntu --class gnu-linux --class gnu --class os {\n\tinsmod ext2\n\tset root='(hd0,2)'\n\tlinux\t/boot/bzImage root=/dev/ram0 rw\n\tinitrd\t/boot/initrd.boot\n}" ; "menuentry 'DOM kernel X86 backup' … set root='(hd0,3)'"
- Same image: `grub.cfg~` differs only by `console=ttyS0,115200n8`; header sets `timeout=10` and
  sources `$prefix/custom.cfg` if present (41_custom). — local grub.cfg — "if [ -f  $prefix/custom.cfg ]; then\n  source $prefix/custom.cfg;\nfi"
- Same image: partition table is MBR (p1 2.1 MB ext2 = GRUB, p2/p3 236.6 MB ext2 boot A/B, p5/p6
  8 MB ext2), GRUB module list has **no `verify`, `pgp` or `gcry_dsa`** module, and p2 `/boot` holds
  bzImage/initrd.boot/rootfs2.bz/rootfs_ext.tgz/qpkg.tar + `.cksum` only (no `.sig`). — local
  experiments/recovery-image-ts-x85/README.txt — "Disklabel type: dos" … "grep verify/pgp/gcry_dsa in p1 moddep.lst\n0"
- GRUB's signature enforcement is a core.img feature driven by `check_signatures=enforce` (GNU
  manual, for orientation; GRUB 1.98 above has no such module). — https://gnu.org/software/grub/manual/grub/html_node/Using-digital-signatures.html — "GRUB’s core.img can optionally provide enforcement that all files subsequently read from disk are covered by a valid digital signature."
- Current QTS (5.2.11) GRUB-side logic only *reads* `check_signatures`; it never sets it. —
  local `fw/check_variable.cfg` — "if [ \"$check_signatures\" = \"enforce\" ]; then\n    set skip_sig=\"--skip-sig\""
- **Inferred conflict:** `grub_patch.sh` expects `$BOOT_PART_MP/grub/grub.cfg` (update-grub layout
  with a 'Recovery Mode' entry); the TS-1685 factory DOM keeps `grub.cfg` at the root of p1
  (prefix `(,msdos1)/`). If p1 was never re-imaged, `grub_patch.sh` would exit at
  `"grub.cfg not exist."` and the updater's `mkdir -p …/grub; cp check_variable.cfg*` lands in a
  directory GRUB 1.98 never sources. — local `grub_patch.sh` l.236–237; `update_img.sh` l.1053–1061
- Owner-published replacement of DOM kernel/initrd + grub.cfg edit (TS-453Be, UEFI, 2019): put
  Ubuntu's vmlinuz/initrd into p2 as `bzImage`/`initrd.boot`, edit the 'DOM kernel X86' entry. —
  https://github.com/guedou/TS-453Be/blob/master/doc/installation.md — "copy the current Ubuntu kernel and initrd files … to `/boot/qnap/boot/bzImage` and `/boot/qnap/boot/initrd.boot`" … "linux /boot/bzImage root=UUID=17aef8e9-2807-1980-af39-6ac544fcb3af ro" ; also lists alternatives "on the disks, and chainload Ubuntu grub from the DOM grub" and "Unfortunately, it is not possible to permanently boot the NAS from an USB drive to change nothing."
- Owner-published ESP swap (TS-453Be): firmware loads `qnap.efi`; renaming distro GRUB's
  `bootx64.efi` to `qnap.efi` on the DOM ESP boots the new OS. —
  https://github.com/guedou/TS-453Be/issues/5 — "you have to rename the new grub bootloader file /boot/efi/EFI/boot/bootx64.efi on the emmc to qnap.efi.\nThen the NAS starts the new OS regularly with the current grub and nothing has to be copied over."
- QuTScloud DOM image (same MBR disk id `0xb66e61e9` as the TS-X85 image): GRUB 1.99 in a ~2 MB
  p1; author replaced it with GRUB 2.04/SYSLINUX; shows the stock **Recovery Mode** entry =
  same kernel + `qnap_recovery_mode=1`. — https://jxcn.org/2022/03/qnap-official-upgrade/ —
  English translation of the source: "The image downloaded from the official address has GRUB 1.99 as its boot loader, located on /dev/sda1; the partition is about 2 MB."; the source also shows this GRUB entry: `menuentry 'Recovery Mode' … linux /boot/bzImage root=/dev/ram0 rw qnap_recovery_mode=1`.

- Recovery Mode behaviour in QTS 5.2.11 initrd: triggered by `qnap_recovery_mode=1` on the cmdline
  or a `.boot.qnap_recovery_mode` flag on the flash config partition; it hides `mdadm` while the HDD
  system root is probed (so md9/md13 are not assembled), then restores it. — local
  `initrd/etc/init.d/init_check.sh` l.730–758, 1583–1591, 2695–2696 — `cat /proc/cmdline | grep "qnap_recovery_mode=1"` … `mv /sbin/mdadm /sbin/mdadm.ori` … `qnap_recovery_mode=1`
- `qnap_recovery` is toggled through the `sustain_sop` grubenv file. — local `fw/check_variable.cfg` —
  "load_env --file /grub/sustain_sop ${skip_sig} console_redirect uas_disable intel_idle_disable qnap_recovery" ; "set qnap_cmdline=\"${qnap_cmdline} qnap_recovery_mode=1\""
- `console_redirect=yes` in that grubenv adds `console=tty0` (VGA) — relevant if a PCIe GPU is used. —
  same file — "set qnap_cmdline=\"${qnap_cmdline} console=tty0\""
- Whole-DOM overwrite with a foreign loader has been done on a QNAP x86 (TS-269 Pro, XPEnology,
  2014). — https://xpenology.com/forum/topic/2816-booting-from-flash-dom/ — "I used the 'dd' command to overwrite the DOM image with the XPEnology Boot Image and it boots to the GRUB menu" … "I decided to try it again and its booting perfectly now"
- DOM repartitioned and reused as Linux boot disk (TS-559 Pro+, legacy). — https://eldon.me/install-arch-linux-on-qnap-nas/ — "/dev/sdg is the internal USB-attached flash storage, as seen by the **QTS_BOOT_PART[23]** label." … "parted --align optimal --script -- /dev/sdg mklabel msdos mkpart primary 2048s 100% set 1 boot on"
- DOM reflashed with Alpine (TS-870U, 2026) after dumping it; same p1 GRUB / p2 / p3 / p5 / p6
  layout described. — https://willifix.net/blog/install-alpine-linux-on-a-qnap-ts-870u — "Partition 1: GRUB bootloader files and modules. This is where the boot process begins." … "Now we're ready to remove the CD from the VM to see if the DOM boots Alpine. It looks good for me"
- Kernel-side hardening that would gate swapped kernels is absent on TS-X85. — local `FIRMWARE.md`
  §9.7 — "`CONFIG_MODULE_SIG`, `CONFIG_SECURITY_LOCKDOWN_LSM`, `CONFIG_STRICT_DEVMEM` are all **not set**"

## 3. DOM removed, connector, replacements

- TS-1685 HAL declares **one** boot disk on SoC xHCI B00:D20:F0 port 3. — local
  `initrd/etc/model_QY380_QY390_10_11.conf` — "[Boot Enclosure]\nVENDOR = QNAP\nMODEL = BOOT\nMAX_DISK_NUM = 1\nDISK_DRV_TYPE = USB\n[Boot Disk 1]\nDEV_BUS = B00:D20:F0\nDEV_PORT_NS = 3"
- Hardware manual: "Flash memory 512 MB (USB DOM)". — local hardware manual p.9 — "Flash memory                                   512 MB (USB DOM)"
- QNAP DOM part spec as reported by an owner (TS-470 Pro / others): Apacer SLC eUSB, 2×5 header,
  2.54 mm, horizontal; often glued. — https://www.truenas.com/community/threads/adventures-in-truenas-scale-on-qnap-hardware.95372/page-2 — "The QNAP 470 Pro has an Apacer 512 MB SLC eUSB DOM. Specs are typically 5v, 2x5 pin header, 2.54 mm pitch, horizontal (90D STD)" … "apply a heat gun to the non-conductive white staking compound and pinch the plastic stand off tabs."
- Same owner replaced 512 MB DOMs with 16 GB SLC eUSB DOMs as TrueNAS boot pools (TS-253A/TS-453A). —
  https://www.truenas.com/community/threads/adventures-in-truenas-scale-on-qnap-hardware.95372/ — "I ultimately ended up replacing the OEM 512MB eUSB DOMs with 16GB SLC eUSB DOMs for the boot-pool."
- A 9-pin (USB-header) DOM used on a 9-bay QNAP for TrueNAS. — https://reddit.com/r/qnap/comments/10bppgf/replacing_dom_to_install_truenas_scale_sanity — "By the way you can totally use 9-pin DOMs on QNAP. I did that once to play with TNAS on my 9 drive QNAP model and it worked perfectly fine." ; "I used a 32GB DOM for my TrueNAS install."
- DOM header = standard USB 2.0 pin header per a German QNAP-club guide; USB stick on a header
  adapter replaces a dead DOM; removing the DOM also stops some models resetting boot order. —
  https://forum.qnapclub.de/blog/entry/618-defekten-dom-durch-einen-usb-stick-ersetzen — "Meines Wissens verwendet QNAP hier die Standardbelegung von USB2" ; "Manche Geräte stellen die Bootorder nach einem Neustart oder wenn das Gerät von der Spannung getrennt war wieder auf den Standard, also den DOM zurück." ; "Durch das Entfernen des DOM wird dies abgewendet"
- **With the DOM removed the firmware picks the first bootable USB device** (TS-h973AX report). —
  https://www.forum-nas.fr/threads/tuto-installer-proxmox-sur-un-qnap-sans-sortie-video.22215 — "En retirant le DOM du NAS le Qnap va automatiquement choisir le 1er périphérique USB bootable, en l'occurence notre SSD avec Proxmox dessus." (front port not bootable: "Le port en Facade ne permet pas de booter")
- r/unRAID thread on the TS-1685 specifically: a reply says pulling the DOM made the box boot USB
  with no BIOS change (the replier's models are not stated). — https://www.reddit.com/r/unRAID/comments/181889m/guidance_needed_installing_unraid_on_qnap_ts1685/ — "You can open the QNAP and disconnect the DOM, both of mine booted off USB without any changes to the BIOS."
- QNAP sells/replaces DOMs only via support/RMA (no public SKU found); community advice. —
  https://forum.qnap.com/viewtopic.php?t=113460 — "They can probably \" _sell_ \" you a replacement DoM, with the QNAP TS-469L DoM image already pre-installed on it."
- QNAP describes A/B DOM partitions as "Dual boot OS protection". — https://www.qnap.com/en/how-to/faq/article/what-is-the-dual-boot-os-protection-on-nas-device — "Some of the NAS models have 2 boot partitions in the flash memory, it is used as a fail over function during the boot process"
- Note: TS-1685 is single-DOM per its HAL file; the `[Boot Disk 2]` port 1 in the generic
  `model.conf` stub is the internal hub, not a second DOM (local `FIRMWARE.md` §5). No published
  photo/pinout of the TS-1685 DOM socket itself was found.

## 4. Published boots of a non-QNAP OS on QNAP x86 — how it was done

| Model (CPU) | OS | Boot method | Source |
|---|---|---|---|
| **TS-1685 (Xeon D)** | unRAID, TrueNAS CORE | booted from USB stick; only first 6 drives visible | r/unRAID 159ndwy |
| TS-1685 | QNAP Clonezilla (Debian-based) | Del → Boot Option #1 USB; serial-console ISO | QNAP x86 recovery guide |
| TS-h973AX (V1500B, no video) | Proxmox VE | installed on SSD in another PC, moved to rear USB; DOM removed; serial console | forum-nas.fr 22215 |
| TS-473A (V1500B, no video) | TrueNAS SCALE | 4-pin internal UART, BIOS menu on serial, installer serial mode | r/qnap 11lfqgn |
| TS-673 (V1500B) | Arch | 3.5 mm serial, F2/DEL, Save & Exit boot override, `console=ttyS0,115200n8` | open-desk.org |
| TS-453Be (J3455, UEFI) | Ubuntu | F7 USB install to SATA; DOM kernel/initrd swap or rename to `qnap.efi` | guedou/TS-453Be |
| TS-453A/TS-253A | TrueNAS CORE/SCALE, Proxmox | DOM replaced by 16 GB eUSB | TrueNAS forum 91484/95372 |
| TS-453D, TS-653D | TrueNAS/unRAID | DEL/F2; remove QTS boot entry or DOM | r/qnap upe8z8, xamoyb |
| TS-873 (AMD R-series) | TrueNAS SCALE | standard USB installer (HDMI) | blog.ganneff.de |
| TS-x53A | Xubuntu | F2/Del, pick device in rightmost tab | vanschelven/qnap-x53 |
| TS-h973AX | Arch | UART; BIOS allows USB or NVMe boot only | egeek-tech/qnap-nas-from-scratch |
| TVS-h874T (Core i7) | TrueNAS SCALE | HDMI, BIOS boot order, M.2 boot SSD | itdaily |
| TS-559 Pro+, TS-870U, TS-269 Pro | Arch / Alpine / XPEnology | OS written onto the DOM | eldon.me, willifix, xpenology |

Verbatim anchors for the rows above:
- **TS-1685** — https://www.reddit.com/r/unRAID/comments/159ndwy/help_trying_to_use_unraid_on_a_qnap_ts1685/ — "I am trying to load unRAID on my old QNAP TS-1685; however, I find that when I boot the USB drive I see only the first 6 drives in the unit. In the BIOS and in QTS all 16 drives are present.\nSame happens if I boot with TrueNAS core." (thread doesn't say how BIOS was reached; drive-visibility issue belongs to the storage lane)
- TS-h973AX — forum-nas.fr 22215 — "A un moment donné certains utilisateurs recommandaient de procéder a une installation sur un SSD placé dans une autre machine puis de déplacer le SSD dans le Qnap.\nC'est donc cette voie que j'ai tenté." ; "Il n'y a pas de port VGA/HDMI ou autre mais il dispose comme beaucoup de NAS QNAP d'un port série intégré a la carte mère." ; network fix: "On va forcer le nom des Interface Reseau … ca se fait via la MACAddress." ; alternative "Booter depuis une Clé USB/DOM sur un SSD dans le NAS" with `proxmox-boot-tool init /dev/sdb2`
- TS-473A — https://www.reddit.com/r/qnap/comments/11lfqgn/serial_console_and_truenas_on_qnap_ts473a/ — "Luckily, the BIOS presents a menu to the console, plus TrueNAS supports a special serial console install mode. They all use 115200 baud with no parity and 1 stop bit (115200 8N1)." ; pinout "| `TX` | `VCC (3.3V)` | `RX` | `GND` |"
- TS-453A/253A — https://www.truenas.com/community/threads/installing-truenas-on-qnap-devices.91484/ — "I did remove the QNAP DOM before installing TrueNAS to 2 USB flash drives in a mirror setup."
- TS-453D — https://www.reddit.com/r/qnap/comments/upe8z8/ts453d_bios_key_change_boot_order/ — "If not possible you may need to open the machine up and remove the DOM. In some cases you may need to fashion some jumper cables in order to connect your USB stick to the DOM connector." ; "Begin hitting the \"DEL\" key only after hearing the first beep."
- TS-653D — https://www.reddit.com/r/qnap/comments/xamoyb/has_anyone_replaced_the_dom_inside_a_ts253d — "Just run BIOS (DEL or F2 when booting) and remove QnapOS from booting devices. Install TrueNAS on USB, PCIE ssd or external SSD (not possible to boot from inserted ssd) and run, thats all."
- TS-873 — https://blog.ganneff.de/2022/11/from-qnap-qts-to-truenas-scale.html — "As TrueNAS scale is Debian based, and hence a linux kernel, it automatically detects and assembles the old RAID arrays that QTS put on."
- TS-h973AX Arch — https://github.com/egeek-tech/qnap-nas-from-scratch — "The TS-h973AX does not have a graphics card, but is capable of displaying information like POST, boot log information via UART interface." ; search-snippet: "This BIOS v2.20.1274 allowing to boot only from USB device or NVMe d[rive]"
- TVS-h874T — https://itdaily.com/howtos/workplace/truenas-on-a-qnap-nas-zfs/ — "start the device while holding down the BIOS key (usually Del or F12 on QNAP, shortly after the beep). In the BIOS, you set the USB stick as the primary boot source."
- TS-1886XU (Xeon D-2100) — https://www.truenas.com/community/threads/attempting-to-use-qnap-ts-1886xu.92815/ — search-snippet: "I can get it to boot the insta[ller]…" (full thread not retrievable; outcome unknown)
- Windows/ESXi: no bare-metal report found; the ESXi guide found is nested in Virtualization Station. — https://forum.qnap.com/viewtopic.php?t=173303 — "I have been successfully running ESXi 7.0 U2 on QTS 5.1.4 for a few weeks." (VM, not bare metal)

## 5. kexec / chainload from a running QTS

- TS-X85 kernel config: `CONFIG_KEXEC=y`, `CONFIG_KEXEC_JUMP=y`, `CONFIG_KEXEC_FILE` not set,
  `CONFIG_EFI=y`, `CONFIG_EFI_STUB=y`, `CONFIG_EFIVAR_FS` not set, `CONFIG_FB_EFI=y`,
  `CONFIG_VGA_CONSOLE=y`. — local `gpl/x/GPL_QTS/kernel_cfg/TS-X85/linux-5.10-x86_64.config` —
  "CONFIG_KEXEC=y\n# CONFIG_KEXEC_FILE is not set\nCONFIG_KEXEC_JUMP=y"
- No `kexec` userspace binary in the 5.2.11 initrd or rootfs2 (`find -iname '*kexec*'` empty);
  **inferred:** a static kexec-tools build would have to be brought in; with no `LOCKDOWN`/`MODULE_SIG`
  the classic `kexec_load` syscall path is not blocked by kernel policy.
- QTS root is a RAM tmpfs, so on-box changes vanish at reboot; DOM p1/p2/p3 are writable from QTS
  (the updater does `mke2fs` on them). — local `FIRMWARE.md` §5 — "`mount tmpfs 400 MB /new_root`" … "The updater `img_update()` reflashes **both** partitions with `mke2fs`"
- GRUB-level chainload route proposed by an owner ("chainload Ubuntu grub from the DOM grub") — see
  guedou above. On the TS-X85 factory DOM GRUB 1.98 has `chain.mod`, `linux.mod`, `search*.mod`,
  `custom.cfg` sourcing. — local experiments/recovery-image-ts-x85/moddep.lst + grub.cfg
- No published report of kexec-booting a foreign kernel from QTS on any QNAP x86 was found.

## Sources

| URL | Title | Quality | Accessed |
|---|---|---|---|
| file:///mnt/data/qnap-ts-1685/firmware/recovery/F_TS-X85_20170210-1.3.0_512M.img (from https://download.qnap.com/Storage/tsd/fullimage/F_TS-X85_20170210-1.3.0_512M.img) | QNAP TS-1685 DOM recovery image (dissected; dumps in experiments/recovery-image-ts-x85/) | primary | 2026-12-03 |
| file:///mnt/data/qnap-ts-1685/analysis/extract/qts-5.2.11.3683/ (libuLinux_hal.so, model_QY380_QY390_10_11.conf, grub_patch.sh, update_img.sh, init_check.sh, fw/check_variable.cfg) | QTS 5.2.11.3683 TS-X85 firmware extract | primary | 2026-12-03 |
| file:///mnt/data/qnap-ts-1685/gpl/x/GPL_QTS/kernel_cfg/TS-X85/linux-5.10-x86_64.config | QTS GPL kernel config TS-X85 | primary | 2026-12-03 |
| file:///mnt/data/qnap-ts-1685/analysis/FIRMWARE.md | TS-1685 firmware internals (local) | primary | 2026-12-03 |
| file:///mnt/data/qnap-ts-1685/documents/TS-1685-QNAP_Turbo_NAS_Hardware_Manual_EN_FINAL_20180328.pdf | TS-1685 Hardware User Manual 2018 | primary | 2026-12-03 |
| https://qnap.com/en/how-to/faq/article/nas-recovery-guide-for-x86-based-nas | NAS Recovery Guide for x86-based NAS | primary | 2026-12-03 |
| https://www.qnap.com/en/how-to/faq/article/nas-recovery-guide | NAS Recovery Guide (model index) | primary | 2026-12-03 |
| https://www.qnap.com/en/how-to/faq/article/how-do-i-enter-bios-and-console-with-3-5mm-console-port | How do I enter BIOS and Console with 3.5mm Console port? | primary | 2026-12-03 |
| https://www.qnap.com/en/how-to/faq/article/how-to-update-nas-bios-through-the-console-port | How to update NAS BIOS through the console port | primary | 2026-12-03 |
| https://www.qnap.com/en/how-to/tutorial/article/updating-the-bios-on-a-qnap-nas | Updating the BIOS on a QNAP NAS | primary | 2026-12-03 |
| https://qnap.com/en/how-to/faq/article/nas-recovery-guide-for-legacy-x86-based-nas | NAS Recovery Guide for Legacy x86-based NAS | primary | 2026-12-03 |
| https://download.qnap.com/Storage/tsd/fullimage/QNAP_x86-based_NAS_DOM_reflash_guide_v2_DSL.pdf | QNAP x86-based NAS DOM Re-flash Guide | primary | 2026-12-03 |
| https://www.qnap.com/en/how-to/faq/article/what-is-the-dual-boot-os-protection-on-nas-device | What is the Dual boot OS protection on NAS device? | primary | 2026-12-03 |
| https://qnap.com/en/release-notes/quts_hero/h6.0.0.3324/20251125 | QuTS hero h6.0.0.3324 Public Beta release notes | primary | 2026-12-03 |
| https://qnap.com/en-us/operating-system/quts-hero/6.0.0 | QuTS hero h6.0 product page | primary | 2026-12-03 |
| https://community.qnap.com/t/tvs-h674-cannot-enable-advanced-bios-mode/2430 | TVS-H674: cannot enable advanced BIOS Mode (QNAP staff reply) | tertiary | 2026-12-03 |
| https://gnu.org/software/grub/manual/grub/html_node/Using-digital-signatures.html | GNU GRUB Manual: Using digital signatures | primary | 2026-12-03 |
| https://github.com/guedou/TS-453Be/blob/master/doc/installation.md | guedou/TS-453Be — Installing Ubuntu | secondary | 2026-12-03 |
| https://github.com/guedou/TS-453Be/issues/5 | boot/efi on DOM #5 | secondary | 2026-12-03 |
| https://github.com/guedou/TS-453Be/blob/master/doc/qts_firmware_recovery.md | QTS Firmware Recovery (TS-X53B image layout) | secondary | 2026-12-03 |
| https://jxcn.org/2022/03/qnap-official-upgrade/ | QutsCloud reverse-engineering notes (GRUB 1.99 → 2.04, Recovery Mode entry) | secondary | 2026-12-03 |
| https://www.forum-nas.fr/threads/tuto-installer-proxmox-sur-un-qnap-sans-sortie-video.22215 | [Tuto] Installer Proxmox sur un Qnap (Sans sortie Video) | secondary | 2026-12-03 |
| https://www.forum-nas.fr/threads/tuto-clonage-dom-qnap-ts-h973ax.22209/ | [Tuto] Clonage DOM QNAP TS-h973AX | tertiary | 2026-12-03 |
| https://open-desk.org/posts/linux-on-qnap-ts-673/ | Custom Linux on QNAP TS-673 | secondary | 2026-12-03 |
| https://giddi.net/posts/adding-a-serial-port-to-a-qnap-nas/ | Adding a serial port to a QNAP TS-473A NAS | secondary | 2026-12-03 |
| https://github.com/0xGiddi/qnap8528 | qnap8528 EC driver (TS-1685 QY380/QY390 listed, untested) | secondary | 2026-12-03 |
| https://blog.pcfe.net/hugo/posts/2023-03-12-qnap-ts-473a-firmware-updates | QNAP TS-473A Firmware update | secondary | 2026-12-03 |
| https://eldon.me/install-arch-linux-on-qnap-nas/ | Install Arch Linux on QNAP NAS | secondary | 2026-12-03 |
| https://willifix.net/blog/install-alpine-linux-on-a-qnap-ts-870u | Install Alpine Linux on a QNAP TS-870U | secondary | 2026-12-03 |
| https://github.com/vanschelven/qnap-x53 | Installing linux on QNAP X53 devices | secondary | 2026-12-03 |
| https://github.com/egeek-tech/qnap-nas-from-scratch | Install Arch Linux on QNAP TS-h973AX | secondary | 2026-12-03 |
| https://blog.ganneff.de/2022/11/from-qnap-qts-to-truenas-scale.html | From QNAP QTS to TrueNAS Scale | secondary | 2026-12-03 |
| https://itdaily.com/howtos/workplace/truenas-on-a-qnap-nas-zfs/ | Installing TrueNAS on a QNAP NAS | secondary | 2026-12-03 |
| https://forum.qnapclub.de/blog/entry/618-defekten-dom-durch-einen-usb-stick-ersetzen | Defekten DOM durch einen USB Stick ersetzen | secondary | 2026-12-03 |
| https://bigiron.cc/guides/eol-synology-qnap-debian-revival-or-parts-donor | EOL Synology and QNAP NAS Boxes: Debian Revival… | secondary | 2026-12-03 |
| https://www.reddit.com/r/unRAID/comments/159ndwy/help_trying_to_use_unraid_on_a_qnap_ts1685/ | HELP: Trying to use unraid on a QNAP TS-1685 | tertiary | 2026-12-03 |
| https://www.reddit.com/r/unRAID/comments/181889m/guidance_needed_installing_unraid_on_qnap_ts1685/ | Guidance Needed: Installing Unraid on QNAP TS-1685 Without HDMI | tertiary | 2026-12-03 |
| https://reddit.com/r/qnap/comments/181878d/installing_unraid_on_qnap_ts1685_without_hdmi | Installing Unraid on QNAP TS-1685 Without HDMI | tertiary | 2026-12-03 |
| https://community.spiceworks.com/t/help-with-accessing-bios-on-nas-with-only-small-round-console-port/681635 | Help with accessing BIOS on Nas with only small round "console" port (TS-1685) | tertiary | 2026-12-03 |
| https://community.spiceworks.com/t/nas-has-a-console-port-supposedly-for-display-to-access-bios-on-reboot/681634 | Nas has a "console" port… (TS-1685) | tertiary | 2026-12-03 |
| https://www.reddit.com/r/qnap/comments/11lfqgn/serial_console_and_truenas_on_qnap_ts473a/ | Serial console and TrueNAS on QNAP TS-473A | tertiary | 2026-12-03 |
| https://www.reddit.com/r/qnap/comments/upe8z8/ts453d_bios_key_change_boot_order/ | TS-453D bios key / change boot order | tertiary | 2026-12-03 |
| https://www.reddit.com/r/qnap/comments/xamoyb/has_anyone_replaced_the_dom_inside_a_ts253d | Has anyone replaced the dom inside a TS-253D | tertiary | 2026-12-03 |
| https://reddit.com/r/qnap/comments/10bppgf/replacing_dom_to_install_truenas_scale_sanity | Replacing DOM to install TrueNAS Scale | tertiary | 2026-12-03 |
| https://www.truenas.com/community/threads/installing-truenas-on-qnap-devices.91484/ | Installing TrueNAS on QNAP Devices | tertiary | 2026-12-03 |
| https://www.truenas.com/community/threads/adventures-in-truenas-scale-on-qnap-hardware.95372/page-2 | Adventures in TrueNAS SCALE on QNAP Hardware p.2 | tertiary | 2026-12-03 |
| https://www.truenas.com/community/threads/correct-dom-replacement-for-qnap-tvs-1282t-or-boot-from-dual-m2.102532/ | Correct DOM replacement for QNAP TVS-1282T | tertiary | 2026-12-03 |
| https://www.truenas.com/community/threads/attempting-to-use-qnap-ts-1886xu.92815/ | Attempting to use QNap TS-1886XU | tertiary | 2026-12-03 |
| https://forums.servethehome.com/index.php?threads%2Finstall-proxmox-ve-7-8-on-qnap-intel-x86-4-bay-nas-box-additional-notes.42911%2F | Install Proxmox VE 7/8 on QNAP intel x86 4-bay NAS box | tertiary | 2026-12-03 |
| https://forums.servethehome.com/index.php?threads%2Fanybody-installed-another-os-on-qnap-ts-h1886xu-rp-r2.43503%2F | Anybody installed another OS on QNAP TS-h1886XU-RP R2 | tertiary | 2026-12-03 |
| https://xpenology.com/forum/topic/2816-booting-from-flash-dom/ | Booting from Flash DOM (TS-269 Pro) | tertiary | 2026-12-03 |
| https://forum.qnap.net.pl/temat/jak-flashowa%C4%87-bios-po-wy%C5%82%C4%85czeniu-obs%C5%82ugi-usb-na-kt%C3%B3rym-pracuje-dom-disk-on-module.16489 | Jak flashować BIOS po wyłączeniu obsługi USB… | tertiary | 2026-12-03 |
| https://forum.qnap.com/viewtopic.php?start=120&t=157459 | Recover no beep / dead Intel based Qnap x53/x51 p.9 | tertiary | 2026-12-03 |
| https://forum.qnap.com/viewtopic.php?t=113460 | TS-469L Replacement USB DOM | tertiary | 2026-12-03 |
| https://forum.qnap.com/viewtopic.php?t=173303 | ESXi on QNAP QTS 5.1+ (nested, VM only) | tertiary | 2026-12-03 |

## Dead ends searched
- "QNAP check_signatures", "QNAP grub.cfg set check_signatures", "QNAP.EFI", "BOOTX64.EFI QNAP DOM":
  no owner-posted UEFI grub.cfg for any TS-x85/Xeon-D unit; only GRUB manual pages and the
  TS-453Be ESP rename.
- QNAP FAQ/wiki page specific to TS-1685 BIOS entry: none; only the generic 3.5 mm console FAQ and
  the x86 recovery guide (which lists TS-1685). `wiki.qnap.com/wiki/Firmware_Recovery` is gone.
- forum.qnap.com "[HowTo] Replace broken DOM module with a simple USB stick" (t=133899, p=623826/
  623851/625267): all URLs now redirect to community.qnap.com front page; content not retrievable.
- Any successful TS-1685 bare-metal Linux/TrueNAS/unRAID install write-up: none; only the
  "see only the first 6 drives" report and unanswered "how do I reach BIOS" threads.
- TS-h886 / TS-h686 / TS-1886XU / TES-1885U (Xeon D siblings) non-QNAP-OS reports: STH and
  TrueNAS threads exist but bodies were not retrievable or contain no boot details.
- Bare-metal Windows or ESXi on QNAP x86: none found (ESXi only nested inside Virtualization Station).
- kexec on QTS / QNAP x86: no reports (search returned unrelated Synology/kexec pages); Entware x64
  package list page was truncated by the extractor (inconclusive for a kexec-tools package).
- bigiron.cc guide: general advice only ("install Debian or TrueNAS directly to a drive bay"),
  nothing TS-1685-, DOM- or console-specific.
- 0xGiddi/qnap8528 README: lists TS-1685 (QY380/QY390, 22/22) without a tested mark; no boot
  instructions. hardwareresolve.com TS-1685 page: connection failed.
- QTS GPL grub sources: local GPL tarball holds kernel + kernel_cfg only; no QNAP GRUB source found.

## Open questions
1. What is on partition 1 of a TS-1685 DOM that has taken QTS 5.x updates — still the 2017
   GRUB 1.98 MBR layout, or a re-imaged UEFI/`grub/grub.cfg` layout with 'Recovery Mode'? Needs
   `fdisk -l /dev/sdX` + `ls -R` of DOM p1 from the live box (QTS SSH) or a DOM dump.
2. Does the TS-1685 BIOS (QY38 board) boot the DOM in CSM/legacy mode only, and does it offer UEFI
   boot of USB media (UEFI: entries in the F7/Del menu)? Does it expose a Secure Boot menu at all?
3. Exact TS-1685 3.5 mm console pinout and voltage (TS-673 report: RS-232 levels, tip=TX,
   ring=RX); does the TS-1685 BIOS redirect setup to serial (QNAP FAQ implies yes for console-port
   models)?
4. Which rear USB ports are bootable and does the firmware fall back to USB when the DOM is pulled
   on this model (h973AX/forum and r/unRAID reply suggest yes on other units)?
5. Are SATA bays / M.2 SATA slots / a PCIe HBA visible as UEFI or legacy boot targets on the
   TS-1685, or must the boot loader stay on USB (DOM or replacement eUSB)?
6. DOM socket on the TS-1685 board: USB 2×5 header like Apacer eUSB elsewhere? glued? (No photo found.)
7. Why only the first 6 drives appeared under unRAID/TrueNAS on a TS-1685 (storage lane: SATA
   controllers/expander/driver), and whether QTS's hal_app does controller init that Ubuntu lacks.
8. Whether a static `kexec` from QTS can hand over cleanly (EC/watchdog state, xHCI reset) — untested.

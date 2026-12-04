---
type: research-branch
run: qnap-ts-1685-ubuntu-port-2026-12-03
branch: prior-art-logistics
lane: L4
researched: 2026-12-03
status: partial
---

# L4: Prior art and install logistics (QTS → Ubuntu Server on the TS-1685)

Sources and evidence only. Each bullet gives the fact, then the URL or local path, then a verbatim quote. Quotes are exact apart from whitespace, which is normalised where the page wraps lines. Anything marked **(inferred)** is my reasoning and is not stated by the source. Tiers: P = primary (vendor or project docs, source code, local firmware), S = secondary, T = tertiary (forum, Reddit). Saved extracts of every source are in `../experiments/l4-prior-art/extracts/`. Kernel-config and driver checks I ran myself are in `../experiments/l4-prior-art/kernel_config_and_driver_check.txt`.

## 0. TS-1685 baseline facts (local, P)

- The boot flash is a 512 MB USB DOM. — `/mnt/data/qnap-ts-1685/documents/TS-1685-QNAP_Turbo_NAS_Hardware_Manual_EN_FINAL_20180328.pdf` (spec table, p.9) — "Flash memory 512 MB (USB DOM)"
- The rear panel has a console port and the board has six M.2 SATA slots. — same PDF, p.9 and p.13 — "12 Console port" / "6 x M.2 2242/2260/2280/22110 SATA 6 Gb/s"
- QTS's own kernel cmdline runs the serial console on ttyS0 at 115200 and sets pcie_aspm=off and intel_idle.max_cstate=1. — `/mnt/data/qnap-ts-1685/analysis/notes/HARDWARE.md` L175 — "`console=ttyS0,115200n8 … intel_iommu=on iommu=pt pcie_aspm=off memmap=2M$0x8000000 ramoops.* intel_idle.max_cstate=1`"
- The firmware config defines one boot disk, on SoC xHCI port 3. — `/mnt/data/qnap-ts-1685/analysis/FIRMWARE.md` L107 — "one 512 MB USB boot DOM on the SoC xHCI `B00:D20:F0` port 3"
- QTS boots UEFI GRUB from the DOM. — FIRMWARE.md L22 — "UEFI/GRUB on a USB DOM (`EFI/BOOT/QNAP.EFI` or `BOOTX64.EFI`"
- The QTS kernel does not auto-detect md; md9 and md13 are assembled in userspace. — FIRMWARE.md L119–120 — "`CONFIG_MD_AUTODETECT` is **not** set, so `md9`/`md13` are assembled in user space by `hal_app --boot`"

## 1. Published installs of alternative OSes on QNAP x86

### 1a. TS-1685 itself (the only owner reports found)

- **What broke for one owner: only 8 drives were visible outside QTS.** Booting TrueNAS CORE, TrueNAS SCALE and unRAID from USB showed the 6 M.2 drives plus the USB drives, but none of the 16 front bays. Tier T. — https://www.reddit.com/r/truenas/comments/15aetl2/ (2023-07-26, retrieved via api.pullpush.io because Reddit blocked direct fetches) — "Now upon booting I go to storage and I only see 8 drives. The TS-1685 as I have it has 12 HHD, 4 SSDs and 6 M2.SSD internal." Follow-up comment: "TrueNAS Scale also same issue."
- Same owner, cross-posted. — https://www.reddit.com/r/homelab/comments/154w7ec/ (2023-07-20) — "I can still see the HDDs in BIOS, but not when any OS other than QTS is booted."
- Another commenter proposed a workaround: a 16-port HBA plus a PSU swap (proposal only, not done). Tier T. — r/truenas 15aetl2 (marte_91) — "the only way i see this being successful is to get a HBA with 16 ports something like LSI SAS 9300-16I"
- **Corroborating check I ran (P, experiment).** PCI ID `1b4b:1475` (the inferred Marvell 88SE1475 bay controller) appears nowhere in mainline `drivers/ata/ahci.c`, `drivers/scsi/mvsas/mv_init.c` or `drivers/scsi/mvumi.c` (torvalds/linux master), nor in pci.ids. — `../experiments/l4-prior-art/kernel_config_and_driver_check.txt` — "ahci.c matches for 1475: 0" … "pci.ids 1b4b:1475 entry lines: 0". QTS loads the out-of-tree `mv14xx.ko`. — `/mnt/data/qnap-ts-1685/analysis/notes/HARDWARE.md` L58 — "`mv14xx.ko` 6.0.0.1009N (\"Marvell SAS hba driver\") claims `1b4b:1475/1485/1495/1480/1580`". The GPL tarball has only the config header for `CONFIG_QND_SAS_MV`, no driver source. — `/mnt/data/qnap-ts-1685/gpl/listing.txt` — "GPL_QTS/src/linux-5.10/include/config/qnd/sas/mv/version.h". **(inferred)** This is very likely the cause of the 8-drive result above. It is the highest-risk item for an Ubuntu port, and it belongs to the hardware lane.
- **Video for BIOS access, first report:** the same owner fitted a GPU and got a BIOS picture. Tier T. — r/truenas 15aetl2 (bs-geek, 2025-01-25) — "Yes I installed a GPU for VM and performance and a USB keyboard and mouse."
- **Video for BIOS access, contradicting report:** a 2018 TS-1685 owner says no GPU gave any display. Tier T. — https://community.spiceworks.com/t/help-with-accessing-bios-on-nas-with-only-small-round-console-port/681635 (2018-11-01) — "regardless if it is in passthrough mode or not, nothing appears on the display"
- A TS-1685 owner trying TrueNAS 25.04 from a Rufus-written stick hit GRUB errors. Tier T. — https://forums.truenas.com/t/installing-truenas-on-a-qnap-with-an-add-in-pcie-card-with-2-m-2-nvme-drives/53086 (2025-09-17) — "error: unknown file system." The same thread recommends testing on a USB-attached drive: "You may install to a drive in USB adapter to preserve your current QNAS boot device(s)"
- The unRAID-on-TS-1685 question thread has no success report, only a pointer to the console FAQ. Tier T. — https://www.reddit.com/r/qnap/comments/181878d/ (2023-11-22; reply 2025-02-22) — "I think I have an idea, but no way to test it."

### 1b. Sibling and other QNAP x86 models

- **TS-h973AX + Proxmox, French tutorial (T, detailed).** https://www.forum-nas.fr/threads/tuto-installer-proxmox-sur-un-qnap-sans-sortie-video.22215/ (2024-02-09)
  - A serial-console install failed: "J'ai fait pas mal d'essai et je n'ai jamais réussi a installer Proxmox ou même TrueNAS en utilisant le port serie."
  - The method that worked was installing on another machine and moving the disk: "certains utilisateurs recommandaient de procéder a une installation sur un SSD placé dans une autre machine puis de déplacer le SSD dans le Qnap."
  - Boot came from a rear USB port; the front port would not boot: "Mise en place du SSD dans le Qnap (via un adaptateur USB) a l'arriere du NAS (Le port en Facade ne permet pas de booter)"
  - With the DOM removed, the box boots the first bootable USB device: "En retirant le DOM du NAS le Qnap va automatiquement choisir le 1er périphérique USB bootable"
  - The BIOS would not boot the drive bays: "Parce que le bios ne le permet pas, bizarrement les disque bootable sont bien détecté dans le bios"
  - Workaround: bootloader on a USB stick or DOM, root on an internal disk: "proxmox-boot-tool init /dev/sdb2"
  - NIC names change between machines: he pinned the name by MAC (enp1s0 on the build machine, enp5s0 on the QNAP).
  - Enabling GRUB serial before moving the disk stalled the boot: "le processus de démarrage du Qnap devient anormalement long et ne va pas jusqu'au bout"
- **TS-873A + TrueNAS SCALE: boot limited to some ports (T).** https://www.reddit.com/r/qnap/comments/rfdv7a/ (2021-12-13)
  - "the box only boots TrueNas if it is on the M.2 drives or on the SSDs in the last bays 7 and 8."
  - USB install media worked from the front and rear ports, with the DOM removed: "works on front and rear USB ports. I removed the DOM completely"
  - DOM replacement: "slide out the DOM and replace it with a larger 16GB or 32GB DOM … The DOM is USB, but uses SLC NAND so it is very resilient."
  - Fans: "I ended up turning off smart fan in the BIOS (which runs the fans at full power)". Another tester cited "lack of fan control".
- **TS-873 (AMD) → TrueNAS SCALE (S, personal blog).** https://blog.ganneff.de/2022/11/from-qnap-qts-to-truenas-scale.html
  - The DOM is too small: "The one that QTS uses is too small, so no option."
  - He got video from a cheap PCIe card: "HDMI out is simple, get a cheap card and put it into one of the two PCIe-4x slots, done."
  - The DOM is a USB stick on a header: "Turns out it is “just” a USB stick that has an 8+1pin connector." He used a 9-pin-to-USB-A adapter and an M.2 SSD in a USB case.
  - Old arrays auto-assemble: "it automatically detects and assembles the old RAID arrays that QTS put on."
- **TVS-463 + TrueNAS (S, GitHub write-up).** https://github.com/dynek/QNAP_TVS-463
  - NVMe on PCIe would not boot, even after a BIOS update: "I wanted to find out if a newer version could boot from NVMe, maybe it’ll work I thought... by some miracle, and it did not"
  - Workaround: rEFInd plus `NvmExpressDxe.efi` on a USB stick on the DOM header, chainloading the NVMe.
  - DOM replaced: "I managed to destroy the original Apacer DOM, which I eventually replaced with a generic USB stick and a home-made connector."
- **TS-453A, TS-253A, TS-451, TS-853A + TrueNAS (T).** https://www.truenas.com/community/threads/installing-truenas-on-qnap-devices.91484/
  - "I am pleased to report I installed a 16GB SLC eUSB DOM in the TS-453A and re-installed TrueNAS-12.0-U4 CORE."
  - EC1080 failure: "rebooting the system does not work, as the device can't find the boot volume on the mSATA disks."
- **TS-453Be family: NVMe on a PCIe card is not bootable (T).**
  - https://www.truenas.com/community/threads/running-truenas-on-a-qnap-ts-453be-with-nvme-drives-on-an-accessory-card.105788 — "I can boot from a USB drive but not from the nvme drives on the card." and "I replaced the on board Apacer 512MB eUSB DOMs with 16GB SLC eUSB DOMs for TrueNAS."
  - https://www.truenas.com/community/threads/if-you-are-thinking-about-putting-truenas-on-your-qnap-it-is-just-wow-on-mine.107069 — "My biggest challenge was that the QNAP refused to boot from the NVME disks I added via its internal PCI bus."
- **TS-853A / TS-453B + unRAID (T).** https://forums.unraid.net/topic/98828-unraid-on-qnap-nas-my-experience-ts-853a/
  - "CAVEAT1: No fan control now."
  - "CAVEAT2: The 2-line LCD display is stuck on \"SYSTEM BOOTING\"."
  - "CAVEAT3: Shutdown doesn't ever shutdown the machine. It always reboots."
- **DOM facts from owners (T).** https://www.reddit.com/r/qnap/comments/neolkk/ (2021-05)
  - On TS-670/870: "They are USB using the standard USB header pinout. You can buy larger ones too, for instance I have a 32GB one."
  - Voltage warning: "Careful, some models use 3,3V DOMs and not 5V."
  - Split-boot idea: "install only grub+rescue image on the DOM, but have grub boot the raid volume by default."
  - Size: "Truenas will not fit on the DOM."
- **TS-453D: native Linux did not USB-boot for one user (T).** https://www.computerbase.de/forum/threads/natives-linux-auf-qnap-nas-installieren.2065753/ — "Man kommt ins BIOS, kann dort die Bootreihenfolge dauerhaft ändern, aber das NAS bootet nicht vom USB-Stick." Contrast: a TS-453D OMV attempt did boot but lacked a NIC driver (https://forum.openmediavault.org/index.php?thread/41269-issue-with-installing-omv-on-qnap-ts-453d-4g-us/ — "It seems OMV cannot detect what kind of network driver I should use.").
- **Debian 13 on TS-559 Pro+ / TS-459 Pro II (S, blog; older VGA models).** https://dwaves.de/2026/04/04/how-to-install-gnu-linux-debian-13-on-qnap-x86-nas-ts-559-pro-ts-459-pro-ii-… — "make sure the CMOS clock is set correctly or face certificate errors". It also lists the DOM: "sdc 8:32 1 492M 0 disk <--------------- FOUND THE FIRMWARE BOOT DISK"
- **NAS Compares Proxmox and TrueNAS guides assume HDMI, so they don't apply to the TS-1685 as-is (S).** https://nascompares.com/2023/04/10/how-to-install-proxmox-on-your-qnap-nas/ — "A basic USB Keyboard (example HERE but really, any will do) and an HDMI Monitor"
- No published Ubuntu, Debian, Proxmox, OMV or ESXi install on a TS-1685, TES-1685, TES-1885U or TS-1886XU was found (see Dead ends).

### 1c. Big Iron EOL-NAS guide (S, dated 2026-09-04)

https://www.bigiron.cc/guides/eol-synology-qnap-debian-revival-or-parts-donor

- There is **no QNAP-specific section**. QNAP appears only in generic x86 advice and in the CPU list ("most QNAP TS-x53 models").
- Boot chain: "the simplest and most reliable path is to leave that internal device alone, boot from an external USB installer via the BIOS boot menu, and install straight to one of the drive bays."
- Headless: "plan on installing headless - most BIOS/UEFI implementations on these boards will still respond to a hotkey (commonly F2, Del, or Esc) blind, and the Debian installer’s serial console mode works once you’ve got a null-modem or USB-serial adapter wired to the right pins."
- Target disk: "Install to a single drive in one of the bays, or to a small USB/SATA SSD tucked inside the case if you want to keep every hot-swap bay free for the storage pool."
- Fans: "Expect one of two outcomes on first boot: fans pinned at 100% (loud, but safe) or not spinning at all (not safe - watch drive temps)."
- Arrays: "Synology’s md-based RAID and QNAP’s similar layout are both readable from a generic Linux install with mdadm --assemble --scan"
- **Contradiction for the TS-1685:** the guide also says "There’s no HBA to reflash into IT mode, no proprietary RAID metadata fighting your OS for the disks". The TS-1685 bays sit behind a 16-port controller that owners could not see outside QTS (1a).

### 1d. thepeoples.io DS1812+ (closest template; P, project docs)

- Result: "Ramdisk recovery and Debian 13 / OpenMediaVault 8 rebuild tooling for the Synology DS1812+." Layout: "The rebuild keeps USB boot-only, uses a 32 GiB-per-disk OS RAID1, and separates storage into a RAID6 managed by OMV." — https://thepeoples.io/projects/ds1812/
- Honest status: "The scrubbed boot payloads have not undergone a new NAS boot" — same page.
- Firmware boot gate: "The BIOS only starts a USB device whose ID is `F400:F400`." — https://src.thepeoples.io/ds1812/tree/public/docs/ds1812-findings-2026-09-23.md
- kexec was a dead end for them: "kexec looked like a way to jump from that factory kernel into a new one. The NIC enable does not survive the jump. kexec is a dead end here." — https://src.thepeoples.io/ds1812/tree/public/docs/ds1812-unlock-post.md
- LEDs: "All eight green presence lights have now been restored live" (via AHCI LED + GPIO). — findings doc.
- Fans were monitored only, never controlled: "No speed command was sent; existing cooling remains. No automatic fan curve is installed." — https://src.thepeoples.io/ds1812/tree/public/docs/ds1812-monitoring-2026-09-23.md
- Power button and watchdog left untested: "logind now consistently uses HandlePowerKey=ignore. Physical button response was not tested." / "Existing system behaviour preserved; no watchdog experiment or software shutdown test." — monitoring doc.
- Clock trap: "The chassis clock came up as January 2001." — findings doc.
- md safety rule: "Do not scan, create, or force it." — findings doc.
- **(inferred)** Little of the DS1812+ boot chain transfers. The TS-1685 boots standard UEFI GRUB from the DOM and the console FAQ shows a normal boot menu, not a vendor-ID gate. What does transfer: the OS/data split, the md safety rules and the monitoring-only fan approach.

## 2. Headless Ubuntu Server install over serial

### 2a. Serial hardware and BIOS access on QNAP (P + T)

- Cable and speed. — https://www.qnap.com/en/how-to/faq/article/how-do-i-enter-bios-and-console-with-3-5mm-console-port (modified 2021-10-05) — "D-SUB 9P female to 3.5mm stereo plug cable" / "Speed: 115200"
- BIOS keys need a **USB keyboard on the NAS**; the serial line shows output. — same FAQ — "Press Ctrl+F1 on the external USB keyboard to enter Advanced BIOS settings." **(inferred)** Firmware input may not be redirected from serial, so plan on a local USB keyboard for the BIOS boot menu.
- The boot menu key and the EFI shell are available over the console port. — https://qnap.com/en-us/how-to/faq/article/how-to-update-nas-bios-through-the-console-port (2024-11-19) — "Repeatedly press F7 in quick succession until the boot options screen appears." / "Select UEFI: Built-in EFI Shell with the up or down arrow key and then press ENTER."
- QNAP's own TS-1685 recovery path boots a USB stick over serial. — https://www.qnap.com/en/how-to/faq/article/nas-recovery-guide-for-x86-based-nas — TS-1685 is listed with "clonezilla-live-2.5.0-25-amd64_console.iso"; "If your monitor is connected to the NAS via a com port, then select Clonezilla Live (Serial Console)."; "Under Boot Option Priorities > Boot Option #1, specify your USB flash drive."; "Do not select USB DISK MODULE." **(inferred)** This is first-party proof that a USB-booted Linux with serial console works on this model.
- Jack pinout and part number (T). — https://www.reddit.com/r/qnap/comments/16r7lrf/ (2025-08-12) — "Sleeve - GND Ring - Rx Tip -Tx" / "QNAP part number: QNAP CAB-CONSOLE-UPJ-1M8". Also "Baud rate should be 115200 not 9600". One failure report: "could never get it to work." One commenter warns the logic levels may not be standard.

### 2b. Ubuntu Server installer over serial (P)

- Supported, and enabled from the kernel cmdline. — https://documentation.ubuntu.com/server/install/general — "To do this, specify an appropriate console on the kernel command line. A common value is console=ttyS0." / "When running on a serial port, the installer starts in a basic mode that uses only the ASCII character set and black and white colors."
- The installer is also reachable over SSH. — same page — "An alternative to basic terminals is to connect via SSH."
- Zero-touch autoinstall: adding `autoinstall` skips the confirmation. — https://canonical-subiquity.readthedocs-hosted.com/en/latest/howto/autoinstall-quickstart.html — "To skip the need for a confirmation, interrupt the booting process, and add the autoinstall parameter to the kernel command line." Network seed example: "-append 'autoinstall ds=nocloud-net;s=http://_gateway:3003/'"
- Config on the USB stick itself. — https://canonical-subiquity.readthedocs-hosted.com/en/latest/tutorial/providing-autoinstall.html — "copy autoinstall.yaml to the partition containing the contents of the ISO - i.e. to the directory containing the casper sub-directory." Alternative: "subiquity.autoinstallpath=path/to/autoinstall.yaml"
- `early-commands` run before disk probing, so stale QNAP arrays can be torn down there. — https://canonical-subiquity.readthedocs-hosted.com/en/latest/reference/autoinstall-reference.html — "A list of shell commands to invoke as soon as the installer starts, in particular before probing for block and network devices."
- Remastering with Canonical's tool. — https://github.com/ubuntu/livefs-editor — "You want to add an argument to the default kernel command line." Usage: "# livefs-edit $source.iso $dest.iso [actions]". Actions documented: `add-cmdline-arg` (with `persist` default true, so the arg also lands on the installed system) and `add-autoinstall-config`. Example command (assembled from the documented actions, not run here): `livefs-edit ubuntu-24.04.x-live-server-amd64.iso out.iso --add-cmdline-arg console=ttyS0,115200n8 --add-autoinstall-config autoinstall.yaml`
- Community recipe for 24.04/26.04 with serial baked into grub.cfg (S). — https://github.com/YasuhiroABE/ub-autoinstall-iso — "linux /casper/vmlinuz autoinstall \"ds=nocloud-net;s=file:///cdrom/\" quiet --- console=ttyS0,115200n8" / "$ sed -i -e 's/---$/--- console=ttyS0,115200n8/' config/boot/grub/grub.cfg"; tested "with the Ubuntu 26.04 Desktop and Server ISOs". Caveat from the same README: "other systems, such as x270, couldn't work well".
- Older serial-install recipe (S, pre-subiquity). — https://github.com/ynkjm/ubuntu-serial-install — "If you use UEFI boot mode, modify `boot/grub/grub.cfg` only."
- Debian-installer equivalent (P). — https://www.debian.org/releases/stable/amd64/ch05s03.en.html — "console=ttyS0,9600n8; other typical speeds may be 57600 or 115200. Be sure to specify this option after “---”, so that it is copied into the bootloader configuration for the installed system". Default terminal: "The default for serial console in debian-installer is vt102."
- Proxmox has a dedicated serial entry (P), useful for comparison. — https://pve.proxmox.com/wiki/Installation — "Install Proxmox VE (Terminal UI, Serial Console)"
- Build-elsewhere-then-move, a recognised fallback (T). — https://forum.proxmox.com/threads/headless-building-proxmox-server-solution.122641 — "Install Proxmox on a headless server without drive swapping or pre-installing Debian … assuming the server will boot from USB and has some form of serial (RS232) access"
- netboot.xyz only sets a serial cmdline for its GCE path (P, source). — https://github.com/netbootxyz/netboot.xyz/blob/development/roles/netbootxyz/templates/menu/boot.cfg.j2 — ":gce set cmdline console=ttyS0,115200n8". **(inferred)** On bare metal, a serial console needs a custom iPXE build or manual cmdline edits.
- MAAS: the power-driver docs URL returned 404. Not pursued: the TS-1685 has no BMC (see Dead ends).

### 2c. Ubuntu release fit for a 2017 Xeon D (P)

- Kernel lifecycle table. — https://canonical-kernel-docs.readthedocs-hosted.com/reference/hwe-kernels/
  - "26.04.0 LTS | 7.0 | Release April 2026 | EOL April 2031 | ESM March 2036"
  - "24.04.5 LTS (HWE) | 7.0 | … Release August 2026 | EOL April 2029"
  - "24.04.0 LTS | 6.8 | … EOL April 2029"
  - "22.04.5 LTS (HWE) | 6.8 | … EOL April 2027"
  - (table cells, whitespace-normalised)
- Server installs default to the GA kernel. — same page — "Server installations will default to the general availability (GA) kernel and provide the HWE kernel as an option."
- Release cycle. — https://ubuntu.com/about/release-cycle — "Ubuntu 26.04 LTS Released: Apr 2026 | May 2031 | May 2036"; "Ubuntu 24.04 LTS Released: Apr 2024 | May 2029 | May 2034"; "Ubuntu 22.04 LTS Released: Apr 2022 | May 2027 | May 2032"
- **26.04 changed initramfs to dracut, which affects md root (S: contributor statement in an unmerged PR).** — https://github.com/canonical/subiquity/pull/2355 (Closed) — "Ubuntu 26.04 switched from initramfs-tools to dracut. Dracut does not auto-assemble md arrays without the rd.auto=1 kernel parameter, causing boot failure when the root filesystem is on md RAID". Maintainer: "let's allow dracut to migrate to the release pocket of 26.04 and confirm that that has better behavior." Current state unknown (Open question 4).
- The Xeon D-1521/D-1531 microcode stopped changing in 2022 (P). — https://github.com/intel/Intel-Linux-Processor-Microcode-Data-Files/blob/main/releasenote.md (section microcode-20220207) — "| BDX-DE | V2/V3 | 06-56-03/10 | 0700001b | 0700001c | Xeon D-1518/19/21/27/28/31/33/37/41/48". This is the newest BDX-DE V2/V3 row in the file. **(inferred)** Any current Ubuntu `intel-microcode` carries the final revision, so release choice does not matter for microcode.

## 3. Boot-device choice

- The DOM is 492 MB as seen by Linux (P, QNAP). — recovery guide — "All other models: 492 MB"
- **Ubuntu's installer auto-creates a ≥538 MiB ESP, larger than the DOM (P).** — https://canonical-subiquity.readthedocs-hosted.com/en/latest/howto/configure-storage.html — "The installer automatically creates an ESP (with a minimum size of 538 MiB) on a disk when it is selected as a boot device". It also says "The installer cannot edit partition tables." and the workaround: "switch to a shell and use shell commands to edit the partition table … Then select these partitions or devices as mount points in the installer." **(inferred)** Using the DOM as ESP+/boot needs manual pre-partitioning or a custom autoinstall `storage:` config. A 6.8/7.0 kernel plus initrd (~70–100 MB each, not measured) leaves room for about 2 kernel generations on 492 MB.
- Split-boot (GRUB on small flash, root elsewhere) has precedent: Proxmox on TS-h973AX ("proxmox-boot-tool init /dev/sdb2", 1b), TVS-463 rEFInd on the DOM header (1b), the DS1812+ boot-USB-only design (1d), and an owner's suggestion (neolkk, 1b).
- DOM replacement with larger SLC eUSB DOMs is reported on TS-453A, TS-x53A, TVS-672N, TS-670 and TS-870 (1b). **TS-1685 DOM connector, voltage and whether it is socketed rather than glued: not found** (Open question 1). Warning: "Careful, some models use 3,3V DOMs and not 5V."
- Booting from internal SATA varies by model: the TS-873A boots only from M.2 and bays 7–8; the TS-h973AX BIOS refuses its bays. **(inferred)** The TS-1685 M.2 slots sit on the PCH AHCI (`B00:D31:F2`, HARDWARE.md L59), the same class as the TS-873A M.2 that did boot. The 16 bays sit behind the out-of-tree controller, so an M.2 SATA root is the likeliest internal target and the bays are the least likely. Not verified on a TS-1685.
- Booting from NVMe on a PCIe card fails on every QNAP report found (TS-453Be, TS-543be, TVS-463), unless a USB-resident EFI NVMe driver is chainloaded (rEFInd + NvmExpressDxe, dynek).
- Booting from a USB SSD works on many models (TS-h973AX rear port; TrueNAS on 2× USB3 SSD on TS-543be; Ganneff via the DOM header). The front port on TS-h973AX would not boot. The "USB DISK MODULE" entry in the BIOS boot list is the DOM (QNAP guide).

## 4. Wiping QNAP md9/md13 and the data-area LVM

- QNAP's partition roles (S). — https://travenec.cz/surviving-qnap-raid-failure — "/dev/md9 = Configuration, update and root perhaps?" / "/dev/md13 = Web interface engine and other OS extension" / "/dev/md256 = Swap"; also md321/md322 swap. Data lives on sdX3.
- QNAP creates RAID1 system and data arrays with metadata 1.0 (superblock at the **end** of the partition), and some paths use 0.90. Evidence: strings in local firmware `libuLinux_Storage.so.0.0` (P) — "/sbin/mdadm -CfR %s -e 1.0 --name %d --assume-clean --bitmap=none --level=1 --chunk=512 --raid-devices=2 %s %s" and "/sbin/mdadm -CfR %s -e 0.90 --chunk=%d -l%d -n%d -z %llu". A field report (S) agrees: https://blog.lerico.net/posts/restoring-corrupted-qnap-volume — "for me it was 1.0". **(inferred)** A start-of-disk-only wipe leaves 1.0/0.90 superblocks behind. Zero md superblocks or wipe the partition ends too.
- **QNAP's LVM uses non-upstream segment types that stock lvm2 rejects (P local + T).** Firmware strings: "/sbin/lvcreate --type tier-thin-pool --thinpool tp%d …" and "--type thick --thinpool tp%d". Recovery repo: https://github.com/ABLomas/QNAP-LVM-recovery — "WARNING: Unrecognised segment type tier-thin-pool" … "Cannot process volume group vg1"; "It is not merged into mainline kernel." **(inferred)** `lvremove`/`vgremove` may refuse on Ubuntu. Use `pvremove -ff` or `wipefs -a` on the PV (the data md device) before stopping md, or skip LVM and zero the md superblocks and partition table.
- curtin's wipe semantics, used by the Ubuntu installer (P). — https://curtin.readthedocs.io/en/latest/topics/storage.html — "curtin will attempt to tear down the virtual device to allow access to the disk for resetting the disk." / "use of wipe: superblock-recursive is useful to ensure that embedded superblocks on a disk aren’t rediscovered during probing. For example, LVM, bcache and RAID on a partition would have metadata outside of the range of a superblock wipe of the start and end sections of the disk." / "The wipe: pvremove option will execute the pvremove command to wipe the LVM metadata"
- Installer limitations (P). — configure-storage doc — "all logical volumes are linear and all MD RAID devices use the default metadata format (1.2)."
- Known installer bug class with existing RAID members (P, old). — https://bugs.launchpad.net/ubuntu/+source/subiquity/+bug/1876848 (Focal) — "An error occured handling 'raid-md127': ValueError - RAID array device list does not match." Fixed in curtin via "reuse-raid-member-wipe" tests. **(inferred)** Wiping before the installer probes (early-commands or the installer shell) avoids this class.
- A linux-based OS auto-assembles QTS arrays at boot (S). — Ganneff — "it automatically detects and assembles the old RAID arrays that QTS put on. Which TrueNAS can do nothing with, so it helps to manually stop them and wipe the disks."
- **(inferred, not a published procedure)** Teardown order from the sources above. Run it in the installer shell (Ctrl+Z / F2) or in `early-commands`:
  1. `cat /proc/mdstat`
  2. `vgchange -an` (may fail on QNAP segment types)
  3. `pvremove -ff -y /dev/mdN` or `wipefs -a /dev/mdN` for the data md
  4. `mdadm --stop` on every md (md9, md13, md256, md321/322, data)
  5. `mdadm --zero-superblock /dev/sdX{1,2,3,4,5}` for every member
  6. `wipefs -a` on each partition, then the whole disk
  7. `sgdisk --zap-all /dev/sdX`

  Use `mdadm --examine` first to record layouts. bigiron: "confirm that _before_ you start reformatting anything." (whitespace-normalised: "but confirm that before you start reformatting anything").

## 5. Alternatives that keep QTS as the hardware layer

- **Virtualization Station PCIe passthrough is officially supported on all three TS-1685 slots (P).** — https://www.qnap.com/en/how-to/faq/article/how-can-i-check-if-my-pcie-expansion-card-is-compatible-with-virtualization-station (2025-11-04) — "TS-1685 | 1, 2, 3 | SAS, USB, GPU". Note: SATA-interface cards are not listed for the TS-1685; the onboard bay controller is not a passthrough target in this table.
- **Ubuntu Linux Station is a modified, QNAP-pinned Ubuntu desktop container, not a host OS (P).** — https://www.qnap.com/en-us/how-to/faq/article/frequently-asked-questions-about-ubuntu-linux-station (2022-12-01) — "All versions of the Ubuntu Linux desktops are slightly modified in Ubuntu Linux Station application to ensure compatibility with your QNAP devices." / "If you are prompted to update the desktop when using the application, select “Don’t Upgrade”."
- **kexec from QTS (P local; no prior art).** The QTS TS-X85 kernel config has kexec, but the extracted 5.2.11 firmware ships no kexec binary. — `../experiments/l4-prior-art/kernel_config_and_driver_check.txt` — "CONFIG_KEXEC=y" / "# CONFIG_KEXEC_FILE is not set" / "kexec binaries in extracted QTS 5.2.11.3683: 0". The only kexec prior art found was negative (DS1812+: "kexec is a dead end here"). **(inferred)** Even if kexec works, the Ubuntu kernel would still lack `mv14xx`, so the bay controller problem from §1a remains.
- Container Station: product page only (https://qnap.com/en-us/software/container-station). Not evaluated beyond "Supports LXD, Docker, and Kata Containers" (page title).

## 6. Xeon D platform caveats under Ubuntu

- **Ubuntu kernels enable in-kernel md autodetect (P, experiment).** In both `6.8.0-151-generic` (24.04 GA) and `7.0.0-44-generic` (26.04 / 24.04.5 HWE) — `kernel_config_and_driver_check.txt` — "CONFIG_BLK_DEV_MD=y" / "CONFIG_MD_AUTODETECT=y". The QTS kernel has it off (§0).
- …but kernel autodetect only covers 0.90 superblocks on type-0xfd partitions (P). — https://docs.kernel.org/admin-guide/md.html — "When md is compiled into the kernel (not as module), partitions of type 0xfd are scanned and automatically assembled into RAID arrays. This autodetection may be suppressed with the kernel parameter raid=noautodetect. As of kernel 2.6.9, only drives with a type 0 superblock can be autodetected and run at boot time." **(inferred)** QNAP's 1.0 arrays on GPT partitions are not assembled by the kernel. Auto-assembly comes from mdadm's udev/initramfs incremental path, which matches Ganneff's observation.
- Controlling mdadm auto-assembly (P). — https://man7.org/linux/man-pages/man5/mdadm.conf.5.html — "This can be used to disable all auto-assembly (so that only arrays explicitly listed in mdadm.conf or on the command line are assembled)". Example in the man page: "AUTO +1.x homehost -all".
- iTCO watchdog, EDAC, ACPI button, microcode and ASPM config on Ubuntu kernels (P, experiment): "CONFIG_ITCO_WDT=m", "# CONFIG_WATCHDOG_NOWAYOUT is not set", "CONFIG_EDAC_SBRIDGE=m", "CONFIG_ACPI_BUTTON=y", "CONFIG_MICROCODE=y", "CONFIG_INTEL_IDLE=y", "CONFIG_PCIEASPM_DEFAULT=y", "CONFIG_SENSORS_IT87=m", "CONFIG_IGB=m", "CONFIG_IXGBE=m", "CONFIG_SERIAL_8250_CONSOLE=y" (6.8.0-151 and 7.0.0-44).
- ECC EDAC: `sb_edac` covers Broadwell-DE (P). — https://github.com/torvalds/linux/blob/master/drivers/edac/sb_edac.c — "Broadwell support … DE processor: - 1 IMC" and "#define PCI_DEVICE_ID_INTEL_BROADWELL_IMC_HA0_TA 0x6fa8". QNAP's `i2c-imc.ko` aliases the same 8086:6FA8 (HARDWARE.md L151). **(inferred)** `sb_edac` will bind on the TS-1685 IMC. Not tested.
- iTCO: `lpc_ich` maps 8086:8c54 to Lynx Point, iTCO v2 (P). — https://github.com/torvalds/linux/blob/master/drivers/mfd/lpc_ich.c — "{ PCI_VDEVICE(INTEL, 0x8c54), .driver_data = LPC_LPT }," and ".iTCO_version = 2,". **The TS-1685 LPC device ID is unverified** (Open question 6).
- intel_idle has a native Xeon D table (P). — https://github.com/torvalds/linux/blob/master/drivers/idle/intel_idle.c — "X86_MATCH_VFM(INTEL_BROADWELL_D, &idle_cpu_bdx),". Parameter semantics (P): https://docs.kernel.org/admin-guide/kernel-parameters.html — "intel_idle.max_cstate= … 1 to 9 specify maximum depth of C-state." / "pcie_aspm= … off Don't touch ASPM configuration at all. Leave any configuration done by firmware unchanged." **(inferred)** Copying QTS's `pcie_aspm=off intel_idle.max_cstate=1` is the conservative starting cmdline. No source explains why QNAP set them.
- The X552/X557 10GbE link-drop bug is documented for 12-core Xeon D only (S). — https://tinkertry.com/how-to-work-around-intermittent-intel-x557-network-outages-on-12-core-xeon-d — "This issue never affected the popular Xeon D-1541 systems with 8 cores." / "Anybody with a 12 core Xeon D system using the X557 10GbE ports". **(inferred)** The 4- and 6-core D-1521/D-1531 are outside the reported population.
- Fans, LEDs, buttons and VPD through the EC: qnap8528 lists the TS-1685 (P, project). — https://github.com/0xGiddi/qnap8528 — "| TS-1685 | QY380 | QY390 | 22/22 | |". Its CI builds against Ubuntu headers: "The workflow builds against the packaged kernel headers of Debian 12 and 13, Ubuntu 24.04 and 26.04". The TS-1685 row has no "Tested" mark (contrast: "TS-873A … ✅ Tested"). The older Stonyx QNAP-EC driver depends on QNAP's library: "this driver uses a library that is supplied by QNAP in it's NAS operating system."
- LCD: on the TS-453A it is an A125 board on ttyS1 at 1200 baud (P, project). — https://github.com/GaryCooper23/truenas-qnap-lcd — "Device: `/dev/ttyS1` (COM2, I/O 0x2F8) — `ttyS0` is the serial console header" / "Framing: 1200 baud, 8N1, no flow control". Local firmware suggests the TS-1685 uses `lcd_tool` on ttyS1 at **19200** (HARDWARE.md L271, unverified), a conflict with the TS-453A value.
- ACPI power button: no TS-1685 report. On the DS1812+ the input devices exist, but the physical button was "not tested" (1d). unRAID on TS-853A: shutdown always reboots (1b).

## Sources

| URL | Title | Quality | Accessed |
|---|---|---|---|
| file:///mnt/data/qnap-ts-1685/documents/TS-1685-QNAP_Turbo_NAS_Hardware_Manual_EN_FINAL_20180328.pdf | TS-1685 Hardware User Manual (2018-03-28) | primary | 2026-12-03 |
| file:///mnt/data/qnap-ts-1685/analysis/FIRMWARE.md | Local firmware analysis | primary (local) | 2026-12-03 |
| file:///mnt/data/qnap-ts-1685/analysis/notes/HARDWARE.md | Local hardware notes | primary (local) | 2026-12-03 |
| file:///mnt/data/qnap-ts-1685/gpl/x/GPL_QTS/kernel_cfg/TS-X85/linux-5.10-x86_64.config | QTS GPL kernel config TS-X85 | primary (local) | 2026-12-03 |
| file:///mnt/data/qnap-ts-1685/analysis/extract/qts-5.2.11.3683/rootfs2/usr/lib/libuLinux_Storage.so.0.0 | QTS storage library strings | primary (local) | 2026-12-03 |
| file:///home/ghively/Vault/06-Research/_runs/qnap-ts-1685-ubuntu-port-2026-12-03/experiments/l4-prior-art/kernel_config_and_driver_check.txt | Ubuntu kernel config + upstream driver check (experiment) | primary (experiment) | 2026-12-03 |
| https://www.qnap.com/en/how-to/faq/article/nas-recovery-guide-for-x86-based-nas | NAS Recovery Guide for x86-based NAS | primary | 2026-12-03 |
| https://www.qnap.com/en/how-to/faq/article/how-do-i-enter-bios-and-console-with-3-5mm-console-port | How do I enter BIOS and Console with 3.5mm Console port? | primary | 2026-12-03 |
| https://qnap.com/en-us/how-to/faq/article/how-to-update-nas-bios-through-the-console-port | How to update NAS BIOS through the console port | primary | 2026-12-03 |
| https://www.qnap.com/en/how-to/faq/article/how-can-i-check-if-my-pcie-expansion-card-is-compatible-with-virtualization-station | QNAP PCIe Compatibility Guide (Virtualization Station) | primary | 2026-12-03 |
| https://www.qnap.com/en-us/how-to/faq/article/frequently-asked-questions-about-ubuntu-linux-station | FAQ about Ubuntu Linux Station | primary | 2026-12-03 |
| https://documentation.ubuntu.com/server/install/general | Operating the server installer | primary | 2026-12-03 |
| https://canonical-subiquity.readthedocs-hosted.com/en/latest/howto/autoinstall-quickstart.html | Autoinstall quick start | primary | 2026-12-03 |
| https://canonical-subiquity.readthedocs-hosted.com/en/latest/tutorial/providing-autoinstall.html | Providing autoinstall configuration | primary | 2026-12-03 |
| https://canonical-subiquity.readthedocs-hosted.com/en/latest/reference/autoinstall-reference.html | Autoinstall configuration reference | primary | 2026-12-03 |
| https://canonical-subiquity.readthedocs-hosted.com/en/latest/howto/configure-storage.html | Configuring storage | primary | 2026-12-03 |
| https://github.com/ubuntu/livefs-editor | livefs-editor | primary (Canonical dev tool) | 2026-12-03 |
| https://canonical-kernel-docs.readthedocs-hosted.com/reference/hwe-kernels/ | HWE kernels | primary | 2026-12-03 |
| https://ubuntu.com/about/release-cycle | Ubuntu release cycle | primary | 2026-12-03 |
| https://ubuntu.com/kernel/lifecycle | Ubuntu kernel lifecycle | primary | 2026-12-03 |
| https://github.com/canonical/subiquity/pull/2355 | filesystem: add rd.auto=1 to grub for storage with md RAID | secondary (unmerged PR) | 2026-12-03 |
| https://bugs.launchpad.net/ubuntu/+source/subiquity/+bug/1876848 | Installation of Focal on a linux raid consistently fails | primary (bug tracker) | 2026-12-03 |
| https://curtin.readthedocs.io/en/latest/topics/storage.html | curtin storage config | primary | 2026-12-03 |
| https://www.debian.org/releases/stable/amd64/ch05s03.en.html | Debian Installation Guide 5.3 Boot Parameters | primary | 2026-12-03 |
| https://pve.proxmox.com/wiki/Installation | Proxmox VE Installation | primary | 2026-12-03 |
| https://docs.kernel.org/admin-guide/md.html | RAID arrays (md) admin guide | primary | 2026-12-03 |
| https://docs.kernel.org/admin-guide/kernel-parameters.html | Kernel parameters | primary | 2026-12-03 |
| https://man7.org/linux/man-pages/man5/mdadm.conf.5.html | mdadm.conf(5) | primary | 2026-12-03 |
| https://github.com/torvalds/linux/blob/master/drivers/edac/sb_edac.c | sb_edac.c | primary (source) | 2026-12-03 |
| https://github.com/torvalds/linux/blob/master/drivers/mfd/lpc_ich.c | lpc_ich.c | primary (source) | 2026-12-03 |
| https://github.com/torvalds/linux/blob/master/drivers/idle/intel_idle.c | intel_idle.c | primary (source) | 2026-12-03 |
| https://github.com/torvalds/linux/blob/master/drivers/ata/ahci.c | ahci.c (1b4b:1475 absence check) | primary (source) | 2026-12-03 |
| https://pci-ids.ucw.cz/v2.2/pci.ids | PCI ID repository | primary | 2026-12-03 |
| https://mirrors.kernel.org/ubuntu/pool/main/l/linux/ | linux-buildinfo 6.8.0-151 / 7.0.0-44 debs | primary | 2026-12-03 |
| https://github.com/intel/Intel-Linux-Processor-Microcode-Data-Files/blob/main/releasenote.md | Intel microcode release notes | primary | 2026-12-03 |
| https://github.com/0xGiddi/qnap8528 | qnap8528 IT8528 EC driver | primary (project) | 2026-12-03 |
| https://github.com/Stonyx/QNAP-EC | QNAP-EC hwmon driver | primary (project) | 2026-12-03 |
| https://github.com/GaryCooper23/truenas-qnap-lcd | truenas-qnap-lcd | primary (project) | 2026-12-03 |
| https://github.com/ABLomas/QNAP-LVM-recovery | QNAP-LVM-recovery | secondary | 2026-12-03 |
| https://thepeoples.io/projects/ds1812/ | DS1812+ Debian and OMV | primary (project) | 2026-12-03 |
| https://src.thepeoples.io/ds1812/tree/public/docs/ds1812-findings-2026-09-23.md | DS1812+ findings | primary (project) | 2026-12-03 |
| https://src.thepeoples.io/ds1812/tree/public/docs/ds1812-monitoring-2026-09-23.md | DS1812+ monitoring | primary (project) | 2026-12-03 |
| https://src.thepeoples.io/ds1812/tree/public/docs/ds1812-unlock-post.md | Unlocking a DS1812+ | primary (project) | 2026-12-03 |
| https://src.thepeoples.io/ds1812/tree/public/scripts/ds1812/rebuild/README.md | DS1812+ separate OS and storage | primary (project) | 2026-12-03 |
| https://www.bigiron.cc/guides/eol-synology-qnap-debian-revival-or-parts-donor | EOL Synology and QNAP NAS Boxes: Debian Revival, TrueNAS, or Parts Donor | secondary | 2026-12-03 |
| https://blog.ganneff.de/2022/11/from-qnap-qts-to-truenas-scale.html | From QNAP QTS to TrueNAS Scale | secondary | 2026-12-03 |
| https://github.com/dynek/QNAP_TVS-463 | QNAP_TVS-463 TrueNAS | secondary | 2026-12-03 |
| https://github.com/YasuhiroABE/ub-autoinstall-iso | ub-autoinstall-iso | secondary | 2026-12-03 |
| https://github.com/ynkjm/ubuntu-serial-install | ubuntu-serial-install | secondary | 2026-12-03 |
| https://github.com/netbootxyz/netboot.xyz/blob/development/roles/netbootxyz/templates/menu/boot.cfg.j2 | netboot.xyz boot.cfg.j2 | primary (source) | 2026-12-03 |
| https://tinkertry.com/how-to-work-around-intermittent-intel-x557-network-outages-on-12-core-xeon-d | X552/X557 link-down on Xeon D-1500 | secondary | 2026-12-03 |
| https://travenec.cz/surviving-qnap-raid-failure | Surviving QNAP RAID failure | secondary | 2026-12-03 |
| https://blog.lerico.net/posts/restoring-corrupted-qnap-volume | Restoring Corrupted QNAP Volume | secondary | 2026-12-03 |
| https://dwaves.de/2026/04/04/how-to-install-gnu-linux-debian-13-on-qnap-x86-nas-ts-559-pro-ts-459-pro-ii-how-to-get-a-package-for-older-version-of-debian-10-buster-how-to-set-cmos-clock-manually-or-face-certificate-verificati | Debian 13 on QNAP TS-559 Pro+ | secondary | 2026-12-03 |
| https://nascompares.com/2023/04/10/how-to-install-proxmox-on-your-qnap-nas/ | How to Install Proxmox on your QNAP NAS | secondary | 2026-12-03 |
| https://www.forum-nas.fr/threads/tuto-installer-proxmox-sur-un-qnap-sans-sortie-video.22215/ | [Tuto] Installer Proxmox sur un Qnap (Sans sortie Video) | tertiary | 2026-12-03 |
| https://forums.truenas.com/t/installing-truenas-on-a-qnap-with-an-add-in-pcie-card-with-2-m-2-nvme-drives/53086 | Installing TrueNAS on a QNAP (TS-1685) | tertiary | 2026-12-03 |
| https://www.truenas.com/community/threads/installing-truenas-on-qnap-devices.91484/ | Installing TrueNAS on QNAP Devices | tertiary | 2026-12-03 |
| https://www.truenas.com/community/threads/running-truenas-on-a-qnap-ts-453be-with-nvme-drives-on-an-accessory-card.105788 | TrueNAS on TS-453Be with NVMe card | tertiary | 2026-12-03 |
| https://www.truenas.com/community/threads/if-you-are-thinking-about-putting-truenas-on-your-qnap-it-is-just-wow-on-mine.107069 | TrueNAS on QNAP "just wow" | tertiary | 2026-12-03 |
| https://forums.unraid.net/topic/98828-unraid-on-qnap-nas-my-experience-ts-853a/ | Unraid on QNAP NAS (TS-853A) | tertiary | 2026-12-03 |
| https://forum.proxmox.com/threads/headless-building-proxmox-server-solution.122641 | Headless building Proxmox server solution | tertiary | 2026-12-03 |
| https://community.spiceworks.com/t/help-with-accessing-bios-on-nas-with-only-small-round-console-port/681635 | Help accessing BIOS (TS-1685 console port) | tertiary | 2026-12-03 |
| https://www.reddit.com/r/truenas/comments/15aetl2/ | Loading TrueNAS on a QNAP TS-1685 (via pullpush) | tertiary | 2026-12-03 |
| https://www.reddit.com/r/homelab/comments/154w7ec/ | TrueNAS/unRAID on a TS-1685 (via pullpush) | tertiary | 2026-12-03 |
| https://www.reddit.com/r/qnap/comments/181878d/ | Installing Unraid on QNAP TS-1685 Without HDMI (via pullpush) | tertiary | 2026-12-03 |
| https://www.reddit.com/r/qnap/comments/16r7lrf/ | 3.5mm Console/debug port (via pullpush) | tertiary | 2026-12-03 |
| https://www.reddit.com/r/qnap/comments/neolkk/ | Reformatting the QNAP DOM for another OS (via pullpush) | tertiary | 2026-12-03 |
| https://www.reddit.com/r/qnap/comments/rfdv7a/ | TrueNAS Scale on TS-873A boots only from M.2 and last two SATA (via pullpush) | tertiary | 2026-12-03 |
| https://www.computerbase.de/forum/threads/natives-linux-auf-qnap-nas-installieren.2065753/ | Natives Linux auf QNAP-NAS installieren | tertiary | 2026-12-03 |
| https://forum.openmediavault.org/index.php?thread/41269-issue-with-installing-omv-on-qnap-ts-453d-4g-us/ | OMV on TS-453D | tertiary | 2026-12-03 |

## Dead ends searched

- **Ubuntu, Debian, Proxmox, OMV or ESXi on a TS-1685, TES-1685, TES-1885U, TS-1886XU or TS-h886.** Searched: "QNAP TS-1685 install Ubuntu OR Debian OR Proxmox OR TrueNAS", "TS-1685 TrueNAS SCALE install", "QNAP TS-1886XU Proxmox install console", "QNAP TS-h886 TrueNAS install", "QNAP TES-1885U Linux install OR TrueNAS". Only TrueNAS/unRAID attempts were found, and they ended at the 8-drive wall.
- **Big Iron QNAP section:** none exists in the guide; the page is generic.
- **Reddit direct fetch:** blocked by a bot wall (old.reddit JSON, the browser, and the web_extract backend all failed). Retrieved through `api.pullpush.io` archive instead. Those comment bodies are the archived text.
- **Ubuntu kernel `annotations` on git.launchpad.net:** 403. Used the buildinfo debs from mirrors.kernel.org instead.
- **MAAS power-driver docs:** 404 at canonical.com/maas/docs/reference-power-drivers and maas.io. MAAS also needs PXE plus a power driver; the TS-1685 has no BMC (no IPMI in the hardware manual). Not pursued.
- **netboot.xyz serial build:** none found. The template sets the serial cmdline only for GCE.
- **kexec on QNAP:** no published use. The QTS kernel supports it, but no binary ships.
- **TS-1685 DOM photos, connector, vendor:** none found. HARDWARE.md also lists this as open.
- **A "GRUB on DOM, root on M.2 SATA" Ubuntu report on any QNAP:** none. The closest are Proxmox on TS-h973AX (bootloader on USB, root on a bay SSD) and rEFInd on TVS-463.
- **Upstream driver for 1b4b:1475:** none in ahci, mvsas or mvumi, and no pci.ids entry. I did not grep the whole kernel tree, so a driver elsewhere is unlikely but not excluded.

## Open questions

1. TS-1685 DOM physical form: connector (9/10-pin USB header?), 3.3 V vs 5 V, socketed or glued, and whether the board has a second free USB header. This decides whether a 16–32 GB SLC eUSB DOM replacement is the clean boot device. **(inferred)** Highest-value photo to obtain.
2. Can the TS-1685 BIOS boot UEFI from an M.2 SATA slot (PCH AHCI) and from the front bays? Only sibling evidence exists: TS-873A yes for M.2; TS-h973AX no for bays.
3. Does a GPU in a TS-1685 PCIe slot give POST/BIOS video? The two owner reports conflict (bs-geek yes, 2025; wesleystoltz no, 2018).
4. Ubuntu 26.04 dracut and md-root auto-assembly: was rd.auto handled in dracut or curtin after PR #2355 closed? It matters for any root-on-md (M.2 RAID1) design on 26.04. 24.04 uses initramfs-tools (not verified in this lane).
5. The bay-controller blocker: does any Linux driver (QNAP mv14xx source, Marvell OEM driver, ahci quirk) support 1b4b:1475, or must the bays be re-cabled to an LSI HBA as one commenter proposed? Cross-lane with hardware.
6. TS-1685 LPC/PCH device ID (iTCO binding), the ACPI power-button path (EC vs ACPI), and whether QTS's `pcie_aspm=off` / `intel_idle.max_cstate=1` fix a known Xeon D or board issue. The Intel D-1500 spec update is NDA (search hit only).
7. LCD interface on the TS-1685: ttyS1 at 19200 (local firmware hint) or 1200 (A125 on TS-453A)?
8. Does the QNAP console port need non-RS-232 logic levels? One Reddit commenter suspected so and one builder failed. QNAP sells CAB-CONSOLE-UPJ-1M8.
9. Whether 26.04.1 has shipped (a point release normally enables LTS-to-LTS upgrades). Not checked.

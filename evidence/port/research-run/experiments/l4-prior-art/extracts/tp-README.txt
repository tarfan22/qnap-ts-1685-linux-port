# DS1812+ separate OS and storage

The default is **32 GiB per disk in an eight-member OS RAID1**, with the
remaining space on each disk in an eight-member storage RAID6. The existing
F400:F400 USB contains only EFI/kernel/ramdisk/recovery boot payloads. Debian
13 and OMV 8 run on the internal OS mirror. OMV can reconfigure storage later;
the OS boot image contains no data-array UUID or required storage mount.

This is a **destructive rebuild**, not an in-place data migration. Back up any data you need before proceeding, and inspect your own disk serials.
The supplied source template is specific to this DS1812/kernel/sticker MAC;
substitute and validate the actual machine's identity before use elsewhere.
Do not run the historical d-i-provision.sh.

See [publication validation](../../../docs/VALIDATION.md) for post-scrub checks.

## Components

- capture-os.sh: plan by default; --apply streams an OS-only tar archive while
 configuration writers are stopped, then restarts previously active services.
 Copy over SSH into a private directory on another host, with pipefail set.
 It excludes the old NAS data by an explicit top-level OS directory list.
- build-runtime.py: run on the NAS to package its native Python, partitioning,
 mdadm, filesystem and SSH tools and libraries. It includes no credentials.
- create-plan.py: generate new array/filesystem UUIDs and a reviewable plan from
 a saved inventory and verified OS archive. Never regenerate UUIDs halfway
 through a migration; amend the existing plan's backup/boot hashes instead.
- build-rebuild-images.py: build independent RAM recovery and the OS-mirror
 boot image from the proven diagnostic archive/template. Supply the actual
 authorized public keys, new root UUIDs and pristine matching ext4 module.
 Supply your actual LAN1 sticker MAC with `--lan1-mac`; the builder replaces
 the anonymized MAC in the source template.
 Supply a private Ed25519 recovery host key with `--rescue-host-key` (mode 0600).
 Pin the generated `rescue-host-key.pub` through a trusted connection before
 booting. Both images remove unauthenticated telnet and HTTP diagnostics.
 RAM recovery starts key-only SSH and does not assemble disks, format anything,
 or restore anything automatically. Generated recovery images contain the
 private host key: store them privately and never commit or publish them.
- prepare-boot-chain.py: retain the proven EFI machine code/device-handle fix;
 replace only same-length embedded menu and GRUB configuration data. Both
 normal and recovery selectors restore the modern RAM recovery menu before
 handing control to their respective payload. Factory files remain present.
- install-boot.py: plan by default; verifies the exact boot-USB serial, source
 bundle hash, existing kernel hash, FAT layout and space before copying files. Unchanged payloads are skipped when calculating atomic-copy
 headroom and are not rewritten.
 It unmounts/remounts read-only and compares durable bytes. It never changes
 partition tables. Back up both FAT partitions off the NAS first. Obsolete
 initrd backup files may need to be archived elsewhere to provide headroom.
- rebuild.py: plan by default; --apply also requires --confirm-plan-sha256.
 Refuses the running OS, non-RAM recovery/archive, missing or changed disks,
 active swap/arrays/LVs, mounted targets, bad/incomplete backups and missing
 boot-success payloads. It partitions by reviewed serial, checks geometry,
 creates both arrays, checks UUIDs/levels/member count, creates fresh ext4
 (zero reserved-block percentage on the separate data filesystem),
 restores the OS, writes separate mounts/OMV records, and installs boot rearm.
- rearm-boot.py: a systemd oneshot validates the running OS mirror and recorded
 USB payloads after the OMV engine is active, then rearms Debian. A failed boot
 retains the independent RAM recovery path. Boot payload changes require an
 explicit update of their recorded hashes.

## Staging and cutover

1. Run `python3 rebuild.py --inventory` on the NAS and save its JSON on the
 workstation. Inspect serials, sizes, current filesystems and installed software. Save
 both USB FAT images off the NAS and compare their hashes with the devices.
2. Capture and verify the OS archive off the NAS. It contains private SSH host
 keys and configuration: never commit it or publish it through an HTTP server.
3. Create the plan; build and test both images and the EFI configuration changes.
 Record the USB serial and installed boot-payload hashes in the plan. Validate
 the tools in an isolated chroot/RAM-backed environment before booting them.
4. Install the boot bundle in `rescue` mode, read-back verify, then restart into
 RAM recovery. Use the previously pinned recovery SSH host key.
 No internal-disk changes occur merely by booting recovery.
5. Transfer the private OS archive over SSH into /stage (a separate 1200 MiB
 tmpfs). Transfer this directory as /stage/rebuild, the current postinstall directory
 as /stage/postinstall, generated menus as /stage/chain, and plan.json beside them. The recovery root is a 512 MiB tmpfs.
 Re-check available RAM and disk identities before applying.
6. Review `python3.13 /stage/rebuild/rebuild.py --plan /stage/plan.json
 --archive /stage/os-final.tar.gz`. Use the displayed plan hash with --apply
 and --confirm-plan-sha256 only after the destructive disk list is approved.
7. Inspect restored fstab, OMV database, SSH keys and root/data UUIDs. Preserve
 the supplied post-install helpers and OS-storage policy. Verify the new
 arrays' resync is running; unlike the legacy array, they must not remain
 frozen. Initial synchronization can continue while the NAS is online.
8. To activate the restored OS without another hardware cycle, write exactly
 its filesystem UUID plus newline to /stage/activate-os, then exit SSH. Stop
 the recovery SSH listener first so teardown does not race new sessions. PID1
 validates the marker, moves the restored root, unmounts recovery tmpfs and
 explicitly executes BusyBox switch_root. Busy mounts are retried ten times;
 failure keeps PID1 alive and attempts to restore key-only SSH if the native
 recovery runtime is still available. Do this only
 after restore checks.
9. Verify the running root and data are different filesystems, correct RAID
 levels/member counts, OS mutation refusal, data management, .4/sticker MAC,
 SMART, temperature/fans, LEDs and boot-success rearm. Run selected post-install
 deployment steps on the separated system. A subsequent cold boot is a
 separate validation of the normal OS-mirror boot image.

The rebuild destroys all old NAS content. Retain both off-NAS OS backups and
USB images until the new layout and recovery path are proven. A script failure
does not authorize blindly repeating partitioning against partially restored
disks; inspect the stage and resume deliberately from RAM recovery.

## OMV policy

The postinstall `os-policy` step protects structural storage mutations against
the root mirror, its component partitions, parent disks and boot USB. It leaves
root mounted read/write for Debian and SSH administration. Read-only inspection
and SMART remain available. The native MD plugin handles data operations;
unallocated, signature-free `ds1812-data` partitions are added to the MD
and filesystem candidate pickers, while
OS devices are removed from that picker. Repartitioning the shared physical
disks and resizing the OS allocation remain SSH tasks.

OMV does not expose a pre-mutation RPC extension hook. Two narrow, idempotent
hooks in its dispatcher invoke the separate policy helper. ExecStartPre checks
and reapplies them after package replacement, refusing unsupported dispatcher
structure. A similarly guarded block-device patch handles partition sector
sizes, and a reserved-data backend preserves native format/wipe operations
inside the data partition. See ../postinstall/README.md for the RAM-disk
integration test. Keep these compatibility tests when upgrading OMV. This is protection
against storage-management mistakes, not a boundary against an administrator
who can run arbitrary commands through plugins or scheduled jobs.

## Tests

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/ds1812/rebuild/test-rebuild.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/ds1812/postinstall/test-postinstall.py
php scripts/ds1812/postinstall/test-storage-policy.php
php scripts/ds1812/postinstall/test-data-partition.php
# Requires chroot capability; run against both generated images:
python3 scripts/ds1812/test-init-handoff.py /private/build/os-mirror.gz
python3 scripts/ds1812/test-init-handoff.py /private/build/rescue.gz
```

Tests cover layout/identity/refusal, archive safety and required contents,
root/data configuration, RPC patch idempotency, root ancestry vs sibling data,
mutation rejection/data forwarding, candidate preservation, embedded boot
configuration changes, recovery gating, and exact packed handoff behavior.
They do not substitute for the live post-rebuild and cold-boot checks.


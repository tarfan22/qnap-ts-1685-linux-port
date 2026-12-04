# F_TS-X85_20170210-1.3.0_512M.img (QNAP-published TS-1685 DOM recovery image)
url: https://download.qnap.com/Storage/tsd/fullimage/F_TS-X85_20170210-1.3.0_512M.img
sha256: f20135fd305289942d209e935246bbc888d69252ebe65e9903228378e5b3843c
local: /mnt/data/qnap-ts-1685/firmware/recovery/F_TS-X85_20170210-1.3.0_512M.img

## fdisk -l
Disk F_TS-X85_20170210-1.3.0_512M.img: 492 MiB, 515899392 bytes, 1007616 sectors
Units: sectors of 1 * 512 = 512 bytes
Sector size (logical/physical): 512 bytes / 512 bytes
I/O size (minimum/optimal): 512 bytes / 512 bytes
Disklabel type: dos
Disk identifier: 0xb66e61e9

Device                            Boot  Start     End Sectors   Size Id Type
F_TS-X85_20170210-1.3.0_512M.img1          32    4351    4320   2.1M 83 Linux
F_TS-X85_20170210-1.3.0_512M.img2 *      4352  488959  484608 236.6M 83 Linux
F_TS-X85_20170210-1.3.0_512M.img3      488960  973567  484608 236.6M 83 Linux
F_TS-X85_20170210-1.3.0_512M.img4      973568 1007615   34048  16.6M  5 Extended
F_TS-X85_20170210-1.3.0_512M.img5      973600  990207   16608   8.1M 83 Linux
F_TS-X85_20170210-1.3.0_512M.img6      990240 1007615   17376   8.5M 83 Linux

## p1 GRUB version string (kernel.img/normal.mod)
1.98+20100804-5ubuntu3

## p1 /grubenv
# GRUB Environment Block
saved_entry=0
prev_saved_entry=

## p2 /boot listing
  36433   40755 (2)      0      0    1024  9-Feb-2017 23:27 .
      2   40755 (2)      0      0    1024  9-Feb-2017 23:27 ..
  36434  100644 (1)      0      0   7518832  9-Feb-2017 23:27 bzImage
  36435  100644 (1)      0      0      67  9-Feb-2017 23:27 bzImage.cksum
  36436  100644 (1)      0      0   22036850  9-Feb-2017 23:27 initrd.boot
  36437  100644 (1)      0      0      72  9-Feb-2017 23:27 initrd.boot.cksum
  36438  100644 (1)      0      0   50419344  9-Feb-2017 23:27 rootfs2.bz
  36439  100644 (1)      0      0      71  9-Feb-2017 23:27 rootfs2.bz.cksum
  36440  100644 (1)      0      0   12373608  9-Feb-2017 23:27 rootfs_ext.tgz
  36441  100644 (1)      0      0      75  9-Feb-2017 23:27 rootfs_ext.tgz.cksum
  36442  100644 (1)      0      0   102666240  9-Feb-2017 23:27 qpkg.tar
  36443  100644 (1)      0      0      70  9-Feb-2017 23:27 qpkg.tar.cksum


## grep verify/pgp/gcry_dsa in p1 moddep.lst
0

---
name: extracting-android-images
description: >-
  Unpack Android partition images from the packages that ship them: an A/B
  OTA payload.bin, a dynamic super.img, an Android sparse image, a boot
  image, and the older block-OTA .dat image. Use when opening an OTA zip,
  a factory or fastboot image set, payload.bin, super.img, a sparse image,
  boot.img, vendor_boot.img, init_boot.img, recovery.img, or system.new.dat.
  /extracting-android-images
---

# Extracting Android images

The file you start from is a container. Unwrap one layer at a time until the bytes are a filesystem image or a boot image.

| Package | What is inside |
|---------|----------------|
| A/B OTA zip | `payload.bin` and `payload_properties.txt`. Recovery looks for `payload.bin` |
| Fastboot / factory image set | One file per partition. A dynamic-partition device packs the OS partitions into one `super.img`. Xiaomi's archive layout is in `oem-xiaomi` |
| Block OTA zip | `<partition>.new.dat` and `<partition>.transfer.list` |

A payload for a dynamic device names the logical partitions (`system`, `system_ext`, `product`, `vendor`, `odm`, and the `*_dlkm` partitions). Those come out as their own images. `super.img` is the fastboot packaging of the same partitions. Unpack `super.img` when that is the file you have.

## payload.bin

An `update_engine` payload. Magic `CrAU`, major version 2. A header, a protobuf manifest (`system/update_engine/update_metadata.proto`), then the blobs. The manifest names each partition and the operations that rebuild it.

A full payload has no `old_partition_info`. Empty blocks are `ZERO`. The rest are `REPLACE`, `REPLACE_BZ`, or `REPLACE_XZ`. `--enable_replace_zstd` switches the compressed form to `REPLACE_ZSTD`. A delta payload has `old_partition_info`, and its operations read the old partition (`SOURCE_COPY`, `SOURCE_BSDIFF`, `BROTLI_BSDIFF`, `PUFFDIFF`, and on later minor versions `ZUCCHINI` and `LZ4DIFF`).

`ota_extractor` (`system/update_engine/aosp/ota_extractor.cc`, host binary) writes `<partition>.img`. `--payload` is the payload file. `--payload_offset` is the byte where that payload starts when the file is a larger container. `--output_dir` is the destination. `--partitions` is a comma-separated subset. An incremental payload needs `--input_dir` of the old `<partition>.img` files. From the payload alone it applies `REPLACE`, `REPLACE_BZ`, `REPLACE_XZ`, `REPLACE_ZSTD`, and `ZERO`. From the old images it applies `SOURCE_COPY`, `SOURCE_BSDIFF`, `BROTLI_BSDIFF`, `PUFFDIFF`, `ZUCCHINI`, `LZ4DIFF_BSDIFF`, and `LZ4DIFF_PUFFDIFF`. It fills the verity hash tree and FEC, then checks the new partition hash.

`payload_info` (`system/update_engine/scripts/payload_info.py`) prints the header and the manifest.

https://github.com/erfanoabdi/update_payload_extractor is a Python 2 extractor. Its `extract.py` writes the same `<partition>.img` names, and `--list_partitions` prints sizes. A delta uses `--source_dir` of old `<partition>.img` files, and a partition with no source file is skipped. The operations it applies are `REPLACE`, `REPLACE_BZ`, `REPLACE_XZ`, `ZERO`, `SOURCE_COPY`, `SOURCE_BSDIFF`, `BROTLI_BSDIFF`, and `PUFFDIFF`. Diff operations run `bspatch` and `puffin` from `tools/<OS>/bin` in that repository.

## super.img

A liblp image. The first 4096 bytes are reserved, then the geometry (`LP_METADATA_GEOMETRY_MAGIC` `0x616c4467`) and the header (`LP_METADATA_HEADER_MAGIC` `0x414C5030`). Logical partitions are extents in that metadata. The format is `system/fs/fs_mgr/liblp`. The metadata minor version runs through 2.

A fastboot `super.img` is usually sparse. Both tools below read the raw geometry, so expand the sparse image first. `super_empty.img` is metadata with no partition bytes.

`lpunpack` (`system/extras/partition_tools`, host tool) copies every linear extent to `<name>.img`. It stops when the file is still sparse. `-p` selects partitions, `-S` selects the slot, and `-i` adds another image when an extent's target is a further super image.

`superunpack` from https://github.com/munjeni/super_image_dumper dumps the first extent of each partition into the current directory. The suffix comes from the magic it recognizes: `.ext4`, `.img` for an Android boot image, `.elf`, `.vfat`, and `.bin` for anything else, including erofs. A trailing `1` clears the ext4 shared-blocks flag. `resize2fs` and `e2fsck -E unshare_blocks` then make that image writable.

## Android sparse images

A transfer encoding. Magic `0xed26ff3a`, in `system/core/libsparse/sparse_format.h`. Chunks are raw (`0xCAC1`), fill (`0xCAC2`), don't-care (`0xCAC3`), and CRC32 (`0xCAC4`). Don't-care is a hole in the expanded image.

`simg2img` expands sparse to raw. `img2simg` packs raw into sparse. Both are host tools in that directory. The Debian package `android-sdk-libsparse-utils` ships them, plus `simg_dump`. `simg2img` requires the sparse magic.

Fastboot images and `super.img` are the files that arrive sparse. A payload-extracted image and a boot image are already raw.

## Boot image

`boot.img`, `init_boot.img`, and `recovery.img` start with `ANDROID!`. `vendor_boot.img` and `vendor_kernel_boot.img` start with `VNDRBOOT`. The header version sits with the first size fields. The layout is `system/tools/mkbootimg/include/bootimg/bootimg.h`. `unpack_bootimg` in that directory reads both magics. `--format=mkbootimg` prints the arguments that rebuild the image.

Versions 0 through 2 share one layout, and each version adds a piece. Version 3 replaces that layout.

| Header | `ANDROID!` image | Companion `VNDRBOOT` image |
|--------|------------------|----------------------------|
| 0 | Kernel, ramdisk, optional second stage. Page size is in the header | |
| 1 | Version 0, plus a recovery dtbo or acpio | |
| 2 | Version 1, plus a dtb | |
| 3 | Kernel and generic ramdisk. Page size is 4096. Load addresses leave this image | Vendor ramdisk, dtb, vendor cmdline. Its own page size |
| 4 | Version 3, plus a signature after the ramdisk | Version 3, plus a vendor ramdisk table and bootconfig |

Header 4 vendor ramdisk types are platform (always loaded), recovery, and dlkm. Each entry has a name, a size, an offset, and a board id.

`init_boot` is an `ANDROID!` image that carries the generic ramdisk, with a kernel size of 0. `boot` then keeps the kernel and its ramdisk is empty. `vendor_kernel_boot` is a `VNDRBOOT` image, and the dtb moves there when that partition exists. A non-A/B `recovery.img` is a boot image, and on header 1 and 2 it also carries the recovery dtbo or acpio. On A/B the recovery ramdisk is the boot ramdisk, or a vendor ramdisk of type recovery.

Each piece is padded to the page size. `unpack_bootimg` writes `kernel`, `ramdisk`, and the other pieces the header sizes name: `second`, `recovery_dtbo`, `dtb`, `boot_signature`, `vendor_ramdisk` or `vendor_ramdiskNN`, `bootconfig`.

The ramdisk file is a compressed cpio. Gzip is the default (`1f 8b`). `BOARD_RAMDISK_USE_LZ4` selects legacy lz4 (`02 21 4c 18`), the form the kernel decompressor accepts. `BOARD_RAMDISK_USE_XZ` selects xz (`fd 37 7a 58 5a 00`). An uncompressed newc cpio starts with `070701`. Decompress the file, then extract the cpio.

A version 2 image stores one dtb. An older kernel concatenates dtbs onto the kernel, and those stay inside the extracted `kernel`. A flattened device tree starts with `0xd00dfeed`. https://github.com/PabloCastellano/extract-dtb splits that concatenation. `dtc` turns one dtb into text.

A dtbo image is a table of overlays, magic `0xd7b7ab1e` (`system/libufdt`). An AVB hash footer can follow a boot image. The header sizes cover the boot image itself.

## Block OTA `.dat` images

A non-A/B block package stores a partition as `<partition>.new.dat` plus `<partition>.transfer.list`. The `.dat` is often brotli (`.new.dat.br`); decompress that first. `sdat2img.py` from https://github.com/xpirt/sdat2img applies the transfer list and writes a raw ext4 image.

An incremental block package ships `<partition>.patch.dat`. Applying that patch needs the old image. `sdat2img` applies a full `.new.dat` only.

## The raw image

ext4, erofs, or f2fs. Dynamic-partition ext4 often has the shared-blocks read-only feature, so it mounts read-only until the blocks are unshared. erofs is read-only. Mounting or extracting that filesystem produces the directory dump `proprietary-files` reads.

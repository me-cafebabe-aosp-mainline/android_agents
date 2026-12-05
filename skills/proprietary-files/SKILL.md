---
name: proprietary-files
description: >-
  LineageOS proprietary blob lists and extract-utils. Use when reading or
  editing a proprietary-files list, extract-files.py or extract-files.sh,
  setup-makefiles, blob pinning, or the generated vendor tree.
---

# Proprietary files

The list lives in the device tree. extract-utils copies those files into `vendor/<oem>/<device>` and writes the makefiles that install them. The device makefile inherits that vendor makefile (`device-tree-structure`).

Published vendor repositories are in `community-lineageos`.

## About LineageOS extract-utils

`extract-files` reads the lists and a source. The default source is `adb`. A directory dump is the other common source. An install zip in the AOSP format is a source too; a LineageOS zip is one example, and so is any other zip in that format. Unpacking a zip by hand is in the local wiki, `pages/extracting_blobs_from_zips.md` and `pages/extracting_blobs_from_zips_manually.md`. The manual page still names `extract-files.sh`.

Several source arguments mean the first is a dump and each later one is an incremental OTA applied on top of it.

`setup-makefiles` rewrites the vendor makefiles from the lists. On the Python tools, `setup-makefiles.py` is `extract-files.py --regenerate_makefiles`.

One product usually has one `proprietary-files.txt`. A header comment records the source build fingerprint. Another list is for blobs that are not part of every install.

`tools/extract-utils/sort-blobs-list.py` sorts a list. A device tree may wrap that script. A script that only one tree carries is that tree's own helper.

The short public note is `pages/internal/working_with_blobs.md`. The line format below is the one both parsers accept.

### List lines

```
[-]source[:destination][;ARG[=value]]...[|sha1][|fixup_sha1]
```

- `#` starts a comment. A blank line and then a comment starts a section. `--section` keeps one section. The shell matches the comment as a case-insensitive substring. Python matches it with `fnmatch`. `--section` limits extraction. Makefile generation reads the whole list.
- The first path component is the partition (`vendor`, `odm`, `system`, `system_ext`, `product`). The rest is the path on that partition.
- A leading `-` forces a module. These become modules without the dash: `.so` under `lib` or `lib64`, `.ko` under `lib/modules`, files under `bin` or `lib/rfsa`, `.apk`, `.jar`, `.apex`, and files under `etc/vintf`.
- `:` is the installed name when it differs from the source name. The extractor tries the installed name first, then the source name. `;TRYSRCFIRST` tries the source name first.
- `;ARG` is a flag for extraction or for the generated makefile. Common flags are `PRESIGNED`, `SYMLINK`, `MODULE_SUFFIX`, and `REQUIRED`. The full set is `FileArgs` in `tools/extract-utils/extract_utils/file.py`.
- The first hash pins the bytes before fixups. The second pins the bytes after fixups. When the copy already in the vendor tree matches either hash, that copy is kept. `--kang` rewrites the pins. A comment on a kanged or patched line says where the blob came from.

```
vendor/lib64/libblob.so
-vendor/lib64/libneeded.so
vendor/lib64/libstock.so:vendor/lib64/librenamed.so
vendor/app/App.apk;PRESIGNED
vendor/lib64/libpinned.so|<sha1>|<fixup_sha1>
```

### Python

LOS 22 and later. LOS 24 ships only these templates, under `tools/extract-utils/templates/single-device` and `multi-device`.

`ExtractUtilsModule(device, vendor)` registers `proprietary-files.txt`. The common script defines `module` at import time. `add_proprietary_file` registers another list. `add_copy_files_guard(name, value, invert=...)` wraps that list's entries in the generated product makefile. The files are still extracted.

`blob_fixups` maps an installed path, or a tuple of paths, to a chained `blob_fixup()`. The methods (patchelf, regex, binary replace, patch files) are in `extract_utils/fixups_blob.py`. Patch files sit in the device tree, and the fixup names them. `lib_fixups` starts from the shared `lib_fixups` and adds a rule for a whole library name, such as a `_vendor` suffix. A fixup stays in the tree that owns the file.

`namespace_imports` is written into the generated `Android.bp` `imports`. What a Soong namespace does is in `building-how-to`.

A common tree uses `ExtractUtils.device`. A device tree that shares one uses `ExtractUtils.device_with_common(module, '<common>', vendor)`. That imports the common tree's `extract-files.py` and runs both vendor trees. `--only-common`, `--only-target`, and `--only-name` limit the run.

`add_firmware_proprietary_file` reads `proprietary-firmware.txt` as radio images. `add_generated_carriersettings` builds a carrier-settings list from the dump.

### Shell

Through LOS 22.2. The templates are `tools/extract-utils/templates/single-device` and `multi-device` in that tree. The helper is `extract_utils.sh`. `blob_fixup` is a shell function. The list line is the one above.

The helper extracts the path passed to `extract` or `extract_firmware`. Which lists to pass, including a flag that switches directories or pulls in a further common tree, is code in that device tree's own script.

The family template works like this. The device script sets `DEVICE`, `VENDOR`, and `DEVICE_COMMON`, then runs the common `extract-files.sh`. The common script sources the device script so both `blob_fixup` functions apply, and the device script returns immediately when it is sourced.

## Avoid using proprietary files with DMCA takedown risk

Megvii / Face++ libraries and SenseTime license files draw takedown requests against public repositories. The Python extractor aborts when the basename matches and the file bytes match (`extract_utils/prohibited_files.py`).

Listing them is fine during early bringup. Keeping them is fine when that vendor tree will stay private. `--allow-prohibited-files` is how the Python extractor allows that extract. Remove them before the vendor tree is published. Shim replacements are in `device-bringup-overview`.

The shell extractor has no such check. A list that will be published still leaves them out.

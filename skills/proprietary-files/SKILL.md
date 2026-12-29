---
name: proprietary-files
description: >-
  LineageOS proprietary blob lists and extract-utils. Use when reading or
  editing a proprietary-files list, adapting one from another device,
  extract-files.py or extract-files.sh, setup-makefiles, blob pinning,
  the generated vendor tree, or a fixup that redirects a blob's imports
  to a shim (such as legacy ION on a mainline kernel).
---

# Proprietary files

The list lives in the device tree. extract-utils copies those files into `vendor/<oem>/<device>`
and writes the makefiles that install them. The device makefile inherits that vendor makefile (`device-tree-structure`).

Anyone can publish a vendor repository wherever they want.
LineageOS publishes its vendor repositories under the TheMuppets organization (`community-lineageos`).

## About LineageOS extract-utils

`extract-files` reads the lists and a source.
The default source is `adb`. A directory dump is the other common source.
An install zip in the AOSP format is a source too;
a LineageOS zip is one example, and so is any other zip in that format.
Unpacking a zip by hand is in the local wiki,
`pages/extracting_blobs_from_zips.md` and `pages/extracting_blobs_from_zips_manually.md`.
The manual page still names `extract-files.sh`.

Several source arguments mean the first is a dump and each later one is an incremental OTA applied on top of it.

`setup-makefiles` rewrites the vendor makefiles from the lists. On the Python tools, `setup-makefiles.py` is `extract-files.py --regenerate_makefiles`.

One product usually has one `proprietary-files.txt`. Another list is for blobs that are not part of every install.

`tools/extract-utils/sort-blobs-list.py` sorts a list. A device tree may wrap that script. A script that only one tree carries is that tree's own helper.

The short public note is `pages/internal/working_with_blobs.md`. The line format below is the one both parsers accept.

### List lines

```
[-]source[:destination][;ARG[=value]]...[|sha1][|fixup_sha1]
```

- `#` starts a comment. A blank line and then a comment starts a section. `--section` keeps one section. The shell matches the comment as a case-insensitive substring. Python matches it with `fnmatch`. `--section` limits extraction. Makefile generation reads the whole list.
- The first path component is the partition (`vendor`, `odm`, `system`, `system_ext`, `product`). The rest is the path on that partition. Python uses that component as the lookup root and does not fill in a default. The shell extractor treated a missing prefix as `system`. An unprefixed path is resolved from the dump root, so write the partition on every line.
- A leading `-` forces a module. With ELF checking on, these also become modules: `.so` under `lib` or `lib64`, `.ko` under `lib/modules`, files under `bin` or `lib/rfsa`, `.apk`, `.jar`, `.apex`, and files under `etc/vintf`. `.apk`, `.jar`, `.apex`, and vintf files do so even when the check is off.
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

### A list from another device is that device's set

Deleting lines the new source lacks keeps the intersection of the two devices.

This device can ship files the other list never named.

Extract only reports a path the list already names, and the linker only reports a `DT_NEEDED` entry,
so a configuration file or an ELF opened by `dlopen` stays invisible.

A directory of modules one HAL opens by name, such as `vendor/<lib>/camera`, is one family.
Compare the extraction source for each family and add what a consumer on this device opens.

A 32-bit executable never loads a 64-bit library, and a 64-bit executable never loads a 32-bit one.

Vendors often ship the unused bitness as leftovers, so the other bitness is not required just because the dump has it.

When the common list already names a module, leave it there. Do not
also list it on the device, including the other bitness of the same
basename, until the common copy is shown not to work on this device.

### A family common list is shared

A common list installs into every device that inherits that tree.
Extracting it from one device dump replaces those blobs for every
sibling. Pins that do not match that dump fail the run. That is a
warning that the dump is not the source those pins name, not a
reason to unpin and refill from one sibling.

A blob that differs on one device belongs on that device's list.
Keep the common copy for the others.

A blob the common list still lacks can be copied from one device
dump for bringup. Extract only that entry. Do not re-extract the
rest of the common list from that dump. Mark the line as from that
device, and treat it as temporary until a proper family source
exists.

### Globbing on the source

List lines are literal paths. extract-utils does not expand wildcards in them.

A generated list is one way to fill a family from the source.

A hand-written list still has to be compared with the source, as the previous section says.

- `add_generated_proprietary_file(file_list_name, partition, rel_path=None, regex=None, skip_file_list_name=None)` builds its list from the source directory. A file is kept when `regex` matches its path relative to `partition/rel_path`.
- `skip_file_list_name` names a list of paths to leave out. Those paths are relative to `partition/rel_path` too, not to the partition root.
- The list is rewritten only with `--regenerate` (`-r`). Without that flag, the existing file is used.
- Commit the regenerated list and review it with `git diff`. That diff shows what changed between two dumps.

Keep pinned, renamed, and fixed-up entries in a hand-written list.

### Generated vendor makefiles

`Android.bp` and `*-vendor.mk` in the vendor tree are extract-utils output.
Persistent changes belong in the device list and `extract-files.py`.
Regenerating writes the vendor files.

A hand edit of a generated vendor makefile is only a local test.
Do not commit it. Put the same change in the list or in
`extract-files.py`, then regenerate.

### A rerun wipes the vendor tree

Vendor output goes to the tree that holds the `tools/extract-utils` the script loads.

That root is found by resolving the path, so a `tools/` symlink in another tree sends the output into the tree it points to.

Check `extract_utils/tools.py` before trusting the output location.

Each run empties the vendor directory except its dot entries, so `.git` survives, and then re-extracts.

Commit or back up hand edits in a generated vendor tree before running.

`--only-target` handles only the device's own list.
The common tree's list runs in a full run or with `--only-common`.
A failing common entry stops the full run and leaves `--only-target` unaffected.

### A missing file, a bad pin, or a name clash stops the build

- A listed file that the source lacks stops a full run with `file not found`. Remove the entry when none of the firmware you have contains it.
- Soong builds a module once per variation the product requests. Variations include architecture, OS, SDK version, and recovery. A dependency has to provide the consumer's variation. Otherwise the error is `dependency "<dep>" of "<module>" missing variant`, and it names the requested variation beside the ones that exist. A 32-bit consumer of a library that was listed only under `lib64` (`arch:arm`) is one case. Give the dependency a source for each variation its consumers are built for, or stop building the consumer for the variation it lacks.
- extract-utils decides those architectures from the list. The same relative path under `lib` and `lib64` becomes one module (`CommonFileTree.common_files`) whose `compile_multilib` follows the ELF classes. A path listed under only one of them is only that bitness. The pairing is not limited to a 32/64 ELF pair: any same-named files are paired, and `write_elfs_package` then requires each file to be an ELF with a machine and a bitness. `lib/rfsa` is removed before the pairing and written as `prebuilt_rfsa`. `lib64/rfsa` is not, so a non-ELF file left there is generated as a shared library.
- A pin that matches neither the source nor the backup stops the run with `Some files failed to process`. A pin is a claim about the bytes, so decide which side is right before you edit it. A common list also changes the blobs of every device that uses it, so say so in the commit.
- A module name has to be unique among the namespaces visible to the product. Two definitions fail with `found in multiple namespaces`. Remove one, or stop making both namespaces visible. A vendor prebuilt and a source module the product already builds are one case. Keep a prebuilt the source tree does not build. The same basename under `lib/` in one tree and `lib64/` in another is still one module name. Pairing of the two bitnesses into a single module only happens inside one list.
- A prebuilt that selects over a source module of the same base name has to install to the same partition. Soong fails with `partition is different`, naming both partitions and both modules. The prebuilt's partition comes from its path. A `vendor` prebuilt paired with a `system_ext_specific` source module is one case. Rename one module, or do not select the prebuilt over that source.
- Scan for name collisions before a build. Compare the `name:` values in the generated `Android.bp` with the namespaces in `PRODUCT_SOONG_NAMESPACES`. Soong reports one failure per run, so a scan finds the rest at once.

### Comments only name the section and the source of the blobs

Do not write explanatory comments in a list, such as what a blob does, why it is listed, pinned, or
patched, or what was removed. Put that in the commit message.

These are the comments a list has:

- The header says where the unpinned blobs came from: a build fingerprint (`<product>-user <release> <id> release-keys`), a CAF tag (`LA.UM.<...>`), or a sentence naming the device and the package version. Further header lines name other dumps that contributed blobs. "unless pinned" on that line means a pinned entry can come from somewhere else.
- A section title is the subsystem or component (`# Audio`, `# GNSS configs`, `# Bluetooth (A2DP)`). A blank line comes before it. That text is the `--section` name.
- A group taken from another device or package says so on its title: `# <component> - from <device or package>`. That is the note for a kanged blob. A pinned or patched blob gets the same kind of note.

### ELF checking

Makefile generation reads each packaged ELF and writes its `DT_NEEDED` entries as `shared_libs`.
`check_elf_files` stays on, so the build fails when one of those libraries cannot be resolved. Hexagon blobs skip the check.

`;DISABLE_CHECKELF` still records the dependencies and sets `check_elf_files: false` on that module.
`;DISABLE_DEPS` records no dependencies and turns the check off. `lib_fixups` rewrites dependency names before they are written.

`check_elf_files: false` still skips the check for that prebuilt.
Soong runs it when the property is on, the module is a device module,
`BUILD_BROKEN_PREBUILT_ELF_FILES` is unset, and `RELEASE_SOONG_CHECK_ELF_FILES` is true. 
That flag is true from the `bp4a` release config on, so Android 16 and 17 run the check in Soong.
`BUILD_BROKEN_PREBUILT_ELF_FILES` turns it off for the whole build.

extract-utils warns that `check_elf=False` on `ExtractUtilsModule` is deprecated and will be removed in Android 16.
LineageOS 23.2 and 24 still accept it, and it still writes `check_elf_files: false` and skips `shared_libs` for every generated prebuilt.
`TARGET_ENABLE_CHECKELF` left with the shell extractor.

### Python

LineageOS 22 and later. LineageOS 23 ships only these templates,
under `tools/extract-utils/templates/single-device` and `multi-device`.

`ExtractUtilsModule(device, vendor)` registers `proprietary-files.txt`.
The common script defines `module` at import time. `add_proprietary_file` registers another list.
`add_copy_files_guard(name, value, invert=...)` wraps that list's entries in the generated product makefile.
The files are still extracted.

`blob_fixups` maps an installed path, or a tuple of paths, to a chained `blob_fixup()`.
The methods (patchelf, regex, binary replace, patch files) are in `extract_utils/fixups_blob.py`.
Patch files sit in the device tree, and the fixup names them.
`lib_fixups` starts from the shared `lib_fixups` and adds a rule for a whole library name, such as a `_vendor` suffix.
A fixup stays in the tree that owns the file.

`namespace_imports` is written into the generated `Android.bp` `imports`.
Those imports are not transitive.
A namespace that uses a module has to import the namespace that defines it,
including a namespace that some other imported namespace already imports.
What a Soong namespace does is in `building-how-to`.

A common tree uses `ExtractUtils.device`.
A device tree that shares one uses `ExtractUtils.device_with_common(module, '<common>', vendor)`.
That imports the common tree's `extract-files.py` and runs both vendor trees.
`--only-common`, `--only-target`, and `--only-name` limit the run.

`add_firmware_proprietary_file` reads `proprietary-firmware.txt` as radio images.
`add_generated_carriersettings` builds a carrier-settings list from the dump.

### Shell

Through LineageOS 22.2; removed in LineageOS 23.0 (Python `extract-files.py` only).
The templates are `tools/extract-utils/templates/single-device` and `multi-device` in that tree.
The helper is `extract_utils.sh`. `blob_fixup` is a shell function. The list line is the one above.

The helper extracts the path passed to `extract` or `extract_firmware`.
Which lists to pass, including a flag that switches directories or
pulls in a further common tree, is code in that device tree's own script.

The family template works like this. The device script sets `DEVICE`, `VENDOR`, and `DEVICE_COMMON`,
then runs the common `extract-files.sh`. The common script sources the device script so both `blob_fixup`
functions apply, and the device script returns immediately when it is sourced.

## A blob that drives a missing device node itself needs its libc imports redirected

Replacing a `DT_NEEDED` library does not reach a blob that opens a
device node and issues the ioctls itself. Legacy ION is the usual
case. Some vendor libraries open `/dev/ion` directly instead of
linking `libion.so`, and a mainline kernel has no `/dev/ion`. A blob
that only links `libion.so` needs just `replace_needed`.

Such a blob shows both signs: the device path in its strings, and
`open`, `__open_2` (the FORTIFY variant), or `ioctl` among its
undefined dynamic symbols.

The fix points those imports at a shim library. The shim emulates the
old interface and passes every other path and fd through to libc,
because the rename catches every call of that name in the blob. The
fixup does three things:

- Renames the imports with `patchelf --rename-dynamic-symbols`, which
  reads a map file of `old new` lines. A name the blob does not import
  is skipped.
- Clears the version of each new name with
  `patchelf --clear-symbol-version`. The renamed import keeps its libc
  version (`ioctl@LIBC`), while the shim exports it unversioned. The
  prebuilt ELF check in the build matches name and version, and
  reports `Unresolved symbol` until the version is gone.
- Adds the shim with `add_needed`.

`blob_fixup` has no method for the first two. `call()` runs a function
with the signature of the built-in fixups, and passes it a temporary
directory as `tmp_dir`. Take patchelf from `patchelf_version_path_map`.
Renaming needs patchelf 0.18 or later. Put the shim's Soong namespace in
`namespace_imports`.

For legacy ION on a mainline kernel, the shim is `libion_dmaheap` from
`hardware/mainline/qcom`. It exports `ion_legacy_open`,
`ion_legacy_open_2`, and `ion_legacy_ioctl`, and serves the ION
ioctls from dma-buf heaps:

```python
from os import path

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.tools import patchelf_version_path_map
from extract_utils.utils import run_cmd

ion_legacy_symbols = {
    '__open_2': 'ion_legacy_open_2',
    'ioctl': 'ion_legacy_ioctl',
    'open': 'ion_legacy_open',
}


def ion_legacy_impl(ctx, file, file_path, *args, tmp_dir=None, **kwargs):
    patchelf = patchelf_version_path_map['0_18']
    map_path = path.join(tmp_dir, 'ion_legacy.map')

    with open(map_path, 'w') as f:
        for old, new in ion_legacy_symbols.items():
            f.write(f'{old} {new}\n')

    run_cmd([patchelf, '--rename-dynamic-symbols', map_path, file_path])
    for new in ion_legacy_symbols.values():
        run_cmd([patchelf, '--clear-symbol-version', new, file_path])


blob_fixups: blob_fixups_user_type = {
    'vendor/lib64/libQSEEComAPI.so': blob_fixup()
        .add_needed('libion_dmaheap.so')
        .call(ion_legacy_impl),
}  # fmt: skip
```

## Avoid using proprietary files with DMCA takedown risk

Megvii / Face++ libraries and SenseTime license files draw takedown requests against public repositories.
The Python extractor aborts when the basename matches and the file bytes match (`extract_utils/prohibited_files.py`).

Listing them is fine during early bringup. Keeping them is fine when that vendor tree will stay private.
`--allow-prohibited-files` is how the Python extractor allows that extract.
Remove them before the vendor tree is published. Shim replacements are in `device-bringup-overview`.

The shell extractor has no such check. A list that will be published still leaves them out.

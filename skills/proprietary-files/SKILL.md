---
name: proprietary-files
description: >-
  LineageOS proprietary blob lists and extract-utils. Use when reading or
  editing a proprietary-files list, adapting one from another device,
  extract-files.py or extract-files.sh, setup-makefiles, blob pinning, or
  the generated vendor tree.
---

# Proprietary files

The list lives in the device tree. extract-utils copies those files into `vendor/<oem>/<device>` and writes the makefiles that install them. The device makefile inherits that vendor makefile (`device-tree-structure`).

Anyone can publish a vendor repository wherever they want. LineageOS publishes its vendor repositories under the TheMuppets organization (`community-lineageos`).

## About LineageOS extract-utils

`extract-files` reads the lists and a source. The default source is `adb`. A directory dump is the other common source. An install zip in the AOSP format is a source too; a LineageOS zip is one example, and so is any other zip in that format. Unpacking a zip by hand is in the local wiki, `pages/extracting_blobs_from_zips.md` and `pages/extracting_blobs_from_zips_manually.md`. The manual page still names `extract-files.sh`.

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

Deleting lines the new source lacks keeps the intersection of the two devices. This device can ship files the other list never named. Extract only reports a path the list already names, and the linker only reports a `DT_NEEDED` entry, so a configuration file or an ELF opened by `dlopen` stays invisible. A directory of modules one HAL opens by name, such as `vendor/<lib>/camera`, is one family. Compare the extraction source for each family and add what a consumer on this device opens. A 32-bit executable never loads a 64-bit library, and a 64-bit executable never loads a 32-bit one. Vendors often ship the unused bitness as leftovers, so the other bitness is not required just because the dump has it. Do this whether or not the list is generated.

### Globbing on the source

List lines are literal paths. extract-utils does not expand wildcards in them. A generated list is one way to fill a family from the source. A hand-written list still has to be compared with the source, as the previous section says.

- `add_generated_proprietary_file(file_list_name, partition, rel_path=None, regex=None, skip_file_list_name=None)` builds its list from the source directory. A file is kept when `regex` matches its path relative to `partition/rel_path`.
- `skip_file_list_name` names a list of paths to leave out. Those paths are relative to `partition/rel_path` too, not to the partition root.
- The list is rewritten only with `--regenerate` (`-r`). Without that flag, the existing file is used.
- Commit the regenerated list and review it with `git diff`. That diff shows what changed between two dumps.

Keep pinned, renamed, and fixed-up entries in a hand-written list.

### A rerun wipes the vendor tree

Vendor output goes to the tree that holds the `tools/extract-utils` the script loads. That root is found by resolving the path, so a `tools/` symlink in another tree sends the output into the tree it points to. Check `extract_utils/tools.py` before trusting the output location.

Each run empties the vendor directory except its dot entries, so `.git` survives, and then re-extracts. Commit or back up hand edits in a generated vendor tree before running.

`--only-target` handles only the device's own list. The common tree's list runs in a full run or with `--only-common`. A failing common entry stops the full run and leaves `--only-target` unaffected.

### A missing file, a bad pin, or a name clash stops the build

- A listed file that the source lacks stops a full run with `file not found`. Remove the entry when none of the firmware you have contains it.
- Soong builds a module once per variation the product requests. Variations include architecture, OS, SDK version, and recovery. A dependency has to provide the consumer's variation. Otherwise the error is `dependency "<dep>" of "<module>" missing variant`, and it names the requested variation beside the ones that exist. A 32-bit consumer of a library that was listed only under `lib64` (`arch:arm`) is one case. Give the dependency a source for each variation its consumers are built for, or stop building the consumer for the variation it lacks.
- extract-utils decides those architectures from the list. The same relative path under `lib` and `lib64` becomes one module (`CommonFileTree.common_files`) whose `compile_multilib` follows the ELF classes. A path listed under only one of them is only that bitness. The pairing is not limited to a 32/64 ELF pair: any same-named files are paired, and `write_elfs_package` then requires each file to be an ELF with a machine and a bitness. `lib/rfsa` is removed before the pairing and written as `prebuilt_rfsa`. `lib64/rfsa` is not, so a non-ELF file left there is generated as a shared library.
- A pin that matches neither the source nor the backup stops the run with `Some files failed to process`. A pin is a claim about the bytes, so decide which side is right before you edit it. A common list also changes the blobs of every device that uses it, so say so in the commit.
- A module name has to be unique among the namespaces visible to the product. Two definitions fail with `found in multiple namespaces`. Remove one, or stop making both namespaces visible. A vendor prebuilt and a source module the product already builds are one case. Keep a prebuilt the source tree does not build.
- A prebuilt that selects over a source module of the same base name has to install to the same partition. Soong fails with `partition is different`, naming both partitions and both modules. The prebuilt's partition comes from its path. A `vendor` prebuilt paired with a `system_ext_specific` source module is one case. Rename one module, or do not select the prebuilt over that source.
- Scan for name collisions before a build. Compare the `name:` values in the generated `Android.bp` with the namespaces in `PRODUCT_SOONG_NAMESPACES`. Soong reports one failure per run, so a scan finds the rest at once.

### Comments

`#` lines are how these lists are usually annotated.

- The header says where the unpinned blobs came from: a build fingerprint (`<product>-user <release> <id> release-keys`), a CAF tag (`LA.UM.<...>`), or a sentence naming the device and the package version. Further header lines name other dumps that contributed blobs. "unless pinned" on that line means a pinned entry can come from somewhere else.
- A section title is the subsystem or component (`# Audio`, `# GNSS configs`, `# Bluetooth (A2DP)`). A blank line comes before it. That text is the `--section` name.
- A group taken from another device or package says so on its title: `# <component> - from <device or package>`. That is the note for a kanged blob. A pinned or patched blob gets the same kind of note.

### ELF checking

Makefile generation reads each packaged ELF and writes its `DT_NEEDED` entries as `shared_libs`. `check_elf_files` stays on, so the build fails when one of those libraries cannot be resolved. Hexagon blobs skip the check.

`;DISABLE_CHECKELF` still records the dependencies and sets `check_elf_files: false` on that module. `;DISABLE_DEPS` records no dependencies and turns the check off. `lib_fixups` rewrites dependency names before they are written.

A versioned reference (`name@version`) binds only to that version. An unversioned export, or an export under another version, does not satisfy it. `check_elf_file` fails, and the linker does too. `blob_fixup().clear_symbol_version('name')` drops the version on the reference so it binds to the provider's default definition, whether that definition is unversioned or the library's default version. The symbol still has to exist in a `DT_NEEDED` library. One case is `remote_handle_open@SDSPRPC` against an unversioned `remote_handle_open` in `libcdsprpc.so`. Another is `__aeabi_memcpy@LIBC_PRIVATE` against `__aeabi_memcpy` at `LIBC_N`.

A blob built against an older platform library still needs that library. The current soname drops symbols and symbol versions that a frozen copy still exports. The copy installs under a versioned soname, such as `libui-v34.so`, `libutils-v32.so`, or `libaudioroute-v34.so`. `blob_fixup().replace_needed()` (`patchelf --replace-needed`) changes that one `DT_NEEDED` entry, and makefile generation writes the new name into `shared_libs`. The replacement is the same ELF class and is the copy that exports what the blob references. One needed entry cannot name both the current library and the frozen copy. When the blob needs a symbol from each, a shim that defines the old symbol is added beside the current library. Use the frozen library before a shim, a renamed dynamic symbol, a binary patch, or `check_elf_files: false`.

An undefined symbol that none of the `DT_NEEDED` libraries define fails the same check, and the linker refuses to load the file. Clearing a version cannot create a symbol the provider does not export. When the caller does not depend on the result, a shim that defines the symbol, added to `DT_NEEDED` with `add_needed`, lets the file load. The feature that symbol implemented is absent. `libarcmulticamsat.so` calling `ARC_MCVOZ_EnableRotationCorrection`, which `libmulticam_video_optical_zoom.so` from the same image does not export, is one case.

A C++ signature change leaves the old mangled name undefined even when the platform still has the operation. A template or a new parameter list is a different symbol. When the frozen copy of that library is not the provider, or the blob still needs the current library for other symbols, a compat library that defines the old symbol is a further `DT_NEEDED` entry, through `add_needed`, and a `shared_libs` entry. `android::base::Trim(const std::string&)` became `Trim<T>(T&&)`; `libbase_shim` still defines the old symbol.

A libc++ ABI namespace is part of the mangled name. `libc++_shared.so` exports `std::__ndk1`, mangled as `6__ndk1`. Platform `libc++.so` exports `std::__1`, mangled as `3__1`, and an older platform copy of that soname does too. `replace_needed` onto platform `libc++.so` does not provide `__ndk1`. A blob that already needs `libc++_shared.so` already names the library it was built against, so leave those references. A blob that references `__ndk1` and needs neither runtime gets `libc++_shared.so` through `add_needed`. Renaming the token points the reference at a library that does not export it.

A 32-bit compiler helper that the libc this product builds does not export fails the same check. `libc.map.txt` can still name it, including under `LIBC_PRIVATE`, while the built libc exports only the helpers it implements. The `__aeabi_mem*` family is one of those. The 64-bit division and conversion helpers are not. `libcompiler_rt` is `vendor_available` and exports them unversioned: `__aeabi_ldivmod`, `__aeabi_uldivmod`, `__aeabi_ul2d`, `__aeabi_d2ulz`, `__fixunsdfdi`, and `__udivmoddi4`. `add_needed('libcompiler_rt.so')` on the 32-bit file puts that library on its load list. The caller uses the quotient, remainder, or converted value, so the definition has to be that helper. A 64-bit library does not reference these ARM EABI names, so the 64-bit target of a multilib module does not gain the dependency.

`check_elf_files: false` still skips the check for that prebuilt. Soong runs it when the property is on, the module is a device module, `BUILD_BROKEN_PREBUILT_ELF_FILES` is unset, and `RELEASE_SOONG_CHECK_ELF_FILES` is true. That flag is true from the `bp4a` release config on, so Android 16 and 17 run the check in Soong. `BUILD_BROKEN_PREBUILT_ELF_FILES` turns it off for the whole build.

extract-utils warns that `check_elf=False` on `ExtractUtilsModule` is deprecated and will be removed in Android 16. LineageOS 23.2 and 24 still accept it, and it still writes `check_elf_files: false` and skips `shared_libs` for every generated prebuilt. `TARGET_ENABLE_CHECKELF` left with the shell extractor.

### Python

LineageOS 22 and later. LineageOS 23 ships only these templates, under `tools/extract-utils/templates/single-device` and `multi-device`.

`ExtractUtilsModule(device, vendor)` registers `proprietary-files.txt`. The common script defines `module` at import time. `add_proprietary_file` registers another list. `add_copy_files_guard(name, value, invert=...)` wraps that list's entries in the generated product makefile. The files are still extracted.

`blob_fixups` maps an installed path, or a tuple of paths, to a chained `blob_fixup()`. The methods (patchelf, regex, binary replace, patch files) are in `extract_utils/fixups_blob.py`. Patch files sit in the device tree, and the fixup names them. `lib_fixups` starts from the shared `lib_fixups` and adds a rule for a whole library name, such as a `_vendor` suffix. A fixup stays in the tree that owns the file.

`namespace_imports` is written into the generated `Android.bp` `imports`. Those imports are not transitive. A namespace that uses a module has to import the namespace that defines it, including a namespace that some other imported namespace already imports. What a Soong namespace does is in `building-how-to`.

A common tree uses `ExtractUtils.device`. A device tree that shares one uses `ExtractUtils.device_with_common(module, '<common>', vendor)`. That imports the common tree's `extract-files.py` and runs both vendor trees. `--only-common`, `--only-target`, and `--only-name` limit the run.

`add_firmware_proprietary_file` reads `proprietary-firmware.txt` as radio images. `add_generated_carriersettings` builds a carrier-settings list from the dump.

### Shell

Through LineageOS 22.2; removed in LineageOS 23.0 (Python `extract-files.py` only). The templates are `tools/extract-utils/templates/single-device` and `multi-device` in that tree. The helper is `extract_utils.sh`. `blob_fixup` is a shell function. The list line is the one above.

The helper extracts the path passed to `extract` or `extract_firmware`. Which lists to pass, including a flag that switches directories or pulls in a further common tree, is code in that device tree's own script.

The family template works like this. The device script sets `DEVICE`, `VENDOR`, and `DEVICE_COMMON`, then runs the common `extract-files.sh`. The common script sources the device script so both `blob_fixup` functions apply, and the device script returns immediately when it is sourced.

## Avoid using proprietary files with DMCA takedown risk

Megvii / Face++ libraries and SenseTime license files draw takedown requests against public repositories. The Python extractor aborts when the basename matches and the file bytes match (`extract_utils/prohibited_files.py`).

Listing them is fine during early bringup. Keeping them is fine when that vendor tree will stay private. `--allow-prohibited-files` is how the Python extractor allows that extract. Remove them before the vendor tree is published. Shim replacements are in `device-bringup-overview`.

The shell extractor has no such check. A list that will be published still leaves them out.

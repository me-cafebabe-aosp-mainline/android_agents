---
name: building-how-to
description: >-
  Configure and run a build in an AOSP or AOSP-derived source tree: envsetup,
  product and variant selection, release configs, build variables, partition
  images, OTA packages, fastboot flashall, cold start and page cache,
  and ninja regeneration. Use when sourcing build/envsetup.sh, running lunch,
  breakfast, brunch, m, or mka, choosing TARGET_PRODUCT, TARGET_BUILD_VARIANT,
  or TARGET_RELEASE, building bootimage, systemimage, vendorimage, otapackage,
  bacon, nothing, or selinux_policy, flashing with fastboot flashall or
  fastboot update, reading out/ or get_build_var, writing Android.bp or
  Android.mk module rules, using Soong namespaces, when about to rerun
  breakfast or lunch before m, when building
  out/combined-$TARGET_PRODUCT.ninja with siso or ninja instead of
  regenerating, when a build is slow before it starts, when a build sits
  after `Starting ninja...`,
  avoiding the build stopping right after an error,
  building one 32-bit or 64-bit module, m foo_32, m foo.vendor,
  m foo.recovery, module variants, PRODUCT_PACKAGES :32 :64,
  allmod, pathmod, gomod, outmod, dirmods, installmod, refreshmod,
  hmm, or when the user runs /building-how-to.
---

# Building how-to

This skill describes how to build in an AOSP source tree.

Note: Not all distributions follow the common steps. Some of them might invent their own alternative, with a description on their wiki or README in their manifest repository.

## Setting up the build host

See the relevant sections of [Building for Emulator/AVD](https://wiki.lineageos.org/emulator).

## Typical steps to prepare for building

1. Setup the build environment:

```bash
source build/envsetup.sh
```

More commands are available only after doing that, including build system commands, and commands from host build output.

In the meantime, the script automatically globs `vendorsetup.sh` scripts from the `device`, `vendor`, and `product` directories and invokes them.

2. Select the product, build flavor, and release.

More environment variables are available only after doing that.

AOSP uses the `lunch` command for this.

This is output of `lunch --help` command from Android 17:

```
The lunch command selects the configuration to use for subsequent
Android builds.

Usage: lunch TARGET_PRODUCT [TARGET_RELEASE [TARGET_BUILD_VARIANT]]

  Choose the product, release and variant to use. If not
  supplied, TARGET_RELEASE will be 'trunk_staging' and
  TARGET_BUILD_VARIANT will be 'eng'


Usage: lunch TARGET_PRODUCT-TARGET_RELEASE-TARGET_BUILD_VARIANT

  Chose the product, release and variant to use. This
  legacy format is maintained for compatibility.


Note that the previous interactive menu and list of hard-coded
list of curated targets has been removed. If you would like the
list of products, release configs for a particular product, or
variants, run the following as individual commands:
list_products, list_releases, or list_variants
respectively.
```

`TARGET_PRODUCT` usually looks like this:
- `aosp_<device codename>`
- `lineage_<device codename>`

Usually the device trees define the products.
A product is not exactly the same as a device. Multiple products may belong to the same device.

`TARGET_BUILD_VARIANT` could be one of:
- `user`: Optimized for performance and security, for end users. Bad for device bringup, for example, SELinux could not be turned into Permissive mode.
- `userdebug`: `user` but keeps the ability to debug. LineageOS's official release builds pick this rather than `user`. In practice, this is enough for device bringup. Prefer using that for device bringup.
- `eng`: For engineering.

`lunch` takes `TARGET_PRODUCT [TARGET_RELEASE [TARGET_BUILD_VARIANT]]` or the one-argument form `product-release-variant`.
How a device tree defines those products is in `device-tree-structure`.

`TARGET_RELEASE` is set to a release configuration. A section below explains it.

Many distributions have their own alternative to the `lunch` command,
which is usually a bash function defined on their `vendor/<distribution>/**/envsetup.sh`.

LineageOS's `breakfast` command wraps the `lunch` command.
It's simpler to use, because it only expects the user to supply the device codename.
It sets `TARGET_RELEASE` from `vendor/lineage/vars/aosp_target_release`.
LineageOS adds `roomservice.py`; `lunch` runs it to automatically sync the wanted device repositories. See `repositories-management` skill.

## More information about TARGET_RELEASE

This was introduced in Android 14. `lunch` sets `TARGET_RELEASE` to a release configuration. That name is the lowercase Build ID prefix (`cp2a` for `CP2A....`).

Without a release argument, `lunch` defaults to `trunk_staging`. That is AOSP's development config, not a shipped QPR.

Configs live in `build/release`. Distributions add more under `vendor/<distribution>/release`. `list_releases` lists what the current product can lunch.

Kinds of names under `build/release/release_configs/`:
- `[a-z]p[0-9]a`: one per platform QPR, used for release builds. Newer inherit older, so older names stay on disk. Some older ones set `disallow_lunch_use`.
- `trunk_staging`: AOSP development only.
- `mainline_*`: mainline trains, not platform QPRs.

`aosp_current` in `release_config_map.textproto` aliases the current platform drop.

Distributions lunch only the QPR they ship. That is usually the last `[a-z]p[0-9]a` when sorted alphabetically. On a distro tree, the vendor pin and `BUILD_ID` win; `aosp_current` can lag.

How to read the name as a major and a QPR is in the `general` skill.

## About build variables

Build variables are mostly Makefile variables, from the Makefile build system itself and the product Makefile chain.

For the accurate loading sequence of Makefile variables, please inspect the Makefile build system in `build/make/core` carefully.

Environment variables, soong config variables, and release config variables, are also available in the same domain.

Soong config variables are passed to build variable `SOONG_CONFIG_<namespace>_<variable>`.

Use this command to get the final value of a build variable: `get_build_var <variable>`.

Some special devices might require custom environment variables to be set before build.

## More build system commands

See `hmm` command output for details.

The major types of these commands:
- Select build configuration
- Enter frequently used directories quickly
- Build specified module(s)
- Flashing the device
- Grep on certain types of local files
- List and locate available modules
- (LineageOS addition) Gerrit Code Review operations
- (LineageOS addition) Add git remotes

## allmod, pathmod, gomod, outmod, dirmods, installmod, refreshmod

These are the `*mod*` commands from `hmm`. They read
`module-info.json` under `ANDROID_PRODUCT_OUT` (`allmod` reads
`all_modules.txt`). They need a lunch'd product.

After Android.bp or Makefile changes, `refreshmod` rebuilds that
index (`m module-info`). The others will miss new names until then.

- `allmod`: every module name
- `pathmod <module>`: source directory of that module
- `gomod <module>`: `cd` there. This one is a shell function in
  `build/envsetup.sh`; the rest are scripts in `build/soong/bin`
- `outmod <module>`: installed output paths
- `dirmods <path>`: modules defined in that directory (inverse of
  `pathmod`). `--no-recurse` stays in that directory only
- `installmod [adb install flags] <module>`: `adb install` the
  module's APK

## Register names pick one module variant

Each installable combination of architecture and image is a register
name. `m` and `ALL_MODULES.<name>.*` use that name. `allmod` and
`outmod` list them.

The unsuffixed name is a phony that depends on every multilib of that
image. On a 64-bit-primary device, `m liblog` builds both 64-bit and
32-bit system `liblog`. The 2nd-arch register name adds `_32`, so
`m liblog_32` is 32-bit only.

A module that also has a platform variant gets an image suffix before
the arch suffix:

- `.vendor`
- `.product`
- `.recovery`
- `.ramdisk`
- `.vendor_ramdisk`

`m liblog.vendor` is both vendor bitnesses. `m liblog.vendor_32` is
vendor 32-bit only.

The image suffix is omitted when the module exists only on that
image (`vendor: true`, `recovery: true`, `ramdisk: true`,
`vendor_ramdisk: true`). The unsuffixed name is then that partition.

`PRODUCT_PACKAGES` and `LOCAL_REQUIRED_MODULES` spell bitness with a
colon on the same names:

- `foo:32` resolves to `foo_32`
- `foo:64` resolves to `foo` (the 64-bit primary)
- `foo` resolves to both, when `foo_32` exists

`foo.vendor:32` is `foo.vendor_32`. `m` does not accept the colon
form; pass the register name.

Host-cross 2nd-arch uses `_64` instead of `_32`. Other suffixes
(`.sdk`, NDK, APEX, sanitizers) follow the same register-name
scheme.

## Avoid the build stopping right after an error

Pass `-k 0` to `make`, `m`, or `mka` for the AOSP build,
so that the build system continues building the
remaining buildable targets when an error occurs.
That flag is for the AOSP ninja or siso wrapper.
A plain sub-make, such as an inline kernel `make`, parses `0` as a target
and fails. Use plain `-k` there.

## The build output

- Root of all outputs: `out`
- Host output: `out/host`
- Device output: `out/target/product/<device>`
- Device intermediates: `<device output>/obj`
- (LineageOS addition) Inline kernel building intermediates: `<device intermediates>/{DTB_OBJ,DTBO_OBJ,KERNEL_OBJ}`

For a clean rebuild of a device, usually just deleting the device output directory is good to go.

Dirty rebuilding a device also works, which means the device output directory is kept.

The build system can always make the build output match the latest changes
(except for a small number of modules where custom build rules are used).

In LineageOS, the command `cout` is used to enter the device output directory directly.

## Build partition images

Frequently used PHONY targets for partition images:
- `bootimage`
- `initbootimage`
- `vendorbootimage`
- `recoveryimage`
- `odm_dlkmimage`
- `system_dlkmimage`
- `vendor_dlkmimage`
- `odmimage`
- `systemimage`
- `systemextimage`
- `productimage`
- `vendorimage`

For more of such PHONY targets, check out `build/make/core/{Makefile,main.mk}`.

Build the wanted partition images by running `m` with the corresponding PHONY targets as arguments.

## Build OTA package

AOSP has the PHONY target `otapackage` and its variants.

Distributions usually define their own PHONY target for OTA package,
in `vendor/<distribution>/build/tasks/*.mk`.
It usually just depends on AOSP `otapackage` with their own extra steps.

LineageOS's custom PHONY target for OTA package is called `bacon`.

LineageOS has a command called `brunch <device>` that does `breakfast <device>` and `mka bacon` together.

## Build for fastboot to flash all partitions

Running `m` with no arguments builds all the partition images.

After building, run `fastboot flashall` to flash all the partition images.

Alternatively, if you want the ZIP package of these instead,
run `m updatepackage` to build it, and flash using `fastboot update <package>`.

`fastboot flashall` needs a `board-info.txt`. The file's shape is in `device-tree-structure`. `TARGET_BOARD_INFO_FILE` selects one explicitly.

Fastboot knows what partitions to flash and how, by a fastboot info file, which is like a script. 
The build system could automatically generate it,
however some special devices might need their own one, specified by `TARGET_BOARD_FASTBOOT_INFO_FILE`.

## Adding and maintaining module build rules

Note: This section has nothing to do with the board/device/product configuration files, and formal Makefile build targets.

`Android.mk` is the file that declares module build rules, which existed from the beginning of AOSP.
Usage of `Android.mk` is whitelisted starting from Android 16.

`Android.bp` is meant to replace `Android.mk`. It was introduced together with the Soong build system in Android 7.

`Android.mk` can depend on `Android.bp` modules, but `Android.bp` can never depend on `Android.mk` modules.

One installed path has one rule. An `Android.mk` rule and a Soong module that install the same path make Kati warn `overriding commands for target`, and the `Android.mk` commands are the ones that run. Package the module that already installs the path. This applies to files and to directories. `hardware/qcom-caf/common` already provides `mkdir` modules for the Qualcomm vendor mount points: `vendor_firmware_mnt_mountpoint`, `vendor_bt_firmware_mountpoint`, and `vendor_dsp_mountpoint`. `vendor/lineage/build/core/mkdir.mk` creates other directories the same way.

Check out `build/make/core` for `Android.mk` module handling,
and `build/soong/*/` for `Android.bp` module handling (can look at `*_test.go` for examples).

Use `*_defaults` module types (e.g. `apex_defaults`, `cc_defaults`)
when defining multiple `Android.bp` modules that share a common scheme.

## Soong namespace

Soong namespace is primarily used to isolate different subtrees that have `Android.bp` modules conflicting with each other.

It is similar to the `ifeq ($(USE_THIS_PROJECT),true) ... endif` guard on Makefiles.

Use `//<namespace>:<module>` to reference a module from a non-imported soong namespace.

A soong namespace can import other soong namespaces,
then it can reference modules from the imported soong namespace without the `//<namespace>` prefix.
Imports are not transitive. Namespace C that imports A does not see the namespaces A imports. List those namespaces in C as well. `PRODUCT_SOONG_NAMESPACES` makes a namespace visible to the product. It does not import it into another namespace.

An `Android.bp` module inside a soong namespace can be included in `PRODUCT_PACKAGES`
only if the soong namespace is listed on `PRODUCT_SOONG_NAMESPACES`.

`imports` must name a directory that is itself a soong namespace, so its `Android.bp` declares `soong_namespace`.
A directory with only Make files, or with no `Android.bp`, fails with `namespace <path> does not exist`
even though the directory is there. Remove that import.

Two namespaces that are visible to the same product and both define a module name fail with
`found in multiple namespaces`. Keep one definition.

Example soong namespace definition on `Android.bp`:

```
soong_namespace {
    imports: [
        "hardware/qcom-caf/sm8250",
        "hardware/qcom-caf/wlan",
        "hardware/xiaomi",
        "vendor/qcom/opensource/commonsys-intf/display",
        "vendor/qcom/opensource/commonsys/display",
        "vendor/qcom/opensource/dataservices",
        "vendor/qcom/opensource/display",
        "vendor/xiaomi/sm8250-common",
    ],
}
```

## A slow start before ninja is the page cache

When a build starts, the build system has to check a lot of files:
source files, build rules, and build output.

Right after the build host boots, and until this session has read the tree,
none of those files are in the page cache. The first build has to load them from disk.
On slow storage (for example a hard disk) that first build is much slower than later ones in the same boot.
How long it takes depends on the host.

If the slow part is everything before a `regenerating` line, or before `No need to regenerate ninja file`,
the build is reading source files into the cache.

If the slow part is after `Starting ninja...` and before the build actually starts,
the build is checking output files statuses.

On a cold cache it is the long one. About 50 minutes is a usual case on a slow host, not a limit.
A `ninja may be stuck` warning during that wait does not mean the process is dead.
Later builds in the same boot are much faster once the cache is warm.

## Special build targets

- Kernel related (e.g. `kernel`, `dtbimage`, `dtboimage`): See `vendor/<distribution>/build/tasks/kernel.mk`.
- `nothing`: Builds nothing. `m nothing` checks that product config, Kati, and Soong parse. The step itself only prints `Successfully read the makefiles.`
- `selinux_policy`: Builds the SELinux policies. They land under `$(PRODUCT_OUT)/*/etc/selinux`. Defined by `system/sepolicy/Android.bp`.

## Do not rerun breakfast or lunch just to build

A new shell that runs `breakfast` or `lunch` before `m` rewrites
`out/soong/release-config/release_config-${TARGET_PRODUCT}-${TARGET_RELEASE}.vars`.
The contents often stay the same, but the modification time changes, so the next `m` prints:

```
out/soong/release-config/release_config-<product>-<release>.vars was modified, regenerating...
```

That regeneration takes several minutes and re-parses the Makefiles. Skip it when the build rules have not changed.
A change to the source-file list also requires regeneration, even when that list is produced by a glob.

In a persistent shell that already ran `lunch` or `breakfast`, run `m` again. Do not run `lunch` or `breakfast` another time.

When each command starts a new shell, build the combined ninja file that is already generated.

Starting from Android 17, Soong uses Siso instead of ninja. Use `siso ninja`, not the ninja binary:

```bash
prebuilts/siso/$(get_host_prebuilt_prefix)/siso ninja -f out/combined-${TARGET_PRODUCT}.ninja <targets>
```

On earlier Android versions, the executor is still ninja:

```bash
prebuilts/build-tools/$(get_host_prebuilt_prefix)/bin/ninja -f out/combined-${TARGET_PRODUCT}.ninja <targets>
```

`get_host_prebuilt_prefix` comes from `build/envsetup.sh`. Source that script, and do not run `lunch` or `breakfast` before this command.
This uses the existing ninja file and does not re-parse `Android.bp` or Makefiles.
If an `Android.bp`, a Makefile, or a Soong config variable changed, run `m` and let it regenerate.

Do not mix the two executors on the same `out/`. Siso keeps its own state next to the combined ninja file.

`m nothing` still goes through product config and Kati, so a fresh `breakfast` makes it regenerate too.
Use `m nothing` only when you need that parse check.

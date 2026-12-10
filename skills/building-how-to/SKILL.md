---
name: building-how-to
description: >-
  Configure and run a build in an AOSP or AOSP-derived source tree: envsetup,
  product and variant selection, release configs, build variables, partition
  images, OTA packages, fastboot flashall, cold start and page cache,
  ninja regeneration, and Siso. Use when sourcing build/envsetup.sh, running lunch,
  breakfast, brunch, m, or mka, choosing TARGET_PRODUCT, TARGET_BUILD_VARIANT,
  or TARGET_RELEASE, building bootimage, systemimage, vendorimage, otapackage,
  bacon, nothing, or selinux_policy, flashing with fastboot flashall or
  fastboot update, reading out/ or get_build_var, writing Android.bp or
  Android.mk module rules, using Soong namespaces, when about to rerun
  breakfast or lunch before m, when building
  out/combined-$TARGET_PRODUCT.ninja instead of regenerating, when a build
  is slow before it starts, when a build sits after `Starting ninja...`
  (that pause is Siso, not a hung build), when choosing Siso or
  `SOONG_NINJA`, or when the user
  runs /building-how-to.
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
It automatically picks the current release for `TARGET_RELEASE`, which is the one that LineageOS focuses on.
LineageOS adds `roomservice.py`; `lunch` runs it to automatically sync the wanted device repositories. See `repositories-management` skill.

## More information about TARGET_RELEASE

This was introduced in Android 14.

To list the available release configs, run `ls build/release/release_configs/|cut -d '.' -f 1`.

There are usually these release configs: `[a-z]p[0-9]a` (example: `cp2a`) and `trunk_staging`.

The former one corresponds to each Android QPR version, used for releases;
the latter one is only used for AOSP development.

Distributions commonly use only the latest one from the former one
(the last one when ordered alphabetically), they barely take care of any other configurations.

While AOSP holds the release configurations in `build/release`,
distributions have their own additions in `vendor/<distribution>/release`.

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

Use `//<namespace>/<module>` to reference a module from a non-imported soong namespace.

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
see Siso below. On Android 17 that wait is Siso stating the output tree.
On a cold cache it is the long one. About 50 minutes is a usual case on a slow host, not a limit.
A `ninja may be stuck` warning during that wait does not mean the process is dead.
Later builds in the same boot are much faster once the cache is warm.

## A pause after Starting ninja is Siso, not a hung build

Since Android 17, `m` runs Siso (`prebuilts/siso`) instead of Ninja.
Android 16 defaults to Ninja, and that tree may not ship `prebuilts/siso`.
`SOONG_NINJA=ninja` selects Ninja. `SOONG_NINJA=siso` forces Siso where the prebuilt exists.

Before it runs any build step, Siso loads `out/.siso_fs_state` and `out/.siso_deps`,
then stats the output files recorded there (`update from disk`).
A full product can be well over a million files.
With a cold page cache on slow storage, that scan is the pause after `Starting ninja...`.
`soong_ui` prints `ninja may be stuck` every 5 minutes during it,
because Siso does not update `.ninja_log` until the scan finishes.

Ninja only stats inputs of the targets you named, so the same target can start much sooner.

A persistent `lunch` shell does not skip this scan.
The first `m` after boot still pays for it. Later `m` runs in that boot are faster once the files are cached.

`SOONG_NINJA=ninja m <targets>` still runs product config and Kati, and skips only the Siso scan.
Running the prebuilt `ninja` on the combined ninja file skips product config, Kati, and Siso.
Use that only when the build rules have not changed. See the next section.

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

In a persistent shell that already ran `lunch` or `breakfast`, run `m` again. Do not run `lunch` or `breakfast` another time.
That still uses Siso, so the first `m` after boot can sit at `Starting ninja...`. See the Siso section.

When each command starts a new shell, build the combined ninja file that is already generated:

```bash
prebuilts/build-tools/$(get_host_prebuilt_prefix)/bin/ninja -f out/combined-${TARGET_PRODUCT}.ninja <targets>
```

`get_host_prebuilt_prefix` comes from `build/envsetup.sh`. Source that script, and do not run `lunch` or `breakfast` before this command.
This uses the existing ninja file and does not re-parse `Android.bp` or Makefiles.
If an `Android.bp`, a Makefile, or a Soong config variable changed, run `m` and let it regenerate.

`m nothing` still goes through product config and Kati, so a fresh `breakfast` makes it regenerate too.
Use `m nothing` only when you need that parse check.

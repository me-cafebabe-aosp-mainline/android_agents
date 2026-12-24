---
name: kernel-general
description: >-
  Android kernel orientation: pre-GKI vs GKI 1.0/2.0 and related subsystem
  shifts (ION/DMA-BUF, SDCardFS/FUSE, FBE), common AOSP paths for trees,
  DTs, modules, and defconfigs, keeping deprecated kernels on ACK/SLTS,
  and inline builds via CodeLinaro, LineageOS, and Kleaf.
  Use when classifying or locating an Android kernel tree, maintaining an
  old major, or wiring inline/Kleaf kernel builds.
  Rebasing and OEM tarball intake are kernel-rebasing.
  Overlay device trees on SoC vendor trees are kernel-making-overlayed-dts.
---

# Kernel general

For device kernel bringup and choosing a base kernel, see `device-bringup-overview`.
For rebasing a device or family kernel, and for OEM tarball intake, see `kernel-rebasing`.
For device trees kept as overlays on the SoC vendor trees, see `kernel-making-overlayed-dts`.

## Kernel categories

- Early 3.x: one branch covers multiple Android versions
- 4.14 and earlier: pre-GKI kernels
- 4.19: early GKI development kernel; still mostly used the legacy way
- 5.4: GKI 1.0. In practice still not generic enough, and does not yet behave like a real GKI kernel
- 5.10 onwards: GKI 2.0
- 4.14 onwards: ION v1 -> ION v2
- 5.4 onwards: ION -> DMA-BUF
- 5.4 onwards: SDCardFS deprecation
- `android12-5.4` onwards: FUSE passthrough
- 4.14 onwards: FBE v2 + Metadata encryption mechanisms for userdata

## Common styles for kernel trees

Kernel tree paths in an AOSP tree:
- SoC base kernel from the SoC vendor: `kernel/msm-4.19`
- Device-specific kernel: `kernel/<oem>/<device>`
- Device-family kernel: `kernel/<oem>/<platform>`
- Community-maintained mainline kernel per SoC family: `kernel/mainline/<SoC>-mainline` (matches the
  org name)

Linux device trees:
- Usual device-specific DTs: `arch/arm64/boot/dts/<SoC>/<device>`
- SoC-vendor proprietary DTs: `arch/arm64/boot/dts/vendor` ->
  `vendor/<SoC vendor>/proprietary/devicetrees` in the Android BSP tree

Driver modules:
- In-tree modules (may be symlinks): `drivers/staging/prima`, `techpack/audio`
- Out-of-tree modules: e.g. `vendor/qcom/opensource/audio-kernel` in the AOSP tree

Kernel configurations:
- SoC defconfig: `arch/arm64/configs/(vendor)?/<SoC>_defconfig` (Note: Qualcomm devices normally use
  the `-perf` variant)
- LineageOS device-specific defconfig (rarely used today):
  `arch/arm64/configs/lineageos_<device>_defconfig`
- Device-specific config fragments: `<device family>.config` and `<device>.config` in-tree,
  in subdirs, or out-of-tree

## Qualcomm techpack modules and vendor device trees

Starting with the `msm-4.9` kernel, Qualcomm keeps whole subsystem drivers,
for example audio, in out-of-tree repositories.
In the Qualcomm BSP those repos sync to `vendor/qcom/opensource/*-kernel`
and are symlinked into `techpack/*` in the kernel repo.

Starting with the `msm-4.19` kernel, vendor device trees live in a repository
that belongs to the proprietary BSP.
That repo syncs to `vendor/qcom/proprietary/devicetrees`
and is symlinked into `arch/arm64/boot/dts/vendor`.

The community usually prefers these repos as subtrees inside the kernel repo,
so one kernel repo is enough to carry.

Extracting a device delta from an OEM drop that flattened those trees
is `kernel-rebasing`.

## An OEM driver pack under techpack needs a global include path

To keep OEM drivers self-contained, put them in a new `techpack/<name>/`
that mirrors the in-tree layout.
`techpack/Kbuild` globs `techpack/*/` into the build.
A multi-level `obj-$(CONFIG_...) += drivers/<subsys>/<leaf>/` descent works.

The pack's own `<linux/...>` headers need the pack's `include/` on the global
include path. Add `-I$(srctree)/techpack/<name>/include` to `LINUXINCLUDE`
in the top-level Makefile.
A `LINUXINCLUDE +=` or `subdir-ccflags-y` inside the pack's Makefile does not
reach a multi-level-descended leaf.

Keep infrastructure drivers before the drivers that register with them
in the pack's `obj-*` order. Built-in init follows that order.

## Keeping deprecated kernels alive

In addition to "Minimal kernel requirements" in `device-bringup-overview`:

- Bring compatibility fixes for latest Clang/LLVM toolchain, device-tree compiler, OpenSSL library,
  and other build dependencies.
  Current clang rejects constructs an older OEM toolchain allowed. Expect, per driver:
  - `-Wstrict-prototypes`: a definition with an empty `()` parameter list. Write `(void)`.
  - `-Wpointer-to-int-cast`: a truncating `(int)ptr`. Print the pointer with `%p`,
    or cast to `uintptr_t`.
  - `-Wfortify-source`: `snprintf`, `sscanf`, or `strlcpy` given the source size
    or `PAGE_SIZE` for a smaller fixed destination. Pass `sizeof(dest)`.
    Fix only the flagged sites. A sysfs `.show` callback may pass `PAGE_SIZE`
    with a `char *buf`.
  - `-Wimplicit-int`: a declaration missing its type. Add the type.
  These are toolchain-compat fixes, not behavior changes.
  Keep them out of the import commit.
- Bring CVE fixes from a supported ACK branch.
- Take SLTS updates from organizations such as CIP and OpenELA.

## Inline kernel building support

This is a CodeLinaro and LineageOS add-on.

Pure AOSP does not support building kernels inline;
it only accepts kernels built with its dedicated kernel build system.

CodeLinaro keeps most of the inline kernel build rules in `AndroidKernel.mk` at the root of its
kernel trees, it's normally unused for custom ROMs.

For LineageOS-based distributions, see `vendor/<distribution>/{build,config}/` for the inline kernel
build rules.

The latest LineageOS has added support for building GKI 2.0 kernel trees using the Kleaf kernel
build system during build bootstrap.

Building an old kernel generally requires specifying an older toolchain,
or applying the necessary backports and fixes in the kernel tree.
Without one of those, the build fails with a large number of errors.

A vendor defconfig under `arch/<arch>/configs/vendor/` is selected as
`vendor/<name>_defconfig`.
Config fragments merge with `scripts/kconfig/merge_config.sh`, then `olddefconfig`.
That is the same mechanism LineageOS `TARGET_KERNEL_CONFIG` uses.

`-k 0` belongs to the AOSP `m` / `mka` wrapper.
Plain kernel `make` parses `0` as a target. Use plain `-k` for the kernel.
The AOSP `-k 0` rule is in `building-how-to`.

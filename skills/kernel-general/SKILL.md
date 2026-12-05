---
name: kernel-general
description: >-
  Android kernel tree layout, GKI/pre-GKI categories, common paths for
  defconfigs, device trees, and modules, plus keeping deprecated kernels
  alive and inline kernel builds (CodeLinaro/LineageOS). Use when working
  on Android kernels, choosing GKI vs legacy trees, locating dts/defconfig/
  techpack paths, rebasing or building a device kernel, or asking about
  ION/DMABUF and ACK/SLTS maintenance.
---

# Kernel general

For device kernel bringup and choosing a base kernel, see `device-bringup-overview`.

## Kernel categories

- Early 3.x: one branch covers multiple Android versions
- 4.14 and earlier: pre-GKI kernels
- 4.19: early GKI development kernel; still mostly used the legacy way
- 5.4: GKI 1.0. In practice still not generic enough, and does not yet behave like a real GKI kernel
- 5.10 onwards: GKI 2.0
- 4.14 onwards: ION v1 → ION v2
- 5.4 onwards: ION → DMA-BUF
- 5.4 onwards: SDCardFS deprecation
- `android12-5.4` onwards: FUSE passthrough

## Common styles for kernel trees

Kernel tree paths in an AOSP tree:
- SoC base kernel from the SoC vendor: `kernel/msm-4.19`
- Device-specific kernel: `kernel/<oem>/<device>`
- Device-family kernel: `kernel/<oem>/<platform>`
- Community-maintained mainline kernel per SoC family: `kernel/mainline/<SoC>-mainline` (matches the org name)

Linux device trees:
- Usual device-specific DTs: `arch/arm64/boot/dts/<SoC>/<device>`
- SoC-vendor proprietary DTs: `arch/arm64/boot/dts/vendor` → `vendor/<SoC vendor>/proprietary/devicetrees` in the Android BSP tree

Driver modules:
- In-tree modules (may be symlinks): `drivers/staging/prima`, `techpack/audio`
- Out-of-tree modules: e.g. `vendor/qcom/opensource/audio-kernel` in the AOSP tree

Kernel configurations:
- SoC defconfig: `arch/arm64/configs/(vendor)?/<SoC>_defconfig`
- LineageOS device-specific defconfig (rarely used today): `arch/arm64/configs/lineageos_<device>_defconfig`
- Device-specific config fragments: `<device family>.config` and `<device>.config` in-tree, in subdirs, or out-of-tree

## Keeping deprecated kernels alive

In addition to "Minimal kernel requirements" in `device-bringup-overview`:

- Bring CVE fixes from a supported ACK branch.
- Take SLTS updates from organizations such as CIP and OpenELA.

## Rebasing a kernel tree

In addition to "OSS kernel bringup flow" in `device-bringup-overview`:

(To be added)

## Inline kernel building support

This is a CodeLinaro and LineageOS add-on.

Pure AOSP does not support building kernels inline; it only accepts kernels built with its dedicated kernel build system.

CodeLinaro keeps most of the inline kernel build rules in `AndroidKernel.mk` at the root of its kernel trees.

For LineageOS-based distributions, see `vendor/<distribution>/{build,config}/` for the inline kernel build rules.

Latest LineageOS have added support for building GKI 2.0 kernel trees using Kleaf kernel build system during build bootstrap.

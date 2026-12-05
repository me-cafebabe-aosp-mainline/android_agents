---
name: kernel-general
description:
---

# Kernel general

For device kernel bringup related information, and choosing the correct base kernel for a device, refer to the skill `device-bringup-overview`.

## Kernel categories

- Early versions in 3.x: One branch for multiple Android versions
- 4.14 and earlier: pre-GKI kernels
- 4.19: early GKI development kernel, is still mainly used in the legacy way
- 5.4: GKI 1.0. In practice this still isn't generic enough and doesn't behave the same as the expectations of a GKI kernel yet. 
- 5.10 onwards: GKI 2.0
- 4.14 onwards: ION v1 -> ION v2
- 5.4 onwards: ION -> DMABUF

## Common styles for the kernel trees

Kernel tree path in AOSP tree:
- SoC base kernel by SoC vendor: `kernel/msm-4.19`
- Device-specific kernel: `kernel/<oem>/<device>`
- Device family kernel: `kernel/<oem>/<platform>`
- Community maintained mainline kernel per SoC family: `kernel/mainline/<SoC>-mainline` (matches with their organization name)

Linux device trees:
- Usual device-specific device trees: `arch/arm64/boot/dts/<SoC>/<device>`
- SoC vendor proprietary device trees: `arch/arm64/boot/dts/vendor` -> `vendor/<SoC vendor>/proprietary/devicetrees` in Android BSP tree

Driver modules:
- In-tree modules (can be symlinks): `drivers/staging/prima`, `techpack/audio`
- Out-of-tree modules: `vendor/qcom/opensource/audio-kernel` in AOSP tree

Kernel configurations:
- SoC defconfig: `arch/arm64/configs/(vendor)?/<SoC>_defconfig`
- LineageOS device-specific defconfig (rarely used today): `arch/arm64/configs/lineageos_<device>_defconfig`
- Device-specific config fragments: `<device family>.config` and `<device>.config` in plain, subdirs, or out-of-tree

## Keeping deprecated kernels alive

In addition to the section "Minimal kernel requirements" in `device-bringup-overview` skill:

- Bring CVE fixes from a supported ACK branch.
- Receive SLTS updates from organizations like CIP and OpenELA.

## Rebasing a kernel tree

In addition to the section "OSS kernel bringup flow" in `device-bringup-overview` skill:

(To be added)

## Inline kernel building support

This is a CodeLinaro and LineageOS addon.

Pure AOSP does not support building kernels inline, they only accept using kernels built from their dedicated build system for kernels.

CodeLinaro have the major part of the inline kernel build rules on `AndroidKernel.mk` at root of their kernel trees.

For LineageOS-based distributions, check out `vendor/<distribution>/{build,config}/` for the inline kernel build rules.

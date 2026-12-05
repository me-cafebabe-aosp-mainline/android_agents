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

In addition to "OSS kernel bringup flow" in `device-bringup-overview`.

Prefer rebasing device (or family) commits onto a newer base over merging the new base in.
Do not merge a higher major kernel version onto a lower major "stable" branch — retarget the branch to the new major instead.

### Typical base stack

Most Android device kernels are layered roughly like this (bottom → top):

1. ACK (`androidXX-Y.Z` and related tags)
2. SoC vendor / CodeLinaro (or equivalent) deltas on that ACK
3. OEM/ODM productization
4. Device- or family-specific community commits

A "rebase" in this series usually means: take layer 4 (and only the still-useful parts of layer 3) and replay it onto a newer layer 1+2.
Choosing that newer 1+2 is the same judgment as picking a base in the OSS kernel bringup flow: Android platform fit, tree quality, and driver similarity.

### When rebasing is the right move

- The current major can no longer meet the target Android version (FCM, BPF, and related requirements).
- A cleaner or better-maintained SoC/ACK base exists for the same generation (or a deliberate move to a newer generation).
- Tracking security and bugfix on the *same* major (ACK tags, SoC updates, CIP/OpenELA where applicable) without changing the story of the tree.
- After bringup has proven which commits are load-bearing, and temporary hacks should be dropped or rewritten on the new base.

### What to carry, rewrite, or drop

Carry when it still applies:
- Device and board DTs, early bringup (clk, regulator, machine), and required drivers
- Device/family defconfig fragments and known-good config deltas
- Out-of-tree modules that the hardware still needs (paths often move; the *capability* is what you carry)

Rewrite on the new base when APIs or subsystems moved (common across majors: ION ↔ DMA-BUF, SDCardFS → FUSE, techpack/layout churn, GKI module boundaries).

Drop rather than fight:
- Drivers and configs for hardware this device does not have
- OEM kernel hacks that only existed to paper over a bad userspace
- Stale build glue that the new tree or inline/Kleaf setup replaces

### Conflict mindset

- Shared core or SoC files: favor the new base unless you can explain a device-specific fix.
- Device DT, local config fragments, and unique drivers: favor your side, then re-check against new bindings and configs.
- Do not resolve by blanket `-X ours` / `-X theirs`. A rebase that "completes" with the wrong side kept is worse than a conflict left open.

Large histories full of noise are often clearer to *re-apply as a curated patch series* on the new base than to `git rebase` every commit blindly. Preserve useful commit metadata when you can (see `general` on importing from other repositories); the goal is a readable device delta on a known base, not a perfect replay of every dead end.

### After the rebase

- Rebuild and boot a minimal Android OS (e.g. recovery) before chasing full-system feature work.
- Expect defconfig, module lists, DT bindings, and out-of-tree paths to need a pass even when the git rebase was "clean".
- Do not mix a major-base rebase with unrelated bringup or cleanup in the same testing cycle — one variable at a time.

### GKI-shaped trees

On GKI 2.0-style setups, the generic kernel image and the vendor/device modules may move on different cadences.
Updating vendor modules for a new GKI ABI is not the same problem as rebasing a classic monolithic device kernel onto a new ACK/SoC tag — keep those updates separate and test the ABI surface explicitly.

## Inline kernel building support

This is a CodeLinaro and LineageOS add-on.

Pure AOSP does not support building kernels inline; it only accepts kernels built with its dedicated kernel build system.

CodeLinaro keeps most of the inline kernel build rules in `AndroidKernel.mk` at the root of its kernel trees.

For LineageOS-based distributions, see `vendor/<distribution>/{build,config}/` for the inline kernel build rules.

Latest LineageOS have added support for building GKI 2.0 kernel trees using Kleaf kernel build system during build bootstrap.

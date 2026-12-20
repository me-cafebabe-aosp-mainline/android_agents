---
name: source-tree-structure
description: >-
  Maps where components live in an AOSP or LineageOS source tree,
  enter the component's git repository before using git, and the
  GitHub name for a tree path. Repo manifests are the full list of
  repo-managed repositories. Use when locating a framework, HAL
  (hardware/interfaces, hardware/qcom-caf, hardware/lineage, vendor/),
  sepolicy, init rc, fstab, kernel config, APN, mainline module
  (packages/modules), APEX, recovery, prebuilt, or vendor overlay. Use when
  the user asks where a path lives, which tree owns it, which repositories
  repo manages, or runs /source-tree-structure. Use device-tree-structure
  for the inside of a device tree, and kernel-general for a kernel tree's
  own layout.
---

# Source tree structure

## Common naming conventions for repositories on GitHub

The GitHub repository name is the tree path with `/` replaced by `_`, plus a prefix.

- `vendor/oem/device` -> `proprietary_vendor_oem_device`
- `whatever/else/in/aosp-tree` -> `android_whatever_else_in_aosp-tree`

## Enter the component's git repository before using git

An AOSP source tree is a forest of git repositories,
not a monorepo containing every components.

For example, running `git log frameworks/base` at root of the source tree
will not work (reports `fatal: not a git repository` error), and you should do
`cd frameworks/base && git log` instead.

## Read repo manifests for the full list of repo-managed repositories

See the skill `repositories-management`.

## Some external modules are invisible to most other modules

Some `external/` modules set Soong `visibility` so only framework components and `//vendor` can depend on them.

## Some distributions rebrand Lineage paths

Some distributions import LineageOS components and rebrand them.
`hardware/lineage` may become `hardware/<distribution>`,
and the interface prefix `vendor.lineage.` may become `vendor.<distribution>.`.

## Notable source tree paths

| Path | What it is |
|------|------------|
| `GEMINI.md` at the root of an AOSP repository | Agent instructions |
| `build/make` | Legacy Makefile build system: rules for large components, and basic board and product configuration |
| `build/release` | Release flags |
| `build/soong` | Soong build system: rules for most components |
| `bootable/deprecated-ota` | Legacy non-A/B OTA components |
| `device/<oem>/<device>/AGENTS.md` | Device-specific agent instructions, when the tree provides them |
| `device/lineage/sepolicy` (LineageOS) | LineageOS SELinux policy |
| `external/rust/android-crates-io` | Rust crates |
| `external/wpa_supplicant_8` | `hostapd` and `wpa_supplicant` |
| `frameworks/av/services/audiopolicy/config` | Audio policy configuration |
| `frameworks/native/build` | Dalvik heap size configuration |
| `frameworks/native/data/etc` | Feature and permission XMLs copied to `/{odm,vendor}/etc/permissions` |
| `hardware/interfaces` | AIDL and HIDL HAL interfaces, plus compatibility, default, example, and mock implementations |
| `hardware/interfaces/compatibility_matrices` | Compatibility matrices and VINTF target levels: the HAL versions this tree supports |
| `hardware/libhardware*/include` | Legacy hardware headers |
| `hardware/lineage/compat` (LineageOS) | Shims that keep legacy executables working |
| `hardware/lineage/generic-ims` (LineageOS) | Generic IMS |
| `hardware/lineage/interfaces` (LineageOS) | Generic HALs, middleware HALs, and LineageOS-specific HALs |
| `hardware/qcom` | AOSP forks of Qualcomm HALs, used only on Qualcomm Pixel devices |
| `hardware/qcom-caf` (LineageOS) | Qualcomm HALs from CodeLinaro (formerly CodeAurora Forum, hence "caf"), with local adaptations |
| `hardware/qcom-caf/common` (LineageOS) | Shared Qualcomm makefiles, maintained by the community. Previously in `vendor/<distribution>` |
| `kernel/configs` | Kernel config fragments and lifetimes |
| `lineage/scripts` (LineageOS) | Scripts for device bringup and maintenance |
| `packages/modules/adb` | ADB client and server |
| `packages/modules/Bluetooth` | Framework-side Bluetooth |
| `packages/modules/Connectivity/bpf/loader/NetBpfLoad.cpp` | Kernel versions the BPF loader expects |
| `packages/modules/Wifi` | Framework-side Wi-Fi |
| `packages/services/DeviceAsWebcam` | Device-as-webcam service |
| `prebuilts/clang` | Clang/LLVM toolchains |
| `prebuilts/gcc` | GCC toolchains. The ones that build target executables are deprecated |
| `prebuilts/rust*` | Rust prebuilts |
| `system/apex` | APEX daemon |
| `system/core/fastboot` | Fastboot client and server |
| `system/core/fs_mgr` (former path) and `system/fs/fs_mgr` (current path) | fstab parsing and mount handling |
| `system/core/init` | init and ueventd sources, with a README |
| `system/core/libcutils` | C utility library |
| `system/core/mkbootfs` | Utility that packs a ramdisk |
| `system/core/rootdir` | Root-directory build rules and the core init rc files |
| `system/libbase` | C++ utility library |
| `system/linkerconfig` | Linker configuration |
| `system/sepolicy` | SELinux policy |
| `system/tools/mkbootimg` | Utility that creates, inspects, modifies, and unpacks an Android boot image |
| `system/vold` | Mount handling for userdata and external storage |
| `vendor/<distribution>` | Distribution build rules, customizations, product configuration, aconfigs, and release flags |
| `vendor/<distribution>/build/tasks/kernel.mk` and `vendor/<distribution>/config/BoardConfigKernel.mk` (LineageOS) | Inline kernel build rules |
| `vendor/apn` (LineageOS) | APN source files and build support |
| `vendor/qcom` | Qualcomm HALs and components |

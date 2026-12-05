---
name: source-tree-structure
description: Map of notable AOSP source tree paths. Use when looking for where a component, HAL, sepolicy, kernel config, init, or vendor overlay lives.
---

# Source tree structure

## Common naming conventions for repositories on GitHub

- `vendor/oem/device` -> `proprietary_vendor_oem_device`
- `whatever/else/in/aosp-tree` -> `android_whatever_else_in_aosp-tree`

## Notes

- A lot of components in `external/` have their `visibility` property set to the framework components and the `//vendor` path.
- Some distributions imports LineageOS components and rebrands it. For example, `hardware/lineage` can become `hardware/<distribution>`, interface name `vendor.lineage.` can become `vendor.<distribution>.`.

## Notable source tree paths

| Path | For what |
|------|----------|
| `GEMINI.md` at root of AOSP repositories | Agent instructions |
| `build/make` | Legacy Makefile-based build system, build rules for large components, basic board and product configurations |
| `build/release` | Release flags |
| `build/soong` | Soong build system, build rules for most of components |
| `bootable/deprecated-ota` | Legacy non-A/B OTA components |
| (Custom repositories) `device/<vendor>/<device>/AGENTS.md` | Device-specific Agent instructions |
| (LineageOS addition) `device/lineage/sepolicy` | LineageOS SELinux policy |
| `external/rust/android-crates-io` | Rust crates |
| `external/wpa_supplicant_8` | `hostapd` and `wpa_supplicant` services |
| `frameworks/av/services/audiopolicy/config` | Audio policy configurations |
| `frameworks/native/build` | Dalvik heap size configurations |
| `frameworks/native/data/etc` | Files for `/{odm,vendor}/etc/permissions` |
| `hardware/interfaces` | AIDL/HIDL HAL interface definitions, compat/default/example/mock AIDL/HIDL HALs |
| `hardware/interfaces/compatibility_matrices` | Compatibility matrix and VINTF target-level definitions, HAL versions supported by this AOSP source tree |
| `hardware/libhardware*/include` | Legacy hardware headers |
| (LineageOS addition) `hardware/lineage/compat` | Shim libraries for making legacy executables work |
| (LineageOS addition) `hardware/lineage/generic-ims` | Generic IMS |
| (LineageOS addition) `hardware/lineage/interfaces` | Generic HALs, middleware HALs, LineageOS-specific HALs |
| `hardware/qcom` | AOSP forks of Qualcomm HALs, used for only Qualcomm Pixel devices |
| (LineageOS addition) `hardware/qcom-caf` | Qualcomm HALs from CodeLinaro (formerly CodeAurora, so it's called "caf") with adaptions |
| (LineageOS addition) `hardware/qcom-caf/common` | Common Qualcomm makefiles, maintained by the community. Previously in `vendor/<distribution>` |
| `kernel/configs` | Kernel configurations, lifetimes |
| (LineageOS-specific) `lineage/scripts` | Useful scripts for device bringup, maintenance |
| `packages/modules/adb` | ADB client/server |
| `packages/modules/Bluetooth` | Framework sided Bluetooth handling |
| `packages/modules/Connectivity/bpf/loader/NetBpfLoad.cpp` | Kernel version expectations |
| `packages/modules/Wifi` | Framework sided Wi-Fi handling |
| `packages/services/DeviceAsWebcam` | Device As Web Camera |
| `prebuilts/clang` | Clang/LLVM toolchains |
| `prebuilts/gcc` | GCC toolchains (Note that the ones for building target executables has been deprecated) |
| `prebuilts/rust*` | Rust prebuilts |
| `system/apex` | APEX daemon |
| `system/core/fastboot` | Fastboot client/server |
| `system/core/fs_mgr` (old path) and `system/fs/fs_mgr` (new path) | Fstab parsing, mount handling |
| `system/core/init` | Init and ueventd source code with README |
| `system/core/libcutils` | System helper library for C |
| `system/core/mkbootfs` | Utility to pack ramdisk |
| `system/core/rootdir` | Root directory build rules, core init rc files |
| `system/libbase` | System helper library for C++ |
| `system/linkerconfig` | Linker configuration |
| `system/sepolicy` | SELinux policy |
| `system/tools/mkbootimg` | Utility to create/inspect/modify/unpack Android boot image |
| `system/vold` | Userdata and external storage mount handling |
| `vendor/<distribution name>` | Distribution-specific build rules, customizations, product configurations, aconfigs, release flags, etc. |
| `vendor/qcom` | Qualcomm HALs and components |
| (LineageOS addition) `vendor/<distribution name>/build/tasks/kernel.mk` and `vendor/<distribution name>/config/BoardConfigKernel.mk` | Inline kernel building handling |

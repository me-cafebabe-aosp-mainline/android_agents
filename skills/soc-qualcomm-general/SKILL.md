---
name: soc-qualcomm-general
description: >-
  Qualcomm mobile SoCs on Android: part names (apq, msm, sdm, sm), series
  and generation, CAF (CodeAurora) and CodeLinaro release tags (LA.UM,
  LA.VENDOR, LA.QSSI), device/qcom BSP trees, the proprietary BSP, kernel
  upgrades, stack changes (bootloader, camera, display, Wi-Fi), common
  partitions (abl, modem, persist, xbl), SoC codenames (lito is sm7250,
  not a device), LineageOS qcom-caf forks and shared config, and the
  shared vendor framework compatibility matrix. Use when working on a
  Snapdragon or other Qualcomm SoC, a SoC codename such as lito or
  kona, a CAF or CLO tag, hardware/qcom-caf, a Qualcomm BSP or base
  kernel, a device framework compatibility matrix, or
  /soc-qualcomm-general.
---

# Qualcomm SoC general

This skill covers only Qualcomm mobile SoCs running Android.

## Glossary

| Word | Meaning |
|------|---------|
| ACDB | Audio Calibration Database |
| ADSP | Audio DSP |
| APQ | Application Processor Qualcomm |
| APSS | Application Processor Subsystem |
| CAF | CodeAurora Forum |
| CDP | Core Development Platform |
| CLO | CodeLinaro |
| FFBM | Fast Factory Boot Mode |
| LPASS | Low Power Audio Subsystem |
| MBA | Modem Boot Authenticator |
| MDM | Mobile Data Modem |
| MDSS | Mobile Display Subsystem |
| MSS | Modem Subsystem |
| MTP | Mobile Test Platform |
| NoC | Network-on-chip |
| PIL | Peripheral Image Loader |
| QC | Qualcomm |
| QCA | Qualcomm Atheros |
| QDCM | Qualcomm Display Color Manager |
| QPST | Qualcomm Product Support Tool |
| QRD | Qualcomm Reference Design |
| QSD | Qualcomm Snapdragon |
| QSEE | Qualcomm Secure Execution Environment |
| QSSI | Qualcomm Shared System Image |
| QTI | Qualcomm Technologies, Inc. |
| QUIC / QUICINC | Qualcomm Innovation Center |
| RPM | Resource Power Manager |
| SDM | Snapdragon Mobile |
| SMC | Secure Monitor Call |
| SMMU | System Memory Management Unit |
| SSR | Subsystem Restart |
| TLMM | Top-Level Mode Multiplexer |
| VFE | Video Front-End |
| WCNSS | Wireless Connectivity Subsystem |

Some Chinese blogs list more of these terms.

## SoC series, families, and generations

- Families are the Snapdragon 4xx series, the 6xx series together with the 7xx series, and the 8xx series. For example, Snapdragon 670 and 710 belong to the same family.
- SoC part-name style evolved as `msm89XX` -> `sdmXXX` -> `smXXXX`.
- For part names that start with `apq` or `msm`, the digits after the prefix do not tell you the series, family, or generation.
- For part names that start with `sdm` or `sm`, the first digit is the series. For example, `sm4xxx` is a Snapdragon 4 series SoC.
- For part names that start with `sm`, the second digit is the generation. For example, `sm6150`, `sm7150`, and `sm8150` are the same generation. They are different series and families, but they share similar technologies and software versions.
- For part names that start with `sm`, the last two digits identify the variant in that generation. `50` is usually the original variant. For example, `sm7225` and `sm7250` belong to the same family and generation, and so do `sm8450` and `sm8475`.
- For three-digit market names, used before the `Snapdragon X Gen Y` format, the original variant usually ends in 5, and an upgraded variant adds 5 to that number. For example, Snapdragon 850 is an upgrade of 845, and 870 is an upgrade of 865.
- Legacy family market names do not map onto `sdm` part names. For example, treating Snapdragon 430 (`msm8937`) as `sdm435` is invalid.

## SoC codenames are not part names or device names

`TARGET_BOARD_PLATFORM`, the kernel defconfig, and `QCOM_HARDWARE_VARIANT` are three different strings. The platform value and the defconfig use the SoC codename. The part name is the other name for that silicon. `QCOM_HARDWARE_VARIANT` is the `hardware/qcom-caf/<variant>` directory for a whole kernel family, not the part name of one SoC in it.

From `sm8250` on, source tends to hide the part name and use the codename. `lito` is the codename of `sm7250`. It is not a device. The names the build accepts are in `hardware/qcom-caf/common/qcom_boards.mk`. `qcom_defs.mk` groups them by kernel family (`UM_*_FAMILY`). `BoardConfigQcom.mk` maps each family to one variant. `lito`, `kona`, and `bengal` are `UM_4_19_FAMILY`, and that family uses `sm8250`.

## Open-source releases

[CodeAurora Forum](https://source.codeaurora.org/quic/la) (CAF) was the first site where Qualcomm published the open-source parts of its BSP tree.

In 2022 it moved to [CodeLinaro](https://git.codelinaro.org/clo/la) (CLO), and CAF was shut down permanently.

CLO does not keep every release tag CAF had, especially for end-of-life SoCs.

Every repository there has a huge list of branches and tags.

The repo manifest lives in `platform/manifest`. One manifest covers the open-source parts for a SoC family.
Each tag and branch of that repository also contains every historical file, so the file list is too large for the web UI to show.
To open a manifest in the browser, put the precise file path in the URL.

### Release tags

Example release tag: `LA.UM.9.6.3.r1-06200-89xx.0`.

Release tag prefixes:

- `LA.`: Linux Android
- `LA.QSSI.`: Linux Android Qualcomm Shared System Image
- `LA.VENDOR.`: Linux Android Vendor
- `LA_AU.`: Linux Android Automotive
- `LAW.`: Linux Android Watch

Release-tag prefix style by SoC generation:

- `msm8916`, `msm8960`, `msm8974`, etc: `LA.BR...`
- Generations in between: `LA.UM...`
- Since `sm8450`: `LA.VENDOR...`

The first numeric field after the letter prefix is the Android platform version.
`LA.UM.5` is Android 7, then `6` is 8, `7` is 9, `8` is 10, `9` is 11, and so on.

A `cX` field in the middle of the tag (for example `c26`) marks a maintenance tag.
Those tags get only bug fixes and security patches. Mainstream development happens only on `rX` tags (for example `r1`).

The five-digit field increases with each new tag. It is the version.

`89xx` does not mean every SoC in the `msm89xx` category is covered.

Example release-tag prefix table:

| Main SoC | Actually covered SoCs | Kernel version | CAF/CLO release tag prefix |
|----------|-----------------------|----------------|----------------------------|
| msm8916 | msm8916, msm8929, msm8939 | 3.10 | `LA.BR.` |
| msm8937 (original) | msm8917, msm8920, msm8937, msm8940 | 3.18 | `LA.UM.<x>.6.` |
| msm8937 (new) | msm8917, msm8937, msm8940, qm215, sdm429, sdm439 | 4.9 | `LA.UM.<x>.6.2.` |
| msm8937 (new) | qm215, sdm429, sdm439 | 4.19 | `LA.UM.<x>.6.3.` |
| sdm660 (original) | sdm630, sdm660 | 4.4 | `LA.UM.<x>.2.` |
| sdm660 (new) | sdm660 | 4.14 / 4.19 | `LA.UM.<x>.2.1.` |

CLO release tags:
- https://wiki.codelinaro.org/en/clo/la/release

Third-party channels that announce new release tags:
- CAF: https://t.me/CAFReleases
- CLO: https://t.me/CLOReleases

## Android device trees in the BSP

These device trees are for Qualcomm's engineering devices.
Many ODMs take these trees and modify them directly.

Many of these configurations are not very useful for the custom ROM community.

The typical layout:
- `device/qcom/common`
- `device/qcom/vendor-common`
- `device/qcom/sepolicy{,_vndr}`
- `device/qcom/qssi` (and its variants)
- `device/qcom/<SoC part name or code name>` (usually in `platform/vendor/qcom` on their git host)

The `common` and `vendor-common` device trees have:
- Basic Android configurations
- Basic Qualcomm properties
- List of OSS components to build

The `vendor-common` device tree has:
- Memtrack HAL
- OTA merge configs

The `common` device tree has:
- Bluetooth header
- Bootloader logo tools
- DLKM build rules
- Init rc files and scripts
- JAR profiles
- Media configuration files
- NFC configuration files
- Power headers
- Resource overlays
- Thermal engine headers
- Vendor compatibility matrix
- Vendor init library
- `config.fs` file for `TARGET_FS_CONFIG_GEN`
- `generate_extra_images.mk`
- `privapp-permissions-qti.xml`
- `qti_whitelist.xml`
- `sec_config`

A SoC device tree usually has:
- Fstab
- Kernel module configuration
- Majority of board, device, hardware, and SoC-specific build configurations
- Miscellaneous configuration files
- SoC-specific init rc files and scripts
- Files that newer generations keep in the common repositories (legacy generations still have them here)
- VINTF manifest
- Wi-Fi-related configurations
- `public.libraries*.txt`
- `system.prop`

## The proprietary BSP

A BSP tree produces a bootable build only when the proprietary BSP is included.

Some components even need headers from the proprietary BSP, so they cannot be built without it.

A proprietary BSP mainly includes:
- Components other than the OSS ones that do not involve Qualcomm's core technologies
- Configuration files
- Firmware files
- Framework value-adds as packages
- Interfaces
- Libraries
- Linux device trees (starting with the `msm-4.19` kernel)
- More hardware-specific and SoC-specific build configurations
- SDKs
- Services

Some OEMs publish the proprietary Linux device trees with their own devices' modifications on top, as part of their open-source release, with or without a dedicated commit history.

Typical ODMs and OEMs get the proprietary BSP with prebuilts. Those prebuilts are usually:
- Components that involve Qualcomm's core technologies
- Configuration files
- Connectivity stack
- Core libraries (the open-source side may depend on these too)
- DSP stack
- Executables (including services)
- Firmware files
- Graphics stack
- Interfaces
- Keymaster/Gatekeeper HALs
- TEE stack

That is also why typical ODMs and OEMs do not modify these parts.

Qualcomm proprietary BSP repositories, and the files built directly from them, are illegal when publicly available on the internet.

## SoC kernel upgrades

When a SoC gets a kernel upgrade, it usually moves to a new BSP branch.
That branch is based mostly on the BSP branch a newer SoC launched with, plus the few old components this SoC must keep.

Not every sibling SoC is supported on the new branch.
Those SoCs usually do not have their critical bits ported to the new kernel, but the Android vendor components usually still support them.

Moving to a new BSP base sometimes also requires SoC firmware updates, which the vendor can ship alongside.
The community usually cannot follow those updates, because the firmware is strongly verified and dangerous to experiment with.
In that case, porting the old drivers and blobs is an option.

High-end phone SoCs rarely get a kernel upgrade.
Upgrades usually show up on some low-end SoCs, probably because those SoCs are used not only in phones but also in handheld terminals and IoT devices.

## Major evolutions in the software stack and BSP

- Bootloader: Little Kernel -> Qualcomm EFI stack, since the Snapdragon 835 generation
- Camera stack: mm-camera -> CamX / CHI, since the Snapdragon 845 generation
- Kernel device tree: inside the kernel tree -> linked to the kernel tree at `arch/arm64/boot/dts/vendor` from the proprietary BSP, since the `msm-4.19` kernel (Snapdragon 865 generation)
- Kernel modules: standard Linux in-tree driver style -> subtrees in `techpack/`, since the `msm-4.9` kernel (Snapdragon 835 generation)
- Display stack: MDSS (fbdev) -> DRM stack, since the Snapdragon 845 generation
- Wi-Fi: `prima` / `pronto` -> `qcacld`, since the Snapdragon 820 generation // FIXME

## Common Qualcomm-specific disk partitions

- `abl`: Android bootloader in the Qualcomm EFI bootloader stack
- `aboot`: Little Kernel bootloader
- `dsp`: DSP files, mounted at `/vendor/dsp`
- `fs*`, `modemst*`: Likely unique modem data. People label these "EFS" in TWRP fstabs.
- `modem`: Most of the SoC firmware, mounted at `/vendor/firmware_mnt`. Some devices have a version text file inside.
- `persist`: Persistent data store for the HLOS, mounted at `/mnt/vendor/persist`. It holds calibration data, the MAC address, and similar per-device data. The contents are usually unique to each device.
- `splash`: Bootloader logo. Many ODMs and OEMs ship their own alternative, or change the default format.
- `xbl*`: Part of the Qualcomm EFI bootloader stack

## Common Qualcomm base kernels maintained by LineageOS

Repository URLs follow this format: `https://github.com/LineageOS/android_kernel_qcom_<SoC>`.

The `<SoC>` field in the repository name is the Qualcomm kernel tree it is based on.
Most are the SoC's launch kernel. `msm8953` and `sdm660` are exceptions: those are upgraded kernels.

Each repository holds only one major kernel version.

Besides the SoCs Qualcomm already supports, the community may add support for older SoCs on its own.
The older SoC's original base kernel may then become obsolete.

These base kernels also get community fixes and improvements, merges from ACK/SLTS, CVE fixes, and backports of features from newer kernels, so they stay safe and reliable on later Android versions.

For feature backports, and for the kernel version and branch scheme of these base kernels, see "Kernel feature backports from LineageOS Qualcomm kernels" in the `device-bringup-overview` skill.

SoCs the community has added to these base kernels:

| Base kernel | Added SoCs |
|-------------|------------|
| msm8998 | msm8996 |
| sdm660 | sdm630 |
| sm8250 | sdm845 |

## LineageOS common Qualcomm configurations

SoC-related configuration in the Qualcomm BSP tree is messy and scattered across several places.

LineageOS has long collected it into one place, shared across every device that uses it.

The build-configuration part used to live in `vendor/lineage`.
Starting with the `lineage-21.0` branch, it moved to `hardware/qcom-caf/common`, and every device that wants it has to include those makefiles explicitly.

Many Qualcomm components depend on these common build configurations, especially under the old `Android.mk` rules.

Not every definition comes straight from Qualcomm's code.
Some are based on reverse engineering or on testing real devices.

## LineageOS forks of Qualcomm OSS components

The `-legacy-um` suffix on a forked component name means it was forked from an `LA.UM.` CLO tag for a relatively old SoC.

A SoC family's fork may claim to support other families too.
Still use the fork for that SoC family, and follow what the BSP tree uses.

`bootable/recovery/minui/graphics_drm_qti.cpp` is a copy of `graphics_drm.cpp` with Qualcomm's additions for its DRM display stack.

`device/qcom` holds the common Qualcomm SELinux policies.

`hardware/qcom` is for Google's Qualcomm devices.
LineageOS does not reuse it for other devices.

`hardware/qcom-caf/common` holds miscellaneous files imported from several places.

Each `hardware/qcom-caf/<SoC>` usually has these, forked from that SoC's latest CLO release tag:
- Audio HAL (CLO `hardware/qcom/audio`)
- `dataipa` and/or `data-ipa-cfg-mgr`
- Display HAL (CLO `hardware/qcom/display`)
- Media HAL (CLO `hardware/qcom/media`)

The other components in `hardware/qcom-caf`, and the components in `vendor/qcom/opensource`, are intentionally shared across as many SoC families as possible.

The shared HALs:
- Boot control: `hardware/qcom-caf/bootctrl`
- Health: `vendor/qcom/opensource/healthd-ext/aidl`
- Power: `vendor/qcom/opensource/power`
- Thermal: `hardware/qcom-caf/thermal*`
- USB: `vendor/qcom/opensource/usb`
- Vibrator: `vendor/qcom/opensource/vibrator`
- Wi-Fi: `hardware/qcom-caf/wlan/qcwcn`

LineageOS also strives to convert `Android.mk` rules to `Android.bp` in the forked Qualcomm components.
That changes the configuration scheme, and some usually unused options get dropped.

For legacy Qualcomm devices that use the mm-camera stack, some device trees include their own fork of `hardware/qcom/camera`, with the adaptations and improvements that the device needs.

## Including shared basic Qualcomm components in a LineageOS device tree

Starting with LineageOS 21.0, add this at the top of the device or family makefile:

```Makefile
# Add common definitions for Qualcomm
$(call inherit-product, hardware/qcom-caf/common/common.mk)
```

Add one of these at the top of the SELinux section in the board-configuration makefile:

- `include device/qcom/sepolicy-legacy-um/SEPolicy.mk`
- `include device/qcom/sepolicy_vndr/SEPolicy.mk`

Declare the correct board platform in the `Platform` section of the board-configuration makefile:

```Makefile
TARGET_BOARD_PLATFORM := <ro.board.platform property value>
```

On legacy trees, add this to the `Platform` section of the board-configuration makefile:

```Makefile
BOARD_USES_QCOM_HARDWARE := true
```

`hardware/qcom-caf/common/vendor_framework_compatibility_matrix.xml` is the shared framework compatibility matrix for optional Qualcomm vendor HALs, both HIDL and AIDL. It is a `type="framework"` matrix. `common.mk` does not add it, so the device or family board config has to:

```Makefile
DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE += \
    hardware/qcom-caf/common/vendor_framework_compatibility_matrix.xml
```

Every path in `DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE` has to exist in the tree. A missing path fails the `framework_compatibility_matrix.device.xml` rule. A device matrix and an OEM matrix are further entries in the same variable. They do not replace the shared Qualcomm file.

A path inherited from an older branch is a common missing path. Trees from the LineageOS 18.1 era often still name `vendor/lineage/config/device_framework_matrix.xml`, and current `vendor/lineage` branches do not ship that file.

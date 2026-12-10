---
name: soc-qualcomm-general
description:
---

# Qualcomm SoC general

This skill focuses only on Qualcomm Mobile SoCs with Android OS.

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
| QTI | Qualcomm Technologies Inc |
| QUIC / QUICINC | Qualcomm Innovation Center |
| RPM | Resource Power Manager |
| SDM | Snapdragon Mobile |
| SMC | Secure Monitor Call |
| SMMU | System Memory Management Unit |
| SSR | Subsystem Restart |
| TLMM | Top-Level Mode Multiplexer |
| VFE | Video Front-End |
| WCNSS | Wireless Connectivity Subsystem |

Some Chinese blogs records more of these.

## SoC series, families and generations

- Families are grouped by: Snapdragon 4xx series, 6xx and 7xx series, 8xx series. For example, Snapdragon 670 and 710 belong to the same family.
- The evolution of SoC part name style: `msm89XX` -> `sdmXXX` -> `smXXXX`.
- For SoC part names starting with `apq` and `msm`, we can't figure out the SoC series/family/generation just by the number after it.
- For SoC part names starting with `sdm` and `sm`, the first digit indicates the SoC series. For example, `sm4xxx` is Snapdragon 4 series.
- For SoC part names starting with `sm`, the second digit indicates the generation. For example, `sm6150` `sm7150` `sm8150` belong to the same generation, even though they're different series and family, and they share the similar technologies and software versions.
- For SoC part names starting with `sm`, the last 2 digits of it specifies the variants of a SoC generation. `50` usually stand for the original variant. For example, `sm7225` `sm7250`, and `sm8450` `sm8475`, each pair belong to one same family and same generation.
- For 3-digit SoC market names (before the new `Snapdragon X Gen Y` format), the original SoC variant usually ends with 5, and the upgrade SoC variant adds 5 to the original one. For example, Snapdragon 850 is a upgrade to 845, and 870 is a upgrade to 865.
- We cannot map SoC market name of the legacy SoC families to `sdm` part name. For example, Snapdragon 430 (`msm8937`) -> `sdm435` is invalid.
- New SoC generations (starting from sm8350) tends to hide the part name in source code, and use code name everywhere instead.

## Open-source releases

[CodeAurora Forum](https://source.codeaurora.org/quic/la) is the first site Qualcomm used to publish
their open-source portions of the BSP tree.

In 2022, it's migrated to [CodeLinaro](https://git.codelinaro.org/clo/la) and CAF was shutdown permanently.

CLO does not keep all the release tags which CAF had, especially for EOL SoCs.

Every repositories there have a huge list of branches and tags.

Repo manifest is in repository `platform/manifest`, one manifest cover all the open-source portions for a SoC family.
Each tag/branch of the manifest repository also contain all the historical files,
which makes the list huge, and therefore makes it impossible to view from the browser.
Specify precise path to the manifest file on the URL to view the manifest using browser.

### Release tags

One release tag example: `LA.UM.9.6.3.r1-06200-89xx.0`.

Release tag prefixes:

- `LA.`: Linux Android
- `LA.QSSI.`: Linux Android Qualcomm Shared System Image
- `LA.VENDOR.`: Linux Android Vendor
- `LA_AU.`: Linux Android Automotive
- `LAW.`: Linux Android Watch

Release tag prefix style for different SoC generations:

- msm8916, msm8960, msm8974: `LA.BR...`, 
- In between: `LA.UM...`
- Since sm8450: `LA.VENDOR...`

The first digit field after the alphabet prefix indicates the Android platform version.
`LA.UM.5` stands for Android 7, then `6` -> 8, `7` -> 9, `8` -> 10, `9` -> 11, and so on.

`cX` (example: `c26`) in middle of the release tag string means it's a maintenance tag;
which only gets bug fixes and security patches. Mainstream development happens only on
`rX` (example: `r1`) tags.

The 5-digit field in the release tag increases on every new tags, stands for the version.

`89xx` doesn't mean every SoCs under `msm89xx` category are covered.

Example release tag prefix table:

| Main SoC | Actually covered SoCs | Kernel version | CAF/CLO release tag prefix |
|----------|-----------------------|----------------|----------------------------|
| msm8916 | msm8916, msm8929, msm8939 | 3.10 | `LA.BR.` |
| msm8937 (original) | msm8917, msm8920, msm8937, msm8940 | 3.18 | `LA.UM.<x>.6.` |
| msm8937 (new) | msm8917, msm8937, msm8940, qm215, sdm429, sdm439 | 4.9 | `LA.UM.<x>.6.2.` |
| msm8937 (new) | qm215, sdm429, sdm439 | 4.19 | `LA.UM.<x>.6.3.` |
| sdm660 (original) | sdm630, sdm660 | 4.4 | `LA.UM.<x>.2.` |
| sdm660 (new) | sdm660 | 4.14 / 4.19 | `LA.UM.<x>.2.1.` |

CLO release tag list:
- https://wiki.codelinaro.org/en/clo/la/release

Release tag notification channels maintained by third-party:
- CAF: https://t.me/CAFReleases
- CLO: https://t.me/CLOReleases

## Android device trees in the BSP

These device trees are made for Qualcomm's engineering devices.
A lot of ODMs make modifications using these device trees directly.

Many of these configurations are not too useful for the custom ROM community.

The typical layout:
- `device/qcom/common`
- `device/qcom/vendor-common`
- `device/qcom/sepolicy{,_vndr}`
- `device/qcom/qssi` (and its variants)
- `device/qcom/<SoC part name or code name>` (usually in `platform/vendor/qcom` in their git host)

`common` and `vendor-common` device tree have:
- Basic Android configurations
- Basic Qualcomm properties
- List of OSS components to build

`vendor-common` device tree have:
- Memtrack HAL
- OTA merge configs

`common` device tree have:
- Bluetooth header
- Bootloader logo tools
- DLKM build rules
- Init rcs and scripts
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

SoC device tree usually have:
- Fstab
- Kernel module configuration
- Majority of board/device/hardware/SoC-specific build configurations
- Miscellaneous configuration files
- SoC-specific init rcs and scripts
- The ones now in common repositories for legacy generations
- VINTF manifest
- Wi-Fi related configurations
- `public.libraries*.txt`
- `system.prop`

## About the proprietary BSP

In the BSP tree, you can get a bootable build only when proprietary BSP is included.

Some components even rely on headers from proprietary BSP, so that these cannot be built without it.

A proprietary BSP mainly include:
- Components other than the OSS ones, that does not involve Qualcomm's core technologies
- Configuration files
- Firmware files
- Framework value-adds as packages
- Interfaces
- Libraries
- Linux device trees (starting from msm-4.19 kernel)
- More hardware/SoC-specific build configurations
- SDKs
- Services

Some OEMs publishes the proprietary Linux device trees with their own devices' modifications on top,
as part of their open-source release, with or without dedicated commit history.

Usual ODMs/OEMs gets proprietary BSP with prebuilts, and these prebuilts usually are:
- Components that involve Qualcomm's core technologies
- Configuration files
- Connectivity stack
- Core libraries (which the source code part may also rely on)
- DSP stack
- Executables (including services)
- Firmware files
- Graphics stack
- Interfaces
- Keymaster/Gatekeeper HALs
- TEE stack

That is also why usual ODMs/OEMs won't make modifications on these parts.

The Qualcomm proprietary BSP repositories, and the files directly built from it,
that are publicly available on internet, are illegal.

## SoC kernel upgrades

When a SoC gets a kernel upgrade, the SoC usually gets into a new BSP branch,
mostly based on the BSP branch which a newer SoC was launched on,
with few of the old components that the SoC must retain.

Not all the sibling SoCs are supported together,
these SoCs usually does not have their critical bits ported to the new kernel,
however the Android vendor components usually still support them just fine.

Moving to a new BSP base usually also involve necessary SoC firmware updates,
which the vendor can ship together. The community usually cannot follow that,
because these have strong verification, and are dangerous to play with.
In such scenario, porting old drivers/blobs is an option.

We have seen barely any high-end phone SoC getting kernel upgrades;
it's usually only some of the low-end SoCs getting it, probably because of
low-end SoCs are not used only on phones, but also on hand-held terminals and IoT devices.

## Major evolutions in the software stack and BSP

- Bootloader: Little Kernel -> Qualcomm EFI stack, since Snapdragon 835 generation
- Camera stack: mm-camera -> CamX / CHI, since Snapdragon 845 generation
- Kernel device tree: Inside the kernel tree -> Linked to the kernel tree at `arch/arm64/boot/dts/vendor` from proprietary BSP, since `msm-4.19` kernel which is Snapdragon 865 generation
- Kernel modules: Standard Linux in-tree driver style -> subtrees in `techpack/`, since `msm-4.9` kernel which is Snapdragon 835 generation
- Display stack: MDSS (fbdev) -> DRM stack, since Snapdragon 845 generation
- Wi-Fi: `prima`/`pronto` -> `qcacld`, since Snapdragon 820 generation // FIXME

## Known common Qualcomm-specific disk partitions

- `abl`: Android bootloader in Qualcomm EFI bootloader stack
- `aboot`: Little Kernel bootloader
- `dsp`: DSP files, mounted to `/vendor/dsp`.
- `fs*`, `modemst*`: Likely unique modem data, people label it as "EFS" on TWRP fstab.
- `modem`: Most of the SoC firmwares, mounted to `/vendor/firmware_mnt`. Some devices have version info text file inside it.
- `persist`: Persistent data store for HLOS, mounted to `/mnt/vendor/persist`, holds the device's calibration data, MAC address, etc. Its data is usually unique for every devices.
- `splash`: Bootloader logo, however many ODMs/OEMs implement their own alternative to it, or changes the default format.
- `xbl*`: Part of Qualcomm EFI bootloader stack

## Common Qualcomm base kernels maintained by LineageOS

Repositories URL follow this format: `https://github.com/LineageOS/android_kernel_qcom_<SoC>`.

`<SoC>` field in repository name indicates the Qualcomm kernel tree it's based on.
Most are the SoC's launch kernel (`msm8953` and `sdm660` are exceptions; it's upgraded kernel).

Each repository hold only one major kernel version.

In these base kernels, beside the SoCs already supported by Qualcomm, the community may add
support for the older SoCs on their own, and then the older SoC's original base kernel
may become obsolete.

These base kernels also gets some fixes and improvements from the community,
merges from ACK/SLTS, CVE fixes, and backports of various features from newer kernels,
to keep these base kernels working safely and reliably for more Android versions.

For feature backports, kernel version and branch scheme for these base kernels,
see the section "Kernel feature backports from LineageOS Qualcomm kernels" in `device-bringup-overview` skill.

Table of SoCs added to these base kernels by the community:

| Base kernel | Added SoCs |
|-------------|------------|
| msm8998 | msm8996 |
| sdm660 | sdm630 |
| sm8250 | sdm845 |

## LineageOS common Qualcomm configurations

SoC related configurations in the Qualcomm BSP tree is messy, scattered across multiple places.

LineageOS have always been collecting them to one single place, shared for every of its users.

Previously the build configuration part were put at `vendor/lineage`,
starting from `lineage-21.0` branch it's moved to `hardware/qcom-caf/common`,
and then every devices willing to use it have to include its makefiles explicitly.

Many Qualcomm components heavily rely on these common build configurations to work,
especially back in `Android.mk` build rules times.

Not all of these definitions come directly from Qualcomm's code;
some of these are based on reverse engineering or real life testing.

## LineageOS forks of Qualcomm OSS components

The `-legacy-um` suffix in the forked components name indicates
it's forked from a `LA.UM.` CLO tag for (relatively) legacy SoCs.

Despite a SoC family's fork might say it also support other SoC families,
keep using the appropriate per-SoC family fork. Follow what the BSP tree uses.

`bootable/recovery/minui/graphics_drm_qti.cpp` is a copy of `graphics_drm.cpp`
with Qualcomm's additions for their DRM display stack.

`device/qcom` has common Qualcomm SELinux policies.

`hardware/qcom` is used by Google's Qualcomm devices;
LineageOS does not reuse these for the other devices.

`hardware/qcom-caf/common` holds the miscellaneous files imported from multiple places.

Each `hardware/qcom-caf/<SoC>` usually have these forked from the SoC's own latest release tag from CLO:
- Audio HAL (CLO `hardware/qcom/audio`)
- `dataipa` and/or `data-ipa-cfg-mgr`
- Display HAL (CLO `hardware/qcom/display`)
- Media HAL (CLO `hardware/qcom/media`)

The rest of components in `hardware/qcom-caf` and the components in `vendor/qcom/opensource`
are intentionally shared for as many as possible SoC families.

The shared HALs:
- Boot control: `hardware/qcom-caf/bootctrl`
- Health: `vendor/qcom/opensource/healthd-ext/aidl`
- Power: `vendor/qcom/opensource/power`
- Thermal: `hardware/qcom-caf/thermal*`
- USB: `vendor/qcom/opensource/usb`
- Vibrator: `vendor/qcom/opensource/vibrator`
- Wi-Fi: `hardware/qcom-caf/wlan/qcwcn`

LineageOS strive to convert the `Android.mk` build rules to `Android.bp` in the forked Qualcomm components too.
By doing so, the configuration scheme gets changed, and some usually unused configuration options gets dropped.

For legacy Qualcomm devices where mm-camera stack is used, some device trees include their own fork of
`hardware/qcom/camera` with necessary adaptions for the device and improvements.

## Including shared basic Qualcomm components in a LineageOS device tree

(Starting from LineageOS 21.0) Add this on top of device (family) makefile:

```Makefile
# Add common definitions for Qualcomm
$(call inherit-product, hardware/qcom-caf/common/common.mk)
```

Add one of these on the top of SELinux section on board configuration makefile:

- `include device/qcom/sepolicy-legacy-um/SEPolicy.mk`
- `include device/qcom/sepolicy_vndr/SEPolicy.mk`

Declare the correct board platform in `Platform` section on board configuration makefile:

```Makefile
TARGET_BOARD_PLATFORM := <ro.board.platform property value>
```

(Legacy) Add this to `Platform` section of board configuration makefile:

```Makefile
BOARD_USES_QCOM_HARDWARE := true
```

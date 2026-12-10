---
name: device-tree-structure
description: >-
  Layout of an Android device tree, how the build finds it, and how its
  makefiles load. Use when adding or reading a device tree, product or
  board makefiles, a family or unified tree, device-tree branches, or
  the tree's README and AGENTS.md.
---

# Device tree structure

## How the build system finds the device tree

`lunch` selects `TARGET_PRODUCT`. How to invoke it, and LineageOS `breakfast`, is in the `building-how-to` skill. How the device repositories are fetched is in `repositories-management`.

Three names are easy to mix up:

| Name | What it is |
|------|------------|
| `TARGET_PRODUCT` / `PRODUCT_NAME` | Lunch name, usually `<distro>_<device>` (`lineage_umi`) |
| `PRODUCT_DEVICE` / `TARGET_DEVICE` | Device name. The directory that holds `BoardConfig.mk` is named this |
| Path | Usually `device/<oem>/<device>`. Several lunch targets may share one device |

### Product makefile

Soong's finder lists every `AndroidProducts.mk` under `device/`, `vendor/`, and `product/` into `out/.module_paths/AndroidProducts.mk.list`. `product_config.mk` also adds `build/make/target/product/AndroidProducts.mk`.

Each `AndroidProducts.mk` sets:

- `PRODUCT_MAKEFILES` — one entry per lunch target. `path/to/<product>.mk` names the product from the filename. `<product>:path/to/file.mk` names it explicitly. `LOCAL_DIR` is that file's directory (`LOCAL_PATH` is not set here).
- `COMMON_LUNCH_CHOICES` — old menu entries, `<product>-<user|userdebug|eng>`. It does not select the product.

Product names must be unique across the whole tree. The makefile for `TARGET_PRODUCT` is imported, and `TARGET_DEVICE` is set from its `PRODUCT_DEVICE`.

The product makefile is `$(PRODUCT_NAME).mk` (`lineage_<device>.mk`, `aosp_<device>.mk`). It inherits the distro config and `device.mk`, and sets `PRODUCT_NAME`, `PRODUCT_DEVICE`, brand, and model. `device.mk` holds the hardware configuration shared by every product for that device: packages, copied files, properties, and the inherit of the common tree. Style for both is under makefile styles below.

### Board makefile

`board_config.mk` then looks for exactly one `$(TARGET_DEVICE)/BoardConfig.mk`:

- `$(TARGET_DEVICE_DIR)/BoardConfig.mk` when `TARGET_DEVICE_DIR` was passed on the command line. A makefile cannot set it.
- Otherwise a search under `device/` and under `vendor/`, at most four levels deep (`find -maxdepth 4`), plus `build/make/target/board/$(TARGET_DEVICE)/` and a few fixed emulator paths. `device/<oem>/<device>/BoardConfig.mk` is in range. Deeper files are ignored.

Zero matches, or more than one, is an error. Two device directories with the same name cannot both be present. `TARGET_DEVICE_DIR` becomes the directory that contains the match. That directory is the git root for a normal device, and a subdirectory when one repo builds several devices (`Mi8937/Mi8937_4_19/BoardConfig.mk` for `PRODUCT_DEVICE := Mi8937_4_19`).

A family common tree is not found by this search. Its board file is `BoardConfigCommon.mk`. The device makefile and the board makefile pull it in.

### `Android.mk` and `Android.bp`

`Android.bp` is collected by Soong, not by this search. `Android.mk` is included later, for every tree, not only the current device. Both are described under loading order.

## Typical community device tree layouts

### Standalone vs family

A standalone tree is `device/<oem>/<device>` and does not inherit another device tree.

A family shares makefiles. The device pulls in the next level, which pulls in the one after it:

1. `device/<oem>/<device>`
2. `device/<oem>/<device family>-common`
3. `device/<oem>/<platform family>-common`

Skip a level nobody shares. `device/<oem>/<device>` inheriting `device/<oem>/<platform>-common` directly is normal.

### Organizing the source files

- By subsystem: `audio`, `camera`, `display`, `init`, `input`, `keylayout`, `media`, `panel`, `permissions`, `properties`, `scripts`, `vintf`, and so on.
- By type: `apex`, `components`, `configs`, `docs`, `hals`, `libraries`, `overlays`, `sepolicy`, `services`, `utilities`, and so on.
- By component name: `foo`, `libbar`, and so on.

Overlays show up in three shapes:

- Traditional overlays in `overlay`, plus `overlay-<distro>` for distro-specific resources (`overlay-lineage`).
- RRO packages in `rro_overlays`.
- Both grouped under `overlays/`, as `overlays/overlay-*` and `overlays/rro/`.

SELinux policy is per partition. Put it in `sepolicy/vendor`, `sepolicy/odm`, and so on, and point `BOARD_*_SEPOLICY_DIRS` at that subdirectory. Files dropped straight into `sepolicy/` are not on that path.

What most existing trees do:

- Component name for services and libraries.
- Subsystem for configuration files, either under `configs/` or at the root.
- Type only for `configs`, overlays, and `sepolicy`.

What we recommend:

- Type at the top level.
- Subsystem or component name inside those directories.

### The `build/` directory

Special trees keep extra build rules here. The build system picks them up on its own. Ordinary board and product configuration does not go in this directory.

| Path | What the build does with it |
|------|-----------------------------|
| `build/core/definitions.mk` | Included from `build/make/core/definitions.mk`, after the board makefile. Make functions and extra installed-target variables |
| `build/tasks/*.mk` | Included from `build/make/core/Makefile` during packaging. Extra images and phony targets |
| `build/tools/` | Scripts those makefiles call. Nothing includes this directory automatically |

The globs are only `device/*/`, `device/*/*/`, and the same two depths under `vendor/` and `product/`. A `build/` nested deeper is ignored.

Every matching file in the tree is included, on every build. Guard both makefiles with `USES_DEVICE_<OEM>_<DEVICE>`, which the board makefile has already set. `$(sort)` orders the task files by path, so a numeric prefix (`01-`, `30-`) orders the tasks that belong to one tree.

## Typical device tree makefile styles

This section is style only. Do not treat the snippets as a configuration reference.

In general:

- Keep the sections ordered, and keep the section names short. See the `coding-style` skill.

Root `Android.bp`:

```
soong_namespace {
}
```

A subdirectory of the device tree belongs to that namespace. A `soong_namespace` in a subdirectory is a second namespace, and `PRODUCT_SOONG_NAMESPACES` has to name it separately. Declare the one namespace at the device-tree root.

Root `Android.mk`:

```Makefile
LOCAL_PATH := $(call my-dir)

ifeq ($(USES_DEVICE_OEM_DEVICE),true)
include $(call all-makefiles-under,$(LOCAL_PATH))
# maybe some other definitions here
endif
```

Board configuration makefile:

```Makefile
# Inherit from <oem> <platform>-common
include device/<oem>/<platform>-common/BoardConfigCommon.mk

DEVICE_PATH := device/<oem>/<device>
USES_DEVICE_OEM_DEVICE := true

# Boot parameters
BOARD_BOOTCONFIG += \
    androidboot.hardware=example \
    androidboot.selinux=permissive

BOARD_KERNEL_CMDLINE += \
    clk_ignore_unused

# Build
BUILD_BROKEN_DUP_RULES := true
BUILD_BROKEN_ELF_PREBUILT_PRODUCT_COPY_FILES := true

# Filesystem
ifeq ($(TARGET_BOOTS_16K),true)
BOARD_EROFS_BLOCKSIZE := 16384
BOARD_F2FS_BLOCKSIZE := 16384
endif

# Partitions
BOARD_FLASH_BLOCK_SIZE := 131072 # (BOARD_KERNEL_PAGESIZE * 64)
BOARD_USES_METADATA_PARTITION := true

BOARD_BOOTIMAGE_PARTITION_SIZE := 67108864
BOARD_CACHEIMAGE_FILE_SYSTEM_TYPE := ext4
BOARD_CACHEIMAGE_PARTITION_SIZE := 268435456
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 67108864

# Partitions - dynamic
SSI_PARTITIONS := product system system_ext
TREBLE_PARTITIONS := odm vendor
ALL_PARTITIONS := $(SSI_PARTITIONS) $(TREBLE_PARTITIONS)

BOARD_SUPER_PARTITION_BLOCK_DEVICES := system vendor
BOARD_SUPER_PARTITION_METADATA_DEVICE := system
BOARD_SUPER_PARTITION_SYSTEM_DEVICE_SIZE := 3221225472
BOARD_SUPER_PARTITION_VENDOR_DEVICE_SIZE := 1073741824
BOARD_SUPER_PARTITION_SIZE := $(shell expr $(BOARD_SUPER_PARTITION_SYSTEM_DEVICE_SIZE) + $(BOARD_SUPER_PARTITION_VENDOR_DEVICE_SIZE) )

BOARD_SUPER_PARTITION_GROUPS := my_dynpart
BOARD_MY_DYNPART_SIZE := $(shell expr $(BOARD_SUPER_PARTITION_SIZE) - 4194304 )
BOARD_MY_DYNPART_PARTITION_LIST := $(ALL_PARTITIONS)

$(foreach p, $(call to-upper, $(ALL_PARTITIONS)), \
    $(eval BOARD_$(p)IMAGE_FILE_SYSTEM_TYPE := ext4) \
    $(eval TARGET_COPY_OUT_$(p) := $(call to-lower, $(p))))

# Partitions - reserved size
$(foreach p, $(call to-upper, $(SSI_PARTITIONS)), \
    $(eval BOARD_$(p)IMAGE_EXTFS_INODE_COUNT := -1))

BOARD_ODMIMAGE_EXTFS_INODE_COUNT := 128
BOARD_VENDORIMAGE_EXTFS_INODE_COUNT := 6144

$(foreach p, $(call to-upper, $(SSI_PARTITIONS)), \
    $(eval BOARD_$(p)IMAGE_PARTITION_RESERVED_SIZE := 83886080)) # 80 MB
$(foreach p, $(call to-upper, $(TREBLE_PARTITIONS)), \
    $(eval BOARD_$(p)IMAGE_PARTITION_RESERVED_SIZE := 41943040)) # 40 MB

ifneq ($(WITH_GMS),true)
BOARD_PRODUCTIMAGE_PARTITION_RESERVED_SIZE := 1073741824 # 1024 MB
endif

# PowerShare
$(call soong_config_set,lineage_powershare,powershare_path,/sys/class/power_supply/wireless/reverse_chg_mode)

# Properties
TARGET_SYSTEM_EXT_PROP += $(DEVICE_PATH)/properties/system_ext.prop
TARGET_VENDOR_PROP += $(DEVICE_PATH)/properties/vendor.prop

ifeq ($(PRODUCT_IS_GO),true)
TARGET_PRODUCT_PROP += $(DEVICE_PATH)/properties/product_go.prop
endif

# Recovery
TARGET_RECOVERY_FSTAB := $(DEVICE_PATH)/.../fstab.example

# SELinux
include hardware/.../sepolicy.mk
BOARD_ODM_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/odm
BOARD_VENDOR_SEPOLICY_DIRS += $(DEVICE_PATH)/sepolicy/vendor

# Wi-Fi
BOARD_HOSTAPD_DRIVER := NL80211
BOARD_WPA_SUPPLICANT_DRIVER := NL80211
WIFI_HIDL_UNIFIED_SUPPLICANT_SERVICE_RC_ENTRY := true
WPA_SUPPLICANT_VERSION := VER_0_8_X

# Inherit from the proprietary version
include vendor/<oem>/<device>/BoardConfigVendor.mk
```

Device makefile (`device.mk`):

```Makefile
# Inherit from <oem> <platform>-common
$(call inherit-product, device/<oem>/<platform>-common/<platform>.mk)

# AAPT
PRODUCT_AAPT_PREF_CONFIG := xxhdpi

# Audio
PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*.xml,$(LOCAL_PATH)/audio/,$(TARGET_COPY_OUT_VENDOR)/etc/) \
    frameworks/av/media/libeffects/data/audio_effects.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_effects.xml

PRODUCT_PACKAGES += \
    android.hardware.audio.service \
    android.hardware.bluetooth.audio-impl \
    audio.bluetooth.default \
    audio.primary.tinyhal

PRODUCT_PACKAGES_DEBUG += \
    tinymix

PRODUCT_VENDOR_PROPERTIES += \
    ro.hardware.audio.primary?=tinyhal

# Boot animation
TARGET_SCREEN_WIDTH := 1080
TARGET_SCREEN_HEIGHT := 2340

# Dalvik heap
$(call inherit-product, frameworks/native/build/phone-xhdpi-6144-dalvik-heap.mk)

# Dynamic partitions
PRODUCT_USE_DYNAMIC_PARTITIONS := true

# Init
PRODUCT_PACKAGES += \
    init.example.rc \
    ueventd.example.rc

PRODUCT_PACKAGES += \
    init.example.sh

ifndef SOONG_CONFIG_libinit_vendor_init_lib
$(call soong_config_set,libinit,vendor_init_lib,//$(LOCAL_PATH):init_example)
endif

# Permissions
PRODUCT_COPY_FILES += \
    frameworks/native/data/etc/android.hardware.touchscreen.multitouch.jazzhand.xml:$(TARGET_COPY_OUT_ODM)/etc/permissions/android.hardware.touchscreen.multitouch.jazzhand.xml

# PowerShare
PRODUCT_PACKAGES += \
    vendor.lineage.powershare-service.default

# Scoped Storage
$(call inherit-product, $(SRC_TARGET_DIR)/product/emulated_storage.mk)

# Sensors
PRODUCT_PACKAGES += \
    android.hardware.sensors-service.example

PRODUCT_PACKAGES += \
    android.hardware.sensor.accelerometer.prebuilt.xml \
    android.hardware.sensor.light.prebuilt.xml

# Soong namespaces
PRODUCT_SOONG_NAMESPACES += \
    $(LOCAL_PATH) \
    hardware/<oem>

# Inherit from vendor blobs
$(call inherit-product, vendor/<oem>/<device>/<device>-vendor.mk)
```

`AndroidProducts.mk`:

```Makefile
PRODUCT_MAKEFILES := \
    $(LOCAL_DIR)/aosp_<device>.mk \
    $(LOCAL_DIR)/lineage_<device>.mk

$(foreach build_type, user userdebug eng, \
    $(eval COMMON_LUNCH_CHOICES += aosp_<device>-$(build_type)) \
    $(eval COMMON_LUNCH_CHOICES += lineage_<device>-$(build_type)))
```

`$(PRODUCT_NAME).mk`:

```Makefile
# Inherit from those products. Most specific first.
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit_only.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)

# Inherit some common <distro> stuff.
$(call inherit-product, vendor/<distro>/config/common_full_phone.mk)

# Inherit from device
$(call inherit-product, device/<oem>/<device>/device.mk)

# Device identifier
PRODUCT_NAME := <distro>_<device>
PRODUCT_DEVICE := <device>
PRODUCT_BRAND := <brand>
PRODUCT_MANUFACTURER := <oem>
PRODUCT_MODEL := <model>
```

An `aosp_<device>.mk` is the same shape without the distro inherit. `PRODUCT_NAME` matches the filename.

`board-info.txt`:

```
require board=<board>
```

Several codenames are `require board=<board>|<other>`. The default path is `$(TARGET_DEVICE_DIR)/board-info.txt`. `fastboot flashall` uses this file (`building-how-to`).

`lineage.dependencies`:

```json
[
  {
    "repository": "android_device_<oem>_<device>-common",
    "target_path": "device/<oem>/<device>-common"
  }
]
```

Roomservice reads this file on `lunch`. Optional `branch`, `remote`, and `"type": "kernel"` are in `repositories-management`.

## Places for typical definitions

| What | Where |
|------|--------|
| `BOARD_*` | Board makefiles |
| `PRODUCT_*` | Product makefiles (`<distro>_<device>.mk`, `device.mk`, and makefiles they inherit). Not in board makefiles |
| `TARGET_*` | Board makefile when it is about the board. Device or product makefile when it is about the product |
| `include` | Where the other file has to run at that line. Board makefiles use it for the common board file |
| `inherit-product` | Product makefiles. Not in board makefiles |
| `soong_config_set` | Board makefile when it is about the board. Device or product makefile when it is about the product |

Which assignment wins is under Loading order of makefiles below.

## Typical branching strategy

Name the branch `<distribution>-<version>[_<purpose>]`.

| Piece | Meaning | Example |
|-------|---------|---------|
| Distribution | Short distro name, the same one the platform manifest uses | `lineage` |
| Version | That distro's number for this Android release and QPR. Same string as the manifest branch. Not the API level, and not the `cp2a`-style release config | `24.0` |
| Purpose | Optional underscore suffix for a branch that tracks that version and carries extra work | `_test` |

`lineage-24.0` builds against the `lineage-24.0` platform. `lineage-24.0_test` is a purpose branch cut from it. The version already steps with QPRs (`22.2`, `23.0`, `23.1`, `23.2`, `24.0`); the suffix does not encode another QPR.

Keep one branch per distro version in the same repository. When the platform moves to a new version, add a branch of the new name. The device tree, its family common trees, and its `vendor/<oem>/<device>` tree use that same branch, so one sync gets a matching set. A dependency that must track some other branch is pinned in `lineage.dependencies` (`repositories-management`).

A major version update follows the rebase guidance in the `general` skill.

## inherit-product runs after the caller, include runs immediately

`build/make/core/envsetup.mk` includes `product_config.mk`, then `board_config.mk`. `main.mk` includes `Android.mk` files after that. Later passes see variables set by earlier ones.

`PRODUCT_*` and ordinary make variables (`TARGET_*`, `DEVICE_PATH`, flags you invent) follow different rules. `inherit-product` only merges variables listed in `build/make/core/product.mk`.

### Product makefiles

The selected product makefile is imported by `import-products`. Another makefile is pulled in like this:

| Statement | When the file runs |
|-----------|--------------------|
| `include` | Immediately, in every makefile |
| `inherit-product` | After the makefile that calls it has been parsed |
| `inherit-product-if-exists` | Same as `inherit-product`, and a no-op when the file is missing. Used for vendor makefiles that are not always there |

The current makefile runs to the end, including lines below the `inherit-product` call, before any makefile it inherits. Inherited files then run depth-first. Sibling files run in alphabetical path order, not in call order. A `:=` in a file that runs later overwrites an ordinary variable. Do not use call order to pick a winner. A shared makefile uses `?=` for a default the device makefile should set. `?=` keeps a value that is already set, including one from the environment. The board makefile runs later still, so it can override the same variable.

`include` does not wait. Set variables the included file reads above that line. Lines after an `include` override what the included file set with `:=`.

`LOCAL_PATH` is the product makefile's directory while that file is imported, and empty afterward. `AndroidProducts.mk` has `LOCAL_DIR` instead. Board makefiles set `DEVICE_PATH` themselves.

Consequences for `PRODUCT_*` (the list is `_product_list_vars` and `_product_single_value_vars` in `product.mk`):

- List variables (`PRODUCT_PACKAGES`, `PRODUCT_COPY_FILES`, and the rest of the list) are concatenated. Each parent's items are inserted where that `inherit-product` call sits, so call order is the order of the items. The comment `Most specific first` above those calls is about this order. Use `+=`. A later `:=` replaces the inherit tags recorded earlier in the file, and the inherited items are dropped.
- Single-value variables (`PRODUCT_DEVICE`, `PRODUCT_NAME`, `PRODUCT_MODEL`, and the rest of that list): a value set in the current makefile wins, whether the assignment is above or below the `inherit-product` lines. Set identity variables in `$(PRODUCT_NAME).mk`. If it sets none, the value comes from the alphabetically first inherited makefile that has one. Call order does not.

The board makefile runs after every product makefile, so it can read what they set. A product makefile cannot read a variable that is set only in the board makefile.

Most `PRODUCT_*` are frozen at the end of `product_config.mk`, before the board makefile. A few lists stay writable until `Android.mk` starts: `PRODUCT_COPY_FILES`, `PRODUCT_SOONG_NAMESPACES`, `DEVICE_PACKAGE_OVERLAYS`. Set those in product makefiles too.

### Board makefile

`BoardConfig.mk` is `include`d, not inherited. Execution is top to bottom. A device file includes the common board makefile first, then overrides with `:=`. Variables the common file reads have to be set above that `include`.

### `Android.mk` and `Android.bp`

`readonly-final-product-vars` in `main.mk` runs before any `Android.mk`. Those files define modules. They are the wrong place for `PRODUCT_*` and `BOARD_*`.

The finder records the first `Android.mk` in each directory and stops there (`out/.module_paths/Android.mk.list`). Every such file in the tree is included, not only the current device. `all-makefiles-under` lists only the next directory level (`$(wildcard $(1)/*/Android.mk)`). A file deeper than that is included only when each directory above it calls `all-makefiles-under` again. Guard that include with `USES_DEVICE_<OEM>_<DEVICE>`, set from the board makefile, so other devices do not define their modules and so every product that includes this board file (a second kernel, a unified tree) still builds them. A guard on `TARGET_DEVICE` alone misses those other product names.

`Android.bp` is independent of this. Soong reads it, and a `soong_namespace` contributes packages only when it is listed in `PRODUCT_SOONG_NAMESPACES`. See `building-how-to`.

## Unified device trees

One build of one device tree supports several devices at once. Components that differ by hardware are chosen at runtime. There is still a single `PRODUCT_DEVICE` and a single `BoardConfig.mk`; lunch does not pick the variant.

The usual runtime split:

- The vendor init library (`vendor_load_properties()`, selected with `soong_config_set,libinit,vendor_init_lib`) reads a stable hardware id from sysfs, the cmdline, or the bootloader, and sets that variant's `ro.product.brand`, `ro.product.device`, `ro.product.model`, density, and fingerprint. Don't over-rely on it. It is built into the system image and is absent while a GSI is running.
- An init script or rc sets vendor properties from the same id (audio calibration, which HAL to start). Init rc can start a service when one of those properties matches.
- RROs set `android:requiredSystemPropertyName` and `android:requiredSystemPropertyValue`, so only the matching overlay applies. Shipping every variant's overlay in the one image is normal.
- `TARGET_OTA_ASSERT_DEVICE` lists every codename the package is allowed to install on.

A difference that changes the images (kernel, partition map, whether a partition exists) is a separate product: its own `PRODUCT_DEVICE` and its own `BoardConfig.mk`, in a directory of that name. Those products can live in the same git repository, include the shared board file, and inherit the same `device.mk`.

A family tree is the other way to share code. Each device has its own lunch target and board makefile, and inherits the common tree at build time. Use a family tree when the images must differ. Use a unified tree when one image can boot every variant.

## Markdown files in the device tree

### `AGENTS.md`

Agents read this before touching the repository. Record device-specific hacks, workarounds, and dos and don'ts here. Also say what the tree is, which docs to read first, and which facts belong in a common tree instead of this one.

Mention the agent skill series from the `agents` repository (`skills/`). Link shared guides. Do not paste them in.

### `README.md`

People read this. Keep it current:

- What the device is, and which variants this tree covers
- What works and what does not
- How to build, including extra repositories, patches, and tools
- How to install, including bootloader steps
- Warnings (legal, firmware, data loss) and known issues

Link shared docs here too.

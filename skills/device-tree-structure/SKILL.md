---
name: 
description:
---

# 

## How does the build system look up the device tree

## Typical device tree layouts

## Typical device tree makefile styles

This section only says about the style, do not take it as configuration reference.

Root `Android.bp`:

```
soong_namespace {
}
```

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

Product makefile:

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

## Places for typical definitions

- `BOARD_*` on board makefiles
- `PRODUCT_*` on device/product makefiles, never on board makefiles
- `TARGET_*` on board/device makefiles, depending on which has the relevant section, prefer board makefiles
- `include <makefile>` on board makefiles
- `$(call inherit-product, <device/product makefile>)` on device/product makefiles, never on board makefiles
- `$(call soong_config_set, ...)` depending on which has the relevant section

## Typical branching strategy

`lineage-24.0_test`

## Loading order of Makefiles in device tree

## About unified device trees

## Markdown files in the device tree

### AGENTS.md

### README.md

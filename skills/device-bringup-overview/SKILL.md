---
name: device-bringup-overview
description:
---

# Device bringup overview

## Things to know before bringing up the device on a given Android version

// TODO

whether if already have working android OS or not
FCM and target level
Kernel compatibility
Blobs compatibility, but that's relatively minor

## Before starting to work on the device

1. Backup personal data.

2. Learn how to recover the device from bad state for just in case.

3. Unlock its bootloader to allow loading custom OS.

4. Backup unique data of the device, such as the partitions which cannot be found from the public firmware package.

## The main bringup flow

1. Collect as much as possible of the device's useful information, while it's still running a properly working OS.

2. Collect related necessary components, check what already exists locally are relevant, and search on internet.

3. Get a similar device tree to use as base. If it does not exist or not feasible, create one repository from scratch.

4. Create the initial directory structure, and the basic files.

5. Fill in the very basic parts, such as: architecture, boot image, kernel, partitioning, product makefile, debugging tricks.

6. Include the components that are immediately helpful, such as shared configurations and SELinux policies for a SoC family.

7. Put minimal effort to boot the minimal Android OS, which is usually the recovery image.

8. Make basic features work, such as: basic display, input devices, serial port, USB, disk partition access.

9. Put minimal effort to boot the main Android OS.

10. Fix the things causing unexpected crashes, shutdowns and logspams.

11. Tidy up the temporary changes and hacks, remove the things that are proven to be unnecessary.

12. Make every hardware features work, prefer doing these one by one, from basic to fancy.

13. Make every device-specific software features work, such as: DeviceAsWebcam, external storage mounting, IMS.

14. Perform overall stability test.

15. Write SELinux policy rules and enforce SELinux.

16. Invite more people to test.

17. Do fine tunings, such as: display cutout, rounded corners.

18. Migrate to as many as possible OSS components, can consider also doing some reverse engineering on binaries.

## The flow for upgrading existing device tree to a higher Android version

1. Have the device tree put into higher Android version's worktree.

2. Build it with a debugging flavor, and resolve the build errors.

3. Test it on the device, collect any seen issues.

4. Fix the seen issues, and repeat from step 2, until all the issues are resolved.

## Recommended behaviors

- Add things into the appropriate places, keep everything organized properly.
- Base on latest working OS when appropriate.
- Commit every changes, even for temporary hacks (with "DNM" flag in this case).
- Consider testing the source-built components by replacing the ones in the already working Android OS. Note that binaries from newer Android version would not work on older Android versions, unless if it's linked statically.
- If the device belongs to a family whose the other devices shares the same SoC family, consider maintaining basic compatibility with the other devices in the same family in the source code.
- Initialize git when creating a new repository from scratch.
- Keep on migrating to OSS components, and common/generic/upstream components while keeping the functionality.
- Move onwards step by step, don't do multiple connected things or change too many variables altogether.
- Use control variable method to do testing and identify complicated issues.
- When some device-specific components would take too much of unnecessary effort to get to work (for example, binaries being too old that would require shimming to run), and it's confirmed to be technically possible to import from the other similar devices/SoCs, do that, instead of wasting time on the unnecessary effort.

## Components that usually cannot be used from other devices

- Battery charging related daemons
- Calibration related configuration or firmware files
- Camera stack, sometimes only the sensors related part
- DSP modules
- Fingerprint HAL, sometimes only the authentication part
- Gatekeeper/Keymaster HALs
- non-Android system partitions
- Sensors related
- SoC-related firmware files (these are signed with OEM key)
- Thermal configuration files

## Minimal bootable device tree

Configurations:
- A/B
- Architecture
- Board platform
- Boot image
- Boot parameters (Kernel cmdline, Bootconfig)
- Compatibility hacks for legacy kernels
- Dalvik heap size
- Filesystem
- Firmware loading
- Fstab (without userdata encryption enabled yet)
- Kernel (and modules loading)
- Page size (If the device uses page sizes other than 4K)
- Partitions
- Product makefile inherits
- Ramdisk
- Recovery
- Security patch level definition
- SELinux Permissive (when policies are not complete yet)
- Shipping API level
- Verified Boot
- VINTF manifest with `target-level` declaration
- `TARGET_USES_VULKAN` (If the device uses Vulkan renderer)

Components:
- A compatible kernel
- Audio HAL (Can use AOSP example HAL as fallback)
- Bluetooth HAL (Can use AOSP example HAL as fallback)
- Boot control HAL (If the device uses A/B partition scheme)
- Gatekeeper HAL (Can use AOSP example HAL as fallback)
- Graphics Allocator HAL
- Graphics Composer HAL
- Health HAL (Can use AOSP example HAL as fallback)
- Init and ueventd configuration files
- Keymaster/KeyMint HAL (Can use AOSP example HAL as fallback)
- Memtrack HAL (Can use AOSP example HAL as fallback) // TODO: really necessary? test it.
- OpenGL ES 2.0+
- Power HAL (Can use AOSP example HAL as fallback) // TODO: really necessary? test it.
- Vulkan (If the device uses Vulkan renderer)

Permissions (for `/vendor/etc/permissions`):
- One of the `*_core_hardware.xml`
- `android.hardware.wifi.prebuilt.xml`
- `android.software.credentials.xml`
- `android.software.midi.xml` // TODO: really necessary? test it.

Entries listed above must work if applicable;
invalid ones leads to boot failures.

Added components that crashes can also result in boot failures.

### Hardware component selection

`androidboot.hardware` boot parameter is a selector for:
- Fstab in ramdisk and partitions: `/fstab.<hardware>`
- Hardware init rc: `/vendor/etc/init/hw/init.<hardware>.rc`
- libhardware HAL module: `/vendor/lib/hw/<domain>.<hardware>.rc`

`ro.hardware.<domain>` is a selector for:
- libhardware HAL moduls: `/vendor/lib/hw/<domain>.<hardware>.rc`

Check out `GetFstabPath()` and `GetRecoveryFstabPath()`
on `system/fs/fs_mgr/libfstab/fstab.cpp`
for more details about fstab selection.

Check out `hardware/libhardware/hardware.c`
for more details about libhardware HAL module selection.

### Minimal init rc requirements

Including but usually not limited to:

```
on fs
    # Mount everything that does not require fsck
    mount_all --early

on late-fs
    # Mount RW partitions which need run fsck
    mount_all --late
```

Without `mount_all`, Android will not boot because it considers `/data` is not ready yet.
`mount_all` requires a fstab.

### Minimal kernel requirements

// TODO

## Using already working Android OS image as base for bringup

Compare its `odm` and `vendor` partition file list against the one from OSS build,
see what is missing in the OSS one, to know what to import initially.
Also take care of the file type (some entries could be symlink)
and the file attributes (for example, SELinux label on executables).

Handle files that have common path but usually contain vendor additions;
For example, `build.prop` and `etc/vintf/manifest.xml`.
These also have parts that overlaps with OSS build; check carefully.

Not all types of the findings should be imported as plain unmodified file;
Some types requires working at content level instead of filesystem level.

If you have access to the working Android OS's root shell,
run `ldd <ELF file>` to get the most accurate ELF dependency chain,
or inspect the other items.

OEM defined HAL interfaces are never used by AOSP.
Keep these only if there is known users of these.

SoC vendor defined HAL interfaces are usually used by their own system sided apps,
or the other services in `vendor` partition.

## Gathering needed board and product makefile configurations

// TODO

When unsure, look into the device trees of similar devices for examples.

## Enabling one type of hardware

// TODO

First of all, get the entire HAL stack to run, including its backends.

properties
vintf
overlay
permission

### For types of hardware unsupported by AOSP

Check whether if LineageOS's `hardware/lineage/interfaces`
contain a HAL or HAL interface that matches with the hardware.

If yes, make use of it.

If no, implement a new HAL interface, the HAL and the control app.

## Debugging tips during bringup

- Avoid suppressing dmesg lines printed by the userspace (kernel parameter `printk.devkmsg=on`)
- Build `userdebug` or `eng` flavor instead of `user` (important)
- Enlarge dmesg buffer (kernel parameter `log_buf_len=4M`)
- Enlarge logcat buffer (check `system/logging/logd/LogSize.cpp`)
- Framebuffer console or serial console
- Make ADB start early during boot
- Make the `drivers/power/reset` driver always perform warm reset, for ramoops to work properly
- Override the `console` service on `/system/etc/init/hw/init.rc` to start early, run as root user & group and in `u:r:su:s0` domain
- Ramoops region should be configured to a high memory address, if existing one does not work
- Relax limit on SELinux denial generation (check `system/logging/logd/logd.rc`)
- Temporary service that stores logs to a partition
- `CONFIG_PSTORE` in Linux kernel

## Making ADB start early during boot

The prerequisites:
- Disable ADB authentication (property `ro.adb.secure=0` and `ro.secure=0` on `/system/build.prop`, can also add a hack in `init`/`libinit` to do the override), because ADB authentication is not easy to be done before boot completes.
- Disable APEX compression via `OVERRIDE_PRODUCT_COMPRESSED_APEX := false`, because ADB daemon lives in an compressed APEX by default, and compressed APEX mounting cannot be done before `/data` is mounted as read-write.
- Have the boot parameter `androidboot.apex.early_adbd=true`.
- Init rc trigger based USB setup is used (property `sys.usb.configfs=1`), instead of USB Gadget HAL.
- Init rc trigger based USB setup does not start too late.

## Force enabling ADB on user flavor build

Don't intentionally build `user` flavor for debugging.

This is useful for testing components in an already working Android OS.

`user` flavor build normally cannot have `ro.adb.secure` and `ro.secure` properties overridden to `0` via `build.prop` edit.

The workaround is: Repack the boot image with debug boot image addons.

For how is debug boot image different to normal boot image, trace through `INSTALLED_FILES_FILE_DEBUG_RAMDISK` on `build/make/core/Makefile`.

## Device bringup checklist

Note: The list might not be complete, check the device's specifications for more accurate information.

Major:

- Accessories
- Audio (Internal audio input/output, Bluetooth audio, Media playback, Voice call)
- Battery (Charging, Monitoring, Fast charge, Charging while powered off)
- Biometrics authentication
- Bluetooth
- Boot control (A/B)
- Camera (Every camera sensors, Picture, Video)
- Display (Brightness, Colors, Density, Resolution, HBM mode, other display modes)
- External storage
- GNSS
- Graphics (3D acceleration, OpenGL ES, Vulkan)
- Input devices (Buttons, Touchscreen, Keyboard, Trackpad)
- IR
- LEDs (Flashlight, Indicator LED)
- Media codec
- NFC
- OTA updates
- Radio (SIM, Call, SMS, Data, IMS)
- Reverse charging
- Security (Hardware-backed)
- Sensors
- Stability
- Thermal
- USB (Device mode and Host mode, Display output)
- Userdata encryption
- Vibration (including effects)
- Wi-Fi (STA, AP, P2P, Multiple bands)

Minor:

- Display cutout
- FM Radio
- Performance tuning
- Rounded corners
- Screen casting

## Addressing SELinux denials while bringing up the device

// TODO

Get the paths labeled on the device first, then address denials.

Do not run unrelated things, to avoid getting unrelated denials.

Let the policies belong to its corresponding repository,
don't address denials of everything in one single place.

Recommended to use selogger.

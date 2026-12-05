---
name: device-bringup-overview
description:
---

# Device bringup overview

This skill focuses on the logic for Project Treble compliant devices.

People who are familiar with the pre-Project Treble era are welcome to improve this skill.

## Minimal hardware requirements

- CPU (32-bit ARM): `armv7-a-neon`
- CPU (x86): SSE 4.2 support
- RAM (with 64-bit userspace): 1.5 GiB to just boot, 2 GiB to run smoothly
- Disk partition: around 3 GiB

## Before starting to work on the device

1. Backup personal data.

2. Learn how to recover the device from a bad state, just in case.

3. Unlock its bootloader to allow loading a custom OS.

4. Backup unique data of the device, such as the partitions which cannot be found in the public firmware package.

## The main bringup flow

1. Collect as much useful information about the device as possible, while it's still running a properly working OS.

2. Collect related necessary components, check which locally available ones are relevant, and search on the internet.

3. Get a similar device tree that has reasonable quality to use as a base. If it does not exist or is not feasible, create one repository from scratch.

4. Create the initial directory structure, and the basic files.

5. Fill in the very basic parts, such as: architecture, boot image, kernel, partitioning, product makefile, debugging tricks.

6. Include the components that are immediately helpful, such as shared configurations and SELinux policies for a SoC family.

7. Put minimal effort into booting the minimal Android OS, which is usually the recovery image.

8. Make basic features work, such as: basic display, input devices, serial port, USB, disk partition access.

9. Put minimal effort into booting the main Android OS.

10. Fix the things causing unexpected crashes, shutdowns and log spam.

11. Tidy up the temporary changes and hacks, remove the things that have proven to be unnecessary.

12. Make every hardware feature work, prefer doing these one by one, from basic to fancy.

13. Make every device-specific software feature work, such as: DeviceAsWebcam, external storage mounting, IMS.

14. Perform overall stability testing.

15. Write SELinux policy rules and enforce SELinux.

16. Invite more people to test.

17. Do fine-tuning, such as: display cutout, rounded corners.

18. Migrate to as many OSS components as possible; also consider doing some reverse engineering on binaries.

## The flow for upgrading an existing device tree to a higher Android version

1. Put the device tree into a higher Android version's worktree.

2. Build it with a debugging flavor, and resolve the build errors.

3. Test it on the device, collect any seen issues.

4. Fix the seen issues, and repeat from step 2, until all the issues are resolved.

## OSS kernel bringup flow

1. Boot the prebuilt kernel from an already working Android OS to confirm what to expect.

2. Find the device's already working kernel source.

3. Rebuild the tested kernel from source, and test it, to confirm whether the building steps are correct, and know what was missed.

4. Find the best kernel tree to use as a base. Considerations include Android platform compatibility, code quality and driver similarity.

5. Add the device tree changes and other very basic changes (e.g. clk, regulator, machine setup) to the new kernel tree, and test it in the minimal Android OS (e.g. Android recovery mode).

6. Add the other hardware-related changes, and make all other hardware work. Ignore the parts of changes that are irrelevant to hardware.

## Things to know before bringing up the device

Two cases. The first reuses an existing Android OS or BSP. The second is a device that never ran Android, or a mainline-style kernel.

### If the device already has a working Android OS or BSP

Follow this part if you're willing to reuse components from the
already working Android OS, or an existing Android BSP.
We will call these components "vendor components" below.

In the case of a mainline-style kernel, open-source components exist as a replacement,
and the vendor components usually do not work properly on a mainline-style kernel.
This part won't be too relevant in such a case.

#### Where the BSP comes from

The already working Android OS on a device is usually the device's original OS from the device's vendor,
built from its corresponding BSP.

A BSP normally must contain the device trees, the kernel with its modules, the firmware files, the configuration files, the HALs, and some daemons.

The base BSP normally comes from the SoC vendor, which usually bundles with their own heavily-modded Android framework.
ODMs take the SoC's BSP to bring up the device, then OEMs take the device's BSP from the ODM for making customizations.

Independent ODMs generally don't care about best practices and code quality, they're used to making hacks all over the place, and sometimes resolve an issue in normally unimaginable places.

OEMs might not bother making too many edits in the BSP for their low-end series of devices.

OEMs which are not the top-tier ones also usually don't make too many edits in the BSP.

Most of the vendors usually do things in a similar way in the similar generations of the hardware.

#### What can be obtained and redistributed

The community usually can only get the kernel part of the final BSP source code, and sometimes even that is incomplete.
Therefore, the community usually has to take and reverse engineer from prebuilts.

A relatively small part of the SoC BSP might be made public by the SoC vendor.
To make use of these, some adaptations to replicate ODM/OEM defined behavior might be required.

Some OEMs include components from companies that like to do DMCA takedowns on public repositories on the internet
that contain their own components; famous companies of such are "Megvii Technology Ltd." and "SenseTime Group Ltd.".
Avoid redistributing such components publicly. If such components appear as ELF libraries, try making shim libraries that replace them.

#### How far a BSP branch can go

Each SoC generation (not referring to individual SoC models) is usually bound to its own
BSP branch with its own lifespan, and shares fewer commonalities with different BSP branches.

A SoC generation that has got major software updates (such as a major kernel version upgrade)
usually belongs to a new BSP branch with mixed components from the newer generations.

A BSP branch is usually launched with a specific major kernel version, and a specific VINTF target-level,
which persist forever in the same branch.
These define how many Android versions the BSP will handle in the future (without hacks).

Each Android version has a collection of FCM (framework compatibility matrix);
an FCM defines the requirements on the kernel and the HALs.

Each new Android version (could be a QPR instead of a major release sometimes) gets a new FCM with higher requirements,
usually also has the oldest FCM removed for deprecation,
together with removal of the corresponding support code in the framework.
From what we've observed, an FCM usually survives for 5 major Android versions.

FCM naming convention has been changed to be like `202404` in Android 14 QPR3.

Check out `system/libvintf/include/vintf/Level.h` for Android version to FCM matching.

The device's shipping API level also matters; it affects some compatibility behaviors in Android build system and framework.

#### Making vendor components fit

If the vendor components are too old for a new Android version, or if they are non-standard and hard to get to work with a standard AOSP framework, these are the workarounds which the community often does:
- Take components from other similar devices
- Migrate to an OSS alternative
- Hex-edit on the ELF files
- Load custom-made shim libraries into ELF files with the `patchelf` tool to keep them running or override some functions (LineageOS's `hardware/lineage/compat` has many commonly used shim libraries)
- Wrap an unsupported HAL interface into a still supported HAL interface (by implementing a new HAL service, may also rename the old HAL interface to avoid conflict in registration)

For the SoC-specific parts, it is usually fine to take from the other same SoC generation devices.
As ODMs/OEMs may make edits to these components, prefer taking from the same OEM over from another OEM.

#### HAL interfaces that AOSP does not call

OEM defined HAL interfaces are never used by AOSP.
It doesn't hurt to keep these, but they are useful only if there are known users of these.

SoC vendor defined HAL interfaces are usually used by their own system-side apps,
or the other services in the `vendor` partition.

If an unsupported interface is the only way to access a type of hardware, these are the common workarounds:
- Reverse engineer the service registering to that interface and make an OSS alternative of it. Check out LineageOS's `hardware/lineage/interfaces` repository first for an existing solution.
- Make a middleware service that translates that interface to a supported interface. Check out LineageOS's `hardware/<OEM>` repository first for an existing solution.
- Create your own client for that interface.

### If the device has never run Android or is running a mainline-style kernel

Some platforms might also offer an Android BSP, but a vendor selling a device with that platform
might ship with a non-Android OS. In such a case, "If the device already has a working Android OS or BSP" might be helpful.

Otherwise, we will have to rely on generic components and/or implement things freshly on our own.

For the case of a mainline-style kernel, the `me-cafebabe-aosp-mainline` organization on GitHub
aims at providing shared common device trees and generic components for every device attempting
to run Android on a mainline-style kernel, based on standard Linux behaviors and practices.
Its `android_device_mainline_common` repository contains documentation for bringing up devices on a mainline-style kernel.
Sync these repositories to the local AOSP worktree using its `local_manifests` repo.
The other instances of these repositories are downstream forks.
The instances in the LineageOS organization are maintained separately, and are also downstream forks originally.

## Using an already working Android OS image as a base for bringup

Compare its `odm` and `vendor` partition file list against the one from the OSS build,
see what is missing in the OSS one, to know what to import initially.
Also take care of the file type (some entries could be symlinks),
the mount status on the device (mountpoints may exist in these partitions),
and the file attributes (for example, SELinux label on executables).

Handle files that have a common path but usually contain vendor additions;
for example, `build.prop` and `etc/vintf/manifest.xml`.
These also have parts that overlap with the OSS build; check carefully.

Not all types of findings should be imported as plain unmodified files;
some types require working at content level instead of filesystem level.

If you have access to the working Android OS's root shell,
run `ldd <ELF file>` to get the most accurate ELF dependency chain
(`ldd` comes from `bionic/linker/ldd.sh`), or inspect the other items.

## Recommended behaviors

- Add things into the appropriate places, keep everything organized properly.
- Avoid making framework-side hacks for specific hardware if possible.
- Base on the latest working OS when appropriate.
- Commit every change, even for temporary hacks (with a "DNM" flag in this case).
- Consider testing the OSS components by replacing the ones in the already working Android OS. Note that binaries from a newer Android version would not work on older Android versions, unless they're linked statically.
- If the device belongs to a family whose other devices share the same SoC family, consider maintaining basic compatibility with the other devices in the same family in the source code.
- Initialize and use git when creating a new repository from scratch.
- Keep on migrating to OSS components, and common/generic/upstream components while keeping the functionality.
- Let a device tree be a standalone repository, never have it inside a monorepo.
- Move onwards step by step, don't do multiple connected things or change too many variables at once.
- Never write to or make use of any non-Android partition on the device (e.g. the bootloader) unless explicitly permitted to.
- Reserve some free space (with free inodes too) on at least the `vendor` partition, to allow temporary edits and quick testing. To do this, the filesystem must be EXT4, with `BOARD_EXT4_SHARE_DUP_BLOCKS` disabled.
- Save the special details about the device in the device's agent instructions, like the hacks and workarounds used, and what should be done and what shouldn't.
- Use the control variable method to do testing and identify complicated issues.
- When looking for a device tree to use as a base, firstly look into the LineageOS organization. You can search for their devices in a local clone of the LineageOS Wiki repository. If you cannot find an ideal one from LineageOS, then explore in this order: Device's own community > Family device tree on GitHub (i.e. `android_device_<oem>_<platform>-common`) > Dedicated device tree on GitHub (i.e. `android_device_<oem>_<device>`).
- When some device-specific components would take too much unnecessary effort to get to work (for example, binaries that are too old and would require shimming to run), and it's confirmed to be technically possible to import from other similar devices/SoCs, do that, instead of wasting time on the unnecessary effort.

## Components that usually cannot be used from other devices

- Battery charging related daemons
- Calibration related configuration or firmware files
- Camera stack, sometimes only the sensors related part
- DSP modules
- Fingerprint HAL, sometimes only the authentication part
- Gatekeeper/Keymaster HALs
- non-Android system partitions
- Sensors related
- SoC-related firmware files (these have strong verification and are usually signed with an OEM key)
- Thermal configuration files

## Minimal bootable device tree

These are learned from practice.

Configurations:
- A/B
- Architecture
- Board platform
- Boot image related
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
- Ramdisk related (compression)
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
- Memtrack HAL (Can use AOSP example HAL as fallback) // TODO: really necessary? try without it.
- OpenGL ES 2.0+ (Can specify to use ANGLE to translate from Vulkan)
- Power HAL (Can use AOSP example HAL as fallback) // TODO: really necessary? try without it.
- Vulkan (If the device uses Vulkan renderer)

Permissions (for `/vendor/etc/permissions`):
- One of the `*_core_hardware.xml`
- `android.hardware.wifi.prebuilt.xml`
- `android.software.credentials.xml`
- `android.software.midi.xml` // TODO: really necessary? try without it.

Entries listed above must work if applicable;
invalid ones lead to boot failures.

Some components listed above might look unnecessary,
but in fact the Android framework has a deep connection with these.

Added components that crash can also result in boot failures.

### Hardware component selection

`androidboot.hardware` boot parameter (read into `ro.hardware` property) is a selector for:
- Fstab in ramdisk and partitions: `fstab.<hardware>` in multiple search paths
- Hardware init rc: `/vendor/etc/init/hw/init.<hardware>.rc`
- libhardware HAL module: `/(odm|vendor)/lib(64)?/hw/<domain>.<hardware>.so`

`ro.hardware.<domain>` property is a selector for:
- libhardware HAL modules: `/(odm|vendor)/lib(64)?/hw/<domain>.<hardware>.so`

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
    # Mount RW partitions which need to run fsck
    mount_all --late
```

Without `mount_all`, Android will not boot because it considers `/data` is not ready yet.
`mount_all` requires a fstab.

### Minimal kernel requirements

First of all, the kernel must suit the device, of course.

The kernel must support features required by the targeted Android version,
some of these might be optional as decided by the device tree.

Check for kernel config requirements on `gki_defconfig` in GKI kernel source, or in subdirs of `kernel/configs`, or in the `android/configs` directory in kernel source (ultra legacy).

Check for kernel version requirements in subdirs of `kernel/configs`, though it's mainly used for VINTF checks (which can be disabled), as long as the needed features are ported to a kernel that's marked as deprecated it would still boot and work fine.

Check for kernel version lifetimes on `kernel/configs/kernel-lifetimes.xml`, though it's more about planning and doesn't really matter in fact.

#### About BPF

BPF support became mandatory in Android 12, which is the biggest obstacle for legacy kernels to boot.

`NetBpfLoad.cpp` does determine the BPF feature level mainly depending on the kernel version
(As a sidenote, it is also an indicator of the minimum supported kernel version lately).

Later, `NetBpfLoad.cpp` also checks for 32-bit and the device type.

If its check fails, the booting process gets aborted.

Just relaxing the checks is not enough; BPF program failures can lead to boot failures too.

The community has many attempts of backporting BPF from newer kernels to older kernels,
and dirty hacks in the framework to relax the BPF requirement.

The common Qualcomm kernel repositories in the LineageOS organization with prefix `android_kernel_qcom_`
are usually the best sources for getting BPF backports from.

Note that some people do an in-kernel hack that spoofs a fake kernel version for BPF related processes, in order to pass the kernel version checks.

The LineageOS common Qualcomm kernel repository name to kernel version map, for getting BPF backports:

| Qualcomm SoC | Kernel version | BPF level |
|--------------|----------------|-----------|
| msm8998 | 4.4  | 4.9  |
| sdm845  | 4.9  | N/A  |
| sm8150  | 4.14 | 4.19 (likely) |
| sm8250  | 4.19 | 5.15 |
| sm8350  | 5.4  | 5.10 (likely) |
| sm8450  | 5.10 | N/A  |
| sm8550  | 5.15 | N/A  |

## Gathering needed board and product makefile configurations

Basic board, device and product configurations are read from
`build/make/core/{board,product}_config.mk`,
`build/make/core/config.mk`,
and `build/make/core/soong_config.mk`.

The uncommon configuration entries are usually modules' build configurations;
look into the relevant module's build rules for details.

When unsure, look into the device trees of similar devices for examples.

## Enabling one type of supported hardware

First of all, get the entire HAL stack to run, including its backends.

A HAL stack usually has its own set of:
- Configuration files
- Executables
- Interfaces
- Init rc bits (commands, permissions, services)
- Libraries
- Properties

Then, configure for the Android platform side.

For non-critical types of hardware, we usually have to install
the corresponding permission XML from `frameworks/native/data/etc`,
to let Android know such hardware is available for use.

Some fancy types of hardware like fingerprint, which the framework
needs to know the specifications of, require making overlays for the entries
on XML files in `res/` in framework-related Android packages, such as
`config_biometric_sensors` and `config_intrusiveNotificationLed`.

## Debugging tips during bringup

- Avoid suppressing dmesg lines printed by the userspace (kernel parameter `printk.devkmsg=on`)
- Build `userdebug` or `eng` flavor instead of `user` (important)
- Enlarge dmesg buffer (kernel parameter `log_buf_len=4M`)
- Enlarge logcat buffer (check `system/logging/logd/LogSize.cpp`)
- Framebuffer console or serial console
- Make ADB start early during boot
- Make the `drivers/power/reset` driver always perform warm reset, for ramoops to work properly
- Override the `console` service on `/system/etc/init/hw/init.rc` to start early, run as root user & group and in `u:r:su:s0` domain
- Ramoops region should be configured to a high memory address, if the existing one does not work
- Relax limit on SELinux denial generation (check `system/logging/logd/logd.rc`)
- Temporary service that stores logs to a partition
- `CONFIG_PSTORE` in Linux kernel

## Making ADB start early during boot

The prerequisites:
- Disable ADB authentication (property `ro.adb.secure=0` and `ro.secure=0` on `/system/build.prop`, can also add a hack in `init`/`libinit` to do the override), because ADB authentication is not easy to do before boot completes.
- Disable APEX compression via `OVERRIDE_PRODUCT_COMPRESSED_APEX := false`, because ADB daemon lives in a compressed APEX by default, and compressed APEX mounting cannot be done before `/data` is mounted as read-write.
- Have the boot parameter `androidboot.apex.early_adbd=true`.
- Init rc trigger based USB setup is used (property `sys.usb.configfs=1`), instead of USB Gadget HAL.
- Init rc trigger based USB setup does not start too late.

## Debugging on user flavor build

Don't intentionally build `user` flavor for debugging.

This is useful for testing components in an already working Android OS.

`user` flavor build normally cannot have `ro.adb.secure` and `ro.secure` properties overridden to `0` via `build.prop` edit,
and cannot have SELinux turned to permissive mode via boot parameter.

The workaround is: Repack the boot image with debug boot image addons, and set SELinux state via `setenforce` command in root shell after boot.

To see how a debug boot image differs from a normal boot image, trace through `INSTALLED_FILES_FILE_DEBUG_RAMDISK` on `build/make/core/Makefile`.

## Device bringup checklist

Note: The list might be incomplete, check the device's specifications for more accurate information.

Major:

- Accessories
- Audio (Internal audio input/output, Bluetooth audio, Media playback, Voice call)
- Battery (Charging, Monitoring, Fast charge, Charging while powered off)
- Biometrics authentication
- Bluetooth
- Boot control (A/B)
- Camera (Every camera sensor, Picture, Video)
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

When addressing some denials, you will see the label is too broad (e.g. `u:r:device:s0`, `u:r:sysfs:s0`),
and referencing the broad label directly in policies often results in hitting neverallow denials.
This is because the names or paths need to be labeled with a narrower label first.

Avoid running unusual programs which produce unnecessary denials on the device while collecting denials.

Let the policies belong to their corresponding repository, don't address denials of everything in one single place.

The [selogger](https://github.com/me-cafebabe-aosp-mainline/android_tools_selogger) tool
can collect denials in the background on the device, which is useful for daily basis testing.
It also helps recognize and organize the denials in several ways.

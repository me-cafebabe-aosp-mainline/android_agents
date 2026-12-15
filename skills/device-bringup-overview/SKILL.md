---
name: device-bringup-overview
description: >-
  Guides Project Treble device bringup: main and upgrade flows, BSP reuse vs
  mainline-style kernels, OSS kernel bringup, minimal bootable device trees,
  hardware enablement, SELinux during bringup, debugging tips, isolating
  boot failures, and feature checklists. Use when bringing up or porting a
  device, upgrading a device tree to a newer Android version, enabling
  hardware or HALs, debugging early boot and vendor-component issues, or
  when a device does not boot.
---

# Device bringup overview

This skill focuses on bringup logic for Project Treble compliant devices.

People familiar with the pre-Project Treble era are welcome to improve it.

## Minimal hardware requirements

- CPU (32-bit ARM): `armv7-a-neon`
- CPU (x86): SSE 4.2 support
- RAM (with 64-bit userspace): 1.5 GiB to just boot, 2 GiB to run smoothly
- Disk partition: around 3 GiB

## Before starting to work on the device

1. Back up personal data.

2. Learn how to recover the device from a bad state, just in case.

3. Unlock the bootloader so a custom OS can load.

4. Back up device-unique data, such as partitions that are not in the public firmware package.

## While planning for device bringup

These should be considered before starting to do the actual work:

- Which community or team would you like to work with? If there is one, you may continue with their existing effort and follow their style.
- Would you like to submit the device port to a ROM and maintain it officially when ready? If so, you must comply with their rules from the start. See `community-lineageos` skill for LineageOS.

## The main bringup flow

1. Collect as much useful device information as possible while a working OS is still running.

2. Gather the necessary related components: check what is already available locally, then search the internet.

3. Start from a similar device tree of reasonable quality. If none exists or none is feasible, create a repository from scratch.

4. Create the initial directory structure and basic files.

5. Fill in the basics, such as: architecture, boot image, kernel, partitioning, product makefile, debugging tricks.

6. Pull in immediately useful shared pieces, such as SoC-family configurations and SELinux policies.

7. Put minimal effort into booting a minimal Android OS -- usually recovery.

8. Get basic features working, such as: display, input devices, serial port, USB, disk partition access.

9. Put minimal effort into booting the main Android OS.

10. Fix unexpected crashes, shutdowns, and log spam.

11. Clean up temporary changes and hacks; remove anything that turned out to be unnecessary.

12. Bring up each hardware feature one by one, from basic to fancy.

13. Bring up device-specific software features, such as DeviceAsWebcam, external storage mounting, and IMS.

14. Run overall stability testing.

15. Write SELinux policy rules and enforce SELinux.

16. Invite more people to test.

17. Do fine-tuning, such as display cutout and rounded corners.

18. Migrate to as many OSS components as possible; reverse-engineering binaries is fair game when it helps.

## The flow for upgrading an existing device tree to a higher Android version

1. Put the device tree into a worktree for the higher Android version.

2. Build with a debugging flavor and resolve build errors.

3. Test on the device and collect issues.

4. Fix those issues, then repeat from step 2 until everything is resolved.

## OSS kernel bringup flow

1. Boot the prebuilt kernel from a working Android OS so you know what to expect.

2. Find the device's already-working kernel source.

3. Rebuild that tested kernel from source and boot it, to confirm the build steps and catch anything missed.

4. Pick the best kernel tree as a base. Weigh Android platform compatibility, code quality, and driver similarity.

5. Add device tree changes and other basics (e.g. clk, regulator, machine setup) to the new tree, then test in a minimal Android OS (e.g. recovery).

6. Add the remaining hardware-related changes and get the rest of the hardware working. Skip changes that are irrelevant to hardware.

## Things to know before bringing up the device

Two cases. The first reuses an existing Android OS or BSP. The second is a device that never ran Android, or one running a mainline-style kernel.

### If the device already has a working Android OS or BSP

Follow this part if you want to reuse components from the already-working Android OS or an existing Android BSP.
Call those components "vendor components" below.

For a mainline-style kernel, open-source components usually replace them,
and vendor components usually do not work properly anyway.
This section is less relevant in that case.

#### Where the BSP comes from

The working Android OS on a device is usually the vendor's original OS, built from its BSP.

A BSP normally includes device trees, the kernel and its modules, firmware, configuration files, HALs, and some daemons.

The base BSP usually comes from the SoC vendor, often bundled with their heavily modded Android framework.
ODMs take the SoC BSP to bring up the device; OEMs then take the device BSP from the ODM and customize it.

Independent ODMs generally ignore best practices and code quality. They hack freely, and sometimes fix issues in unlikely places.

OEMs may not bother with many BSP edits on low-end lines.

Non-top-tier OEMs usually keep BSP edits light as well.

Within a given hardware generation, most vendors tend to do things the same way.

OEMs may not release code updates for a device after its initial release.
In that case, look for releases of similar devices that launched later.
Those may contain updates for the older device you want.

ODMs/OEMs generally do not bother modifying the core SoC components;
they mostly only care about differentiating the devices,
adding their own policies, and complying with regulations.

#### What can be obtained and redistributed

The community usually only gets the kernel portion of the final BSP source -- and even that can be incomplete.
So people often reverse-engineer from prebuilts instead.

A relatively small part of the SoC BSP may be published by the SoC vendor.
Using it may still require adaptations to match ODM/OEM-defined behavior.

Some OEMs ship components from companies that issue DMCA takedowns against public repos containing their code --
notably "Megvii Technology Ltd." and "SenseTime Group Ltd.".
Do not redistribute those components publicly. If they show up as ELF libraries, try shim libraries that replace them.
When the extractor refuses them, and when a private list may still name them, see `proprietary-files`.

#### How far a BSP branch can go

Each SoC generation (not each individual SoC model) usually has its own BSP branch and lifespan,
with limited commonality across branches.

A SoC generation that gets major software updates (such as a major kernel upgrade)
usually lands in a new BSP branch that mixes in components from newer generations.

A BSP branch typically launches with a fixed major kernel version and VINTF target-level,
and those stay for the life of the branch.
Together they define how many Android versions the BSP can support later without hacks.

Each Android version has a set of FCMs (framework compatibility matrices).
An FCM defines kernel and HAL requirements.

Each new Android version (sometimes a QPR rather than a major release) ships a new FCM with higher requirements,
often drops the oldest FCM, and removes the matching support code from the framework.
From what we've seen, an FCM usually lasts about 5 major Android versions.

FCM naming changed to the `202404`-style form in Android 14 QPR3.

See `system/libvintf/include/vintf/Level.h` for Android version <-> FCM mapping.

Shipping API level also matters; it affects compatibility behavior in the build system and framework.

#### Making vendor components fit

If vendor components are too old for a new Android version, or too non-standard to work cleanly with AOSP, common community workarounds are:
- Take components from similar devices
- Migrate to an OSS alternative
- Hex-edit the ELF files
- Switch to older Android platform libraries with `patchelf` when the binary needs symbols that newer Android versions removed. Check `prebuilts/vndk` and LineageOS's `hardware/lineage/compat/{libprotobuf,vndk}`.
- Inject custom shim libraries with `patchelf` to keep binaries running or to override functions (LineageOS's `hardware/lineage/compat` has many common shims). If an older Android platform library would fix it, do that instead.
- Wrap an unsupported HAL interface in a still-supported one (implement a new HAL service; optionally rename the old interface to avoid registration conflicts). Check LineageOS's `hardware/lineage/interfaces` first.

Make only the minimum required edits to proprietary binaries.

For SoC-specific parts, taking from other devices in the same SoC generation is usually fine.
Because ODMs/OEMs may patch those components, prefer the same OEM over a different one.

#### HAL interfaces that AOSP does not call

OEM-defined HAL interfaces are never used by AOSP.
Keeping them is harmless, but they only help if something actually uses them.

SoC-vendor-defined HAL interfaces are usually used by the vendor's system-side apps,
or by other services on the `vendor` partition.

If an unsupported interface is the only way to reach some hardware, common workarounds are:
- Reverse-engineer the service that registers on that interface and replace it with an OSS alternative. Check LineageOS's `hardware/lineage/interfaces` first.
- Write middleware that translates the interface into a supported one. Check LineageOS's `hardware/<OEM>` first.
- Write your own client for that interface.

### If the device has never run Android or is running a mainline-style kernel

Some platforms offer an Android BSP even when a vendor ships the device with a non-Android OS.
In that case, the "already has a working Android OS or BSP" section above may still help.

Otherwise, rely on generic components and/or implement what you need from scratch.

For mainline-style kernels, the `me-cafebabe-aosp-mainline` organization on GitHub
aims to provide shared common device trees and generic components for devices running Android
on a mainline-style kernel, following standard Linux practices.
Its `android_device_mainline_common` repository documents that bringup path.
Sync those repos into the local AOSP worktree with its `local_manifests` repo.
Other copies are downstream forks.
The LineageOS copies are maintained separately; they started as downstream forks too.

## Using an already working Android OS image as a base for bringup

Compare the working image's `odm` and `vendor` file lists with the OSS build's lists
to see what is missing from OSS and what to import first.
Also note file types (some entries are symlinks),
mount state on the device (these partitions may contain mountpoints),
and file attributes (for example, SELinux labels on executables).

Watch paths that are shared but often carry vendor additions --
for example `build.prop` and `etc/vintf/manifest.xml`.
Those also overlap with the OSS build; merge carefully.

Not every finding should land as an unmodified file;
some need content-level work rather than a straight filesystem copy.

Some components in the `system`, `system_ext`, and `product` partitions
are also necessary for some features to work,
notably Telephony, IMS, Power-off Alarm, and Wi-Fi Display.

If you have a root shell on the working Android OS,
run `ldd <ELF file>` for the most accurate ELF dependency chain
(`ldd` comes from `bionic/linker/ldd.sh`), or inspect other items.

## Do not write the bootloader or other non-Android partitions

Never write to or rely on non-Android partitions, such as the bootloader, unless that is explicitly allowed, or the working Android OS already does so in the same way.

## Guidelines to follow

- Put things in the right places and keep the tree organized.
- Avoid framework-side hacks for specific hardware when possible. If that is not possible, at least guard the hacks so they do not affect other users.
- Base on the latest working OS when that makes sense.
- Consider testing OSS components by swapping them into the working Android OS. Binaries from a newer Android version usually will not run on older ones unless linked statically.
- If the device is part of a family that shares an SoC family, try to keep basic source compatibility with the siblings.
- When a family tree already ships a component, keep that copy. Do not add a device-specific module, HAL, daemon, or blob of the same name until the common copy is shown not to work on this device.
- Initialize git when creating a new repository from scratch.
- Keep migrating to OSS and to common/generic/upstream components without losing functionality. If a component contains device-specific modifications and has an upstream, try the upstream version with those modifications applied on top.
- Keep each device tree as its own repository; never bury it in a monorepo.
- Move one step at a time -- avoid changing many connected variables at once.
- Leave free space (and free inodes) on at least `vendor` for quick edits and testing. The prerequisite is EXT4 with `BOARD_EXT4_SHARE_DUP_BLOCKS` disabled.
- Record device-specific important/special facts, hacks, workarounds, and dos and don'ts in the device's `AGENTS.md` (`device-tree-structure`).
- Use controlled-variable testing for messy issues.
- When looking for a base device tree, start with LineageOS. Search devices in a local LineageOS Wiki clone. If nothing ideal turns up there, try in this order: the device's own community > family tree on GitHub (`android_device_<oem>_<platform>-common`) > dedicated tree on GitHub (`android_device_<oem>_<device>`).
- When a specific piece is unclear, look at the commits that introduced the same kind of change on a mature tree for a similar device. The current files show the result. The commit shows what it replaced and why. Follow that logic for this device; do not copy the sibling's values as-is.
- If a device-specific component would take too much pointless work (for example an old binary that needs heavy shimming) and importing from a similar device/SoC is technically fine, import it instead.
- When removing or replacing a component, also clean up surrounding pieces that are now obsolete, such as configuration files and properties.
- Bringing up a device across multiple Android versions usually requires many behavioral changes. In that case, use a device tree that already targets the Android version you want as a base or as a reference. That saves a lot of effort.
- If a platform-wide component needs too many device-, driver-, or hardware-specific edits, consider forking it and placing the fork next to the original component or in the device tree.

## Components that usually cannot be used from other devices

- Battery charging daemons
- Calibration configs or firmware
- Camera stack (sometimes only the sensor-related parts)
- DSP modules
- Fingerprint HAL (sometimes only the authentication part)
- Gatekeeper/Keymaster HALs
- non-Android system partitions
- Sensors-related pieces
- SoC firmware (strong verification; usually OEM-signed)
- Thermal configuration files

## Minimal bootable device tree

These come from practice.

Configurations:
- A/B
- Architecture
- Board platform
- Boot image related
- Boot parameters (kernel cmdline, bootconfig)
- Compatibility hacks for legacy kernels
- Dalvik heap size
- Filesystem
- Firmware loading
- Fstab (userdata encryption still disabled)
- Kernel (and module loading)
- Page size (if not 4K)
- Partitions
- Product makefile inherits
- Ramdisk related (compression)
- Recovery
- Security patch level
- SELinux permissive (while policies are incomplete)
- Shipping API level
- Verified Boot
- VINTF manifest with `target-level`
- `TARGET_USES_VULKAN` (if using the Vulkan renderer)

Components:
- A compatible kernel
- Audio HAL (AOSP example HAL works as fallback)
- Bluetooth HAL (AOSP example HAL works as fallback)
- Boot control HAL (if A/B)
- Gatekeeper HAL (AOSP example HAL works as fallback)
- Graphics Allocator HAL
- Graphics Composer HAL
- Health HAL (AOSP example HAL works as fallback)
- Init and ueventd configuration files
- Keymaster/KeyMint HAL (AOSP example HAL works as fallback)
- Memtrack HAL (AOSP example HAL works as fallback) // TODO: really necessary? try without it.
- OpenGL ES 2.0+ (can use ANGLE to translate from Vulkan)
- Power HAL (AOSP example HAL works as fallback) // TODO: really necessary? try without it.
- Vulkan (if using the Vulkan renderer)

Permissions (for `/vendor/etc/permissions`):
- One of the `*_core_hardware.xml` files
- `android.hardware.wifi.prebuilt.xml`
- `android.software.credentials.xml`
- `android.software.midi.xml` // TODO: really necessary? try without it.

Applicable entries above must actually work;
invalid ones cause boot failures.

Some of these look optional,
but the framework is tightly tied to them.

Crashing added components can also block boot.

### Hardware component selection

`androidboot.hardware` (exposed as `ro.hardware`) selects:
- Fstab in ramdisk and partitions: `fstab.<hardware>` in several search paths
- Hardware init rc: `/vendor/etc/init/hw/init.<hardware>.rc`
- libhardware HAL module: `/(odm|vendor)/lib(64)?/hw/<domain>.<hardware>.so`

`ro.hardware.<domain>` selects:
- libhardware HAL modules: `/(odm|vendor)/lib(64)?/hw/<domain>.<hardware>.so`

See `GetFstabPath()` and `GetRecoveryFstabPath()`
in `system/fs/fs_mgr/libfstab/fstab.cpp`
for fstab selection details.

See `hardware/libhardware/hardware.c`
for libhardware HAL module selection.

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

Without `mount_all`, Android will not boot because it treats `/data` as not ready.
`mount_all` needs a fstab.

### Minimal kernel requirements

The kernel must fit the device, of course.

It must also support features required by the target Android version.
Each new Android version silently adds kernel requirements and drops support
for the oldest supported kernel in several components.
Some of those requirements are optional, depending on what the device tree selects.

Some custom ROMs relax newer kernel requirements for older kernels in their
framework, depending on how many hacks they are willing to carry.

Check kernel config requirements in `gki_defconfig` in the GKI kernel source, under `kernel/configs`, or in `android/configs` in the kernel tree (ultra legacy).

Check kernel version requirements under `kernel/configs`. Those mainly feed VINTF checks (which can be disabled). A deprecated kernel can still boot fine if the needed features are ported.

Check kernel version lifetimes in `kernel/configs/kernel-lifetimes.xml`. That is more for planning and usually does not matter in practice.

#### BPF is the biggest blocker for legacy kernels

BPF became mandatory in Android 12 -- the biggest blocker for legacy kernels.

`NetBpfLoad.cpp` mainly picks the BPF feature level from the kernel version
(and lately that also hints at the minimum supported kernel version).

It later also checks 32-bit and device type.

If those checks fail, boot aborts.

Relaxing the checks alone is not enough; failing BPF programs can also break boot.

The community has many BPF backports from newer kernels to older ones,
plus dirty framework hacks to loosen the requirement.

Some people also spoof the kernel version inside the kernel
so that BPF-related processes pass the version checks.

#### Kernel feature backports from LineageOS Qualcomm kernels

LineageOS common Qualcomm kernels often receive feature backports from newer
kernels, so they keep working on later LineageOS versions.
They are usually the best place to pull those backports from.

These repositories may contain only one branch, named for an older LineageOS
version (for example `lineage-20`). That name does not mean the branch
supports only that LineageOS version.

| Qualcomm SoC | Kernel version | BPF level | Last supported LineageOS version |
|--------------|----------------|-----------|----------------------------------|
| msm8998 | 4.4  | 4.9           | 22.2 |
| sdm845  | 4.9  | N/A           | 22.2 |
| sm8150  | 4.14 | 4.19 (likely) | 24.0 |
| sm8250  | 4.19 | 5.15          | 24.0 |
| sm8350  | 5.4  | 5.10 (likely) | 24.0 |
| sm8450  | 5.10 | N/A           | 24.0 |
| sm8550  | 5.15 | N/A           | 24.0 |

This table may be out of date.
For more accurate information, check the Qualcomm devices LineageOS currently
ships, and their kernel versions, on the LineageOS Wiki.

These kernel repositories follow the `android_kernel_qcom_<SoC>` naming scheme.

## Gathering needed board and product makefile configurations

Basic board, device, and product configs are read from
`build/make/core/{board,product}_config.mk`,
`build/make/core/config.mk`,
and `build/make/core/soong_config.mk`.

Less common entries are usually module build configs;
look at the module's build rules for details.

When an entry is unclear, look at the commits that added the same
kind of change on a mature tree for a similar device, and follow
that logic here.

## Enabling one type of supported hardware

First get the whole HAL stack running, including its hardware and software backends.

A HAL stack usually has its own:
- Configuration files
- Executables
- Interfaces
- Init rc bits (commands, permissions, services)
- Libraries
- Properties

Then configure the Android platform side.

For non-critical hardware, install the matching permission XML from `frameworks/native/data/etc`
so Android knows the hardware is available.

Fancier hardware like fingerprint often needs framework overlays for entries
in `res/` XML under framework-related packages -- for example
`config_biometric_sensors` and `config_intrusiveNotificationLed` --
so the framework knows the hardware's specifics.

Optical UDFPS hides the same split on every vendor: a vendor sensor
module, and a community illumination path that includes kernel nodes.
`udfps-bringup-on-xiaomi-sm7250` is the worked example. Read it for the
questions. Take the implementation from a mature sibling of the device
you have. The flags in that skill are the Xiaomi SM7250 chain.

## Stock paths belong to the vendor's own service

The vendor image often ships one piece of a feature. The ROM
reimplements the rest, including the kernel nodes. Stock init, stock
properties, and stock sysfs paths belong to the vendor's own service.

An init `chown` does not create a file, and it does not mean a program
opens that path. The node has to exist in the kernel this tree boots,
and some userspace program has to use it.

## Device trees often keep leftovers

Device trees accumulate entries the current tree does not use. A
makefile variable nothing reads, an overlay name the current framework
no longer reads, or a `chown` of a node this kernel does not create.
Find the reader, or the node, before treating the leftover as the
contract.

## Debugging tips during bringup

- Avoid suppressing userspace dmesg lines (`printk.devkmsg=on`)
- Build `userdebug` or `eng`, not `user` (important)
- Enlarge the dmesg buffer (`log_buf_len=4M`)
- Enlarge the logcat buffer (see `system/logging/logd/LogSize.cpp`)
- Use a framebuffer or serial console
- Start ADB early in boot
- Make `drivers/power/reset` always do a warm reset so ramoops works
- Override the `console` service in `/system/etc/init/hw/init.rc` to start early, as root, in `u:r:su:s0`
- Put the ramoops region at a high memory address if the existing one fails
- Relax SELinux denial generation limits (see `system/logging/logd/logd.rc`)
- Add a temporary service that stores logs on a partition
- Enable `CONFIG_PSTORE` in the kernel and configure it (`console` buffer for dmesg, `pmsg` buffer for logcat).

## Making ADB start early during boot

Prerequisites:
- Disable ADB authentication (`ro.adb.secure=0` and `ro.secure=0` in `/system/build.prop`, or override them from `init`/`libinit`) -- auth is hard to complete before boot finishes.
- Disable APEX compression with `OVERRIDE_PRODUCT_COMPRESSED_APEX := false` -- adbd lives in a compressed APEX by default, and compressed APEX mounting needs `/data` mounted read-write.
- Set boot parameter `androidboot.apex.early_adbd=true`.
- Use init-rc USB setup (`sys.usb.configfs=1`), not the USB Gadget HAL.
- Make sure that USB setup does not start too late.

## Debugging on user flavor build

Don't intentionally build `user` for debugging.

This section is for testing components inside an already-working Android OS.

A `user` build normally cannot force `ro.adb.secure` / `ro.secure` to `0` via `build.prop`,
and cannot flip SELinux to permissive via boot parameter.

Workaround: repack the boot image with debug boot-image addons, then `setenforce` from a root shell after boot.

To see how a debug boot image differs from a normal one, follow `INSTALLED_FILES_FILE_DEBUG_RAMDISK` in `build/make/core/Makefile`.

## Troubleshooting boot issues

- Check whether charger mode boots. If it does, userspace was entered, system partitions were mounted, and second-stage init was run.
- Follow the "Debugging tips during bringup" section above to collect logs, and inspect them carefully.
- Replace layers with known-working images until it boots further, in this order: the kernel and its modules (`*_dlkm` partitions, or `/lib/modules` on `vendor`); then `odm` and `vendor`; then `system`, `system_ext`, and `product` (a GSI is fine for those).
- Set SELinux to permissive on boot.

## Device bringup checklist

Note: this list may be incomplete -- check the device's specs for what actually applies.

Major:

- Accessories
- Audio (internal I/O, Bluetooth audio, media playback, voice call)
- Battery (charging, monitoring, fast charge, charge while powered off)
- Biometrics authentication
- Bluetooth
- Boot control (A/B)
- Camera (every sensor, picture, video)
- Display (brightness, colors, density, resolution, HBM, other modes)
- External storage
- GNSS
- Graphics (3D acceleration, OpenGL ES, Vulkan)
- Input devices (buttons, touchscreen, keyboard, trackpad)
- IR
- LEDs (flashlight, indicator)
- Media codec
- NFC
- OTA updates
- Radio (SIM, call, SMS, data, VoLTE/VoNR, IMS, Video telephony)
- Reverse charging
- Security (hardware-backed)
- Sensors
- Stability
- Thermal
- USB (device and host mode, display output)
- Userdata encryption
- Vibration (including effects)
- Wi-Fi (STA, AP, P2P, multiple bands)

Minor:

- Display cutout
- FM radio
- Performance tuning
- Rounded corners
- Screen casting

## Addressing SELinux denials while bringing up the device

A denial is often a missing label or a bug. Allowing a fallback type
(`device`, `sysfs`, `vendor_file`, `default_prop`) grants every object
of that type, and those allows hit neverallows.
Label the name or the path with a narrower type first.

A Treble neverallow stays a note.
Vendor policy cannot name a private platform domain, and it cannot
grant a core domain an access the platform neverallow forbids.

logd sets the kernel audit rate from `persist.logd.audit.rate` when
boot completes. The default is 5 per second. Denials past that rate
never reach logd. The kernel log and the pstore console keep what
still fits there. `selogger dump` reads those, so a collector that
starts later still sees them. Vendor policy cannot set that property.

Pushing the built policy is in `testing-how-to` skill.

Avoid unusual programs while collecting. They add noise.
The adb shell is one of those, and its denials are not product policy.

Keep policies in the repository they belong to; don't dump every denial fix in one place.

[selogger](https://github.com/me-cafebabe-aosp-mainline/android_tools_selogger)
collects denials in the background during daily testing and sorts them.

## LineageOS device bringup tools

In `lineage/scripts`:

- `best-caf-kernel`: Find the best match for CAF kernels
- `collect-kernel-module-deps`: Collect kernel module dependency chain
- `config-fs-gen`: Reverse engineer `config.fs` configuration
- `motorola`: Tools specific to Motorola devices
- `pixel`: Tools specific to Google Pixel devices

In `lineage/scripts/dev`:
- `beautify_rro.py`
- `commonize_rro.py`
- `decompile_cil.py`
- `extract_aconfig.py`
- `generate_package_map.py`
- `generate_rro.py`
- `match_manifest_tarball.py`
- `print_packages_rro.py`
- `sf_offsets_to_props.py`
- `update_certificates.py`

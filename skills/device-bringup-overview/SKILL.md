---
name: device-bringup-overwiew
description:
---

# Device bringup overview

## The main flow

1. Collect as much as possible of the device's useful information, while it's still running a properly working OS.

2. Collect related necessary components, check what already exists locally are relevant, and search on internet.

3. Get a similar device tree to use as base. If it does not exist or not feasible, create one repository from scratch.

4. Create the initial directory structure, and the basic files.

5. Fill in the very basic parts, such as: architecture, boot image, kernel, partitioning, product makefile, debugging tricks.

6. Put minimal effort to boot the minimal OS, which is usually the recovery image.

7. Make basic features work, such as: basic display, input devices, serial port, USB, disk partition access.

8. Put minimal effort to boot the main OS.

9. Tidy up.

10. Fix the things causing unexpected crashes, shutdowns and logspams.

11. Make every hardware features work, prefer doing these one by one, from basic to fancy.

12. Make every device-specific software features work, such as: DeviceAsWebcam, external storage mounting, IMS.

13. Perform overall stability test.

14. Write SELinux policy rules and enforce SELinux.

15. Invite more people to test.

16. Do fine tunings, such as: display cutout, rounded corners.

17. Cleanup apparently unnecessary components.

18. Migrate to as many as possible OSS components, can consider also doing some reverse enginnering on binaries.

## Recommended behaviors

- Consider testing the source-built components by replacing the ones in the already working OS.
- Move onwards step by step, don't do multiple things or change too many variables altogether.
- Use control variable method to do testing and identify issues.

## Common practices in custom ROM community

(WIP)

- Look what does the professional developers do

## Minimal bootable device tree

(WIP)

- SELinux Permissive

## Debugging tips during early bringup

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
- Disable ADB authentication, because ADB authentication cannot be done before boot completes.
- Disable APEX compression via `OVERRIDE_PRODUCT_COMPRESSED_APEX := false`, because ADB daemon lives in an compressed APEX by default, and compressed APEX mounting cannot be done before `/data` is mounted as read-write.
- Have the boot parameter `androidboot.apex.early_adbd=true`.
- Init rc trigger based USB setup is used (property `sys.usb.configfs=1`), instead of USB Gadget HAL.
- Init rc trigger based USB setup does not start too late.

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

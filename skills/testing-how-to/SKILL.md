---
name: testing-how-to
description:
---

# Testing how-to

## Advanced logcat command usage

Run `logcat --help` for its available parameters.

These include:
- Changing output style
- Reading other logcat buffers (e.g. `kernel`, `radio`, `crash`)
- Resizing logcat buffer

## Building and only the affected modules

From `hmm` command's output:

```
- m:          Makes from the top of the tree.
- mm:         Builds and installs all of the modules in the current directory, and their
              dependencies.
- mmm:        Builds and installs all of the modules in the supplied directories, and their
              dependencies.
              To limit the modules being built use the syntax: mmm dir/:target1,target2.
```

Build only the affected modules using one of these commands.

## Pushing files to the device

Use `adb push` command, to push files from, for example, the build output.

Before doing that, make sure:
- `adbd` is running as root (do `adb root`)
- The target partition is mounted as read-write
- The affected services are stopped

## Stopping and starting Android services

Referring to the services with its executable, defined on init rc files.

- To stop services: `stop [service ...]`
- To start services: `start [service ...]`

If `stop` or `start` was ran without any parameter specified,
then it stops/starts the main Android framework services, including:

- `audioserver`
- `netd`
- `surfaceflinger`
- `zygote`

## Installing an APEX package

APEX package build output is at `out/target/product/<device>/<partition>/apex`.

Use command `adb install <apex package>` to install an APEX package, it usually require a reboot to take effect.

If the APEX supports rebootless update, add `--non-staged` parameter so that the running APEX container is refreshed immediately.

## Mounting partitions as read-write

### Using adb remount

`adb remount` is basically an alias to `adb shell remount`, which executes `remount` command in the target device's shell.

It is useful for devices with dynamic partitions and read-only filesystem; it sets up read-write overlayfs on these partitions.

Use the command `fastboot delete-logical-partition scratch` to remove the overlay.

### Using mount command

`mount -o remount,rw,discard /vendor`

### When in recovery mode

Toggle `Mount/unmount system` from advanced menu first,
it sets up device-mapper block devices (if needed) and mounts `system` partition to `/mnt/system` as read-only.

Read `/etc/recovery.fstab` to be aware of the partitions.
If the partition is marked as `logical`, mount the partition from `/dev/block/mapper`.
Otherwise, follow the mount source path from the fstab to mount the partition.

Be careful about file permissions and SELinux labels when adding or replacing files in partitions in recovery mode;
recovery mode does not follow the partition's proper defaults by default. You might need to set these manually.

## Testing in libvirt QEMU virtual machine

It's more convenient than real device testing, because an AI agent have full control over the hardware and the boot process.

It's also definitely safer than testing on real devices; since everything are just data, and snapshot feature exists.

Select one of these QEMU-compatible device trees (from https://github.com/me-cafebabe-aosp-mainline):
- `virtio_arm64`
- `virtio_arm64only`
- `virtio_x86_64`

Build it using any of these PHONY targets:
- `espimage-install`
- `isoimage-install`

Setup a libvirt QEMU VM with:
- A compatible CPU model (ARM v8.0 or x86_64 with SSE 4.2)
- At least 2.0 GiB of RAM, with shared memory enabled
- `virtio-gpu` for video card, with or without 3D acceleration
- First VirtIO disk with 13 GiB space for system
- Second VirtIO disk with at least 2 GiB space for userdata
- The installation media attached to the corresponding type of storage
- Wanted input devices (at least keyboard)
- AC97/ICH9/USB sound card (optional)
- VirtIO NIC (optional)
- VirtIO VSOCK (optional, for ADB)
- Serial/VirtIO console (optional, for early logs or shell console, configurable on boot menu)

Boot from the installation media, the VM enters the recovery mode from it,
then perform Android's factory reset, and flash the OTA package from the installation media,
the VM is ready for use.

To connect to the VM's adb, go to the VM's GRUB boot menu,
navigate to `Settings` -> `Insecure ADB`, choose `Enable insecure ADB`,
go back to main menu, boot into Android, connect via `adb connect vsock:<Guest CID>:5555`.

## Notes

- Be aware of what will the test affect, and what changes are acceptable on the test platform.
- If the change might affect other users' use-cases, try to replicate the minimal needed environment for it, and test it, if feasible.

---
name: testing-how-to
description:
---

# Testing how-to

## Advanced logcat usage

Run `logcat --help` to see its parameters.

These include:
- Changing the output style
- Reading other logcat buffers (e.g. `kernel`, `radio`, `crash`)
- Resizing the logcat buffer

## Building only the affected modules

From the output of `hmm`:

```
- m:          Makes from the top of the tree.
- mm:         Builds and installs all of the modules in the current directory, and their
              dependencies.
- mmm:        Builds and installs all of the modules in the supplied directories, and their
              dependencies.
              To limit the modules being built use the syntax: mmm dir/:target1,target2.
```

Build only the affected modules with one of these commands.

## Pushing files to the device

Use `adb push` to copy files onto the device, for example from the build output.

Before doing that, make sure:
- `adbd` is running as root (run `adb root`)
- The target partition is mounted read-write
- The affected services are stopped

## Stopping and starting Android services

Refer to each service by the name defined in its init rc file, usually the executable.

- To stop services: `stop [service ...]`
- To start services: `start [service ...]`

If `stop` or `start` is run with no arguments, it stops or starts the main Android framework services, including:

- `audioserver`
- `netd`
- `surfaceflinger`
- `zygote`

## Installing an APEX package

Built APEX packages are at `out/target/product/<device>/<partition>/apex`.

Install one with `adb install <apex package>`. It usually requires a reboot to take effect.

If the APEX supports a rebootless update, pass `--non-staged` so the running APEX container is refreshed immediately.

## Mounting partitions read-write

### Using adb remount

`adb remount` is basically an alias for `adb shell remount`, which runs the `remount` command in the device shell.

It is useful on devices with dynamic partitions and a read-only filesystem: it sets up a read-write overlayfs on those partitions.

Remove the overlay with `fastboot delete-logical-partition scratch`.

### Using the mount command

For example, `mount -o remount,rw,discard /vendor`.

### In recovery

In the Advanced menu, toggle `Mount/unmount system` first.
That sets up device-mapper block devices when needed, and mounts the `system` partition at `/mnt/system` read-only.

Read `/etc/recovery.fstab` to see the partitions.
If a partition is marked `logical`, mount it from `/dev/block/mapper`.
Otherwise, mount it from the source path in the fstab.

When adding or replacing files on a partition from recovery, set file permissions and SELinux labels yourself.
Recovery does not apply the partition's normal defaults.

## Testing in a libvirt QEMU virtual machine

This is more convenient than testing on a real device, because an AI agent has full control over the hardware and the boot process.

It is also safer, because the machine is just data and snapshots exist.

Select one of these QEMU-compatible device trees (from https://github.com/me-cafebabe-aosp-mainline):
- `virtio_arm64`
- `virtio_arm64only`
- `virtio_x86_64`

Build it with one of these PHONY targets:
- `espimage-install`
- `isoimage-install`

Set up a libvirt QEMU VM with:
- A compatible CPU model (ARM v8.0, or x86_64 with SSE 4.2)
- At least 2.0 GiB of RAM, with shared memory enabled
- `virtio-gpu` as the video card, with or without 3D acceleration
- First VirtIO disk: 13 GiB for the system
- Second VirtIO disk: at least 2 GiB for userdata
- The installation media attached to the matching storage type
- The input devices you want (at least a keyboard)
- An AC97, ICH9, or USB sound card (optional)
- A VirtIO NIC (optional)
- VirtIO VSOCK (optional, for ADB)
- A serial or VirtIO console (optional, for early logs or a shell; configurable from the boot menu)

Boot from the installation media. The VM enters recovery from it.
Run Android's factory reset, then flash the OTA package from the installation media.
The VM is then ready to use.

To reach the VM over adb, open its GRUB boot menu, go to `Settings` -> `Insecure ADB`, and choose `Enable insecure ADB`.
Return to the main menu, boot Android, and connect with `adb connect vsock:<Guest CID>:5555`.

## Notes

- Be aware of what the test will affect, and which changes are acceptable on the test platform.
- If the change might affect other users' use cases, replicate the minimal environment needed and test it, when that is feasible.

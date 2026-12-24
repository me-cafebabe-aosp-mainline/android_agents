---
name: testing-how-to
description: >-
  Deploy a change onto a running Android device or a libvirt QEMU virtual
  machine and check it there. Covers logcat buffers and output style,
  building only the modules under test, adb push, init stop and start,
  APEX install, read-write remounts, temporary tmpfs and overlay mounts,
  serving a USB adb device from a host adb server on the network
  (adb -a), flashing a VM with fastboot over IPv4, repacking a boot
  image to edit boot parameters, and the androidboot.boot_timeout boot
  monitor. Use when testing on a device or VM,
  reading logcat, pushing a file with adb, remounting a partition,
  installing an APEX, restarting an init service, trying a file from
  tmpfs, connecting adb over vsock, starting adb with -a, reaching a USB
  device through adb -H, flashing the VM with fastboot, changing SELinux
  mode temporarily, reading or setting properties, testing a boot
  parameter without rebuilding or flashing, debugging a hung boot,
  or when the user runs /testing-how-to.
---

# Testing how-to

This skill expects the test platform to be running a debugging build flavor, with adbd running as root.

## Do not change the test device beyond the test

- Be aware of what the test will affect, and which changes are acceptable on the test platform. Do not make any others.
- If the change might affect other users' use cases, replicate the minimal environment needed and test it, when that is feasible.

## Serving a USB adb device over the network

The adb server that owns a USB device listens on localhost port 5037 by default, so other machines cannot see that device.

Start the server so it listens on every interface:

```bash
adb kill-server
adb -a start-server
```

Remote clients then talk to that server instead of starting their own:

```bash
adb -H <host-ip> devices
```

The USB cable stays connected. This is a host proxy, not `adb tcpip`, which restarts adbd on the device and needs a reachable device address.

Without `-a`, a later `start-server` binds localhost again. Anyone who can reach the listening port can run adb against the attached devices.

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

When there are too many affected modules, consider building the full partition image containing these affected modules instead.

## Pushing files to the device

Use `adb push` to copy files onto the device, for example from the build output.

Before doing that, make sure:
- The target partition is mounted read-write
- The affected services are stopped

The SELinux labels of pushed files follow the running SELinux policy by default.

## Stopping and starting Android services

Refer to each service by the name defined in its init rc file.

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

### Using the mount command

For example, `mount -o remount,rw,discard /vendor`.

This requires a filesystem that can be mounted read-write.
If it cannot, use one of the other methods.

Prefer this over `adb remount` if this works, when the changes to be made should be persistent.

### Using adb remount

`adb remount` is basically an alias for `adb shell remount`, which runs the `remount` command in the device shell.

It is useful on devices with dynamic partitions and a read-only filesystem: it sets up a read-write overlayfs on those partitions.

Remove the overlay with `fastboot delete-logical-partition scratch` in fastbootd mode.

### In recovery

In the Advanced menu, toggle `Mount/unmount system` first.
That sets up device-mapper block devices when needed, and mounts the `system` partition at `/mnt/system` read-only.

Read `/etc/recovery.fstab` to see the partitions.
If a partition is marked `logical`, mount it from `/dev/block/mapper`.
Otherwise, mount it from the source path in the fstab.

When adding or replacing files on a partition from recovery, set file permissions and SELinux labels yourself.
Recovery does not apply the partition's normal defaults.

## Pushing SELinux policy

Build the policy first:

```bash
m selinux_policy
```

Every Android partition has its own `etc/selinux` in the product out.
Find them by globbing `*/etc/selinux` and `*/*/etc/selinux` there.
The path relative to the product out is the path on the device.
Scratch directories from the build match `*/etc/selinux` too. They are not partitions.

Push each directory onto that same path.
Reboot. Init loads the policy from those files at boot.

A file copied onto the partition is labeled from the policy that is loaded now,
not from `file_contexts` that is not loaded yet.
When the new file should have a label from those `file_contexts`,
push the new file after the new policy is loaded and run `restorecon` if necessary,
or set it with `chcon` before the new policy is loaded.

When the set of policy files changes, the build rules change with that set.
`m selinux_policy` picks up a new `.te` or a newly added `BOARD_*_SEPOLICY_DIRS` entry.
A ninja file generated before that list changed does not contain the new files.

## Miscellaneous ways to test new files temporarily

- Run all of the tests in a tmpfs mount, and avoid relying on partition mounts.
- Make your own overlayfs mount.
- Push files or directories into a tmpfs mount, then bind-mount it over the destination.

Android's default tmpfs mounts are mounted with `noexec`.

## Changing SELinux mode temporarily

Use `setenforce` command:

```
usage: setenforce [enforcing|permissive|1|0]

Sets whether SELinux is enforcing (1) or permissive (0).
```

## Reading and setting properties

To read properties:
- `getprop` for all properties
- `getprop <property>` for specified property
- `getprop` with `-Z` to read the assigned SELinux label instead of property value

To set properties temporarily: `setprop <property> <value>`.

To set properties on `build.prop` files: Remount the backing partition as read-write, and edit the file.

## Testing boot parameter changes without rebuilding or flashing

Boot parameters are baked into the boot images at build time from board variables such as
`BOARD_KERNEL_CMDLINE` and `BOARD_BOOTCONFIG`; the bootloader only appends its own,
such as the slot suffix and the verified boot state.
Editing those build variables costs an image rebuild.
To try a parameter change once, edit the built image instead,
and boot it from RAM without flashing it.

`fastboot boot <boot.img>` downloads the image and boots it directly,
writing nothing to any partition.
The next regular reboot is back to the flashed content, so an experiment needs no restore step.
It needs an unlocked bootloader: a patched or repacked image no longer matches its AVB hash,
which only an unlocked bootloader tolerates.

When only the kernel command line of boot.img changes, skip the repack and override it at boot time:

```bash
fastboot boot boot.img --cmdline="<original command line> <new parameter>"
```

`--cmdline` replaces the whole command line field in the boot image header in memory,
so the original parameters must be included as well; `unpack_bootimg` prints them.
The override fails when it does not fit the field, 512 bytes on header v2 and 1536 on v3 and up,
and on header v2 it leaves the tail of a longer original command line untouched in the extra field.

To edit any other boot parameter, repack with `unpack_bootimg`
and `mkbootimg` from `system/tools/mkbootimg`, which the build also installs under
`out/host/linux-x86/bin/`:

```bash
unpack_bootimg --boot_img boot.img --out boot --format=mkbootimg
```

The output is the mkbootimg argument list that reconstructs the image.
Edit the arguments, for example `--cmdline`, then run them with an output file added:

```bash
mkbootimg <edited arguments> --output boot-repacked.img
fastboot boot boot-repacked.img
```

On GKI devices the parameters are split across images: boot.img holds the GKI command line,
while vendor_boot.img holds the vendor command line and the bootconfig.
`fastboot boot` and `--cmdline` only reach boot.img. Init imports `androidboot.*`
parameters from both the kernel command line and the bootconfig into `ro.boot.*`
properties, so injecting a new `androidboot.`
parameter through the boot.img command line still works on a bootconfig device.
When the same key comes from several sources, the first one set wins, in the order: device tree,
bootconfig, kernel command line.

## Making a hung boot panic with androidboot.boot_timeout

A lockup early in boot leaves the device stuck with no new logs,
before RescueParty's bootloop detection can act.
The boot parameter `androidboot.boot_timeout=<seconds>`,
which init exposes as the `ro.boot.boot_timeout` property,
makes second-stage init run a boot monitor that turns such a hang into a kernel panic.
It is implemented in `SecondStageBootMonitor()` in `system/core/init/init.cpp`.

The monitor:

- Runs only on debuggable builds, where `ro.debuggable` is true.
- Waits for `sys.boot_completed` to become `1`. The deadline is the given number of seconds after
  kernel boot, not after init started, so a value lower than the time a normal boot needs panics
  even a working boot.
- On timeout, waits 200 ms for logs to flush, then triggers a kernel panic by writing `c` to
  `/proc/sysrq-trigger`.
- Skips recovery boots, where `sys.boot_completed` is never set.

The panic makes the hang debuggable: the kernel log around it lands in pstore/ramoops when the
device has it, readable from `/sys/fs/pstore/` after a reboot,
and the device reboots by itself when the kernel panic timeout is set,
such as through the `panic=` boot parameter.
Inject the parameter through the boot image as described above; upstream tries values like 30
and 180 seconds, and some bootloaders accept appending it without touching the image,
for example Pixel's `fastboot oem cmdline set androidboot.boot_timeout=30`.

Where the panic reboot lands is decided by the device kernel's reset driver under
`drivers/power/reset`, not by init.
A panic notifier there marks the reboot as caused by a panic,
and the restart handler programs the reboot target that the bootloader reads.
Devices launched with Android generally support configuring that target in the driver,
where it is normally hardcoded.
Stock Qualcomm `msm-poweroff.c`, for example, sends panic reboots to download mode (EDL). When
debugging a boot hang, adjust the panic target so the device lands where it can be inspected,
such as recovery or the bootloader, instead of EDL or looping back into the same broken boot.

When the panic target is a normal reboot, each panic consumes one unsuccessful boot attempt in the
bootloader's A/B retry logic: repeated timeouts can exhaust the slot retry count and switch slots.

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
- Serial or VirtIO consoles (optional, for early logs or a shell; configurable from the boot menu)

Boot from the installation media. The VM enters recovery from it.
Run Android's factory reset, then flash the OTA package from the installation media.
Finally, shut down the VM and remove the installation media. The VM is then ready to use.

The VM's GRUB boot menu has 10 seconds of timeout by default.
Its `Settings` sub-menu has options which are useful for debugging.

To reach the VM over adb, open its GRUB boot menu, go to `Settings` -> `Insecure ADB`, and choose `Enable insecure ADB`.
Return to the main menu, boot Android, and connect with `adb connect vsock:<Guest CID>:5555`.

To flash the VM's partitions over fastboot, enter fastbootd from recovery,
read the IPv4 address printed at the top of the screen,
and run `fastboot` with `-s tcp:<IPv4 address>`.

---
name: udfps-bringup-on-xiaomi-sm7250
description: >-
  Optical under-display fingerprint (FOD, UDFPS). Xiaomi SM7250 / lito is
  the worked example: vendor fingerprint.*.so, community illumination,
  SystemUI pixel pitch, SurfaceFlinger z-order, display FOD_ZPOS, and
  kernel fod_ui. Use when enabling or debugging UDFPS, FOD, fingerprint
  enrollment, fod_ui, or pixel_pitch on any device. On another device,
  read this for the questions and take the implementation from a mature
  sibling of that device.
---

# UDFPS bringup on Xiaomi SM7250

The flags, paths, and commands below are the Xiaomi SM7250 (lito)
chain, for trees that share `sm7250-common` and the Xiaomi AIDL
fingerprint HAL.

## Another device reads this for the questions

On another device, read this section, then close the rest. Take the
implementation from a mature sibling of that device: the commit that
introduced the same kind of change. The current files of that sibling
show the result. The values below are the Xiaomi SM7250 chain.

The questions that stay the same:

- Which file is the vendor sensor module, and which pieces the
  community reimplemented, including the kernel nodes.
- Stock init and sysfs belong to the vendor's own service.
- The framework circle and the icon size are per panel. SystemUI
  `pixel_pitch` is the AOSP overlay rule for any device that draws
  that icon.
- A visible icon can still fail because illumination never reached
  the sensor. Find the signal that device uses the way this chain
  uses `fod_ui`.
- A vendor HAL that already lights the sensor is a different design.
  Leave this chain alone.

A panel's numbers below are an example. Read the HAL sysprop and the
display HAL that `QCOM_HARDWARE_VARIANT` selects. When a value is
unclear, read the commit that introduced the same kind of change on a
mature tree for a similar device, and follow that logic.

On this chain, enrollment needs the circle, the icon size, and
illumination. A running HAL and a visible icon still fail if any one
is wrong.

## Only fingerprint.*.so is the vendor module

The AIDL service opens one legacy module, `fingerprint.<class>.so`.
The class list includes `goodix_fod` and `fpc_fod`. That module
captures, and it answers `extCmd`.

The community owns the rest of this chain, including the kernel
interfaces it polls:

- The AIDL service, its sysprops, and `UdfpsHandler`
- SystemUI geometry (`sensor_location`, `pixel_pitch`)
- `libudfps_extension.xiaomi` and the CAF display `FOD_ZPOS` path
- Kernel `fod_ui`, and `fod_status` when that touch driver registers it

Stock init, stock touchfeature paths, and the stock box properties
belong to Xiaomi's own service. This bringup does not run that
service. A path that exists only on stock says the feature existed.
The community kernel and `libudfpshandler` are the contract for the
nodes.

The handler turns a `fod_ui` change into `extCmd(10, 1|0)`. The
vendor module does not read `fod_ui`. The circle and `pixel_pitch`
place the community overlay. The module reacts to the illumination
command and to the light on the sensor.

From the device, take which `fingerprint.*.so` opens, and this
panel's geometry. From a mature tree's commits, take the community
wiring. Those commits are the community design.

## persist.vendor.fingerprint.sensor_location is a circle

`hardware/xiaomi/aidl/fingerprint/fingerprint.sysprop` is the contract.
Namespace `android.fingerprint.xiaomi.FingerprintHalProperties`.

`persist.vendor.fingerprint.sensor_location` is
`<x>|<y>|<radius>|<display>` in pixels. Extra sensors are
comma-separated. That is the center and the radius. It is not a box.

`persist.vendor.fingerprint.type=udfps_optical` selects
`UNDER_DISPLAY_OPTICAL`, sets `ro.hardware.fp.udfps`, and loads
`UdfpsHandler`. `udfps` is the ultrasonic type. The handler is created
from the type. `persist.vendor.fingerprint.udfps.control_illumination`
is forwarded on the sensor props. Set it the way the commit that moved
a similar device onto this AIDL HAL set it.

These are vendor properties (`persist.vendor.*`). Put them in the
device `vendor.prop` that `TARGET_VENDOR_PROP` installs. A
`PRODUCT_SYSTEM_PROPERTIES` entry does not land in that namespace.

The location belongs on the device, not in the family common makefile.
Each panel has its own circle.

Stock Xiaomi firmware often publishes a top-left box
(`location.X_Y` plus `size.width_height`). The AIDL circle is:

```
center_x = x + width / 2
center_y = y + height / 2
radius   = width / 2
```

A value that cannot be a center on that panel width is still the box
origin. Confirm the panel size from the device overlay before
converting. A sibling's circle is that sibling's panel.

`persist.*` already stored under `/data` survives a flash until a wipe
or an explicit set.

## pixel_pitch sizes the icon inside that circle

SystemUI takes the circle from the HAL location. It sizes the fingerprint
icon from the device overlay `pixel_pitch` (micrometres per pixel):

```
icon_px = udfps_icon_size / pixel_pitch
```

`udfps_icon_size` in SystemUI is a physical size (6000). The default
`pixel_pitch` is `-1`. That logs that the overlay must be set per
device, and the icon size is wrong. Padding inside the sensor bounds is
`(sensor width - icon_px) / 2`.

A wrong pitch draws the bright spot off the optical area even when the
circle center is right. A sibling panel's pitch is the wrong panel.
Measure this panel. Do not reuse the number from the tree you copied.

## surfaceflinger.udfps_lib selects the pressed z-order

The pressed overlay is the layer whose debug name contains
` SurfaceView[UdfpsControllerOverlay](BLAST)`. CompositionEngine calls
`getUdfpsZOrder()` for that layer.

`libcompositionengine` reads Soong config `surfaceflinger.udfps_lib`:

- Set: `-DTARGET_PROVIDES_UDFPS_LIB`, and that module is linked whole.
- Unset: `surfaceflinger_udfps_lib`, whose `getUdfpsZOrder` returns `z`
  unchanged.

The Xiaomi implementation is
`//hardware/xiaomi:libudfps_extension.xiaomi`. On a touched layer it
ORs `FOD_PRESSED_LAYER_ZORDER` into `z`.

Set it from the product makefile when `TARGET_HAS_UDFPS` is true:

```
$(call soong_config_set,surfaceflinger,udfps_lib,//hardware/xiaomi:libudfps_extension.xiaomi)
```

`TARGET_SURFACEFLINGER_UDFPS_LIB` is not read by the build system or by
CompositionEngine. Setting it does not link the extension. The image
you booted must contain the rebuilt `libcompositionengine`. An old
system image still has the stub.

## The display HAL this platform builds must honor that bit

`TARGET_USES_FOD_ZPOS` is mapped by `hardware/qcom-caf/common/BoardConfigQcom.mk`
to `SOONG_CONFIG_qtidisplay_udfps`.

lito is `UM_4_19_FAMILY`, so `QCOM_HARDWARE_VARIANT` is `sm8250`. The
display HAL that builds is `hardware/qcom-caf/sm8250/display`. Its
`udfps` Soong variable adds `-DFOD_ZPOS`. Under that flag the composer
strips `FOD_PRESSED_LAYER_ZORDER` off the layer z, records
`fod_pressed`, and ORs the bit back into the DRM plane z-order. The
panel driver raises `fod_ui` from that.

Confirm `-DFOD_ZPOS` in the variant `QCOM_HARDWARE_VARIANT` names.
An older CAF display (the `sm8150` `select()` form, for example) is not
the HAL this platform links. `TARGET_USES_FOD_ZPOS` alone does nothing
if that flag never reaches the HAL in the image.

## fod_ui is what starts illumination

`sm7250-common` `libudfpshandler` polls, in order:

- `/sys/devices/platform/soc/soc:qcom,dsi-display-primary/fod_ui`
- `/sys/devices/platform/soc/soc:qcom,dsi-display/fod_ui`

On a change it calls the fingerprint module `extCmd` with command
`10` (`COMMAND_NIT`) and param `1` (on) or `0` (off).

If `/sys/touchpanel/fod_status` opens, the same thread writes `1` or
`0` there. The node is created only when that touch driver registers
it. A missing node skips the write. It does not explain `fod_ui`
staying `0`. Do not add a fake sysfs node to finish screen-on enroll.
Screen-off touch behavior is a separate check after `fod_ui` works.

`TARGET_HAS_UDFPS` must be set on the device before the common product
makefile is inherited. That makefile packages `libudfpshandler` and
sets `surfaceflinger.udfps_lib`. The common makefile must not hardcode
a panel circle.

## What a failed enroll is pointing at

The overlay appears and disappears, and `fod_ui` stays `0`: the
community path never reached the panel. The extension was not linked,
the display HAL in the running image was not built with `-DFOD_ZPOS`,
or the kernel this tree boots does not raise `fod_ui` from that plane
bit. The vendor module then fails the capture. Goodix reports
too-fast. An acquired vendor code from finger-down is a different
event.

`fod_ui` toggles and the capture still fails: the vendor module's
response to `extCmd`. That is the first time `fingerprint.*.so` is
the suspect.

A missing `fod_status` node means that touch driver did not register
the community interface. Fix the driver and the handler together. A
fake sysfs file does not implement it.

The icon is the wrong size on a correct center: `pixel_pitch`.

The icon is in the wrong place: `sensor_location` is still another
panel's circle, or the stock box was stored as if it were already a
center.

---
name: udfps-bringup-on-xiaomi-sm7250
description: >-
  Optical under-display fingerprint (FOD, UDFPS) on Xiaomi SM7250 / lito:
  the Xiaomi AIDL fingerprint HAL circle, SystemUI pixel pitch, the
  SurfaceFlinger UDFPS extension, FOD_ZPOS in the CAF display HAL this
  platform builds, and fod_ui illumination. Use when enabling or debugging
  UDFPS, FOD, fingerprint enrollment, fod_ui, or pixel_pitch on a Xiaomi
  SM7250 device. Other vendors and other Xiaomi SoCs do not share this
  chain.
---

# UDFPS bringup on Xiaomi SM7250

This is the optical under-display path used by Xiaomi SM7250 (lito)
trees that share `sm7250-common` and the Xiaomi AIDL fingerprint HAL.
Other vendors, and other Xiaomi SoCs, light the sensor differently.
Do not copy their flags into this chain, and do not treat this chain
as their recipe.

A panel's numbers are an example. Read the HAL sysprop and the display
HAL that `QCOM_HARDWARE_VARIANT` selects. When a value is unclear, read
the commit that introduced the same kind of change on a mature tree for
a similar device, and follow that logic. The current file only shows
the result.

Enrollment needs all three of these. A running HAL and a visible icon
still fail if any one is wrong.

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

The overlay appears and disappears, and `fod_ui` stays `0`: the pressed
bit never reached the panel. The extension was not linked, or the
display HAL in the running image was not built with `-DFOD_ZPOS`. On
the Goodix blob used with this common tree, capture then fails
immediately as too-fast. An acquired vendor code from finger-down is
not that failure.

The icon is the wrong size on a correct center: `pixel_pitch`.

The icon is in the wrong place: `sensor_location` is still another
panel's circle, or the stock box was stored as if it were already a
center.

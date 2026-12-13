---
name: udfps-bringup-on-xiaomi-sm7250
description: >-
  Optical under-display fingerprint (FOD, UDFPS). Xiaomi SM7250 / lito is
  the worked example: vendor fingerprint.*.so, community illumination,
  SystemUI pixel pitch, SurfaceFlinger z-order, display FOD_ZPOS,
  kernel fod_ui, and panel dtsi command properties. Use when enabling
  or debugging UDFPS, FOD, fingerprint enrollment, fod_ui,
  pixel_pitch, or screen-off unlock on any device. On another device,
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
  uses `fod_ui`, and the per-panel command or table that signal
  consumes.
- A vendor HAL that already lights the sensor is a different design.
  Leave this chain alone.
- Screen-off is a finger report from the touch controller into a doze
  sensor, then the same illumination path. The bool the framework
  reads, the sensor type string, the node that sensor polls, and the
  touch-mode call that arms the controller in suspend are that
  device's.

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
- Kernel `fod_ui`, the panel dtsi command properties it consumes, and
  `fod_status` when that touch driver registers it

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
(`location.X_Y` plus `size.width_height`) in the vendor `build.prop`.
Older trees stored that box as `vendor.lineage.fod.position_x`,
`position_y`, and `size`. The AIDL circle is:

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

Calculate it from this panel's diagonal and native resolution:

```
size_mm = diagonal_inches * 25.4
diagonal_px = sqrt(width_px^2 + height_px^2)
pixel_pitch = round(size_mm / diagonal_px * 1000, 2)
```

The result is micrometres per pixel, rounded to two decimals. LineageOS
wiki device data stores that diagonal as `screen.size` in inches and
the resolution as `screen.resolution` (`WxH`). The script that applies
this to those pages is
https://gist.github.com/luk1337/088f16c7c335593017c9b5cd4666a6b0
Use this panel's size and resolution. A copied overlay value is the
panel it was calculated for.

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
kernel below turns that bit into `fod_ui` and a panel command.

Confirm `-DFOD_ZPOS` in the variant `QCOM_HARDWARE_VARIANT` names.
An older CAF display (the `sm8150` `select()` form, for example) is not
the HAL this platform links. `TARGET_USES_FOD_ZPOS` alone does nothing
if that flag never reaches the HAL in the image.

## The kernel turns that plane bit into fod_ui and a panel command

`FOD_PRESSED_LAYER_ZORDER` is `0x20000000` in the kernel UAPI
`include/uapi/drm/sde_drm.h`. On `PLANE_PROP_ZPOS`, the plane driver
strips that bit and sets `PLANE_PROP_FOD`.

CRTC atomic check treats a plane with that property as the FOD layer
and builds `fod_dim_layer`. Its alpha comes from the panel's
`qcom,disp-fod-dim-lut`, pairs of brightness and alpha. A missing LUT
returns alpha 0, so the dim layer is fully transparent.

Use one dimmer. `config_udfpsFrameworkDimming` selects a SystemUI dim
layer and its brightness-alpha array. This chain leaves that bool
false and dims in the kernel LUT. Turning the bool on stacks a second
dim on the same press.

The connector then calls `dsi_panel_set_fod_hbm`. That sends
`qcom,mdss-dsi-dispparam-hbm-fod-on-command` or the matching off
command. After the call it sets `fod_ui` on the DSI display device and
`sysfs_notify`s it. An empty command set returns success and sends
nothing, and `fod_ui` still toggles.

Stock panel dtsi uses different names:
`mi,mdss-dsi-hbm-fod-on-command`,
`mi,mdss-dsi-hbm-fod-off-command`, and
`mi,mdss-dsi-dimlayer-brightness-alpha-lut`. This driver does not read
those. The panel this device selects has to publish the same sequences
under the `qcom,` names. The bytes stay that panel's. A sibling panel's
command list is the wrong panel.

`fod_ui_ready` on the DRM connector is Xiaomi's own notify. The
community handler does not poll it.

## fod_ui is what starts the vendor illumination command

`sm7250-common` `libudfpshandler` polls, in order:

- `/sys/devices/platform/soc/soc:qcom,dsi-display-primary/fod_ui`
- `/sys/devices/platform/soc/soc:qcom,dsi-display/fod_ui`

On a change it calls the fingerprint module `extCmd` with command
`10` (`COMMAND_NIT`) and param `1` (on) or `0` (off).

`/sys/touchpanel` exists as soon as `tp_common` loads. A file under it
exists only after that touch driver calls `tp_common_set_<name>_ops`.

`fod_status` is the node the handler writes, `1` or `0`, when the file
opens. That write is userspace telling the driver to arm FOD. A field
named `fod_status` inside the driver is not this node. A missing file
skips the write. It does not explain `fod_ui` staying `0`, and a fake
sysfs file does not implement it.

`fp_state` is a different node. The touch driver publishes it when a
finger is in the FOD area. Screen-off reads it. It does not light the
panel.

`fod_ui` is on the DSI display sysfs. This tree labels
`soc:qcom,dsi-display` as `vendor_sysfs_graphics`, which also covers
the `-primary` path, and the fingerprint HAL is allowed that type.
`fp_state` and `fod_status` are `sysfs_touchpanel`. The sensors HAL
and the fingerprint HAL need that type, or enforcing mode denies the
poll and the write. Init may chown `fod_status`. That chown does not
create the file.

## Screen-off reports a finger, then runs the same illumination path

Screen-on enroll does not use this path.

The framework reads `config_screen_off_udfps_enabled`.
`config_supportScreenOffFod` and `config_supportScreenOffUdfps` are
not read. `config_dozeUdfpsLongPressSensorType` names the doze sensor.
On this chain that string is `org.lineageos.sensor.udfps`.

`sensors.udfps` is that sensor. It polls `fp_state` as `x,y,in_area`,
first `/sys/devices/virtual/touch/tp_dev/fp_state`, then
`/sys/touchpanel/fp_state`. The common tree packages it and lists it
in the sensors HAL config.

Doze registers that sensor as the UDFPS long press. The aconfig flag
`screen_off_unlock_udfps` selects whether the sensor requires AOD.
Confirm the flag in the release this tree builds. The secure setting
`screen_off_udfps_enabled` is the user toggle.
`config_screen_off_udfps_default_on` is its default.

Leave `doze_display_state_supported` false. While it is false, a doze
pulse is sent as `STATE_ON` instead of `STATE_DOZE`, so the panel
command can run. The framework default is already false.

The touch controller keeps FOD detection during suspend only when its
FOD mode is on. Focaltech stores that mode in an internal field from
`setModeValue(Touch_Fod_Enable)`, mode `10`, or from
`Touch_Aod_Enable`, mode `11`. Suspend keeps the gesture when
`aod_status` is set, or when the FOD field is neither `-1` (not
enabled) nor `100` (no fingers enrolled). With the field at `0` the
driver still notifies `fp_state` and then drops the touch.

That call is `SET_CUR_VALUE` on `/dev/xiaomi-touch`. In this kernel
header `SET_CUR_VALUE` is `0`, and `_IOC_NR(0x5400)` is `0`, which is
the command the working handler sends. Stock touchfeature opens that
device and issues the same ioctl. The stock init file also chowns
`/sys/class/touch/tp_dev/fod_status`. No binary in the stock vendor
image contains that path. This Focaltech driver creates `tp_dev` with
`fod_test` and does not create `fod_status` there.

`/sys/touchpanel/fod_status` reaches the field only when the driver
registered `tp_common_set_fod_status_ops` and the store writes it.
This driver does not. The sm7250 handler writes that sysfs node and
leaves `onAcquired` empty, so it never issues the ioctl.

The handler that does is the sm6150 one. On acquired vendor code `21`
(waiting for authentication) or `23` (waiting for enroll) it sends
mode `10` with value `1`. On a good acquire, and on cancel, it sends
value `-1`. The domain that issues the ioctl needs access to
`xiaomi-touch`. Stock gives the node to `system` because touchfeature
runs there. A handler inside the fingerprint HAL needs the HAL domain
allowed instead.

Once the sensor fires, SystemUI shows the overlay and the screen-on
path runs: plane bit, panel command, `fod_ui`, `extCmd`. The panel
command has to be valid in the power state the panel is actually in.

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

`fod_ui` toggles and the spot never brightens: the panel command did
not run. The dtsi still has the `mi,` names, the command set is empty,
or the bytes belong to another panel. `fod_ui` moves either way.

`fod_ui` toggles, the spot brightens, and the capture still fails: the
vendor module's response to `extCmd`. That is the first time
`fingerprint.*.so` is the suspect.

A missing `fod_status` node means that touch driver did not register
`tp_common_set_fod_status_ops`. Fix the driver and the handler
together.

Screen-on enroll works and screen-off does not: the finger report
never reached doze. Check `fp_state`, the sensor type string, the
overlay bool the framework reads, and whether mode `10` was sent on
`/dev/xiaomi-touch`. A `fod_status` sysfs write does not arm this
Focaltech driver. Illumination after that report is the screen-on
path.

The icon is the wrong size on a correct center: `pixel_pitch`.

The enrollment ring is `config_udfpsEnrollProgressBar`. The overlay
setup that converted the stock box stores `(stock size / 2) + 5`
there. A stock size of 197 became 104. Settings expands the sensor
box by that integer on every side. The resource comment says dp. The
view that multiplies by the overlay scale factor treats it as pixels.
The Settings default of 280 is not a measurement of this panel.

The icon is in the wrong place: `sensor_location` is still another
panel's circle, or the stock box was stored as if it were already a
center.

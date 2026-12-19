---
name: implementing-generic-hals
description: >-
  Implementing a generic HAL in the tree the user named: kernel-backed
  services, legacy wrappers, and vendor extension interfaces. Use when
  writing or extending an open-source HAL, packaging a HAL as an APEX,
  adding a VINTF fragment, a control interface, or a settings app, or
  choosing binder or a socket between an app and a vendor process.
  hardware/mainline/common and hardware/lineage/interfaces are the worked
  examples, not a default destination.
---

# Implementing generic HALs

A generic HAL implements one stable interface for a class of hardware. It probes what the kernel exposes, and it keeps board-specific values in properties or config files.

## Where the HAL goes

The tree the user named is the destination. Match the siblings already in that tree: the directory, the implementation's short name, the copyright header (`code-style`), the APEX signing key, the sepolicy, and the compatibility matrix.

`hardware/mainline/common` and `hardware/lineage/interfaces` are the examples this skill quotes. Extend one of them when the user asked to change it, or when the new hardware belongs in a HAL that already lives there. A request to implement a HAL for another tree is not a request to add files to those two.

Before writing a new service, look through both collections and through `device/mainline/common/optional/README.md`. That README is the catalog of HALs a mainline device tree can already select. When one of them already does the job, select it from the device makefile. Leave the new code out of those trees.

In the destination tree:

- Put the sources next to that tree's other HALs.
- The short name is the one its siblings use. The examples below use `mainline` and `lineage`.
- An APEX that replaces the platform HAL for that domain keeps the manifest name `com.android.hardware.<domain>`. The module name carries the implementation. The signing key and certificate are the ones sibling APEXes in that tree use.
- SELinux, `service_contexts`, and `file_contexts` for the HAL and its app go in the vendor policy of the device tree that installs them.
- A vendor interface uses that tree's owner: `vendor.<owner>.<domain>`. Its optional compatibility-matrix entry ships with that tree. `vendor.mainline.*`, `vendor.lineage.*`, and the matrices named later belong to those two trees. Reuse one of those interfaces when the destination tree already depends on it. Do not take that dependency only to reuse the name, and do not add the new interface to the other tree's matrix.
- Install the module the way that device tree already installs HALs. `PRODUCT_PACKAGES` is the usual mechanism. `device/xiaomi/violet` adds `android.hardware.light-service.lineage` that way. A `TARGET_<DOMAIN>_HAL` value under `device/mainline/common/optional/` is only for a mainline device tree.

Properties stay `vendor.<domain>.*` in every tree. That prefix belongs to the HAL domain and is shared by every implementation of it.

The two example collections:

- `hardware/mainline/common` is for a mainline Linux kernel. The same components build on pristine AOSP, so names in this tree do not contain `lineage` or `lineageos`. Copyright headers still name The LineageOS Project. The header form is `code-style`.
- `hardware/lineage/interfaces` holds generic services, wrappers, and Lineage-only interfaces. Modules there use `lineage` in the service name and `vendor.lineage.*` for extension interfaces. Follow the sibling module in that tree.

Read the component's `AGENTS.md` and `README` before editing its code. Nested agent files are not loaded just because the repo root was. A component `INITIAL_IMPLEMENTATION.md` is a one-time bring-up brief: follow its design, and leave the file alone during later feature work. Inside `hardware/mainline/common`, `interfaces/power/mainline` and `interfaces/thermal/mainline` are still briefs, with no service yet. The sensors implementation to extend there is `interfaces/sensors/mainline`. `interfaces/sensors/mainline_orig` is an older copy of that HAL.

Where the trees sit is `source-tree-structure`. Which HALs a device needs at boot, and when to wrap a vendor blob instead of rewriting it, are `device-bringup-overview`. C++ and Kotlin style, SPDX headers, and formatters are `code-style`. Commit messages are `git-commit-style`. When a change has to cover every case of a rule, not only the one in the request, that is `general` ("Scope of a change"). Builds, tree-wide search, and flashing follow `general` too.

`hardware/mainline/common/Android.bp` declares a Soong namespace. A product that uses a module from that tree adds `hardware/mainline/common` to `PRODUCT_SOONG_NAMESPACES`. What a namespace does is `soong-config-examples`.

## Kernel-backed, wrapper, and vendor-extension HALs

| Shape | What it implements | Examples |
|---|---|---|
| Kernel-backed | The current AIDL HAL against a standard Linux API. Capabilities come from probing. | Mainline audio (ALSA and UCM), camera (V4L2), sensors (IIO and input, backends loaded with `dlopen`), vibrator (input force-feedback), `drmfb` (DRM/KMS), USB gadget. Lineage lights (`/sys/class/leds`), IR. |
| Wrapper | The interface the framework calls now, in front of `libhardware` or an older HIDL the device still ships. | Lineage camera AIDL over `camera_module`, fingerprint `Legacy2Aidl`, vibrator `aidl-legacy` over `vibrator.h`, `android.hardware.sensors@2.0-subhal-impl-1.0` over a sensors 1.0 poll device, radio 1.4 legacy and the radio config 1.1 wrapper. Mainline audio effect `legacy`. |
| Vendor extension | An interface AOSP does not call. VINTF-stable. A separate backend when the kernel API differs. | `vendor.lineage.livedisplay` (sysfs vs SDM), `vendor.lineage.health` (charging control and fast charge), `vendor.lineage.touch` (one interface per feature), `vendor.lineage.powershare`. `vendor.mainline.audio` and `vendor.mainline.sensors` are the settings-app side of a HAL, not a second interface for the framework. |

`hardware/lineage/interfaces/_backend` and `_frameworks` are interface support libraries (radio config HAL sources, display service, stats). They are not HAL services to copy. `power-libperfmgr` is a maintained fork of the AOSP libperfmgr power HAL. A new allocator is an AIDL HAL beside the other HALs in the destination tree. `hardware/mainline/common/libhardware/gralloc/gbm` is the older libhardware allocator.

A new binary is for a different kernel interface. Lineage USB ships four services. `aidl-basic` and HIDL `1.3-basic` publish one fixed UFP port and report role switch as not supported. `1.3-dual_role_usb` and `1.1-typec` drive ports that can change role. A board-specific sysfs path is a property or a Soong config. `lineage_usb` `usb_control_path` and `lineagelight` `scan_for_backlight_devices` are that kind of switch. The service reports the abilities the backend actually has.

LiveDisplay's sysfs service registers each feature (`IAdaptiveBacklight`, `IDisplayColorCalibration`, and the rest) only when that feature was compiled in, and the VINTF fragment lists only those instances. A feature the device lacks is an interface that is not installed.

## Before adding a service

The contract, the example or default implementation, and VTS live in `hardware/interfaces/<domain>/aidl/`. VTS is the `vts/` subdirectory. Behavior matches that VTS. AOSP framework compatibility matrices for those interfaces live in `hardware/interfaces/compatibility_matrices`.

Whether a service already exists, and which tree receives the new files, is Where the HAL goes.

Extend a backend, a device class, or a quirk table when the new hardware speaks an API the service already has. Add a service when the instance does not exist yet, or when the kernel API is one the current service does not speak.

One process owns a given instance. A second provider of `IComposer/default`, `IFactory/default`, or a camera provider breaks the device. The mainline camera HAL serves internal and external cameras, so it is not installed together with the external camera provider. `drmfb` scans out the buffers its allocator describes, so those two are chosen as a pair, one composer and one allocator.

Never rename an AOSP HAL interface. Implement the newest AIDL version this tree's framework compatibility matrix still accepts. HIDL remains where these trees still ship it: Lineage USB 1.1 and 1.3, `drmfb-hidl`, and the sensors sub-HAL. The HIDL deprecation is `general`.

For a new component, confirm the plan before creating implementation files. What counts as large enough to confirm first is `general`.

## How the service is put together

The frontend implements the AIDL and contains no driver quirks. A backend speaks one kernel subsystem. Sensors loads backends with `dlopen` and adds a composite sensor only for a type no backend provided. Lights discovers device objects under sysfs and reads each node's capabilities (`max_brightness`, `timer` trigger, Qualcomm blink nodes) from that directory. LiveDisplay and the USB variants are separate services, chosen at build time.

Probe first: sysfs, ioctl, uevent, ALSA cards, V4L2 nodes, DRM nodes. The common case works with no config. Properties and config files carry what probing cannot know, such as a mount matrix, effect durations, which DRM card when several exist, or a sysfs path that is not the standard one. The property prefix is `vendor.<domain>.*`, shared by every implementation of that domain. Document each key in the component `README`.

Soong config chooses which modules and compile-time flags the product builds. Name the namespace after the component. `mainline_audio`, `sensors_hal_mainline`, `camera_hal_mainline`, `lineagelight`, and `lineage_usb` are namespaces those HALs already have. The setter syntax is `soong-config-examples`. The HAL source does not name a board.

Missing optional hardware, or a missing config directory, drops that feature. The HAL still serves what it found.

A stored setting that can leave the device silent, without sensors, or unable to start the HAL is applied as a trial. The HAL reverts it unless the user confirms in time, and after the HAL fails to start with it a few times. A property starts the HAL with stored state ignored. `interfaces/audio/mainline/control/SettingsStore.*` is that mechanism.

The VINTF fragment lists the version and `fqname` the process actually registers (`ILights/default`, `IVibrator/default` together with `IVibratorManager/default`) and ships with the binary or inside the APEX.

Feature XMLs under `frameworks/native/data/etc` claim what the device has. A camera XML for a facing the device lacks makes camera apps misbehave, so the product installs the XMLs that match its cameras. Mainline camera can bundle every camera XML through `include_all_permission_xmls`; leave that off unless every claimed facing is real. IR is installed only on a device that has an IR blaster, and that product makefile installs `android.hardware.consumerir.prebuilt.xml` with the service.

C++ is the usual language for the service. Apps that ship with a HAL are Kotlin. Style, `libbase`, and "no exceptions, return the interface's error type" are `code-style`. Split a source file that no longer fits in one reading.

A new component under `hardware/mainline/common` gets:

- `README.md` for human readers, including every property and config key.
- `AGENTS.md` for the facts the code does not show: hard rules, quirk tables, reference paths. Paths are relative to the AOSP tree root. No host paths, user names, lunch targets, or device serials.
- `CLAUDE.md` next to it, containing only the line `@AGENTS.md`.

Keep `README.md` and `AGENTS.md` in the same change as the behavior they describe.

Useful sources, relative to the tree root:

- APEX build rules: `build/soong/apex/apex.go`
- C/C++ module rules: `build/soong/cc/cc.go`
- `libbase` headers: `system/libbase/include/android-base`

## Names in `hardware/mainline/common`

The suffix is the destination tree's short name, from Where the HAL goes. This table is `hardware/mainline/common`, whose short name is `mainline`.

Start from the reference implementation under `hardware/interfaces/<domain>/aidl/default/` (the `cc_binary`, and the `service` line in its rc). Replace a trailing `.example`, `.default`, or `-default` with the implementation's short name. Append the short name when the reference has no such suffix.

`<domain>` follows the AIDL package path: `sensors`, `audio`, `graphics.allocator`, `graphics.composer`, `usb.gadget`, `camera.provider`.

| What | Pattern | Example |
|---|---|---|
| Binary | reference name, suffix replaced | `android.hardware.sensors-service.mainline` |
| init `service` name | reference service, suffix replaced or appended | `vendor.sensors-mainline` |
| APEX module (`name` in `Android.bp`) | `com.android.hardware.<domain>.<impl>` | `com.android.hardware.sensors.mainline` |
| APEX manifest `"name"` | `com.android.hardware.<domain>`, no implementation suffix | `com.android.hardware.sensors` |
| `LOG_TAG` | this implementation, so its lines are distinct | `MainlineSensors` |
| Properties | `vendor.<domain>.*` | `vendor.sensors.*` |

The manifest name is what makes the APEX an alternative to the default one for that HAL. Several modules may share it. The module name is how the build tells them apart. Changing the manifest name to include the implementation produces an APEX that does not replace the default.

APEXes in this tree use `key: "com.android.hardware.key"` and `certificate: ":com.android.hardware.certificate"`. They are `vendor: true` and `updatable: false`: they are not Mainline-train modules. They still set `supportsRebootlessUpdate` so a test install can replace them without a reboot.

When the framework starts and restarts the HAL by a fixed service name, keep that name. Audio does this. `audioserver.rc` restarts `vendor.audio-hal-aidl`, so the mainline audio rc registers that stock name and points it at `android.hardware.audio.service-aidl.mainline`. The binary name still carries `mainline`.

Lineage-tree modules keep the names they already have (`android.hardware.light-service.lineage`, `vendor.lineage.livedisplay`). Do not rename them onto the table above.

## APEX rebootless update

Ship a HAL as an APEX when the device must be able to pick among implementations of that HAL, or when the HAL should update with its app and control interface. A standalone tool need not be an APEX. Lineage lights, IR, USB, vibrator-legacy, and LiveDisplay are vendor binaries: `vendor: true` (or `proprietary: true` where the module already is), `relative_install_path: "hw"`, an init rc, and a VINTF fragment. Leave those as binaries unless they have to replace another implementation of the same HAL.

A HAL that has to run before `/data` is mounted sets `"bootstrap": true` in the APEX manifest. Graphics allocator, graphics composer, boot control, and USB gadget do.

Rebootless update has four parts:

1. The manifest sets `supportsRebootlessUpdate` to true. Without it, a non-staged install is refused.

```json
{
    "name": "com.android.hardware.vibrator",
    "supportsRebootlessUpdate": true,
    "version": 1
}
```

2. On a rebootless update, init unloads the old APEX, loads the new one, and sets `apex.<manifest name>.ready=true`. The old process is killed. Its class is not started again, so nothing else starts the new binary. Every service in the APEX has a trigger. The property uses the manifest name, not the module name. A service that implements a second HAL in the same APEX (the audio effect HAL) gets its own `start` line.

```
on property:apex.com.android.hardware.vibrator.ready=true
    start vendor.vibrator-mainline
```

3. apexd sets that property only on a rebootless update, never at boot. Directory creation and permissions stay on a boot trigger such as `on early-boot`. The service is in `class hal`, which init starts at boot and does not start again after the update.

4. The process handles `SIGTERM` while clients are still connected. It leaves no state that blocks the next instance. Clients handle a HAL that dies.

`adb install` of an APEX is staged and applies on the next boot. A rebootless install is `adb install --non-staged <apex>`. Afterward `/apex/apex-info-list.xml` lists the new file as active (`isFactory="false"`, under `/data/apex/active/`), and the service is running under a new pid. `--force-non-staged` ignores a missing `supportsRebootlessUpdate` and is only for debugging.

apexd pins the updated APEX on the block device behind `/data`. A `tmpfs` `/data` has no such device. A device that boots that way (the live ISO) sets `apexd.config.use_fiemap=false` before apexd starts. `device/mainline/generic` sets it in `configs/properties/vendor.prop`. Restarting apexd to apply the property reboots the device, because apexd is a critical service.

## SELinux for the HAL process

Run in the existing `hal_<domain>_default` domain when that domain already has the device-node rights. Add further allow rules in the policy of the tree that selects the HAL. For mainline device trees that is `device/mainline/common/sepolicy/vendor/`.

A Soong `run_as_root` flag exists on some HALs so a developer can skip device-node permissions. Products leave it unset.

## Wiring into a mainline device tree

This section is only the switch inside a mainline device tree. Any other destination follows Where the HAL goes.

For a mainline device tree the implementation and the switch are different repositories.

| Half | Path |
|---|---|
| Implementation | `hardware/mainline/common/interfaces/<domain>/<name>/` |
| Selection | `device/mainline/common/optional/<domain>-hal_<name>/` |
| Catalog | `device/mainline/common/optional/README.md` |
| Defaults | `device/mainline/common/optional/options.mk` |

The device makefile sets `TARGET_<DOMAIN>_HAL` to the short name (`mainline`, `lineage`, `lineage-basic`). The optional makefile installs the package only when the variable matches. `optional/_template.mk` is the empty skeleton.

With a new HAL in that mainline device tree:

- Add `optional/<dir>/product.mk`, and `board.mk` or a `sepolicy/` directory when the HAL needs them.
- Add one row to `optional/README.md`: the variable, the value, the directory, and one line on what it is, with a link to the HAL `README`.
- Add a default in `options.mk` only when that implementation is safe on every device. Use `?=`.
- Put SELinux in `device/mainline/common/sepolicy/vendor/`.
- If the sources were imported, add a row to the Upstreams table in `hardware/mainline/common/README.md`.
- Leave the default that existing devices already get.

The optional makefile also installs the pieces that have to travel with the HAL: the product-side compatibility matrix, a privileged product app, an Android TV overlay when `PRODUCT_IS_ATV` is true, and feature XMLs that are true for every device that selects this HAL.

## Prefer binder over a socket

An app and a vendor process that belong to one component talk over binder. The server registers a named service. The client's domain is allowed to `find` that service and `binder_call` the server domain. No other domain is.

A local socket is a file. The client is an app uid, so it is not in the daemon's group. The mode then has to be world-accessible, `0666`, or the app cannot connect. Every local process can open that socket. SELinux is the only check left, and a mode of `0666` is not the access control for the call.

When the server is a vendor process and the client is an app, the interface is VINTF-stable. Shipping both ends in one APEX does not relax that. The control interface section below is that interface.

A socket remains the channel for a peer that runs before servicemanager exists, such as a charger-mode program with no app client, and for a kernel API that is already a socket. Do not add a socket next to a binder service so the client can avoid binder, and do not change the client into a HAL domain only to give the socket a tighter mode.

## Settings app and control interface

Add an app when a person needs to change HAL behavior the framework API does not expose. The app ships inside the HAL APEX (`apps:` on the `apex` module), and its sources live in `settings/` next to the HAL, so the app, the HAL, and the interface between them update together. Package names, the state directory, and the SELinux domain use the destination tree's owner, from Where the HAL goes. The `mainline` strings in this section are that tree's.

An APK inside a vendor APEX is a vendor app. PackageManager scans it as part of `/vendor/apex`. That decides permissions and SELinux.

### Privileged permissions

A vendor app requests no privileged permission.

Android grants a privileged permission to a privileged vendor app only when that permission's protection level also includes `vendorPrivileged`. Framework permissions almost never do (`shouldGrantPrivilegedOrOemPermission()` in `AppIdPermissionPolicy.kt`). A requested privileged permission with no allowlist entry makes `system_server` throw at `onSystemReady()` when privapp enforcement is on, and the device does not boot. For a vendor app the allowlist is read from `/vendor/etc/permissions` only, never from the APEX's own `etc/permissions`, so an APEX that updates on its own would lose an allowlist shipped beside it.

A feature that needs a privileged permission (for example `MODIFY_AUDIO_ROUTING`) is a separate small app on the product partition, with its allowlist on `/product`. `MainlineAudioRouting` is that app. It runs as `priv_app` and cannot call the vendor HAL, so it does its work without the control interface.

Ordinary permissions, such as `RECEIVE_BOOT_COMPLETED`, are fine.

### Build and signing

Build against an SDK. Use `sdk_version: "module_current"` when the app calls `ServiceManager.isDeclared()` or `waitForDeclaredService()` (module-lib APIs). Use `system_current` otherwise. No `platform_apis`, and no hidden APIs.

Sign with a certificate other than the platform key. A system image signed with different keys, such as a GSI, would otherwise change what the app is allowed to do.

Every static library the app links must be `apex_available` for this APEX. AndroidX, Material, and kotlinx-coroutines are `//apex_available:anyapex`. SettingsLib lists a fixed set of APEXes and is not available here, so these apps use AndroidX Preference with a Material theme. An `android_library` shared by more than one app lists both `//apex_available:platform` and this APEX.

### SELinux for the app

With no rule of its own, the app runs as `priv_app` or `platform_app`. Those are `coredomain` and may not call a vendor service. Give it a vendor domain in the vendor policy of the device tree that installs the app. In a mainline device tree that file is `device/mainline/common/sepolicy/vendor/seapp_contexts`:

```
user=_app isPrivApp=true name=vendor.mainline.audio.settings domain=mainline_audio_settings_app type=app_data_file levelFrom=all
```

Match package name and privilege. A `seinfo` match depends on the system image's signing keys, so a GSI would miss it. A rule that names the package outranks the platform's generic rules.

Mark the app `privileged: true` so the `isPrivApp=true` match applies, and an extra installed app of the same name does not receive the domain. The app still requests no privileged permission.

The domain is `type <domain>, domain;` and `app_domain(<domain>)`. It may `find` `app_api_service` for the framework APIs it uses, `find` the HAL's service type, and `binder_call` the HAL domain. `device/mainline/common/sepolicy/vendor/mainline_audio_settings_app.te` is a complete example.

### The control interface

The package is `vendor.<owner>.<domain>`, with the interface the app needs (`IControl`, `IVirtualSensors`, and so on). In the mainline tree `<owner>` is `mainline`. The framework never calls it. When the destination tree already has an interface for this feature, implement that interface, or a backend of it. A second control interface beside it splits the clients. Which owner to use is Where the HAL goes.

The interface is VINTF-stable: `stability: "vintf"` on the `aidl_interface`, and `@VintfStability` on every type. Shipping both ends in one APEX does not relax this. A binder of an unstable interface served by a vendor process has vendor stability, and the app process runs the system's libbinder. The call fails with "Cannot do a user transaction on a vendor stability binder". The check is in `frameworks/native/libs/binder/BpBinder.cpp`.

Versioning:

- Set `owner`. The frozen dumps live in `aidl_api/<name>/`. Commit those dumps. Do not commit `__pycache__` or `*.pyc` from Python tests; ignore them when the component has Python and no parent `.gitignore` covers them.
- A new interface starts `frozen: false`. The build checks it against `aidl_api/<name>/current/`. After every `.aidl` edit, run `m <name>-update-api`. That is an Android build; ask before starting one (`general`).
- Freeze with `m <name>-freeze-api` before the interface ships.
- To change a frozen interface: set `frozen: false`, edit, run `m <name>-update-api`. That makes the next version the latest. In the same change, bump the HAL's VINTF fragment to that version, widen the compatibility-matrix entry to the range (`1-2`), and switch the `-V<n>-ndk` and `-V<n>-java` library names. Add only new methods, or new parcelable fields at the end. A new `String` or array field needs a default (`= ""`, `= {}`) or `@nullable`, because a reader of the new version sees that value when the writer is older. Freeze again before it ships.

Declare the instance in the APEX VINTF fragment. AOSP's framework matrices do not know a `vendor.*` interface. Add an optional entry in a `vintf_compatibility_matrix` with `product_specific: true`, and install that module from the product makefile that installs the HAL. The entry is `optional="true"`, the package name, the version range, each interface, and instance `default`. VINTF would otherwise flag the HAL as unknown. The framework never requires it.

In the mainline tree that matrix sits next to the HAL and the optional `product.mk` installs it. `interfaces/audio/mainline/aidl/compatibility_matrix.mainline.audio.xml` is the pattern. A new `vendor.lineage.*` interface goes in `hardware/lineage/interfaces/compatibility_matrices/compatibility_matrix.lineage.xml`, also `optional="true"`, installed as `framework_compatibility_matrix.lineage.xml`. Add it there rather than starting a second Lineage matrix. An interface for any other owner uses that owner's matrix, as in Where the HAL goes.

Label the service in the device's vendor `service_contexts`. The HAL calls `addService` on that instance name.

The HAL may change how it behaves for the app. It must not change what it has already reported to the framework (the port list, the sensor list) until it restarts.

The app finds the service with `ServiceManager.waitForDeclaredService()`, off the main thread, with a timeout. The UI still works, with less detail, while the HAL is restarting or absent.

### State the HAL keeps for the app

Keep it in `/data/vendor/<owner>_<domain>`. The mainline tree uses `mainline`, so its audio HAL creates the directory from the APEX rc:

```
on early-boot
    mkdir /data/vendor/mainline_audio 0770 audioserver audio
```

init parses APEX rc once `/data` is mounted (`perform_apex_config` during `post-fs-data`), and `early-boot` runs before `class_start hal`. The `apex.<manifest name>.ready` property is the wrong trigger for this mkdir: apexd sets it only on a rebootless update (`LoadApexFromInit()` in `system/apex/apexd/apexd.cpp`), never at boot. Label the directory in vendor `file_contexts` with a `data_file_type`.

A missing directory (no SELinux label yet, or `/data` not mounted) costs persistence. The HAL's real function still works.

Key state by identities that survive reboot: card ids, device paths, sensor names. Indexes, port ids, and handles assigned at runtime do not survive. Write a file by writing a temporary file, `fsync`, and `rename`.

### Names for the app

`<Domain>` / `<domain>` is the HAL's domain. This table is the mainline tree. Another tree swaps `mainline` and `Mainline` for its own owner and keeps the shape of each row.

| What | Pattern | Example |
|---|---|---|
| Control AIDL package | `vendor.mainline.<domain>` | `vendor.mainline.audio` |
| App module, inside the APEX | `Mainline<Domain>Settings` | `MainlineAudioSettings` |
| App package | `vendor.mainline.<domain>.settings` | `vendor.mainline.sensors.settings` |
| A further app | `Mainline<Domain><Purpose>`, package `vendor.mainline.<domain>.<purpose>` | `MainlineAudioRouting`, `vendor.mainline.audio.routing` |
| Source directory | `settings/` next to the HAL | `interfaces/audio/mainline/settings/` |
| State directory | `/data/vendor/mainline_<domain>` | `/data/vendor/mainline_audio` |
| SELinux domain | `mainline_<domain>_<purpose>_app` | `mainline_audio_settings_app` |

### Settings and Android TV

Settings injects tiles from system apps, and an APK inside an APEX counts. The activity declares `com.android.settings.action.IA_SETTINGS`, `com.android.settings.category` for the page it belongs to, `com.android.settings.group_key` to place it inside a category of that page, and `com.android.settings.order` within the group.

A dynamic summary comes from a `ContentProvider` named by `com.android.settings.summary_uri`. Settings does not catch every exception that provider throws. A throw there crashes Settings, so the provider returns a value or empty data and does not throw.

TvSettings injects no tiles. It has empty slots: slice preferences whose URI and title are overlayable strings in `packages/apps/TvSettings/Settings/res/values/overridable_strings.xml`, shown only while a provider answers for that URI. Display & sound has one for audio (`default_audio_output_settings_slice_uri`). Look for a slot on the screen this HAL belongs to before adding any other TV entry point.

Fill the slot with a vendor RRO for `com.android.tv.settings` that sets only those strings, and install the RRO when `PRODUCT_IS_ATV` is true. `MainlineAudioTvSettingsOverlay` is installed that way from `optional/audio-hal_mainline/product.mk`. Overlaying a TvSettings layout or preference XML means keeping a copy of that screen across every TvSettings release. The partner customization APK (`com.tv.settings.action.PARTNER_CUSTOMIZATION`) is also the wrong tool: TvSettings uses the first one it finds, and that APK has to list every preference of the screen it changes.

Serve the slice with the framework `android.app.slice` API. TvSettings' `TvSliceLib` builds against the platform and cannot go in an APEX; TvSettings converts a framework `Slice` itself. Build rows in the layout its `SlicePreferenceUtil` reads. A row with a `PendingIntent` (`SUBTYPE_INTENT`) opens a page of the app. Pass `android.permission.MANAGE_SLICE_PERMISSIONS` to the `SliceProvider` constructor. That is a signature permission TvSettings holds, so TvSettings receives the slice and other apps get the framework's permission request. `onBindSlice()` runs under a StrictMode policy that kills the process on disk reads, so it does not call the HAL or open files. Pages used with a remote get a `values-television` theme, no Up button, and slider steps that suit a key press.

`interfaces/audio/mainline/settings/` (`TvSliceProvider.kt`, `tv/`) is the implementation to read.

### App code

One class owns every call to the HAL, and one class owns every change to a system setting, so a page cannot skip the check, the stored trial, or the confirmation. Binder calls run off the main thread. A `BroadcastReceiver` that has work uses `goAsync()`. The HAL owner catches `RemoteException`, `SecurityException`, and the runtime exceptions Binder builds from HAL errors (`IllegalArgumentException`, `IllegalStateException`, `ServiceSpecificException`; see `Parcel.createExceptionOrNull()`), and the page shows less. A `ContentProvider` that runs inside another process's call, including a Settings summary, does not throw.

Preferences built in code are `isPersistent = false`. The value lives in the HAL or the framework, not in the app's SharedPreferences. Give them stable keys, and update a page in place when its structure did not change, so a value change does not reset scroll position or a slider the user is moving.

The rest of Kotlin structure (a fragment that only renders, `ViewModel` and `StateFlow`, string resources, edge-to-edge insets, R8 keep rules for classes named from the manifest) is `code-style`.

## Wrappers

Translate at the boundary and keep the old types there. `biometrics/fingerprint/aidl/include/Legacy2Aidl.h` converts `HardwareAuthToken` to `hw_auth_token_t` and back, including endianness. The camera provider holds a `camera_module_t` and publishes AIDL devices. The sensors sub-HAL opens a sensors 1.0 poll device and speaks the 2.0 sub-HAL interface to `android.hardware.sensors-service.multihal`.

The new service registers the instance name the framework looks up. When the old service would register that same instance, the product installs one of them. Renaming the old interface to avoid the clash is covered in `device-bringup-overview`.

Return the new interface's status for the old HAL's failures. Advertise a capability only when the backend implements it.

## What stays out of the HAL

Per-device tables for facts the kernel can already report. Calibration blobs, firmware, and secrets. A framework change that exists for one board. An OEM interface that nothing in AOSP or the ROM calls (`device-bringup-overview`). Proprietary blob lists and shim libraries (`proprietary-files`, `device-bringup-overview`). `ro.hardware` and libhardware module file names (`device-bringup-overview`). Product makefile layout beyond the optional-module switch (`device-tree-structure`).

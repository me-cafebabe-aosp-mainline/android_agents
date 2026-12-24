---
name: oem-xiaomi
description: >-
  Xiaomi, Redmi, and POCO bring-up facts: bootloader permission, fastboot
  firmware packages, MiCode kernel branches, the ODMs and part vendors
  behind the low-end series, and firmware version id.
  Use when unlocking one of these phones,
  separating a China unit from a Global one, downloading a fastboot package,
  finding a published kernel branch, tracing a shared BSP or part vendor,
  or understanding xiaomi firmware version id.
  /oem-xiaomi
---

# Xiaomi OEM

## Firmware version ID

A stable ID `V14.0.5.0.TJBMIXM` on MIUI, or `OS4.0.5.0.XOBCNXM` on HyperOS. The suffix is seven characters:

| Characters | Meaning |
|------------|---------|
| 1 | On MIUI, the Android platform letter. `T` is the build whose filename says `13.0`. On a HyperOS `OS...` id, the Android version is the filename field or the updater page |
| 2 | Device code, not the codename. `umi` on that Android 13 build is `JB` |
| 2 | Region letters. Usual stable IDs end in the channel codes from Unlock permission (`CNXM`, `MIXM`, and the rest) |
| 2 | Branch. `XM` is the usual stable branch |

Other region and branch pairs occur. The seven-character split still holds.

## Bootloader unlocking

Redmi and POCO use the same Xiaomi account and the same unlock server.

The unlock is Xiaomi signing the device token. `fastboot getvar token` reads it. Older devices use `fastboot oem get_token`. The token carries the codename, the CPU id, and a random value that changes on every reboot, so a signature from before that reboot is dead. The device checks the signature with a public key in the firmware. `fastboot oem unlock` then stores the unlocked state.

The account region, the sales region, and the wait all have to pass before that signature exists. How the token and the signature fit together is `encryptData.md` in the MiUnlockTool tree.

### Unlock permission

The account's registration region and the device's sales region are a pair. The installed ROM leaves the sales region as it was. A China unit with a seller-flashed Global ROM is still a China unit. A mismatched pair comes back as code 20045, "the place where the account is registered does not match the place where the phone is sold".

The channel code at the end of the OS version string is the sales region:

| Code | Region |
|------|--------|
| `CNXM` | Mainland China |
| `MIXM` | Global |
| `EUXM` | EEA |
| `INXM` | India |
| `IDXM` | Indonesia |
| `RUXM` | Russia |

On HyperOS the account can be bound only after a Xiaomi Community grant. Xiaomi's Boot Loader Lock FAQ says that grant is audited, only some users receive it, only an account registered outside mainland China can apply, and only a non-mainland device is eligible. The grant expires and has to be applied for again. That page says Xiaomi Community is the only official way to apply. The same page still carries the old MIUI sentences, including older device caps. The code the unlock server returns is the rule that is in force. How many devices one account may unlock is under the wait, below.

A device that has stayed on MIUI still uses bind-and-wait. The FAQ says the original method remains for a device that has not moved to HyperOS.

Mainland China ran its own grant. For the HyperOS years that grant was a Community quiz with a small quota. At the end of 2025 the China Community app lost the application entry. From the start of 2026 a mainland unit has no official grant. The FAQ above is still the page that describes the non-mainland rules.

Global, EEA, India, Indonesia, Russia, and the other non-mainland channels share that global application. The account has to be old enough for the server. Thirty days is the usual floor. A daily quota opens at 00:00 Asia/Shanghai. Whatever the Community app shows for that account is the grant.

Unisoc Xiaomi and Redmi phones are outside this account flow.

### Official and unofficial unlock tool

Mi Flash Unlock is the official tool. It runs on Windows. [MiUnlockTool](https://github.com/MiForge/MiUnlockTool) calls the same `/api/v3/ahaUnlock` endpoint and stages the same `encryptData`. It still needs the Community grant, the account bind, and the wait. It also runs on Linux, macOS, and Android, and it can keep a login session.

`miunlock-codes-reference.md` in that tree is the code catalog. `dataCenterZone` there selects which account server is queried. The wrong zone is also reported as 20045, worded "please use the common user tool".

### What affects bootloader unlock wait time

The wait lives on Xiaomi's server. Code 20036 is the ordinary answer: it states the remaining hours, and the length depends on the product. Binding the account again under Developer options, Mi Unlock status, starts that clock over. Logging a different Xiaomi account in during the wait does the same.

The server is weighing:

- How long this account has stayed bound to this device. The bind is the clock.
- The SIM. Code 10013 is a device that is not activated, or one activated for under 7 days. Activation is the SIM as seen on mobile data. Xiaomi's older FAQ also limits one SIM to pairing two devices in three months.
- A factory reset that drops the bind. The wipe that the unlock itself performs comes later, at the moment the signature is accepted.
- A new device against one already in use. A newly sold model is held, and 20036 is where the product's own hour count shows up. An account Xiaomi treats as low-trust is held longer. The old FAQ still prints 15 days for a bind made after 2018-11-22, and 60 days for some accounts. On HyperOS the hours people are given are often 72 or 168. A suspended account sits at 144 hours and that number does not fall.
- How many devices this account has already unlocked. Since 2025, code 10023 refuses another device in the same year. Code 20030 refuses another `encryptData` in the same month. "3 per account", "1 per month", and "4 per year" are older sentences on the FAQ page. The returned code is the live limit.
- The Community grant, on HyperOS. The wait starts once the grant exists and the account is bound.
- Find Device holding the phone (20038), or an account Xiaomi has restricted (20033). Those stay until the lock or the restriction is lifted.

### After unlocking

On a current device the unlock factory-resets the phone. Xiaomi's FAQ dates that wipe to Mi 6, Mi Mix 2, Mi Note 3, and later models. The codenames that still unlock with user data left in place are listed in MiUnlockTool's FAQ, and the tool says which case this device is before it continues. Xiaomi treats the warranty as void. The boot splash and Developer options both show the unlocked state.

An official fastboot package run with `flash_all_lock` locks it again. Mi Flash defaults to that script. A Global package on a China unit is the restriction in Miscellaneous notes.

### Unlock bootloader by hacking

These routes leave the account signature out. Each one is a SoC family, and each one closes per chip and per build. A current Snapdragon HyperOS phone usually has no open route here.

MediaTek: `mtkclient` talks to the BROM. On a preloader that still accepts that handshake, the tool can rewrite the lock flag without `encryptData`. A later preloader closes the handshake.

Qualcomm: emergency download (EDL, 9008) needs a firehose programmer signed for that device, plus a per-device authorization Xiaomi's server issues. Service-center accounts are the ones that receive it. Mainland models are generally left out of that authorization. A programmer that skips the signature check has appeared only for particular old devices.

Unisoc phones have no account unlock, and no shared BROM-style route of the MediaTek kind.

## Downloading firmware packages

[XM Firmware Updater](https://xmfirmwareupdater.com/) lists the public packages by codename, channel, and version. It is not Xiaomi. A version page has three files:

| Kind | File | What you get |
|------|------|----------------|
| Fastboot | `.tgz` | Partition images as plain files, the flash scripts, and the EDL programmer set. Keep this one |
| Recovery | Full ROM `.zip` | The same ROM packed for the stock updater. Partitions are not loose files |
| Incremental | OTA `.zip` | A delta that applies only on top of one named older build |

The site's separate Firmware page is a small zip of bootloader and modem images, meant to flash from a custom recovery. It is a subset of the fastboot archive.

The channel in the name is the sales region. A Global package on a China unit is the restriction in Miscellaneous notes.

### File name

```
<codename>[_<channel>]_images_<version>_<date>.0000.00_<android>_<channel>[_<hash>].tgz
```

| Piece | Meaning |
|-------|---------|
| `codename` | `fastboot getvar product`. A variant (`onclite`) is its own name |
| `channel` | A word such as `global` or `cn`. A China package often has no word before `_images_` |
| `version` | Firmware version ID |
| `date` | `YYYYMMDD.0000.00` |
| `android` | Numeric Android version, such as `13.0` |
| `hash` | Ten hex digits. A repacked copy may drop them |

The unpacked top directory drops the date, the trailing channel word, and the hash: `umi_global_images_V14.0.5.0.TJBMIXM_13.0`. `misc.txt` repeats `device` and `build_number`.

A MIUI weekly build uses a short version (`9.3.21`, `21.11.24`) and has no seven-character suffix.

### Inside a fastboot archive

`images/` holds the partition files (`.img`, `.mbn`, `.elf`, `.bin`).

- Older partition maps ship `system.img`, `vendor.img`, and `cust.img` separately.
- A dynamic-partition build ships one `super.img` in their place.

`images/` also has `rawprogram*.xml`, `patch*.xml`, a `prog_*firehose*` programmer, and `anti_version.txt`.

Scripts come as `.sh` and `.bat`:

| Script | What it does |
|--------|----------------|
| `flash_all` | Full flash. Erases userdata |
| `flash_all_lock` | Full flash, then `fastboot oem lock` |
| `flash_all_except_storage` | Flashes the OS and leaves user storage. Many packages have it |
| `flash_all_except_data`, `flash_all_except_data_storage`, `flash_all_lock_crc`, `flash_factory` | Older packages only |

Each script checks `fastboot getvar product` against the codename. It stops when `fastboot getvar anti` is higher than `images/anti_version.txt`.

`flash_all` scripts also flash `crclist.txt` at the start of the session, which makes the bootloader verify subsequent partition writes against the stock CRCs. Flashing a modified image (such as a patched `boot.img`) in the same session fails with `Check CRC failed`; `fastboot reboot bootloader` clears the in-memory CRC list.

## Open source releases

Phone, Redmi, and POCO kernel source is under [MiCode](https://github.com/MiCode). The index is the default branch, `README`, of [Xiaomi_Kernel_OpenSource](https://github.com/MiCode/Xiaomi_Kernel_OpenSource).

### Index

`README.md` on the `README` branch is the catalog. One row is one drop.

| Column | Meaning |
|--------|---------|
| Branch | Branch that holds the tree |
| Device | Every product that shares the branch |
| Android version | Platform letter of the drop |
| Base tag | Public kernel the snapshot was cut from |
| Link | The tree. A link can leave this repo for a companion repo |

### Branch names

```
[<bsp->]<codename>-<letter>-oss[-test]
```

- `codename` is one device. The Device column lists the whole family.
- `letter` is the Android platform letter: `jb`, `kk`, then `l` through `w`. MIUI and HyperOS versions do not appear in the name.
- `bsp-` is the prefix on many newer platform drops, as in `bsp-zorn-v-oss`.
- `-test`, and an underscore in the codename, both occur (`goku-u-oss-test`, `emerald_r-u-oss`).

| Branch | Family |
|--------|--------|
| `dipper-p-oss` | Mi 8, Mi MIX 2S, Mi MIX 3, POCO F1 |
| `popsicle-w-oss` | Xiaomi 17, 17 Pro, 17 Pro Max |

### Which drops exist

- Most devices have a row. No row means that board has no drop of its own.
  Its sources may still live in a sibling's drop.
- The table lags the launch. A phone can be on sale with no branch yet.
- The next Android letter is a new branch when Xiaomi publishes one (`cepheus-p-oss`, then `cepheus-q-oss`). Many devices stay on the first drop.
- Commits titled "Updating kernel opensource" belong to that same drop.

### What a branch contains

| Base tag | Source |
|----------|--------|
| `LA.UM...`, `LA.VENDOR...` | CAF |
| `alps-...`, or the word `MTK` | MediaTek |
| `release-w-qcom-sm8850` | Newer Qualcomm tag |
| `release-v-xring-O1` | Xiaomi XRING |

Xiaomi's own delta is usually one commit, `Kernel: Xiaomi kernel changes for ...`, sometimes plus a small fixup. Xiaomi publishes no development history. History under that commit is the public base.

A drop usually ships the device trees for every board on its BSP branch.
The device-specific drivers and the defconfig usually cover only the named board
and the siblings that share its hardware.
A board's own driver, such as its touch panel, charger, or camera,
comes from that board's own drop.
Enumerate what each board uses from its device tree, then pull the matching drops.

Xiaomi cleans the tree before publishing:

- The source the shipping kernel was built from can be missing.
- The cleanup sometimes changes logic, so the tree does not behave like the device.
- Unfinished code for engineering variants that never shipped is still in the tree.

Taking the drop apart and moving onto the public base is in `kernel-rebasing`.

### Companion repositories

On newer platforms the kernel is split. The branch name is the same in each repo. Each repo's default branch carries the same kind of table, with fewer rows. An older drop can still be one tree inside `Xiaomi_Kernel_OpenSource`. A missing companion branch means that piece stayed in the kernel tree, or was never published.

A given drop may flatten some companion pieces into the kernel tree and leave
others only in the companion repo. Check each component: the source may be in
the kernel drop, or only in the companion.

| Repository | Piece |
|------------|-------|
| `kernel_devicetree` | Device tree |
| `kernel_build` | Build glue |
| `vendor_qcom_opensource_audio-kernel` | Qualcomm audio |
| `vendor_qcom_opensource_camera-kernel` | Qualcomm camera |
| `vendor_qcom_opensource_wlan` | Qualcomm WLAN |
| `vendor_qcom_opensource_data-kernel` | Qualcomm data |
| `vendor_qcom_opensource_display-devicetree` | Qualcomm display DT |
| `vendor_qcom_opensource_ais-kernel` | AIS camera |
| `vendor_qcom_proprietary_camera-devicetree` | Qualcomm camera DT |
| `vendor_qcom_proprietary_display-devicetree` | Qualcomm display DT, proprietary tree |
| `vendor_opensource_display-drivers` | Display drivers |
| `vendor_xiaomi_proprietary_touch-driver` | Touch |
| `MTK_kernel_modules` | MediaTek modules |
| `MTK_kernel_device_modules` | MediaTek device modules |
| `mtkcam-kernel_device_modules` | MediaTek camera modules |
| `SPRD_kernel_module` | Unisoc modules |
| `SPRD_common_module` | Unisoc common modules |

### Other MiCode trees

Same table shape, other products:

| Repository | Product |
|------------|---------|
| `MiTV_OpenSource` | Televisions |
| `MiBox_Kernel_OpenSource` | Mi Box |
| `MiWatch_Kernel_Opensource` | Mi Watch |
| `mi1_kernel` | Mi 1, before the combined tree |
| `mi2_kernel` | Mi 2 kernel |
| `mi2_lk` | Mi 2 bootloader |
| `mi2_wlan_module` | Mi 2 WLAN |

The rest of the organization is old MIUI patchrom and app source. `device_xiaomi` is an empty table.

## ODMs and component vendors

Outside ODMs design the low-end series. FIH, Longcheer, and Wingtech are examples.

Devices from the same ODM on the same SoC family usually share one BSP branch.
A build for one of those devices may contain code from the others.

One model is built from more than one vendor's parts.
Often one vendor supplies most of the units, and the others cover the rest of the run.
Camera sensors are split that way. Examples of the other parts:

| Part | Examples |
|------|----------|
| Display panel | Huaxing, Ilitek, Samsung |
| Fingerprint | FPC, Goodix |
| Touchscreen | FocalTech, Goodix, Imagis, Novatek |

The stock OS tells the fitted vendor apart by:

- Which combination of parts is present
- The kernel command line
- GPIO values
- Probing each vendor's driver

## A device tree named MTP or QRD is the SoC reference, not the phone

Some Qualcomm devices are built from Qualcomm's MTP (Mobile Test Platform) or QRD (Qualcomm Reference Design).
When the Linux device tree is not under the device's own name, look in the MTP and QRD trees.

## The cust partition is stock-only

The `cust` partition is only used by the stock OS. An AOSP build can repurpose it.

## A China unit rejects a Global firmware package

Newer Xiaomi devices refuse a Global firmware package on a China unit.

---
name: soong-config-examples
description: Soong config variables from product/board Make into Android.bp. Use when soong_config_set, soong_config_variable, select(), soong_config_module_type, converting Android.mk conditionals, or BoardConfig soong config.
---

# Soong config examples

Product and board Make set namespaced variables; Android.bp reads them. Prefer `select(soong_config_variable("ns", "var"), { ... })` over `soong_config_module_type`.

Macros: `build/make/core/config.mk`. Platform vars: `build/make/core/android_soong_config_vars.mk`. Select: `build/soong/docs/selects.md`. Older wrappers: `build/soong/README.md` (Soong config variables). String-enum rule: `build/make/Changes.md`. Conversion notes: `build/soong/docs/mk2bp.md`.

## Do not put device variables in the ANDROID namespace

Namespace `ANDROID` is reserved. Do not add device or vendor variables there.

If an `Android.bp` has `soong_namespace {}`, the product also needs `PRODUCT_SOONG_NAMESPACES += <path>` so those modules are visible. That list is separate from Soong config namespaces.

## Set a Soong config variable

1. Pick a namespace named after the component (`tinyhal`, `brcm_libbt`, `mainline_audio`). The setter creates it.
2. Set from a device/product makefile or `BoardConfig*.mk`:

```
$(call soong_config_set_bool,tinyhal,tinyhal_compress_playback,true)
$(call soong_config_set,tinyhal,out_rate_default,48000)
$(call soong_config_set,libinit,vendor_init_lib,//$(DEVICE_PATH):init_foo)
```

3. Read in `Android.bp`. Match the setter type to the branch: `soong_config_set_bool` -> unquoted `true:`; `soong_config_set` -> a quoted string or `any @ name` (one string); `soong_config_set_string_list` -> `any @ name` (a list).

```
cflags: [
    "-Werror",
] + select(soong_config_variable("tinyhal", "tinyhal_compress_playback"), {
    true: ["-DTINYHAL_COMPRESS_PLAYBACK"],
    default: [],
}) + select(soong_config_variable("tinyhal", "out_rate_default"), {
    any @ flag_val: ["-DOUT_RATE_DEFAULT=" + flag_val],
    default: ["-DOUT_RATE_DEFAULT=44100"],
}),
```

`default` matches unset (and, as a catch-all, a set value). `any` matches only a set value and binds it. A select with no `default` is a build error when nothing matches.

Keep numeric comparisons and other Make-only logic in Make, then pass the result as a string. `select()` does not compare `TARGET_SCREEN_DENSITY`.

## Macros

From `build/make/core/config.mk`. Prefer these over `add_soong_config_*` and over assigning `SOONG_CONFIG_*` by hand.

| Macro | Effect |
|-------|--------|
| `soong_config_set` | String. Use when the value is interpolated in Blueprint. |
| `soong_config_set_bool` | Bool for `true:` branches. Only the word `true` is true; anything else is false. |
| `soong_config_set_int` | Integer. Non-integers error. |
| `soong_config_set_string_list` | Space-separated list. `any @ name` binds that list. |
| `soong_config_set_if_exist` | `soong_config_set` only when the value is non-empty. |
| `soong_config_append` | Append to the existing value. |
| `soong_config_get` | Read it back in Make. |

Each value is also the Make variable `SOONG_CONFIG_<namespace>_<variable>`. Last `soong_config_set` wins (`:=`).

A common makefile can leave a default the device may already have set:

```
ifndef SOONG_CONFIG_libinit_vendor_init_lib
$(call soong_config_set,libinit,vendor_init_lib,//$(MAINLINE_COMMON_PATH):init_mainline_common)
endif
```

## Patterns

Bool flags (cflags, shared_libs, apex contents): `external/tinyhal` (`tinyhal`), `hardware/mainline/common/interfaces/audio/mainline/Android.bp` (`mainline_audio`), `hardware/broadcom/libbt` (`brcm_libbt`). Document the namespace in a comment on the `Android.bp` that owns it.

Pass a string or module through `any @`:

```
whole_static_libs: [
    "libbase",
] + select(soong_config_variable("xiaomi_kona", "variant_lib"), {
    any @ lib: [lib],
    default: ["libvariant_default"],
}),
```

A Soong module path is a string: `$(call soong_config_set,libinit,vendor_init_lib,//$(DEVICE_PATH):init_foo)`. For a file that is not already a module, add a `filegroup` and pass `//device/foo/bar:vnd_baz.txt` (`brcm_libbt` `custom_bt_config`).

A list of strings (`external/minigbm-upstream/Android.bp`). Make is space-separated; `any @ flag_val` is the list, spliced into a list property:

```
$(call soong_config_set_string_list,minigbm_upstream,cflags,-DDRV_I915 -DDRV_XE)
```

```
cflags: [
    "-Wall",
] + select(soong_config_variable("minigbm_upstream", "cflags"), {
    any @ flag_val: flag_val,
    default: [],
}),
```

`soong_config_set` would bind one string with spaces, which is wrong for `cflags`. The same splice is used for module names (`sensors_hal_mainline` `include_custom_backends`, `mainline_common_apex_wpa_supplicant` `include_prebuilts`).

Bind once at file scope, then concatenate into several properties (`vendor/lineage/charger`):

```
lineage_charger_density = select(soong_config_variable("lineage_charger", "density"), {
    any @ flag_val: flag_val,
    default: "mdpi",
})

prebuilt_etc {
    name: "lineage_charger_battery_scale",
    src: lineage_charger_density + "/battery_scale.png",
    ...
}
```

The dpi bucket is computed in Make (`vendor/lineage/config/BoardConfigSoong.mk`) and passed with `soong_config_set`.

Several variables at once: first matching branch wins. `any` vs `default` is how `hardware/broadcom/libbt` prefers a custom filegroup, then `include/vnd_<device>.txt`, then generic:

```
srcs: select((soong_config_variable("brcm_libbt", "custom_bt_config"),
              soong_config_variable("brcm_libbt", "device")), {
    (any @ custom_bt_config, default): [custom_bt_config],
    (default, any @ device): ["include/vnd_" + device + ".txt"],
    (default, default): ["include/vnd_generic.txt"],
}),
```

`vendor/lineage/bootanimation` uses the same shape for height/width/half_res vs a prebuilt zip. `half_res` is `soong_config_set` (string) because the genrule command interpolates it.

Enum of sources (`prebuilt_etc.src` is selectable):

```
src: select(soong_config_variable("XIAOMI_KONA", "PARTITION_SCHEME"), {
    "vab": "etc/fstab_AB.qcom",
    default: "etc/fstab.qcom",
}),
```

`device/xiaomi/sm8250-common/rootdir/Android.bp` still wraps `prebuilt_etc` with `soong_config_module_type` for this.

## soong_config_module_type

Older boilerplate: declare `soong_config_string_variable` / `soong_config_bool_variable`, a wrapper type, then `soong_config_variables: { ... }`. `soong_config_string_variable` `values` must list every string it can be set to (or empty); anything else is a build error. `conditions_default` is the fallback. Import a type from another file with `soong_config_module_type_import`.

New code uses `select()`. `external/tinyhal` migrated bool wrappers to `select()` on the real `cc_library_shared`.

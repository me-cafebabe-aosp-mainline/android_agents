---
name: kernel-making-overlayed-dts
description: >-
  Device kernel device trees as overlays on the SoC vendor trees.
  SoC vendor files stay untouched except labels and preprocessor guards.
  Overlays live in their own directory, shared fragments stay shared,
  and the built blobs are checked against the OEM drop.
  Use when turning an OEM kernel device tree into overlays, splitting
  base and dtbo, or proving an overlay blob matches the OEM drop.
---

# Overlayed kernel device trees

Device changes sit in their own directory and amend the SoC vendor device trees.
The SoC vendor files stay as the SoC vendor wrote them, apart from labels and preprocessor guards.
Taking a tarball apart and choosing a base is `kernel-rebasing`.
Where kernel trees live is `kernel-general`.

## Leave the SoC vendor device trees unchanged

Do not change an SoC vendor device tree except:

- A label on a node the overlay has to enter.
- A preprocessor guard around an SoC vendor include the device must not parse.

A label is a name on the existing node, not a copy of that node.
Keep that edit mechanical so the next SoC vendor drop still merges.

A guard skips an include that cannot be parsed into this board:
a default camera or panel file that collides, or that this board replaces entirely.
Define the macro in the device's top-level file, before that include.
Do not use a guard to change properties. Change those from the overlay.

## Keep the overlay tree in its own directory

Put overlay sources in a new directory.
Do not add them beside the SoC vendor files.

The files the dts Makefile builds may stay at that directory's top.
Fragments go in subdirectories.

A base dtb plus a dtbo splits that directory into `base/` and `dtbo/` before any device directory.
Compile-time amendments go under `base/` and are included into the dtb.
Amendments the bootloader applies go under `dtbo/`.
The dtbo's top-level file is `/dts-v1/;` and `/plugin/`.
The dts Makefile names the base blob that plugin applies to (`<name>.dtbo-base`).
Do not include the same fragment from both sides.
A node compiled into the base and again into the dtbo is applied twice.

Inside `base/`, and inside `dtbo/`, give each device its own directory.
Fragments those devices still share live on that same side, in a directory each device includes.
Do not add a third top-level directory that mixes base and dtbo fragments.

When there is no dtbo, the device directories sit directly under the overlay directory,
with the shared fragments beside them.

When the device adds only a dtbo on top of an unchanged SoC-vendor base dtb,
there is no `base/` side. Put each device directory directly under the overlay
directory, with the shared dtbo fragments beside them.
Do not invent an empty `base/`.
The dts Makefile maps each dtbo to the SoC base blobs with `<name>.dtbo-base`.

Build the same products the OEM drop built.
A base plus a dtbo is not a substitute for one flattened blob, or the reverse.

## Build only the device this config selects

Gate each board's dtb and dtbo with a `CONFIG_MACH_*` option, or the option this tree already uses.
`make dtbs` then builds that device.
A dts Makefile that lists every board with no option builds every board in the directory.

A dtbo target may name a subdirectory path.
kbuild descends that path, and `<name>.dtbo-base` still resolves.

## Include the SoC vendor tree, then the overlay

The top-level file includes the SoC vendor device tree first.
After that, include shared overlay fragments, then this device's fragments.
Overlays come after that include.
A guard macro that the SoC vendor file tests is defined above it.

Keep `model`, `compatible`, and the SoC vendor board-id properties in that top-level file.

## Share what is still shared

A fragment two devices still share lives in one file, included from each of them.
Do not copy it into each device directory.

A one-line difference is an override in that device's directory, on the shared node.
It is not a copy of the shared file.

Each subsystem is its own `.dtsi`, included from the device or from the shared file that needs it.
When that file would hold variants that are never on the board together, such as alternate panels,
put each variant in its own `.dtsi` under the subsystem.
The device includes the variant it ships.

## Indent with tabs only

Indent with tabs. One tab is one nesting level.
Do not indent with spaces, and do not mix spaces into the indent.

## Enter an existing node by its label

If the node has a label, amend it with `&label { ... }`.
If it has none, optionally add a label on the SoC vendor node and use that.
When the SoC vendor file cannot take a label, enter the node by its path, `&{/path/to/node}`.
A path reference breaks when the node moves.
Do not paste a second copy of the node.

Hardware the SoC vendor tree does not describe is a new node under the parent that owns it.

Repeat `&label` once per source block.
Do not mix two sources in one brace block.

In a `/plugin/` file, write `&label { ... }` the same way.
dtc turns that reference into a fragment.
Leave `fragment@N`, `target`, and `__overlay__` for dtc to generate.

## A newer dtc rejects what a flat build tolerated

Building the device tree as an overlay with the current dtc can fail
where the OEM's older or flat build passed.

When one `&label` block appears twice, or a node sets a property twice,
the overlay dtc merges them into one fragment and errors
`duplicate_property_names`. A flat dtc kept the last value.

Reconcile to that flat result. Fold the repeated `&label` blocks into one,
and remove the earlier copy of a duplicated property,
so the merged node equals the flat build.

## Name the source of a block

Put one comment line immediately above the block.
Name the SoC vendor file or the OEM file the block came from.
Mark a block that has no original as new, so a later rebase can tell them apart.

## Delete a property or a node in place

Delete a property with `/delete-property/`.
Delete a node with `/delete-node/`.
Do that on the existing node.

When the OEM tree only turns a node off, set `status = "disabled"`.
Do not delete a node the OEM blob still contains.
Delete when the property or node is absent in that blob.

When every child of a bus is deleted and the OEM node also drops `#address-cells` and `#size-cells`,
delete those properties on that bus.
A child that still carries `reg` keeps the cells. dtc checks `reg` against them.

## Do not delete a node to make a small edit

Override the properties that change.
Delete the node and define it again only when it shares almost nothing with the SoC vendor node.
Replacing a property does not need `/delete-property/` first.
Use `/delete-property/` when the property must be gone.

## Guards and kernel config in device tree sources

C preprocessor guards are allowed in device tree files.

A per-board choice that is not a `CONFIG_*` option is a macro defined in the top-level file before
the includes that test it.

The dts preprocessor must read `include/generated/autoconf.h`,
or a `CONFIG_*` guard does not follow the kernel being built.

## A macro may expand to a node

The dts preprocessor is the C preprocessor, so a `#define` may expand to a node.
Call the macro where that node belongs, inside its parent.
Use a macro when several nodes share one shape and differ by its arguments.
A node that appears once is written out.
The macro body uses tabs, including each line continued with `\`.

## Include device tree files from an upper directory

A dtb build runs the C preprocessor with `-I scripts/dtc/include-prefixes` and `-nostdinc`.
A quoted `#include` is searched in the directory of the file that contains it,
then in `scripts/dtc/include-prefixes`.

Each entry under `scripts/dtc/include-prefixes` is a symlink to a device tree directory.
The per-arch symlink is already there, for example `arm64` to `arch/arm64/boot/dts`.
An overlay under that arch can include a SoC-vendor file through that existing
symlink. Write that include as `#include "<arch>/..."`, with no `../` in the path.

Point a new symlink there only when the same upper directory is included often
enough to want a short name.

## Prove the overlay matches the OEM drop

The overlay is wrong until its built blobs match the OEM drop's blobs.
Phandle numbers may differ. The rest may not.

Use the same defconfig, fragments, and the kernel tree's `scripts/dtc/dtc` for both builds.
`-A` (auto-alias of labels) is not in every dtc.

Save the decompiled OEM trees outside the git checkout before switching commits.

1. On the unmodified OEM drop, `make dtbs`.
2. Decompile each product with the kernel tree's dtc:

```
scripts/dtc/dtc -I dtb -O dts -o <output dts> -s -@ -A <input dtb>
```

`-s` sorts nodes and properties. `-@` emits `__symbols__`. `-A` emits label aliases.

3. Check out the parent of the OEM drop.
   That parent must still contain the SoC vendor device trees the OEM drop was based on.
   If the OEM drop commit is what added those trees, start from that commit
   and replace the device side, instead of from a parent that does not have them.
4. Import the overlay tree and build the same products the same way.
5. Decompile those blobs with the same command.
6. Diff the decompiled trees.
   Ignore phandle values and the cells that reference them.
   A label added so the overlay can enter a node also appears in `__symbols__`,
   and in `/aliases` because of `-A`. Ignore those entries.
   Any other node, property, or value is a real difference.

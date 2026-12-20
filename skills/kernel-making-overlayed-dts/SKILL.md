---
name: kernel-making-overlayed-dts
description: >-
  Device kernel device trees as overlays on the SoC vendor trees.
  Vendor files stay untouched except labels and preprocessor guards.
  Overlays live in their own directory, shared fragments stay shared,
  and the built blobs are checked against the OEM drop.
  Use when turning an OEM kernel device tree into overlays, splitting
  base and dtbo, or proving an overlay blob matches the vendor drop.
---

# Overlayed kernel device trees

Device changes sit in their own directory and amend the SoC vendor device trees.
The vendor files stay as the vendor wrote them, apart from labels and preprocessor guards.
Taking a tarball apart and choosing a base is `kernel-rebasing`.
Where kernel trees live is `kernel-general`.

## Leave the SoC vendor device trees unchanged

Do not change a SoC vendor device tree except:

- A label on a node the overlay has to enter.
- A preprocessor guard around a vendor include the device must not parse.

A label is a name on the existing node, not a copy of that node.
Keep that edit mechanical so the next vendor drop still merges.

A guard skips an include that cannot be parsed into this board:
a default camera or panel file that collides, or that this board replaces entirely.
Define the macro in the device's top-level file, before that include.
Do not use a guard to change properties. Change those from the overlay.

## Keep the overlay tree in its own directory

Put overlay sources in a new directory under the architecture's dts tree.
Do not add them beside the SoC vendor files.

The files the dts Makefile builds stay at that directory's top.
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

Build the same products the OEM drop built.
A base plus a dtbo is not a substitute for one flattened blob, or the reverse.

## Include the vendor tree, then the overlay

The top-level file includes the SoC vendor device tree first.
After that, include shared overlay fragments, then this device's fragments.
Overlays come after that include.
A guard macro that the vendor file tests is defined above it.

Keep `model`, `compatible`, and the vendor board-id properties in that top-level file.

## Share what is still shared

A fragment two devices still share lives in one file, included from each of them.
Do not copy it into each device directory.
A one-line difference is an override in that device's directory, on the shared node.
It is not a copy of the shared file.

Each subsystem is its own `.dtsi`, included from the device or from the shared file that needs it.

## Enter an existing node by its label

If the node has a label, amend it with `&label { ... }`.
If it has none, add a label on the vendor node and use that.
Do not paste a second copy of the node.

Hardware the vendor tree does not describe is a new node under the labeled parent that owns it.

Repeat `&label` once per source block.
Do not mix two sources in one brace block.

## Name the source of a block

Put one comment line immediately above the block.
Name the vendor or stock file the block came from.
Mark a block that has no original as new, so a later rebase can tell them apart.

## Delete a property or a node in place

Delete a property with `/delete-property/`.
Delete a node with `/delete-node/`.
Do that on the existing node.

When the OEM tree only turns a node off, set `status = "disabled"`.
Do not delete a node the OEM blob still contains.
Delete when the property or node is absent in that blob.

## Do not delete a node to make a small edit

Override the properties that change.
Delete the node and define it again only when it shares almost nothing with the vendor node.
Replacing a property does not need `/delete-property/` first.
Use `/delete-property/` when the property must be gone.

## Guards and kernel config in device tree sources

C preprocessor guards are allowed in overlay files, and on vendor includes as above.
A per-board choice that is not a `CONFIG_*` option is a macro defined in the top-level file before
the includes that test it.

The dts preprocessor must see `include/generated/autoconf.h`,
or a `CONFIG_*` guard does not follow the kernel being built.

## Point includes at the vendor tree

Vendor sources include each other by a short prefix, such as `#include "<soc>/..."`.
That prefix has to resolve to the SoC vendor directory.
If an upstream directory uses the same prefix, the include path cannot serve both.
Point the prefix at the vendor tree, and stop building the upstream directory it replaces.
Do not stop building unrelated SoCs because a vendor tree exists.
Keep a way to build with the vendor tree left out.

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
   That parent must still contain the SoC vendor device trees the drop was based on.
   If the drop commit is what added those trees, start from the drop and replace the device side,
   instead of from a parent that does not have them.
4. Import the overlay tree and build the same products the same way.
5. Decompile those blobs with the same command.
6. Diff the decompiled trees.
   Ignore phandle values and the cells that reference them.
   A label added so the overlay can enter a node also appears in `__symbols__`,
   and in `/aliases` because of `-A`. Ignore those entries.
   Any other node, property, or value is a real difference.

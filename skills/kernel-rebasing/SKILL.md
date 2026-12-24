---
name: kernel-rebasing
description: >-
  Rebase an Android device or family kernel onto a public ACK/SoC base.
  Covers OEM or ODM tarball intake, reading a vendor-drop commit one
  slice at a time, what to carry, rewrite, or drop, the order to import
  that delta, keeping it maintainable, community trees as references,
  restoring Qualcomm techpack and vendor device-tree repos, and keeping a GKI
  image update separate from the device rebase. Use when importing an
  OEM kernel tarball, splitting a vendor-drop commit, rebasing or
  updating a device kernel, or cleaning a device delta.
---

# Kernel rebasing

Move a device or family kernel onto a public ACK plus SoC base.
Kernel categories, tree paths, and inline builds are `kernel-general`.
Device trees as overlays on the SoC vendor trees are `kernel-making-overlayed-dts`.
Choosing a base during bringup is "OSS kernel bringup flow" in `device-bringup-overview`.
Commit provenance when importing is `general`.

## Do not keep developing on an OEM kernel tarball

OEM (or ODM) "kernel source" drops are often a tarball, not a git history.
Treat them as **source intake**, then move to a known public base.
Do not live on the tarball long term.

Prefer rebasing device (or family) commits onto a newer base over merging the new base in.
Do not merge a higher major kernel version onto a lower major "stable" branch.
Retarget the branch to the new major instead.

Replay the kept delta one slice at a time, each slice in its own commit.
Prefer that over growing commits on top of the raw import forever.

## Prove the drop, then keep it as a snapshot

Unpack, build with the OEM's stated defconfig/fragments,
and boot that artifact on a working OS before cleanup or rebase.
A tarball that does not rebuild is evidence, not a base.

Import it as a vendor-drop commit (or tag): download URL or portal name, build/firmware id, date,
and path inside the archive.
The tarball is a snapshot. Do not invent fake history for it.
Splitting that snapshot without inventing OEM history is "Read the vendor drop one slice at a time".

Kernel code is usually under GPL-family terms,
but the archive can still mix non-redistributable bits or incomplete corresponding source.
Record where the drop came from. Do not redistribute what you cannot justify.
Prefer moving unique device work onto a clearly redistributable public base.

Once the public-base tree builds and boots, the OEM drop is reference material,
not the day-to-day tree.

## A blind import may come first

It is fine to import the drop blindly first, then do fixup and cleanup later.

## Replay the device delta onto ACK plus the SoC tree

Most Android device kernels are layered roughly like this (bottom -> top):

1. ACK (`androidXX-Y.Z` and related tags)
2. SoC vendor / CodeLinaro (or equivalent) deltas on that ACK
3. OEM/ODM productization
4. Device- or family-specific community commits

A rebase takes layer 4, and only the still-useful parts of layer 3,
and replays them onto a newer layer 1+2.
Kernel version, ACK-like markers, SoC defconfig/techpack layout, and DT style point at an ACK + SoC
generation. Use that to pick the public 1+2 base, not to stay on the dump.
Choosing that newer 1+2 is the same judgment as picking a base in the OSS kernel bringup flow:
Android platform fit, tree quality, and driver similarity.

## Check sibling device branches for a family kernel

When making a device family kernel, also check the other devices' branches
for missing changes or components.
Prefer the newest branches.

## Rebase when the base is what changed

- The current major can no longer meet the target Android version (FCM, BPF,
  and related requirements).
- A cleaner or better-maintained SoC/ACK base exists for the same generation (or a deliberate move
  to a newer generation).
- Tracking security and bugfix on the *same* major (ACK tags, SoC updates,
  CIP/OpenELA where applicable) without changing the story of the tree.
  What to bring onto an old major is "Keeping deprecated kernels alive" in `kernel-general`.
- After bringup has proven which commits are load-bearing, and temporary hacks should be dropped
  or rewritten on the new base.

## Read the vendor drop one slice at a time

A vendor-drop commit is often the whole OEM delta in one diff.
That diff fills an agent session before any curation.
Read the file list, split the delta into small commits, and judge one slice at a time.
Replay onto ACK/SoC, or a clean community tree.

Two shapes:

- The OEM names the public SoC tag and puts the import commit on top of it.
  Xiaomi does this; see `oem-xiaomi`. The OEM delta is that one commit.
  Its file list is `git show --name-only` on the import.
  `git diff <parent> <import>` is the same delta.
- Most OEMs publish a flattened tree whose import commit has no such parent.
  The public base is the one in "Replay the device delta onto ACK plus the SoC tree".
  The file list is `git diff --name-only <base> <drop>` between the two trees.
  When that import is the root commit, `git show` on it is the whole kernel.
  A three-dot range (`A...B`) needs a merge base, so use it only when the import's parent is the
  public base.

Tag the untouched import before changing it.
That tag is the provenance snapshot from "Prove the drop, then keep it as a snapshot".

On a branch that starts at the public base, split the delta into smaller commits before any carry,
rewrite, or drop judgment. Decide each slice from the file list, not from the hunks.
A slice is one component as the paths name it: one device DT plus the dtsi it includes,
one defconfig or fragment, one driver directory.
A DT, a defconfig fragment, and a driver are one slice when the names show one feature.
A directory whose name list is still many components is not a slice yet.
Go one level down, and commit only then. Each split commit says it was split from that tag.
The tag remains the OEM snapshot. The split commits are not the OEM's history.

After the split, the small commit's own file list is the scope of that slice.
Judge it with "Carry, rewrite, or drop", with "Leave these changes out of the device delta",
and with "What tarballs often get wrong".
A path on the drop list needs that name list and a "drop" line in the notes, not a full read of the
diff.
Record the path, the decision, and the commit that landed it in the handover notes `general` asks
for, outside the kernel repo. The next pass starts from those notes and the next untouched slice.

Not every agent can launch a subagent.
Do this work in the current session when it cannot: finish one slice, write the decision down,
then open the next.
When the agent can launch subagents, use one for a job that would bring a large diff back into this
session:

- The whole-delta name list is too large to group here.
  The subagent takes one directory's names and returns the slice groups.
  It does not return file contents.
- A split commit is large enough that its diff would crowd this session.
  The subagent returns carry, rewrite, or drop, plus one line of why.
  It does not return the diff, and it does not commit on this branch.
  Several of these can run at once, because they only read.

This session keeps the notes and lands the commits, in order, on one tree.
A name list that already fits, or a slice of a few files about to be committed,
stays in this session.

## What tarballs often get wrong

- Incomplete trees: Missing specific drivers or submodules
- No useful history: ACK/SoC/OEM changes flattened into one tree
- Not bit-identical to the shipped boot image, even when the drop looks "complete"
- Proprietary DT under `dts/vendor` (or equivalent) which is outside of the kernel tree
- Build glue aimed at the OEM's internal Android version, not yours
- Whole submodules imported with ODM/OEM additions mixed in,
  so the device delta cannot be separated from the upstream base
- Build-time options the shipping device needs that stay at the OEM's internal default,
  or that are enabled only in a defconfig you are not building
- Some files use CR/LF line endings wrongly, so run `dos2unix` on them
- A UTF-8 BOM, UTF-16, or a flipped executable bit on some files
- A Kconfig or patch committed with stray leading `+` diff markers, so it will not parse
- A dangling `#include` of a file the OEM cleaned out and did not publish

Repair packaging damage as part of getting a usable import.
Those defects are not the device delta.

## Leave these changes out of the device delta

- Random cherry-picks from upstreams, often without clear reason or commit metadata
- Leftover code for early engineering device variants (EVT/DVT and similar) that never shipped
- Optimizations written only for the OEM's own Android framework
- Components irrelevant to hardware, such as an added filesystem driver
- Style-only changes with no behavior change: new code in the wrong style, existing code restyled,
  lines added or removed, whitespace changes, and switches between tabs and spaces
- Log prints made more verbose
- Build-time options added to the code, unused by any shipping device
- Components added only for debugging
- Changes for hardware this device does not have
- Display and touch panel drivers inherited from SoC vendor engineering devices,
  unless this device still uses those panels
- Changes for third-party peripherals that are not part of the shipping device,
  such as a partner dock

Usually drop changes under these paths:
- `fs`, except `fs/pstore/`
- `kernel/sched`
- `mm`
- `net`

Usually drop changes to these components:
- Android Binder

## Repair a rewrite, a copied subsystem, or a reimplementation

- A full rewrite of an existing path. Import that rewrite under a different name.
- An entire subsystem copied so device-specific changes can live in the copy.
  Apply those changes to the original subsystem instead.
- An existing feature ignored and reimplemented. Use the existing feature.

## Carry, rewrite, or drop

The device delta is what you carry forward.
While curating, drop changes a custom ROM never uses on this device.
A rewrite, a copied subsystem, or a reimplementation is handled in
"Repair a rewrite, a copied subsystem, or a reimplementation".

Carry when it still applies:
- SoC, board, and device DTs, and early bringup (clk, regulator, machine)
- Defconfigs or config fragments, and known-good config deltas
- Code changes in the drivers this device uses
- Unique drivers/modules for the *shipping* device,
  including out-of-tree modules the hardware still needs (paths often move;
  the *capability* is what you carry)

Do not ignore code changes inside drivers that already exist.
This is especially important for the audio, camera, and display stacks.

## Reconcile OEM edits to drivers the base already has

Split the delta into drivers the new base lacks, and drivers it already has.
Import a missing driver. Do not import the OEM's older copy of a driver
the base already carries. That copy downgrades the base.

Isolate the OEM's real change, then apply it to the base's newer file
as a guarded, additions-only edit.
When the drop flattened a whole subsystem, diff the drop's copy against
the same upstream baseline the OEM started from, then carry only that
difference.
"Favor the side that owns the file" still decides conflicts.

ODM/OEM edits to SoC components they barely customize, such as the GPU,
are usually optimizations and often optional.
Still read them. Do not drop them unread.

Do not drop a driver from its name alone.
Check whether this device uses it, for example in the device trees.

A leftover config symbol is inert while its driver is absent.
It goes live when that driver or its Kconfig is imported,
and then builds a driver the board does not use.
After importing a driver, re-check each board fragment against that board's
device tree.

Keep Makefile `obj` order, and GKI `modules.load` or `modules.order`,
when a later driver depends on hardware state, or on procfs or sysfs
entries, left by the driver loaded before it.

Rewrite on the new base when APIs or subsystems moved (common across majors:
ION <-> DMA-BUF, techpack/layout churn, GKI module boundaries).

Work on one subsystem at a time.

Drop rather than fight:
- Changes listed in "Leave these changes out of the device delta"
- OEM kernel hacks that only existed to paper over a bad userspace
- Stale build glue that the new tree or inline/Kleaf setup replaces

## Import the device delta in dependency order

Import in this order, so a later slice can depend on an earlier one:
- Platform Kconfig
- defconfigs and config fragments
- `drivers/of`
- Device trees
- Early kernel setup
- CPU
- `drivers/clk`
- GPIO and pinctrl
- Regulator
- Serial
- Storage
- Thermal
- Other SoC changes
- Power supply
- USB
- Other PMIC changes
- Firmware
- I2C and SPI
- Backlight
- Display
- Touchscreen
- Audio
- Camera
- Everything else

## The commit that introduces a new component stays that component

Do not mix build fixes or behavioral changes into the commit that introduces
a new component. Only code formatting is allowed there.

## Keep the device delta maintainable

- Adapt the device to follow common behaviors and to use common components when possible.
- Add config changes as fragments, and include those fragments in the build.
  Do not edit existing configs directly.
- Add device-tree changes as overlays on the SoC vendor trees
  (`kernel-making-overlayed-dts`).
- Guard device-specific code changes, for example
  `#if IS_ENABLED(CONFIG_MACH_OEM_DEVICE1) || IS_ENABLED(CONFIG_MACH_OEM_DEVICE2)`.
  `CONFIG_MACH_*` is usually bool, so `defined()` and `IS_ENABLED()` match today.
  `IS_ENABLED()` is still the kernel test if that option ever becomes a tristate.
  Ideally, these should only show up as additions on `git diff`, not deletions.

A full rewrite, a copied subsystem, or a reimplementation from a tarball is handled in
"Repair a rewrite, a copied subsystem, or a reimplementation".

- When you add a heavily changed component, import it as a separate component.
  Do not import those changes into the existing component.
- Import large device-specific functions into a separate source file,
  and call those functions from the existing file. Do not mix them into existing source files.
- Organize device-specific components, and rename any whose name is confusing.

## Favor the side that owns the file

- Shared core or SoC files: favor the new base unless you can explain a device-specific fix.
- Device DT, local config fragments, and unique drivers: favor your side,
  then re-check against new bindings and configs.
- Do not resolve by blanket `-X ours` / `-X theirs`. A rebase that "completes" with the wrong side
  kept is worse than a conflict left open.

## Re-apply a noisy history as a curated series

Large histories full of noise are often clearer to re-apply as a curated patch series on the new
base than to `git rebase` every commit blindly.
Draw each slice from the file list first ("Read the vendor drop one slice at a time").
Preserve useful commit metadata when you can (see `general` on importing from other repositories).
The goal is a readable device delta on a known base, not a perfect replay of every dead end.

## Boot a minimal OS before changing another variable

- Rebuild and boot a minimal Android OS (e.g. recovery) before chasing full-system feature work.
- Expect defconfig, module lists, DT bindings, and out-of-tree paths to need a pass even when the
  git rebase was "clean".
- Do not mix a major-base rebase with unrelated bringup
  or cleanup in the same testing cycle -- one variable at a time.

## Keep a GKI image update separate from a device rebase

On GKI 2.0-style setups, the generic kernel image and the vendor/device modules may move on
different cadences.
Updating vendor modules for a new GKI ABI is not the same problem as rebasing a classic monolithic
device kernel onto a new ACK/SoC tag.
Keep those updates separate, and test the ABI surface explicitly.

## A community kernel is not the OEM delta

Community trees often refactor interfaces that ODM/OEM drivers expose,
and sometimes reimplement those pieces.

When you use a community kernel as a reference, separate those later changes
from the OEM device delta.
Keep the OEM driver interface as the device delta.
Later community refactors are optional follow-up work.

## Restore Qualcomm techpack and vendor device-tree repos before extracting the delta

Qualcomm techpack modules and vendor device trees sit outside the kernel repo.
The layout is in `kernel-general` and `soc-qualcomm-general`.

If the kernel-repo portion of an OEM drop contains a whole techpack module
or a whole vendor device-tree directory, import those changes onto the matching
version of the matching repos, then extract the device delta.

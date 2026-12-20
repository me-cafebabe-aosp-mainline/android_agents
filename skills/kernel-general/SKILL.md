---
name: kernel-general
description: >-
  Android kernel orientation: pre-GKI vs GKI 1.0/2.0 and related subsystem
  shifts (ION/DMA-BUF, SDCardFS/FUSE, FBE), common AOSP paths for trees,
  DTs, modules, and defconfigs, OEM kernel tarball intake, slicing a
  large vendor-drop commit from its file list, keeping deprecated
  kernels on ACK/SLTS, rebasing device deltas onto ACK/SoC bases
  (including GKI image vs vendor modules), keeping that delta maintainable
  (config fragments, overlay dtsi files, guarded code, separate files,
  and clearer component names), and inline builds via CodeLinaro,
  LineageOS, and Kleaf. Use when classifying or locating an Android
  kernel tree, importing an OEM kernel release tarball, splitting that
  vendor-drop commit into slices, rebasing or updating a device/family
  kernel, keeping a device delta maintainable,
  maintaining an old major, or wiring inline/Kleaf kernel builds.
---

# Kernel general

For device kernel bringup and choosing a base kernel, see `device-bringup-overview`.

## Kernel categories

- Early 3.x: one branch covers multiple Android versions
- 4.14 and earlier: pre-GKI kernels
- 4.19: early GKI development kernel; still mostly used the legacy way
- 5.4: GKI 1.0. In practice still not generic enough, and does not yet behave like a real GKI kernel
- 5.10 onwards: GKI 2.0
- 4.14 onwards: ION v1 -> ION v2
- 5.4 onwards: ION -> DMA-BUF
- 5.4 onwards: SDCardFS deprecation
- `android12-5.4` onwards: FUSE passthrough
- 4.14 onwards: FBE v2 + Metadata encryption mechanisms for userdata

## Common styles for kernel trees

Kernel tree paths in an AOSP tree:
- SoC base kernel from the SoC vendor: `kernel/msm-4.19`
- Device-specific kernel: `kernel/<oem>/<device>`
- Device-family kernel: `kernel/<oem>/<platform>`
- Community-maintained mainline kernel per SoC family: `kernel/mainline/<SoC>-mainline` (matches the
  org name)

Linux device trees:
- Usual device-specific DTs: `arch/arm64/boot/dts/<SoC>/<device>`
- SoC-vendor proprietary DTs: `arch/arm64/boot/dts/vendor` ->
  `vendor/<SoC vendor>/proprietary/devicetrees` in the Android BSP tree

Driver modules:
- In-tree modules (may be symlinks): `drivers/staging/prima`, `techpack/audio`
- Out-of-tree modules: e.g. `vendor/qcom/opensource/audio-kernel` in the AOSP tree

Kernel configurations:
- SoC defconfig: `arch/arm64/configs/(vendor)?/<SoC>_defconfig` (Note: Qualcomm devices normally use
  the `-perf` variant)
- LineageOS device-specific defconfig (rarely used today):
  `arch/arm64/configs/lineageos_<device>_defconfig`
- Device-specific config fragments: `<device family>.config` and `<device>.config` in-tree,
  in subdirs, or out-of-tree

## Keeping deprecated kernels alive

In addition to "Minimal kernel requirements" in `device-bringup-overview`:

- Bring compatibility fixes for latest Clang/LLVM toolchain, device-tree compiler, OpenSSL library,
  and other build dependencies.
- Bring CVE fixes from a supported ACK branch.
- Take SLTS updates from organizations such as CIP and OpenELA.

## Do not keep developing on an OEM kernel tarball

OEM (or ODM) "kernel source" drops are often a tarball, not a git history.
Treat them as **source intake**, then move to a known public base -- do not live on the tarball long
term.
For the prove-then-rebase loop, see "OSS kernel bringup flow" in `device-bringup-overview`.
For commit provenance when importing, see `general`.

Conceptual flow:

1. **Prove the drop** -- unpack, build with the OEM's stated defconfig/fragments,
   and boot that artifact on a working OS before cleanup or rebase.
   A tarball that does not rebuild is evidence, not a base.
2. **Snapshot in git with provenance** -- import as a vendor-drop commit (or tag): download URL
   or portal name, build/firmware id, date, and path inside the archive.
   The tarball is a snapshot; do not invent fake history for it.
   How to split that snapshot without inventing OEM history is
   "Read the vendor drop one slice at a time".
3. **Identify the real base** -- kernel version, ACK-like markers, SoC defconfig/techpack layout,
   and DT style point at an ACK + SoC generation.
   Use that to pick a public 1+2 base (see rebasing below), not to stay on the dump.
4. **Separate the device delta** -- SoC, board, and device DTs; defconfigs or config fragments;
   code changes in the drivers this device uses; and unique drivers/modules for the *shipping*
   device. While curating, drop changes a custom ROM never uses on this device.
   The catalog is "Leave these changes out of the device delta" below.
   That delta is what you carry forward.
5. **Rebase or re-apply onto a public base** -- replay the delta onto ACK/SoC (or a clean community
   tree) one slice at a time, each slice in its own commit.
   See "Read the vendor drop one slice at a time". Prefer that over growing commits on top of the
   raw import forever.
   Format the imported code and fix its other style issues in their own commits,
   separate from the behavior change.
6. **Stop depending on the tarball** -- once the public-base tree builds and boots,
   the OEM drop is reference material, not the day-to-day tree.

### Read the vendor drop one slice at a time

A vendor-drop commit is often the whole OEM delta in one diff.
That diff fills an agent session before any curation.
Read the file list, split the delta into small commits, and judge one slice at a time.

Two shapes:

- The OEM names the public SoC tag and puts the import commit on top of it.
  Xiaomi does this; see `oem-xiaomi`. The OEM delta is that one commit.
  Its file list is `git show --name-only` on the import.
  `git diff <parent> <import>` is the same delta.
- Most OEMs publish a flattened tree whose import commit has no such parent.
  Step 3 picks the public base.
  The file list is `git diff --name-only <base> <drop>` between the two trees.
  When that import is the root commit, `git show` on it is the whole kernel.
  A three-dot range (`A...B`) needs a merge base, so use it only when the import's parent is the
  public base.

Tag the untouched import before changing it. That tag is the provenance snapshot from step 2.

On a branch that starts at the public base, split the delta into smaller commits before any carry,
rewrite, or drop judgment. Decide each slice from the file list, not from the hunks.
A slice is one component as the paths name it: one device DT plus the dtsi it includes,
one defconfig or fragment, one driver directory.
A DT, a defconfig fragment, and a driver are one slice when the names show one feature.
A directory whose name list is still many components is not a slice yet.
Go one level down, and commit only then. Each split commit says it was split from that tag.
The tag remains the OEM snapshot. The split commits are not the OEM's history.

After the split, the small commit's own file list is the scope of that slice.
Judge it with the carry set in "What to carry, rewrite, or drop",
with "Leave these changes out of the device delta",
and with "What tarballs often get wrong". A path on the drop list needs that name list
and a "drop" line in the notes, not a full read of the diff.
Record the path, the decision, and the commit that landed it in the handover notes `general` asks
for, outside the kernel repo. The next pass starts from those notes and the next untouched slice.

Format the imported code in its own commit, from the replayed result.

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

### What tarballs often get wrong

- Incomplete trees: Missing specific drivers or submodules
- No useful history: ACK/SoC/OEM changes flattened into one tree
- Not bit-identical to the shipped boot image, even when the drop looks "complete"
- Proprietary DT under `dts/vendor` (or equivalent) which is outside of the kernel tree
- Build glue aimed at the OEM's internal Android version, not yours
- Whole submodules imported with ODM/OEM additions mixed in,
  so the device delta cannot be separated from the upstream base
- Build-time options the shipping device needs that stay at the OEM's internal default,
  or that are enabled only in a defconfig you are not building

### Leave these changes out of the device delta

- Random cherry-picks from upstreams, often without clear reason or commit metadata
- Leftover code for early engineering device variants (EVT/DVT and similar) that never shipped
- Optimizations written only for the OEM's own Android framework
- Components irrelevant to hardware, such as an added filesystem driver
- Style-only changes with no behavior change: new code in the wrong style, existing code restyled,
  lines added or removed, whitespace changes, and switches between tabs and spaces
- An entire subsystem copied so a small device-specific change can live in the copy
- Log prints made more verbose
- Build-time options added to the code, unused by any shipping device
- Components added only for debugging
- Existing features ignored and reimplemented unnecessarily
- A full rewrite of an existing path to hold a small change
- Changes for hardware this device does not have
- Changes for third-party peripherals that are not part of the shipping device,
  such as a partner dock

### Licensing and redistribution

Kernel code is usually under GPL-family terms, but the archive can still mix non-redistributable
bits or incomplete corresponding source.
Record where the drop came from, do not redistribute what you cannot justify,
and prefer moving unique device work onto a clearly redistributable public base.

## Rebasing a kernel tree

In addition to "OSS kernel bringup flow" in `device-bringup-overview`.

Prefer rebasing device (or family) commits onto a newer base over merging the new base in.
Do not merge a higher major kernel version onto a lower major "stable" branch -- retarget the branch
to the new major instead.

### Typical base stack

Most Android device kernels are layered roughly like this (bottom -> top):

1. ACK (`androidXX-Y.Z` and related tags)
2. SoC vendor / CodeLinaro (or equivalent) deltas on that ACK
3. OEM/ODM productization
4. Device- or family-specific community commits

A "rebase" in this series usually means: take layer 4 (and only the still-useful parts of layer 3)
and replay it onto a newer layer 1+2.
Choosing that newer 1+2 is the same judgment as picking a base in the OSS kernel bringup flow:
Android platform fit, tree quality, and driver similarity.

### When rebasing is the right move

- The current major can no longer meet the target Android version (FCM, BPF,
  and related requirements).
- A cleaner or better-maintained SoC/ACK base exists for the same generation (or a deliberate move
  to a newer generation).
- Tracking security and bugfix on the *same* major (ACK tags, SoC updates,
  CIP/OpenELA where applicable) without changing the story of the tree.
- After bringup has proven which commits are load-bearing, and temporary hacks should be dropped
  or rewritten on the new base.

### What to carry, rewrite, or drop

Carry when it still applies:
- SoC, board, and device DTs, and early bringup (clk, regulator, machine)
- Defconfigs or config fragments, and known-good config deltas
- Code changes in the drivers this device uses
- Unique drivers/modules for the *shipping* device,
  including out-of-tree modules the hardware still needs (paths often move;
  the *capability* is what you carry)

Rewrite on the new base when APIs or subsystems moved (common across majors: ION <-> DMA-BUF,
SDCardFS -> FUSE, techpack/layout churn, GKI module boundaries).

Drop rather than fight:
- Changes listed in "Leave these changes out of the device delta"
- OEM kernel hacks that only existed to paper over a bad userspace
- Stale build glue that the new tree or inline/Kleaf setup replaces

### Conflict mindset

- Shared core or SoC files: favor the new base unless you can explain a device-specific fix.
- Device DT, local config fragments, and unique drivers: favor your side,
  then re-check against new bindings and configs.
- Do not resolve by blanket `-X ours` / `-X theirs`. A rebase that "completes" with the wrong side
  kept is worse than a conflict left open.

Large histories full of noise are often clearer to *re-apply as a curated patch series* on the new
base than to `git rebase` every commit blindly.
Draw each slice from the file list first ("Read the vendor drop one slice at a time"). Preserve
useful commit metadata when you can (see `general` on importing from other repositories);
the goal is a readable device delta on a known base, not a perfect replay of every dead end.

### Keep the device delta maintainable

- Adapt the device to follow common behaviors and to use common components when possible.
- Add config changes as fragments, and include those fragments in the build.
  Do not edit existing configs directly.
- Add device-tree changes as overlay `.dtsi` files,
  and include those files in the device-specific DT. Do not edit existing device trees directly.
- Guard device-specific code changes, for example
  `#if defined(CONFIG_MACH_OEM_DEVICE1) || defined(CONFIG_MACH_OEM_DEVICE2)`.

A copied subsystem or a rewritten path is noise when a tarball made it only to hold a small device
change. Split the component out when the device delta on it is already large.

- Import a heavily changed component as a separate component.
  Do not import those changes into the existing component.
- Import large device-specific functions into a separate source file,
  and call those functions from the existing file. Do not mix them into existing source files.
- Organize device-specific components, and rename any whose name is confusing.

### After the rebase

- Rebuild and boot a minimal Android OS (e.g. recovery) before chasing full-system feature work.
- Expect defconfig, module lists, DT bindings, and out-of-tree paths to need a pass even when the
  git rebase was "clean".
- Do not mix a major-base rebase with unrelated bringup
  or cleanup in the same testing cycle -- one variable at a time.

### GKI-shaped trees

On GKI 2.0-style setups, the generic kernel image and the vendor/device modules may move on
different cadences.
Updating vendor modules for a new GKI ABI is not the same problem as rebasing a classic monolithic
device kernel onto a new ACK/SoC tag -- keep those updates separate
and test the ABI surface explicitly.

## Inline kernel building support

This is a CodeLinaro and LineageOS add-on.

Pure AOSP does not support building kernels inline;
it only accepts kernels built with its dedicated kernel build system.

CodeLinaro keeps most of the inline kernel build rules in `AndroidKernel.mk` at the root of its
kernel trees.

For LineageOS-based distributions, see `vendor/<distribution>/{build,config}/` for the inline kernel
build rules.

The latest LineageOS has added support for building GKI 2.0 kernel trees using the Kleaf kernel
build system during build bootstrap.

Building an old kernel generally requires specifying an older toolchain,
or applying the necessary backports and fixes in the kernel tree.
Without one of those, the build fails with a large number of errors.

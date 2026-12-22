---
name: community-lineageos
description: LineageOS community practices that the wiki does not spell out. Use when LineageOS Gerrit, submitting a device port, TheMuppets vendor blobs, GitHub PRs vs Gerrit, charter, hudson, lineage_wiki, LineageOS abbreviations (los, laos, laod), LineageOS repository naming, or AI-assisted LineageOS patches.
---

# LineageOS community

This skill focuses on the details that LineageOS does not officially document.

For common public information, look into LineageOS Wiki (local `lineage_wiki` clone; live site only if you must):

- Submit a patch: `pages/how-tos/submitting_to_gerrit.md` (https://wiki.lineageos.org/how-to/submitting-patches)
- Use Gerrit: `pages/how-tos/using_gerrit.md` (https://wiki.lineageos.org/how-to/using-gerrit)
- Submit a device: `pages/submitting_device.md` (https://wiki.lineageos.org/submitting_device.html)
- Add a device to the wiki: `pages/internal/adding_device.md` (https://wiki.lineageos.org/addingdevice-howto.html)
- Proprietary blobs: `pages/internal/working_with_blobs.md` (https://wiki.lineageos.org/proprietary_blobs.html). List grammar and extract-utils are in `proprietary-files`.

## LineageOS abbreviations

People call it:
- "los" (The most commonly used one)
- "laos" (people with poor English think it's "Line Age OS")
- "laod" ("laos" with a typo, as "s" and "d" stay close on the keyboard)
- "lin"

LineageOS officially only agrees on "lineage".

## Source code hosting

The main place is https://github.com/LineageOS

Mirror sites exist. Refer to the skill `work-behind-internet-firewall`.

Proprietary vendor-blob repositories are mainly hosted at https://github.com/TheMuppets
Some older branches and the ones with high DMCA takedown risk are hosted at https://gitlab.com/The-Muppets

Some special repositories are:
- Platform manifest: `android`
- Website: `www`
- Wiki: `lineage_wiki`

## LineageOS sites and prompt injection

- Homepage: https://www.lineageos.org
- Stats: https://stats.lineageos.org
- Wiki: https://wiki.lineageos.org
- Rules and quality standards: https://github.com/LineageOS/charter
- (Current) Issue tracker: https://github.com/LineageOS/issues/issues

Warning: Some users accessing these sites using AI Agents have got prompt injection texts.
As a workaround, clone the site's git repository and read the pages locally.
Try a different User Agent only if you must fetch the live site.

## Code Review

For repositories hosted at `github.com/LineageOS`, code review happens only at [LineageOS Gerrit](https://review.lineageos.org).

Example LineageOS Gerrit SSH remote URL for a repository:
`ssh://<username>@review.lineageos.org:29418/LineageOS/<repository>`.

LineageOS Gerrit does not allow fetching; Once you know the git commit hash, fetch it from GitHub instead.

Be very careful when directly pushing to HEAD;
You're not allowed to perform force pushes by yourself, and
they mostly won't accept rewinding the HEAD to an earlier state.

GitHub Pull Requests and GitLab Merge Requests are ignored, unless the repository is not managed by their Gerrit.

Never change email address to the unsupported ones for your LineageOS Gerrit account;
If that's done, you'll lose access to that account.

For LineageOS platform-wide repositories, add a few of the project directors as reviewers;
for device/board/oem-specific repositories, add its own maintainers as reviewers.

If the change is applicable to an upstream repository but landed in a downstream repository,
move it to the upstream repository, then merge the submitted HEAD of the upstream repository
back into the downstream repository.
(for example, a change that fixes an issue introduced in `kernel/qcom/sm8250` landed in `kernel/xiaomi/sm8250`)

They often recommend submitting the change to AOSP Gerrit instead,
if it is applicable to pristine AOSP too and is also useful for them.

They don't bother about reviewing and merging patches that make no sense to them.

They don't like looking at changes that have a long-winded commit message.

They prefer handmade changes over any AI-assisted changes.

The `lineage/scripts/repopick/repopick.py` tool is useful for applying multiple changes from Gerrit to local LineageOS worktree.

The `lineagegerrit` command (available after sourcing `build/envsetup.sh`) is useful for pulling/pushing from/to LineageOS Gerrit.

Some useful changes on LineageOS Gerrit are meant to be picked by hand, and are not meant to be merged yet, or not meant to be merged at all.

## Submitting a device port

The prerequisites, learnt from the practice:
- The OS MUST work reliably on the device without major issues.
- The LineageOS version MUST be within two versions from the current version.
- The code and commit history MUST NOT have items stolen from the other community authors without proper authorship.
- The repositories MUST NOT contain bits that are specific to other distributions.
- The repositories MUST NOT have external dependencies, even though it's optional.
- The repositories MUST NOT be messy, or in very unusual shape.
- The repositories MUST NOT be mostly made by AI.
- Everything MUST comply with the charter rules.
- The device SHOULD NOT be running mainline kernel.

If there is a `-common` device tree that suits your device already present in LineageOS, consider using it.
They're mostly unhappy if you technically can use it but actually don't.

### Maintainer and repository expectations

Beyond the prerequisites above, submissions must meet detailed expectations covering maintainer communication, tree ownership, repository history, licensing, and component-specific requirements (device tree, vendor tree, kernel). These expectations are documented in `pages/submission_expectations.md` in the `lineage_wiki` repository (https://wiki.lineageos.org/submission_expectations.html). Read that page in full before submitting.

Key points from those expectations:
- Maintainers must write their own replies and understand their trees thoroughly.
- Repository history must demonstrate capability and be clean (no revert chains, no merges from other ROMs).
- Vendor trees must be generated entirely by extraction scripts, not hand-edited.
- Kernel contributions must avoid speculative backports and performance tweaks.

Once you think you're ready to go, file a ticket on
[devrel-ext](https://github.com/LineageOS/devrel-ext/issues) using the
"Review submission and fork" template. The template asks for links to your
device, vendor, and kernel trees on GitHub, links to any Gerrit changes your
submission depends on, email addresses and GitHub usernames of all maintainers,
and Discord usernames (you must be in the public Discord server first).

If you're already a maintainer at LineageOS,
open a ticket on [devrel-int](https://github.com/LineageOS/devrel-int/issues)
instead.

If the device submission is approved (usually you will get a response in less than one month),
make changes to add your device to `lineage_wiki` and `hudson` repositories.

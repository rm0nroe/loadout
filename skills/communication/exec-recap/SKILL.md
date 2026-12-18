---
name: exec-recap
description: Summarizes what shipped in a version range, date range or commit range as a plain-language TLDR for a non-technical executive who has never seen the project. Use when the user asks for a TLDR, recap, summary or "what changed" for executives, leadership, stakeholders or a non-technical audience, across versions ("1.6 to 1.7"), a time window ("last two days", "since Oct 1") or commits ("since a1b2c3d", "between two hashes").
---

# Exec recap

Turn a range of work into a recap a busy executive who has never heard of the product reads in under a minute. Every claim traces to a release note, merged PR or commit; the wording carries none of the engineering.

## 1. Pin the range

Start with the evidence the user provided. With release notes, an exported change log or a supplied range alone, summarize the covered work directly. Name gaps in coverage and leave unknown release or deployment status open. Skip repository steps when no repository is in scope.

For a repository, use the project's version control and available read tools. The commands here illustrate Git. Use the requested repository and branch. Otherwise resolve its actual default branch from the provider or the remote HEAD. Select the remote associated with that repository, including on forks. Fetch tags and the selected branch when access allows. Use the verified tip as `<tip>` below. For a local-only repo, use the confirmed local branch or requested commit. Disclose any limits on freshness. If several branches fit and the choice affects the answer, ask instead of guessing.

Use the available provider's release and merge records. Commands beginning with `gh` below are optional GitHub examples. Other providers can supply equivalent records through an API, CLI or export. Without them, use reachable tags, changelogs and commit history. Explicitly distinguish committed work from confirmed releases. Never infer deployment from a merge.

- **Versions** ("from 1.6 to 1.7.1", "since 1.5"). Read the release list (`gh release list -L 50`; no GitHub releases: tags plus `CHANGELOG.md`). **From** = the first release of the starting line ("from 1.6" means 1.6.0); **To** = the version named, or the latest release when none is. If **To** is not released yet, the recap ends at the latest release and the first line says so plainly ("The latest release is 1.7.0. There is no 1.7.1 yet."). Commits = `<tag before From>..<To>`, plus `<latest-tag>..<tip>` as pending work.
- **Dates** ("last two days", "this week", "since Oct 1", "Oct 1 to Oct 7"). Calendar days in the user's local time zone, today counted as day one ("last two days" = yesterday and today); an open end runs to now. Releases = those whose `publishedAt` falls in the window (`gh release list -L 50 --json tagName,publishedAt`; `publishedAt` is UTC, so convert to the user's zone before comparing). Commits = `TZ="$zone" git log "$tip" --since="$start" --until="$end"` (git reads the window in the process time zone).
- **Commits** ("since a1b2c3d", "between a1b2c3d and e4f5a6b"). Confirm each hash exists (`git cat-file -e <sha>^{commit}`) and that the first is an ancestor of the second (`git merge-base --is-ancestor A B`; swap them when given in reverse). "Since A" = `A..<tip>`, A itself excluded; "between A and B" = `A..B`. Releases = tags in that span (`git tag --merged B --no-merged A`); a release tagged on A itself stays out, like A.

For a commit range, stop if an endpoint is missing or the histories are unrelated. A date range can include releases even if it contains no commits. If no records cover the requested range, say so.

## 2. Gather the facts

- Read fresh release notes for the range, for example `gh release view <tag> --json body -q .body`. Use supplied notes when they cover the selected range.
- Read every commit in range that no release covers: `git log --format='%h %ad %s%n%b' --date=short <range>`, and the merged PR body behind it when there is one (`gh pr list --state merged --search <sha>`). This work becomes themes like any release, and the status line names which themes are finished but not yet released. Only claim nothing is pending if the evidence covers the full range.
- Status facts come only from evidence in this session, the artifacts (release notes stating builds are attested count), or the user's own word: where it is installed and verified, build attestation, what is pending. A fact you lack is left out. When the installed release is newer than the range's end, say "the latest release, which includes all of this".
- Done when each release-note bullet and each uncovered commit in range is accounted for: used in a theme, or dropped as invisible to an executive (checksums, upgrade commands, version bumps, CI, docs-only changes, internal refactors with no visible effect).

## 3. Write it

Format, in this order:

1. **First line**: the range as resolved, in the user's terms ("Here's 1.6.0 through 1.7.0:", "Here's Oct 6 to 7, five releases:", "Here's everything since a1b2c3d (Oct 6):"), plus the unreleased-version note from step 1 when it applies.
2. **Title**, bold: `<Product>, <first date> to <last date>: what changed`, dates taken from the first and last release or commit in range (one date when they fall on the same day), with the month written once when both dates share it ("Oct 6 to 7").
3. **Orientation**, two sentences: what the product does for its users, in words an outsider knows; how many updates shipped in the range (releases, or changes when the range is mostly unreleased commits) and their overall theme (reliability, polish, speed).
4. **Themes**, a numbered list of 3 to 5. Group bullets by the benefit people feel, never one item per release. Each item: a bold outcome label of two to four words ("Safer undo.", "Upgrades no longer get stuck."), then one or two sentences on what people notice now. The label covers every sentence under it ("Everyday fixes" when visual and non-visual fixes share an item).
5. **Status**, one bold-labeled line: where it is live and verified, whether downloads are verifiable, and any finished work waiting on the next release.

Plain-language rules:

- Translate every term an outsider would stop on: for example, a plugin becomes "built-in controls", a bundled coding agent becomes "the built-in AI assistant", a config conflict becomes "upgrades got stuck". Product and company names stay.
- Leave out file names, commands, flags, config keys, hashes, issue numbers, and version numbers inside theme items (versions belong only in the first line).
- Describe the effect on people, past to present: "Small windows no longer show a stray colored band at the top."
- Calm, factual verbs. Superlatives and hype words stay out.
- Commas, periods and parentheses carry the punctuation; no em dashes.

## 4. Check before sending

- **Trace**: every theme sentence maps to a release-note bullet, a merged PR or commit in range, or a verified session fact.
- **Outsider read**: reread as someone who never saw the repo; any word that needs a glossary gets translated.
- **Length**: the recap fits on one phone screen, about 200 words.

## Example from fictional release notes

> **Field Journal, Oct 6 to 7**
>
> Field Journal lets inspection teams record findings on site. Three updates made offline work easier.
>
> 1. **Fewer lost edits.** Closing the app during an inspection now saves the draft on the device.
> 2. **Clearer sync status.** Each report shows whether the office has received it.
> 3. **Faster retries.** Inspectors can resend one failed photo without uploading the whole report again.
>
> **Status.** The team published all three updates. Installation on field devices is unconfirmed.

<p align="center">
  <img src="assets/banner.svg" alt="Loadout: 14 agent skills in three field kits, built for the task" width="100%">
</p>

# loadout

Agent skills I use every day, cleaned up for other people. Small on purpose: each one does one job and was kept because it kept earning its place.

Start with a request in plain language. Each skill works on its own. Copy one complete skill directory into any agent that reads [Agent Skills](https://agentskills.io/specification), or point your agent at its `SKILL.md`. Keep its scripts and references beside it. The plugin is optional.

Skills use the tools your project already has. A local work file can be the entire tracker. A merge request can come from any forge. Read access to a linked record matters only when the task depends on it. If a required source cannot be refreshed, the agent stops before resuming. See [requirements](#requirements) for the few operations that need a runtime or specific access.

## Updating to 3.1.0

All 14 skills can run from their own folders. `write` recognizes merge requests and team chat, `clip` can prepare HTML when a desktop clipboard is unavailable, and `roundtable` can run in one conversation. For trackers without a reliable revision number, `checkpoint` can compare a consistent set of fields across agents.

Refresh the plugin or replace the copied folders and start a fresh session. For a plugin install, check the installed version is `3.1.0`. Existing 3.0.0 checkpoints remain readable. Keep the same revision method when resuming work.

### Upgrading from 2.x

The two commands `checkpoint-save` and `checkpoint-load` now share one [checkpoint](skills/productivity/checkpoint/SKILL.md) skill. Use `checkpoint save OPS-17` or `checkpoint load OPS-17`. The separate `checkpoint-list` command shows active keys. Existing files stay in place. To consolidate earlier saves, identify the files for one ticket, reconcile them with current work and ask for a new save linking those files under **Supersedes**. Keep any original files that the links point to.

Version 3.0.0 added `issue-verify` and `improvement-loop`. If you copied older Loadout skills by hand, retire only your verified old Loadout copies. Other packages may provide similarly named commands.

## Install

For example, copy `skills/engineering/issue-verify/` into your agent's skills directory. Then ask it to verify a bug report against the code or evidence you supply.

For a plugin installation, choose your host below.

Claude Code:

```bash
claude plugin marketplace add rm0nroe/loadout
claude plugin install loadout@rm0nroe
```

Codex CLI with plugin support:

```bash
codex plugin marketplace add rm0nroe/loadout
codex plugin add loadout@rm0nroe
```

Or install them as plain skill files for Claude Code, Codex and other agents with [skills.sh](https://skills.sh), picking the ones you want:

```bash
npx skills@latest add rm0nroe/loadout
```

In Claude Code, plugins from this marketplace don't auto-update by default. Turn it on in `/plugin` (Marketplaces tab, select `rm0nroe`, Enable auto-update), or update by hand with `claude plugin update loadout@rm0nroe`. In Codex, refresh the marketplace with `codex plugin marketplace upgrade rm0nroe`, then run `codex plugin add loadout@rm0nroe` again. Copied skill files are yours to edit, and `npx skills update` pulls new versions. Pick one way per runtime: installing both leaves you with every skill twice.

Upgrading from 1.x? The plugin was renamed from `rm0nroe-loadout` to `loadout` in 2.0.0, so skills are now `/loadout:<skill>`. Remove the old one first: `claude plugin uninstall rm0nroe-loadout@rm0nroe` (Codex: `codex plugin remove rm0nroe-loadout@rm0nroe`), then install `loadout@rm0nroe` as above.

Or copy a single skill folder into `~/.claude/skills/` for Claude Code or `~/.codex/skills/` for Codex.

Then, in any Claude Code session:

```
/loadout:write a Slack message: the deploy slipped to Friday
```

In Claude Code, skills installed as a plugin are namespaced (`/loadout:<skill>`). Copied into `~/.claude/skills/`, they run as `/<skill>`. Most also trigger on plain requests ("draft a PR description", "explain that simply").

In Codex, invoke a copied skill as `$write`, `$relay`, or `$checkpoint load OPS-17`. Start a fresh session after updating installed skills so the new names are discovered.

## Requirements

| Skill | Access and tools |
|---|---|
| `checkpoint`, `checkpoint-list` | Private local storage. Save and load require Python 3.9+ and fresh access to applicable sources. Only Git operations require Git. Listing needs directory read access alone. |
| `issue-verify`, `improvement-loop`, `roundtable` | Work from supplied evidence or the workspace. Use the project's own tools to implement and test. All three can run with one agent. |
| `write` | Python 3.9+ and private scratch files for verification and profile setup. Manual drafts can run without them and must be labeled. Optional profiles live in `~/.config/ghostwriter/` or `$GHOSTWRITER_HOME`. |
| `clip` | A rich clipboard on the intended device. A rendered draft or HTML file works when clipboard access is unavailable. The bundled converter uses Python 3. |
| `exec-recap` | Release records, a change log or repository history. |
| `docs-prune`, `slop-radar` | Source access or supplied evidence. Index verification needs the project's indexer. Live interaction checks need a browser. |
| `readme-banner` | Licensed outlines or a tool to create them, plus an SVG viewer. The optional helper uses Python 3.10+ and fontTools. |
| `relay`, `break-it-down`, `simplify` | The conversation or supplied material. |

## Communication

- **write**: drafts chat messages, emails, PR titles and bodies, review comments, commits, release notes, postmortems, tickets, articles, docs and site copy in your own voice. Keeps facts, code, identifiers and URLs byte-exact. Ask it to "set up my voice" for optional questionnaire onboarding; it proposes a private persona for your approval. No personal persona is bundled. Never sends.
- **relay**: writes a message for someone who was not in the conversation, so you can forward it as a handoff.
- **break-it-down**: rewrites the last reply as a direct explanation. Blunt point, numbered facts, the mix-up named, one rule. No metaphors.
- **simplify**: explains the last reply with one everyday analogy and numbered roles.
- **clip**: copies rich text through an available clipboard or prepares a formatted draft for manual copying.
- **exec-recap**: turns a version range, a date range ("last two days") or a commit range into a one-screen, plain-language recap for executives who have never seen the project. Every line traces back to a release note, PR or commit.

## Sessions

One ticket has one active file, such as `~/.local/share/loadout/checkpoints/acme-ops/OPS-17.md`. Set `LOADOUT_CHECKPOINT_DIR` to an absolute path for another private store. Scope identifies the owning project across worktrees. The key comes from your tracker, local backlog or a stable name you choose.

- **checkpoint save OPS-17** replaces the current handoff and links earlier versions under **Supersedes**. Identical saves do nothing. A concurrent change blocks the overwrite.
- **checkpoint load OPS-17** requires fresh evidence. A local backlog works offline. For a PR the agent must check the latest head, actual target and its current tip, review state and linked tickets. If a required source changed or cannot be checked, reconcile before resuming.
- **checkpoint-list** shows current keys grouped by scope, without opening old versions.

Keep team status in the PR description and the relevant work record. The [checkpoint helper](skills/productivity/checkpoint/references/sources.md) compares fresh observations supplied by your agent. When a provider lacks a complete revision identifier, agents can supply the same named fields and the helper calculates a digest. It never publishes status or restarts automated work. Sealed checkpoints remain with the controller that owns them.

## Engineering

- **issue-verify** checks each reported problem against current evidence, separating confirmed defects, prior fixes, inaccurate claims and unknowns.
- **improvement-loop** selects one measurable gap, compares options, implements within scope and checks the result before another iteration.
- **roundtable** compares four perspectives on a decision and turns the findings into an action plan. It can run sequentially or with authorized reviewers.
- **slop-radar**: audits a screenshot, URL or source tree for generic, AI-template design choices.
- **docs-prune**: finds stale docs so code indexers and knowledge graphs only see live content.
- **readme-banner**: designs a README hero banner as one self-contained SVG, wordmark converted to font outlines so it renders the same on every machine. Made this repo's banner.

## License

MIT. `write` includes third-party material under MIT; see its [third-party notices](skills/communication/write/THIRD_PARTY_NOTICES.md). The banner uses Saira Stencil One outlines; its [SIL Open Font License](assets/SAIRA-STENCIL-OFL.txt) is included beside the SVG.

## Release checks

Run `python3 tools/check-package.py <previous-release-commit>` before publishing. It checks skill names, bundled resources and the banner count and rejects a reused version. Run `python3 tools/test-checkpoint-contracts.py` and `python3 -m unittest discover -s skills/communication/write/tests`. Run `python3 -m unittest discover -s skills/communication/clip/tests` on any platform. The native text conversion test skips when `textutil` is unavailable.

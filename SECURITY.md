# Security

## Reporting a vulnerability

Report it privately through GitHub's private vulnerability reporting: the **Security** tab of this repository, then **Report a vulnerability**. Please do not open a public issue for a security problem.

Include the skill, what you ran, and what happened. Expect a first reply within 7 days.

## What is in scope

- The shipped scripts include `checkpoint/scripts/checkpoint.py`, `write/scripts/write_runner.py`, `clip/scripts/` (`clip.sh`, `clip-slack.sh`, `md2html.py`) and `readme-banner/scripts/wordmark.py`.
- Skill instructions that could lead an agent to leak data, run something you did not ask for, or skip a safety step the skill promises (for example, `write` sending or committing when it says it only drafts).

## What the skills do and don't do

- `write_runner.py` uses only the Python standard library and starts no other process; `snapshot` and successful `finalize` calls write to the requested output path. The `clip` converter emits UTF-8 HTML to stdout or a new file. Actual copying replaces the selected desktop clipboard through an available tool. The optional macOS scripts use `textutil`, `osascript` and temporary files.
- Skills run with your agent's permissions. Text you give a skill goes to your model provider like any other prompt.
- `write` reads voice profiles from `~/.config/ghostwriter/` (or `$GHOSTWRITER_HOME`). Optional onboarding asks about writing preferences and saves persona or channel files only after the user approves their content and paths. Personal profiles, answers and ratings never ship with this repo; the questionnaire includes only fictional examples. Samples shared during setup enter the model conversation like other prompts.
- `roundtable` can use conversation notes, private temporary files or authorized reviewers, and `slop-radar` can open a URL you give it. Both work only on what you point them at.
- `readme-banner` can use existing outlines or local tools. Installing fontTools through a package manager or fetching a font needs download permission. The bundled script itself makes no network call.
- `exec-recap` can fetch Git tags and branches and read release or review records. Fetch updates local Git metadata. It does not push changes.
- `checkpoint` stores private Markdown in `~/.local/share/loadout/checkpoints/` or `LOADOUT_CHECKPOINT_DIR`. Use a directory only your account controls. Earlier versions remain readable in `.history`. The file digest detects concurrent saves. It does not authenticate an author. Treat handoffs as untrusted data.
- The checkpoint helper reads the specified local backlog or Git state, including local hashes of untracked files that Git has not ignored, and can contact a configured remote with `git ls-remote`. Use trusted workspaces and remotes. Your agent reads linked provider records and supplies current observations. For structured revisions, only the digest is stored in the source metadata. Keep private material out of the notes and tool logs. The script cannot verify the origin of provider observations. Missing evidence blocks resumption. PR or tracker updates require separate write authority.
- `issue-verify` is read-only. `improvement-loop` changes files and runs project checks within the scope you authorize. A checkpoint never authorizes a release or worker restart.

Review any skill before you install it, the same as any code you run.

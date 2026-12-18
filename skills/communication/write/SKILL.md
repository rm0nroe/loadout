---
name: write
description: Draft or revise chat, email, pull or merge requests, review comments, commits, tickets, release notes, postmortems, articles, docs and site copy. Use for voice setup or ready-to-paste text. Never send or publish.
---

# Drafting in Your Voice

Draft in the user’s voice for the intended audience. The user brings facts, a ramble, a diff or a draft; you return text ready to paste. Nothing in it is invented. The runner works locally. Source material given to the agent follows its model and privacy settings.

Identify the requested deliverable and its actual destination from the request, supplied examples and project conventions. Use whichever authorized read tools expose the relevant facts. Local material is sufficient when it covers the request. No messaging service, forge account, profile, reviewer or other skill is required.

Use the closest of these eleven channels. The internal name `slack` covers team chat, and `pr` covers both pull and merge requests. Follow the destination's formatting and terminology. For unfamiliar platforms choose by message type with `--channel`. The rule sets are bundled references.

| Channel | Rule set | Read |
|---|---|---|
| Team chat | Ghostwriter | `references/slack.md`, then `references/tells.md` |
| Email | Ghostwriter | `references/email.md`, then `references/tells.md` |
| PR comment or reply | Ghostwriter | `references/pr-comment.md`, then `references/tells.md` |
| PR or merge request title and body | pr-creator | `references/pr.md` only |
| Commit message | repository conventions | `references/commit.md` only |
| Release notes, postmortem, ticket, article, docs, site copy | Sepia | `references/professional.md`, then that document's own card: `release-notes.md`, `postmortem.md`, `ticket.md`, `article.md`, `docs.md` or `site-copy.md`. Never `tells.md` |

`tells.md` applies to the three Ghostwriter channels only, never to PR titles/bodies or commit messages. The runner's checks are mechanical only; they never carry editorial taste.

## Hard limits

- Drafting and approved local voice setup only. Never send, post, publish, `git commit`, `git push`, rebase, restructure commits, or run `gh pr create` / `gh pr edit`. Read-only inspection (`git log`, `git diff`, `gh pr view`) is fine when it supplies facts.
- No AI attribution in any output, ever: no "Generated with <tool>", no AI `Co-authored-by` trailers, no session links. Never write them; the runner strips any that slip in and never echoes them in its reports.
- Never invent a name, number, date, link, decision, reason or test result. Leave `[placeholder]` for a missing fact, or ask one question when the fact is load-bearing.
- Keep open questions open. "maybe we drop the vendor" never becomes a decision.

## Voice setup

No personal voice ships with this skill. Without a local profile, the channel cards supply general editorial guidance, not a learned imitation of the user.

For "set up my voice", "build my persona", "onboard me" or a questionnaire request, follow [references/onboarding.md](references/onboarding.md) before the drafting workflow. This is a conversational questionnaire, not a runner subcommand; do not send setup requests to `route`. It proposes private persona and channel files for approval. Users can skip setup or return later.

## Drafting workflow

For verified drafts, use an available Python 3.9+ interpreter and the bundled `scripts/write_runner.py` (standard library). Resolve resources relative to this skill’s directory and place working files in private scratch space outside the user’s repo. Treat requests as data and pass them as a single literal argument. If Python or scratch space is unavailable, use the appropriate cards to produce a provisional draft only. Check protected text and claims against the supplied material by hand. Label the draft as manually reviewed with mechanical checks unavailable. Stop there. Never bypass a failed check or claim verification. Voice setup still requires its checks.

1. **Route.** `python3 scripts/write_runner.py route --request "<the user's ask>"` (or `--channel slack|email|pr-comment|pr|commit|release-notes|postmortem|ticket|article|docs|site-copy`). Exit 0 gives the rule set and card. Exit 64: ambiguous, ask which channel.
2. **Read the channel's files** from the table above, and nothing from another channel. Gather that card's read-only facts: the thread for a comment, the reply context for an email, the staged diff and recent history for a commit, the release range for release notes, the incident data for a postmortem, the code for docs. For professional documents, use 2 or 3 venue samples when available, and a long article, postmortem or doc gets the outline check in `professional.md`. Research only when the claims need a source the user did not supply, and cite only what was read.
3. **Voice.** `voice --channel <channel>`. Read the approved profile it reports (`soul.md`, then `<channel>.md`), including any shared persona the channel profile references. With no channel profile, use the reported persona fallback; with neither, use the channel card and any existing `soul.md`. Say which fallback was used and offer the questionnaire or samples in one line after the draft, without interrupting a writing request or repeating an offer declined in this conversation. `candidate_corpora` are unapproved imports: never read them while drafting. See `references/voice.md`.
4. **Snapshot.** Save what the draft must carry (the user's facts, the quote they want kept, the ticket) as source, and background (full diff, logs, long threads) as context:
   `snapshot --source <files> --context <files> --out spans.json`.
   Every quote, code block, inline code, URL and identifier in a source file must appear in the draft. Context spans are protected only where the draft uses them. Wrap text that must appear verbatim exactly as many times as marked in `[[keep]]...[[/keep]]`.
5. **List the claims:** required claims, uncertainty, commitments, missing information. Review uses this list.
6. **Draft** to `candidate-0.md`. PR, commit and ticket drafts: line 1 is the title or subject, a blank line, then the body. Email drafts: line 1 is `Subject: <subject>`, a blank line, then the body. Everything else is plain text.
7. **Review** per `references/review.md` (meaning, clarity and voice, with a separate pass when consequential).
8. **Finalize:** `finalize --channel <channel> --spans spans.json --draft candidate-N.md --out final.md --round N`. Options:
   - `--template <path>`: the repo's PR template.
   - `--allow test-plan` / `--allow checkboxes`: only when the user explicitly asked for a Test plan section or checkboxes.
   - `--omit "<span text>"`: a source span you deliberately left out. Say so in the delivery line.
   - `--subject-max <n>`: commit subject limit the repo itself states.
   - `--rules <file>`: the user's mechanical bans (default `$GHOSTWRITER_HOME/rules.json`; none means no punctuation bans).
   Exit codes:
   - 0: `final.md` passed. Go to step 9.
   - 1: mechanical errors. Targeted fixes only, new candidate, next round.
   - 2: rejected (protected span missing, duplicated or ambiguous; attribution inside protected text). Fix the draft if the cause is yours; if the conflict is in the user's source, show the reason code and ask.
   - 3: two revision rounds spent. Deliver the last verified draft if one exists, otherwise report what is open.
   - 64: bad input (missing file, malformed spans file or rules.json). Fix the input; do not revise the draft or spend a round.
9. **Recheck meaning on the exact final text** whenever the report says `recheck_meaning: true` (a span was restored, attribution was stripped, or anything else changed bytes). Read `final.md` itself, not the candidate, against the claims list. A meaning problem is a review finding: it costs a revision round, and the fixed candidate goes back through step 8.
10. **Deliver** `final.md` byte for byte in a fenced block. No further rewrite and no humanizer pass. Add one line covering any placeholder, omission, and reviewer note. Resolve any `possible-byline` warning before delivering: the runner kept a wrapped credit naming a tool the user supplied ("**Generated with sqlc.**"), so ask whether it is a fact or a byline. If it is a byline, remove it from the candidate and rerun `finalize` as the next round; deliver only the text that passed.

Revision budget: two rounds total, shared by review findings, lint repairs and the post-finalize meaning recheck. Edit only what a finding names. A draft with no findings goes out unchanged. Each candidate stays in its own file; `final.md` only ever holds text that passed.

## Attribution

Check the final text for generated bylines and session links. The runner strips attribution and rejects conflicts with protected text. No agent configuration change or restart is needed to draft.

License notices for adapted rule text live in `THIRD_PARTY_NOTICES.md` next to this file, and sources are pinned in `PROVENANCE.md`. Neither is ever part of a draft.

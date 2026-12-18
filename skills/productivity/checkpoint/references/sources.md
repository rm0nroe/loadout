# Fresh source observations

Invoke `python3 -I <skill-dir>/scripts/checkpoint.py save SCOPE KEY` or replace `save` with `load`. Send one JSON object through standard input with a serializer. Do not interpolate notes into shell code. Run from the checked project root. Read the exit status. A nonzero exit blocks the operation.

## Local backlog example

For an initial save of `OPS-17` in `acme-ops`, read the exact entry and its context first. The helper fingerprints the full file, so even an unrelated edit requires review.

```json
{
  "expected": null,
  "sources": {"backlog": "BACKLOG.md"},
  "notes": "OPS-17. Reproduced the timeout. Next, test the retry limit."
}
```

For subsequent operations pass the exact `expected` returned by inspect. Omit `notes` and `prior` on load. For a repository include `"git": true` as well. This checks HEAD, branch, the staging index, working-tree changes and untracked file contents. Git-ignored inputs and nested submodule changes need separate checks when relevant. Keep scratch files outside this tree.

## Work tracked remotely

For a PR, query its live provider and the ticket provider separately using the host's authorized tools. Use complete source IDs including the provider and project. Include the following applicable members inside `sources`. Replace every placeholder with an observed value.

```json
{
  "git": true,
  "base": {"remote": "origin", "branch": "develop"},
  "pr": {
    "id": "forge/owner/project/pull/52",
    "head": "<full current PR head object ID>",
    "remote": "origin",
    "ref": "refs/pull/52/head",
    "base": "develop",
    "base_head": "<full current target tip object ID>",
    "state": "open",
    "revision": "<current PR revision>"
  },
  "tracker": {
    "id": "tracker/workspace/OPS-17",
    "state": "in progress",
    "revision": "<current ticket revision>"
  }
}
```

- For `base`, choose the verified target repository remote and actual base branch. The helper queries the live ref with Git, including when there is no PR. With a PR, the two target observations must agree. If the target has no configured remote, obtain its live tip through the provider instead. Never substitute a cached tracking ref or the historical base commit of a merged PR.
- When the forge exposes a PR head ref, include its configured remote and verified full ref in `pr`. The helper checks the live head against the provider response. Use the actual forge ref or verified source branch, especially on forks. Omit both optional fields only if direct Git lookup is unavailable for this PR.
- The agent supplies `pr` and `tracker` from fresh API, CLI, connector or UI reads. The helper compares these observations. It cannot authenticate the provider, establish that a submitted value is fresh or perform team updates. Never use an old value when a live query fails.
- Use a provider revision covering relevant changes or a stable digest of freshly read fields. Include amendments to the description, reviews, checks, comments and linked work that a basic updated timestamp misses. Exclude read timestamps. Use the actual native state, even for completed work. The helper blocks common terminal states even on a matching snapshot. Apply the tracker’s actual workflow rules to custom states.
- For multiple records, check each individually. Use the primary record for the structured fields and include a deterministic digest of all sorted linked IDs, revisions, states, heads and target tips in its `revision`. Report each changed record when reconciling.
- Add new sources as work evolves. The helper rejects a save dropping a required source or changing a ticket or PR identity. For a genuine transfer, reconcile it with the user first and retain the original as historical evidence. Never use date or version suffixes as a workaround.
- To reference older manually named files on save, add `"prior": ["/absolute/path/to/verified-old-note.md"]` at the top level. Only link verified private Markdown handoffs for this ticket. Do not include secrets, controller views or arbitrary files.

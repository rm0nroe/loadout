---
name: docs-prune
description: Audit stale documentation and recommend safe exclusions from a project's search, sync or indexing tools. Use for documentation cleanup, archive reviews or stale search results.
---

# Prune stale documentation

Identify the corpus, the user's goal and what consumes these files. Read project instructions, indexer or sync configuration and existing filters where available. A file listing or supplied documents can support a limited audit without an indexer. Never assume a particular graph, vault, version control system or directory layout.

## 1. Inventory

Use the host's file search, a tracked-file list or the supplied inventory. Include the project's documentation formats. Separate generated, vendored and build output from authored docs. Report counts and sizes by directory when available. For a live index, sample results and record which sources are visible before changing anything.

## 2. Classify

Check incoming links, code references, manifests, project instructions, active work and revision history. A date, filename or file size alone cannot establish staleness.

| Risk | Evidence | Default |
|---|---|---|
| Low | Superseded plans or completed handoffs with a current replacement and no live references | Propose exclusion |
| Medium | Historical research, uncertain ownership or incomplete reference checks | Flag for review |
| High | Current guidance, active specifications, work records, architecture or anything still referenced | Keep indexed |

For each candidate, report the path, risk, supporting evidence and proposed action. Mention size only if measured. Describe the expected benefit in the user's terms. Avoid unsupported cost estimates.

## 3. Apply only authorized changes

For an audit, stop at recommendations. If authorized to change indexing, edit the narrowest documented exclusion mechanism for the actual consumer. Preserve existing rules and exceptions. Explain how to reverse the change. With no configured consumer, return the proposed list and leave the workspace alone.

- For a search crawler, use its path filters. For a sync job, check whether excluding a path removes destination files before proceeding.
- For Graphify, use `.graphifyignore`. For example, exclude `docs/archive/` only if all its contents qualify. To keep an exception, use a contents pattern such as `docs/archive/*` and an explicit inclusion where supported.
- Do not change version-control ignores to satisfy an unrelated indexer. Keep original documents in place. Consider deletion only on explicit request after verifying recovery and checking references.

## 4. Verify

Use the consumer's preview, file list or authorized refresh. Confirm that selected files disappeared from results, retained examples still resolve, and the originals remain intact. For Graphify, an authorized `graphify update .` can refresh the index. Respect shrink guards and investigate unexpected losses. If no verification tool is available, report the change as unverified. Separate proposed changes from applied changes.

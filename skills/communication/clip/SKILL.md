---
name: clip
description: Copy a draft or Markdown file as rich text for pasting into chat, a tracker or a document. Use when asked to copy or clip formatted text or repair a paste that lost its formatting.
---

# Copy formatted text

Use the supplied file or the most recent finalized draft. Confirm the source if the choice is ambiguous. Preserve the wording and links. Only replace the clipboard on the intended device. Never submit text to the destination.

## Choose an available route

1. Check which clipboard the agent can reach, what formats it accepts and whether it belongs to the user’s active desktop. A remote shell or container may have a different clipboard. Prefer a host tool that can write rich text to the correct device.
2. Use an available safe Markdown renderer or the bundled `scripts/md2html.py`. Resolve paths from this skill directory. With Python 3, run `python3 -I "<skill-dir>/scripts/md2html.py" "<draft.md>" "<draft.html>"` in private scratch space. Use a new output path. The converter also accepts stdin and writes stdout when given no paths.
3. Use the target's supported format. A plain-text destination can receive plain text on explicit request. Preserve rich formatting by default.

| Available capability | How to deliver |
|---|---|
| Host clipboard API | Write sanitized HTML or rich text through the host. Include a plain-text representation when supported. |
| macOS with Bash, Python 3, `textutil` and `osascript` | From this skill directory, run `bash scripts/clip-slack.sh "<draft.md>"` for Slack's attributed-string paste. Use `bash scripts/clip.sh "<draft.md>"` for Jira, Notes, Docs and other HTML/RTF targets. Both convert Markdown themselves. |
| Wayland with `wl-copy` | Run `wl-copy --type text/html < "draft.html"` on the desktop. |
| X11 with `xclip` | Run `xclip -selection clipboard -t text/html -i < "draft.html"` on the desktop. |
| Windows or another desktop with a rich clipboard command | Verify HTML support in local help first. For example, only use `Set-Clipboard -AsHtml` when that switch is available. Provide the rendered HTML as one UTF-8 string. |
| No usable rich clipboard | Return a rendered draft or a self-contained HTML file that the user can open and copy. Say the clipboard was not changed. |

The bundled renderer supports bold, inline code, fenced code, headings, nested dash bullets (two spaces per level), paragraphs and HTTP(S) links. Avoid raw HTML and unsupported formatting. Use descriptive link labels for trackers that expand bare URLs into cards.

Check the tool result before claiming success. Name the source, target and format. If delivery fails, report the error and offer the rendered result. Never silently substitute a plain-text copy. A successful write verifies delivery to the clipboard only. Do not claim a successful paste without observing it. Refresh the copy after requested edits.

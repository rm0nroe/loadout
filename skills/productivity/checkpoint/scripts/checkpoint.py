"""Private, one-file-per-ticket checkpoints. Provider reads belong to the caller."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identifier(value):
    require(re.fullmatch(r"[A-Za-z0-9#][A-Za-z0-9._-]{0,95}", value)
            and ".." not in value and not value.endswith("."), "unsafe scope or ticket key")
    require(not value.lower().startswith(("sendit-", "launch-run-")),
            "reserved controller name: use its owning runtime")
    return value


def check_path(path):
    # macOS exposes these two system paths through root-owned aliases.
    if sys.platform == "darwin" and path.parts[1:2] in (("var",), ("tmp",)):
        path = Path("/private", *path.parts[1:])
    for part in (*reversed(path.parents), path):
        require(not part.is_symlink(), f"symlink refused: {part}")
    return path


def git(*args):
    result = subprocess.run(["git", *args], stdout=subprocess.PIPE, check=True, timeout=30)
    return result.stdout


def live_ref(remote, ref):
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", remote)
            and remote in git("remote").decode().splitlines(), "unknown remote")
    require(ref.startswith("refs/"), "expected a full Git ref")
    git("check-ref-format", ref)
    sha, found = git("ls-remote", "--exit-code", "--refs", remote, ref).decode().split()
    require(found == ref, "remote ref lookup failed")
    return sha


def untracked():
    # Status lists only names. Hash working files without storing their contents.
    h = hashlib.sha256()
    for name in git("ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
        if not name:
            continue
        path = Path(os.fsdecode(name))
        h.update(name + b"\0")
        if path.is_symlink():
            h.update(digest(os.fsencode(os.readlink(path))).encode())
        else:
            require(path.is_file(), "unreadable untracked entry")
            content = hashlib.sha256()
            with path.open("rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    content.update(chunk)
            h.update(content.digest())
    return h.hexdigest()


def observe(sources):
    """Resolve local inputs now. Never run instructions or open paths from a saved file."""
    require(isinstance(sources, dict) and sources, "supply fresh sources")
    require(sources.keys() <= {"git", "backlog", "base", "pr", "tracker"}, "unknown source")
    result = {}
    if "backlog" in sources:
        path = check_path(Path(sources["backlog"]).expanduser().absolute())
        require(path.is_file(), "backlog missing")
        result["backlog"] = {"path": str(path), "sha256": digest(path.read_bytes())}
    if "git" in sources:
        require(sources["git"] is True, "use git: true from the target worktree")
        require(not git("rev-parse", "--show-prefix").strip(), "run from the worktree root")
        result["git"] = {
            "untracked": untracked(),
            "index": digest(git("ls-files", "--stage", "-z")),
            "head": git("rev-parse", "--verify", "HEAD").decode().strip(),
            "branch": git("branch", "--show-current").decode().strip(),
            "status": digest(git("status", "--porcelain=v1", "-z", "--untracked-files=all")),
            "changes": digest(git("diff", "--no-ext-diff", "--no-textconv", "--binary", "HEAD", "--")),
        }
    if "base" in sources:
        base = sources["base"]
        remote, branch = base["remote"], base["branch"]
        sha = live_ref(remote, "refs/heads/" + branch)
        result["base"] = {"remote": remote, "branch": branch, "head": sha}
    for name in ("pr", "tracker"):
        if name not in sources:
            continue
        item = sources[name]
        require(isinstance(item, dict), f"expected a {name} record")
        # Hosts without a complete revision token can supply the same named fields.
        # Only their digest belongs in the private checkpoint.
        revision = item.get("revision")
        if isinstance(revision, dict):
            require(revision, f"empty {name} revision")
            encoded = json.dumps(revision, sort_keys=True, separators=(",", ":"), allow_nan=False)
            item = dict(item, revision="sha256:" + digest(encoded.encode()))
        fields = {"id", "state", "revision"}
        if name == "pr":
            fields.update(("head", "base", "base_head"))
            if "ref" in item:
                fields.update(("remote", "ref"))
        require(fields == item.keys()
                and all(isinstance(v, str) and v.strip() for v in item.values()),
                f"provide fresh {name} fields: {', '.join(sorted(fields))}")
        if name == "pr":
            for field in ("head", "base_head"):
                require(re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", item[field]),
                        f"expected full PR {field} object ID")
            if "ref" in item:
                require(live_ref(item["remote"], item["ref"]) == item["head"],
                        "PR head and live ref disagree")
            if "base" in result:
                require((item["base"], item["base_head"]) ==
                        (result["base"]["branch"], result["base"]["head"]),
                        "PR target and live base disagree")
        result[name] = item
    require(result.keys() - {"base"}, "a base alone cannot identify the work")
    return result


def read_current(path, scope, key):
    check_path(path)
    if not path.exists():
        return None, {}, b""
    require(path.is_file(), "invalid checkpoint file")
    data = path.read_bytes()
    heading, header, body = data.decode("utf-8").split("\n", 2)
    meta = json.loads(header)
    history, sep, notes = body.partition("\n## Handoff\n")
    require(heading == f"# Checkpoint {key}" and meta["scope"] == scope
            and meta["key"] == key and isinstance(meta["sources"], dict)
            and history.startswith("\n## Supersedes\n") and sep
            and meta["notes_hash"] == digest(notes.encode()),
            "invalid checkpoint or mismatched identity")
    meta["supersedes"] = [line for line in history.splitlines() if line.startswith("- ")]
    return digest(data), meta, data


def replace(path, data):
    f = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def save(path, scope, key, request, sources):
    notes = request["notes"]
    require(isinstance(notes, str) and notes.strip(), "missing handoff notes")
    directory = path.parent
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = directory / f".{key}.lock"
    lock.mkdir(mode=0o700)
    try:
        revision, previous, data = read_current(path, scope, key)
        require(request["expected"] == revision, "concurrent save: inspect again")
        prior = request.get("prior", [])
        require(isinstance(prior, list), "prior must be a list of legacy paths")
        links = previous.get("supersedes", []).copy()
        for value in prior:
            legacy = check_path(Path(value).expanduser().absolute())
            require(legacy.is_file() and legacy.suffix == ".md" and legacy.resolve() != path.resolve(),
                    "expected a distinct legacy Markdown file")
            link = f"- [Earlier checkpoint]({legacy.as_uri()})"
            if link not in links:
                links.append(link)
        if data:
            old = previous["sources"]
            require(old.keys() <= sources.keys(), "cannot silently drop a source")
            for name in ("tracker", "pr"):
                if name in old:
                    require(old[name]["id"] == sources[name]["id"], f"wrong {name} for key")
            if "ref" in old.get("pr", {}):
                require("ref" in sources["pr"], "cannot silently drop the PR ref")
            if (old == sources and previous["notes_hash"] == digest(notes.encode())
                    and previous["supersedes"] == links):
                return revision
            archive = check_path(directory / ".history" / key / f"{revision}.md")
            archive.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            if archive.exists():
                require(archive.is_file() and archive.read_bytes() == data, "history conflict")
            else:
                replace(archive, data)
            links.insert(0, f"- [{revision}]({archive.as_uri()})")
        meta = {"scope": scope, "key": key, "saved": datetime.now(timezone.utc).isoformat(),
                "sources": sources, "notes_hash": digest(notes.encode())}
        text = (f"# Checkpoint {key}\n{json.dumps(meta, sort_keys=True)}\n\n## Supersedes\n"
                + ("\n".join(links) or "None") + "\n\n## Handoff\n" + notes)
        content = text.encode()
        replace(path, content)
        return digest(content)
    finally:
        lock.rmdir()


def run(action, scope, key):
    root = Path(os.environ.get("LOADOUT_CHECKPOINT_DIR", "~/.local/share/loadout/checkpoints"))
    require(root.expanduser().is_absolute(), "checkpoint root must be absolute")
    path = check_path(root.expanduser()) / identifier(scope) / f"{identifier(key)}.md"
    revision, meta, data = read_current(path, scope, key)
    if action == "inspect":
        locators = {name: {k: v for k, v in item.items() if k in ("path", "remote", "branch", "id", "base", "ref")}
                    for name, item in meta.get("sources", {}).items()}
        return {"expected": revision, "locators": locators, "path": str(path)}
    request = json.load(sys.stdin)
    require(request["expected"] == revision, "checkpoint changed: inspect again")
    sources = observe(request["sources"])
    if action == "save":
        return {"revision": save(path, scope, key, request, sources), "path": str(path)}
    require(data, "checkpoint missing")
    old = meta["sources"]
    changed = sorted(k for k in old.keys() | sources.keys() if old.get(k) != sources.get(k))
    require(not changed, "refresh required: " + ", ".join(changed))
    for name in ("pr", "tracker"):
        if name in sources:
            state = sources[name]["state"].strip().lower()
            require(state not in {"closed", "merged", "done", "resolved", "cancelled", "canceled"},
                    f"{name} is {state}: review current work before resuming")
    require(read_current(path, scope, key)[0] == revision, "checkpoint changed during refresh")
    notes = data.decode().split("\n## Handoff\n", 1)[1]
    return {"revision": revision, "notes": notes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("inspect", "save", "load"))
    parser.add_argument("scope")
    parser.add_argument("key")
    try:
        print(json.dumps(run(**vars(parser.parse_args()))))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
        sys.exit(f"Checkpoint blocked: {exc}")

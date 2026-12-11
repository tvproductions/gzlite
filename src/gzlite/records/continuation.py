"""Select and update the continuation in a lite records snapshot."""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gzlite.records.continuation_note import GitState, encode_note, read_note
from gzlite.records.project import SIDECARS, VIEWS, RecordsProject
from gzlite.records.schema import (
    PATTERNS,
    json_bytes,
    parse_sidecars,
    read_json,
    require,
    validate_text,
)
from gzlite.records.views import generated_region, render_views, sha

WORK = VIEWS["work"]
_WORK_DATA = SIDECARS["work"]
_FENCES = re.compile(rb"(?m)^ {0,3}(`{3,}|~{3,})([^\r\n]*)")
_SELECTORS = re.compile(rb"(?m)^<!-- gzlite: continuation[ \t][^\r\n]*")
_SELECTOR = re.compile(rb"<!-- gzlite: continuation (prose|execution) ([a-zA-Z0-9-]+) -->")
_MARKERS = re.compile(rb"(?m)^<!-- gzlite: continuation-(begin|end) ([a-z0-9-]+) -->\r?$")
_RESERVED = re.compile(r"(?m)^<!-- (?:/?gzlite:records:|gzlite: continuation(?:[ \t-]|$))")


@dataclass(frozen=True, slots=True)
class Continuation:
    """The live note and the identity needed to detect a stale save."""

    target: str
    source: Path
    revision: str
    narrative: str | None
    saved_git: GitState | None
    span: tuple[int, int] | None = None

    def report(self, git: GitState) -> dict[str, object]:
        """Report the saved content and compare its observed Git state."""
        return {
            "target": self.target,
            "source": self.source.as_posix(),
            "revision": self.revision,
            "continuation": self.narrative,
            "saved_git": self.saved_git,
            "current_git": git,
            "git_drift": None if self.saved_git is None else self.saved_git != git,
        }


def git_state(project: RecordsProject) -> GitState:
    """Read the symbolic branch and exact commit, including detached or unborn HEAD."""
    branch = project.git("symbolic-ref", "--quiet", "HEAD", check=False)
    commit = project.git("rev-parse", "--verify", "--quiet", "HEAD^{commit}", check=False)
    require(branch.returncode in (0, 1), "could not read the current Git branch")
    require(
        commit.returncode == 0 or (commit.returncode == 1 and branch.returncode == 0),
        "could not read the current Git commit",
    )
    return {
        "branch": branch.stdout.removesuffix(b"\n")
        .decode("utf-8", "surrogateescape")
        .removeprefix("refs/heads/")
        or None,
        "commit": commit.stdout.removesuffix(b"\n").decode("ascii") or None,
    }


def _revision(target: str, files: Mapping[Path, bytes]) -> str:
    digests = {path.as_posix(): sha(raw) for path, raw in files.items()}
    return f"sha256:{sha(json_bytes([target, digests]))}"


def _mask_fenced_code(raw: bytes) -> bytes:
    """Ignore code examples without moving any marker or generated-region offset."""
    active = bytearray(raw)
    opener: re.Match[bytes] | None = None
    for fence in _FENCES.finditer(raw):
        run, tail = fence.groups()
        if opener is None:
            if run.startswith(b"~") or b"`" not in tail:
                opener = fence
        elif run.startswith(opener[1][:1]) and len(run) >= len(opener[1]) and not tail.strip():
            start, end = opener.start(), fence.end()
            active[start:end] = b" " * (end - start)
            opener = None
    if opener is not None:
        active[opener.start() :] = b" " * (len(raw) - opener.start())
    return bytes(active)


def _prose_span(raw: bytes, record_id: bytes, start: int, end: int) -> tuple[int, int]:
    markers = [marker for marker in _MARKERS.finditer(raw) if marker[2] == record_id]
    if len(markers) != 2 or (markers[0][1], markers[1][1]) != (b"begin", b"end"):
        raise ValueError("PENDING missing or ambiguous prose continuation boundaries")
    begin, finish = markers[0].end() + 1, markers[1].start()
    require(finish < start or begin >= end, "prose continuation intersects generated work")
    require(not _MARKERS.search(raw, begin, finish), "overlapping prose continuations")
    require(not _SELECTORS.search(raw, begin, finish), "selector inside prose continuation")
    return begin, finish


def _execution(document: dict[str, Any], record_id: str) -> dict[str, Any]:
    rows: list[dict[str, Any]] = document["records"]
    for row in rows:
        if row["id"] == record_id:
            return row
    raise ValueError(f"PENDING missing execution continuation {record_id}")


def resolve(current: Mapping[Path, bytes]) -> Continuation:
    """Find the one selected and well-formed continuation."""
    raw = current[WORK]
    view = generated_region("work", raw)
    if view is None:
        raise ValueError("PENDING missing generated region WORK.md")
    searchable = _mask_fenced_code(raw)
    selectors = [
        marker
        for marker in _SELECTORS.finditer(searchable)
        if marker.start() < view.start or marker.start() >= view.end
    ]
    if len(selectors) != 1:
        raise ValueError("PENDING missing or ambiguous continuation selector in WORK.md")
    selected = _SELECTOR.fullmatch(selectors[0].group())
    if selected is None:
        raise ValueError("invalid continuation selector in WORK.md")
    kind, record_id = (part.decode() for part in selected.groups())
    target = f"{kind}:{record_id}"
    if kind == "execution":
        require(bool(re.fullmatch(PATTERNS["id"], record_id)), "invalid execution continuation ID")
        data = current[_WORK_DATA]
        entry = _execution(read_json(data), record_id)
        git, narrative = read_note(entry["continuation"], structured=True)
        return Continuation(
            target, _WORK_DATA, _revision(target, {WORK: raw, _WORK_DATA: data}), narrative, git
        )
    require(bool(re.fullmatch(PATTERNS["namespace"], record_id)), "invalid prose continuation ID")
    begin, end = _prose_span(searchable, selected[2], view.start, view.end)
    git, narrative = read_note(raw[begin:end].decode().replace("\r\n", "\n"), structured=False)
    return Continuation(target, WORK, _revision(target, {WORK: raw}), narrative, git, (begin, end))


def _replace_prose(raw: bytes, span: tuple[int, int], body: str) -> bytes:
    """Replace the selected body, matching the opening marker's line ending."""
    begin, end = span
    if raw[begin - 2 : begin] == b"\r\n":
        body = body.replace("\n", "\r\n")
    return raw[:begin] + body.encode() + raw[end:]


def candidate_files(
    current: Mapping[Path, bytes], selected: Continuation, message: str, git: GitState
) -> dict[Path, bytes]:
    """Prepare the selected note and regenerate its view when stored in the sidecar."""
    validate_text(message, multiline=True, context="continuation message")
    require(not _RESERVED.search(message), "continuation message contains a reserved marker")
    if not message.endswith("\n"):
        message += "\n"
    candidate = dict(current)
    structured = selected.span is None
    body = encode_note(message, git, structured=structured)
    if selected.span is not None:
        candidate[WORK] = _replace_prose(current[WORK], selected.span, body)
    else:
        document = read_json(current[_WORK_DATA])
        _execution(document, selected.target.partition(":")[2])["continuation"] = body
        candidate[_WORK_DATA] = json_bytes(document)
        snapshot = parse_sidecars({path: candidate[path] for path in SIDECARS.values()})
        candidate[WORK] = render_views(snapshot, candidate)[WORK]
    return candidate

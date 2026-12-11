"""Encode saved handoff content within the existing Markdown and JSON fields."""

import json
import re

from gzlite.records.schema import exact, read_json, require, validate_text

_STATE = "<!-- gzlite: continuation-v1 "
_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")

type GitState = dict[str, str | None]


def read_note(text: str | None, *, structured: bool) -> tuple[GitState | None, str | None]:
    """Read managed Git state and narrative, or preserve an existing project note."""
    if text is None or not text.strip():
        return None, None
    first, _, body = text.partition("\n")
    if not first.startswith(_STATE):
        return None, text
    require(first.endswith(" -->"), "invalid saved continuation Git state")
    state = read_json(first.removeprefix(_STATE).removesuffix(" -->").encode())
    keys = {"branch", "commit"}
    exact(state, keys | {"message"} if structured else keys, "saved continuation Git state")
    branch: object = state["branch"]
    commit: object = state["commit"]
    if branch is not None and (not isinstance(branch, str) or not branch):
        raise ValueError("invalid saved continuation branch")
    if commit is not None and (not isinstance(commit, str) or not _COMMIT.fullmatch(commit)):
        raise ValueError("invalid saved continuation commit")
    narrative: object = state["message"] if structured else body
    if not isinstance(narrative, str):
        raise ValueError("missing saved continuation message")
    validate_text(narrative, multiline=True, context="saved continuation message")
    return {"branch": branch, "commit": commit}, narrative


def encode_note(message: str, git: GitState, *, structured: bool) -> str:
    """Keep execution notes single-line without changing the published field schema."""
    state = {**git, "message": message} if structured else git
    metadata = json.dumps(state, ensure_ascii=True).replace(">", r"\u003e")
    line = f"{_STATE}{metadata} -->"
    return line if structured else f"{line}\n{message}"

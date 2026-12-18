"""Three-way line merge for reviewed instruction fragments."""

from collections.abc import Iterator
from dataclasses import dataclass
from difflib import SequenceMatcher

_MARKER = "GZLITE-CONFLICT"


@dataclass(frozen=True)
class Merge:
    content: bytes
    conflicts: tuple[str, ...]


@dataclass(frozen=True)
class _Edit:
    start: int
    stop: int
    lines: list[str]
    local: bool


def _lines(content: bytes) -> list[str]:
    text = content.decode("utf-8")
    if _MARKER in text or "\x00" in text:
        raise ValueError("Reserved conflict delimiter or NUL in fragment")
    if "\r\n" in text and "\n" in text.replace("\r\n", ""):
        raise ValueError("Mixed fragment line endings")
    normalized = text.replace("\r\n", "\n")
    if "\r" in normalized:
        raise ValueError("Unsupported fragment line ending")
    return normalized.splitlines(keepends=True)


def validate_fragment(content: bytes) -> None:
    """Reject invalid input or any remaining conflict delimiter."""
    _lines(content)


def _edits(base: list[str], side: list[str], *, local: bool) -> list[_Edit]:
    matcher = SequenceMatcher(None, base, side, autojunk=False)
    return [
        _Edit(i, j, side[k:m], local) for tag, i, j, k, m in matcher.get_opcodes() if tag != "equal"
    ]


def _deletion_span(base: list[str], edits: list[_Edit], index: int) -> tuple[int, int]:
    """Find the span covered by every equivalent position of this deletion."""
    edit = edits[index]
    lower = edits[index - 1].stop if index else 0
    upper = edits[index + 1].start if index + 1 < len(edits) else len(base)
    start, stop = edit.start, edit.stop
    width = stop - start
    while start > lower and base[start - 1] == base[start + width - 1]:
        start -= 1
    while stop < upper and base[stop] == base[stop - width]:
        stop += 1
    return start, stop


def _shifted_overlap(base: list[str], edits: list[_Edit], other: list[_Edit]) -> bool:
    """Check equivalent deletion positions against edits on the other side."""
    for index, edit in enumerate(edits):
        if edit.lines:
            continue
        start, stop = _deletion_span(base, edits, index)
        identical = _Edit(edit.start, edit.stop, [], not edit.local)
        if (start, stop) != (edit.start, edit.stop) and any(
            start < change.stop and change.start < stop for change in other if change != identical
        ):
            return True
    return False


def _ambiguous(base: list[str], side: list[str], edits: list[_Edit], other: list[_Edit]) -> bool:
    # Repeated lines can give different anchors depending on scan direction.
    reverse = _edits(base[::-1], side[::-1], local=edits[0].local)
    return edits != [
        _Edit(len(base) - edit.stop, len(base) - edit.start, edit.lines[::-1], edit.local)
        for edit in reversed(reverse)
    ] or _shifted_overlap(base, edits, other)


def _groups(edits: list[_Edit]) -> Iterator[list[_Edit]]:
    group: list[_Edit] = []
    end = 0
    for edit in sorted(edits, key=lambda e: (e.start, e.stop)):
        # Insertions sharing a gap compete. Touching replacements are disjoint.
        same_gap = group and group[0].start == end == edit.start == edit.stop
        # Appending after a removed final newline would join unrelated lines.
        joins_lines = edit.start == end and any(
            e.stop == end and e.lines and not e.lines[-1].endswith("\n") for e in group
        )
        if group and edit.start >= end and not same_gap and not joins_lines:
            yield group
            group = []
        group.append(edit)
        end = max(end, edit.stop)
    if group:
        yield group


def _render(base: list[str], group: list[_Edit], *, local: bool) -> str:
    cursor = group[0].start
    result = []
    for edit in group:
        if edit.local == local:
            result.extend(base[cursor : edit.start])
            result.extend(edit.lines)
            cursor = edit.stop
    result.extend(base[cursor : max(edit.stop for edit in group)])
    return "".join(result)


def _block(original: str, local: str, target: str, identifier: str) -> str:
    parts = []
    for label, value in (("original", original), ("local", local), ("target", target)):
        parts.append(f"<<<< {_MARKER} {identifier} {label}\n")
        parts.append(value)
        if value and not value.endswith("\n"):
            parts.append("\n")
    parts.append(f">>>> {_MARKER} {identifier} end\n")
    return "".join(parts)


def merge_fragment(base: bytes, local: bytes, target: bytes) -> Merge:
    """Combine independent edits and mark conflicting alternatives in base order."""
    original, ours, theirs = map(_lines, (base, local, target))
    if ours == theirs or original == theirs:
        return Merge(local, ())
    ending = "\r\n" if b"\r\n" in local else "\n"
    if original == ours:
        return Merge("".join(theirs).replace("\n", ending).encode(), ())

    left = _edits(original, ours, local=True)
    right = _edits(original, theirs, local=False)
    if _ambiguous(original, ours, left, right) or _ambiguous(original, theirs, right, left):
        block = _block("".join(original), "".join(ours), "".join(theirs), "conflict 1")
        return Merge(block.replace("\n", ending).encode(), ("conflict 1",))

    cursor = 0
    parts = []
    conflicts = []
    for group in _groups(left + right):
        start = group[0].start
        parts.extend(original[cursor:start])
        cursor = max(edit.stop for edit in group)
        before = "".join(original[start:cursor])
        a = _render(original, group, local=True)
        b = _render(original, group, local=False)
        if a == b or b == before:
            parts.append(a)
        elif a == before:
            parts.append(b)
        else:
            conflicts.append(f"conflict {len(conflicts) + 1}")
            parts.append(_block(before, a, b, conflicts[-1]))
    parts.extend(original[cursor:])
    return Merge("".join(parts).replace("\n", ending).encode(), tuple(conflicts))

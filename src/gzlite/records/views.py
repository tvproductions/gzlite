"""Deterministic Markdown rendering with byte-preserving region replacement."""

import hashlib
import html
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gzlite.records.continuation_note import read_note
from gzlite.records.project import VIEWS
from gzlite.records.schema import CATEGORIES, SEMVER, SHAPES, Snapshot

OPEN = b"<!-- gzlite:records:"


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def escape(text: str) -> str:
    """Escape Markdown punctuation and HTML for project-supplied plain text."""
    return re.sub(r"([\\`*_{}\[\]()#+\-.!|~])", r"\\\1", html.escape(text, quote=False))


def _display_mapping(value: dict[str, Any]) -> str:
    """Render record references and nested fields in their schema order."""
    if set(value) == {"namespace", "id"}:
        return escape(value["id"])
    for shape in SHAPES.values():
        fields = [column.split(":")[0] for column in shape.split()]
        if set(fields) == set(value):
            break
    else:
        fields = sorted(value)
    return ", ".join(f"{key}: {_display(value[key])}" for key in fields if value[key] is not None)


def _display(value: Any) -> str:
    """Render scalar, nested and ordered-reference values without trusting markup."""
    if isinstance(value, dict):
        return _display_mapping(value)
    if isinstance(value, list):
        items: list[Any] = list(value)
        if value and all(
            isinstance(item, dict) and set(item) == {"namespace", "id"} for item in value
        ):
            items.sort(key=lambda item: (item["namespace"], item["id"]))
        elif value and all(
            isinstance(item, dict)
            and set(item) == {"locator", "revision", "record_id", "availability"}
            for item in value
        ):
            items.sort(
                key=lambda item: (
                    item["locator"],
                    item["revision"] or "",
                    item["record_id"] or "",
                    item["availability"],
                ),
            )
        return "; ".join(_display(item) for item in items)
    return escape(str(value))


def _ordinary_body(snapshot: Snapshot, artifact: str) -> bytes:
    rows = []
    for entry in sorted(snapshot.groups[artifact], key=lambda row: row["id"]):
        title = entry.get("title", entry.get("version", entry.get("outcome")))
        label = f" — {_display(title)}" if title else ""
        rows.append(f"- {entry['id']}{label}")
        for key in (column.split(":")[0] for column in SHAPES[entry["type"]].split()):
            value = entry[key]
            if value is not None and value != []:
                text = _display_continuation(value) if key == "continuation" else _display(value)
                rows.append(f"  - {key.replace('_', ' ').capitalize()}: {text}")
    return ("\n".join(rows or ["No records yet."]) + "\n").encode()


def _display_continuation(value: str) -> str:
    """Keep the generated view readable while preserving legacy field rendering."""
    try:
        saved_git, narrative = read_note(value, structured=True)
    except ValueError:
        return escape(value)
    if saved_git is None or narrative is None:
        return escape(value)
    return escape(narrative.rstrip("\n")).replace("\n", "\n    ")


def _entries(rows: list[dict[str, Any]]) -> str:
    """Render one entry per line in its declared source or release order."""
    return "\n".join(
        row["summary"] if row["origin"] is not None else f"- {escape(row['summary'])}"
        for row in sorted(rows, key=lambda item: item["position"])
    )


def _grouped(rows: list[dict[str, Any]]) -> list[str]:
    groups = []
    for category in CATEGORIES:
        entries = [row for row in rows if row["category"] == category]
        if entries:
            groups.append(f"### {category.capitalize()}\n\n{_entries(entries)}")
    return groups


def changelog_body(snapshot: Snapshot) -> bytes:
    """Render user-facing history and unreleased entries in approved order."""
    by_release: dict[str | None, list[dict[str, Any]]] = {}
    for item in snapshot.groups["changelog"]:
        key = None if item["release"] is None else item["release"]["id"]
        by_release.setdefault(key, []).append(item)
    sections = ["## Unreleased", *_grouped(by_release.get(None, []))]
    releases = snapshot.groups["releases"]
    recent = sorted(
        (row for row in releases if row["state"] == "published" and row["history"] is None),
        key=lambda row: tuple(map(int, row["version"].split("."))),
        reverse=True,
    )
    historical = sorted(
        (row for row in releases if row["history"] is not None),
        key=lambda row: row["history"]["position"],
    )
    for release in (*recent, *historical):
        entries = by_release.get(release["id"])
        if entries:
            version = release["version"]
            label = version if re.fullmatch(SEMVER, version) else escape(version)
            sections.append(f"## {label}")
            sections.extend(
                _grouped(entries) if release["history"] is None else [_entries(entries)]
            )
    return ("\n\n".join(sections) + "\n").encode()


def region(artifact: str, body: bytes) -> bytes:
    """Wrap an LF body in its versioned markers and hash the body bytes."""
    header = f"<!-- gzlite:records:v1 {artifact} sha256={sha(body)} -->\n".encode()
    return header + body + f"<!-- /gzlite:records:v1 {artifact} -->\n".encode()


@dataclass(frozen=True, slots=True)
class GeneratedRegion:
    """The byte range and verified body of an existing generated view."""

    start: int
    end: int
    body: bytes


def generated_region(artifact: str, raw: bytes) -> GeneratedRegion | None:
    """Locate an intact generated region and return its body with LF endings."""
    raw.decode("utf-8")
    marker_lines = list(
        re.finditer(rb"(?m)^(?:<!-- gzlite:records:|<!-- /gzlite:records:)[^\n]*(?:\n|$)", raw)
    )
    if not marker_lines:
        return None
    name = artifact.encode()
    opening = rb"<!-- gzlite:records:v1 " + name + rb" sha256=([0-9a-f]{64}) -->\r?\n"
    closing = rb"<!-- /gzlite:records:v1 " + name + rb" -->\r?\n?"
    if len(marker_lines) != 2:
        raise ValueError(f"MALFORMED GENERATED REGION {VIEWS[artifact]}")
    first, last = marker_lines
    digest = re.fullmatch(opening, first.group())
    if digest is None or not re.fullmatch(closing, last.group()):
        raise ValueError(f"MALFORMED GENERATED REGION {VIEWS[artifact]}")
    old = raw[first.end() : last.start()].replace(b"\r\n", b"\n")
    if sha(old).encode() != digest[1]:
        raise ValueError(f"EDITED GENERATED REGION {VIEWS[artifact]}")
    return GeneratedRegion(first.start(), last.end(), old)


def replace_view(artifact: str, raw: bytes | None, body: bytes) -> bytes:
    """Replace an intact generated region while preserving surrounding bytes."""
    if raw is None:
        title = "Changelog" if artifact == "changelog" else artifact.capitalize()
        return f"# {title}\n\n".encode() + region(artifact, body)
    existing = generated_region(artifact, raw)
    if existing is None:
        separator = b"\n" if raw.endswith(b"\n") else b"\n\n"
        return raw + separator + region(artifact, body)
    if body == existing.body:
        return raw
    return raw[: existing.start] + region(artifact, body) + raw[existing.end :]


def render_views(snapshot: Snapshot, originals: Mapping[Path, bytes | None]) -> dict[Path, bytes]:
    """Validate and render the complete Markdown candidate."""
    return {
        path: replace_view(
            name,
            originals.get(path),
            changelog_body(snapshot) if name == "changelog" else _ordinary_body(snapshot, name),
        )
        for name, path in VIEWS.items()
    }

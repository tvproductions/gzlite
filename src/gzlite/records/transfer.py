"""Observe pinned source authorities and prepare brownfield changelog bytes."""

import json
import re
import subprocess
from collections.abc import Iterator
from http.client import HTTPMessage
from pathlib import Path, PurePosixPath
from typing import IO, Any
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from gzlite.fingerprint import canonical
from gzlite.records.project import RecordsProject, read_optional
from gzlite.records.schema import PATTERNS, Snapshot, exact, require
from gzlite.records.views import changelog_body, region, sha

SourceRef = dict[str, Any]
Transfer = dict[str, Any]
SourceObservations = dict[str, bytes]
_ISSUE = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/([1-9][0-9]*)")
_RANGE = re.compile(r"bytes:(0|[1-9][0-9]*)-(0|[1-9][0-9]*)")
_GRAPHQL = """
query($id:ID!, $cursor:String) {
  node(id:$id) { ... on Issue {
    parent { id number url }
    projectItems(first:100,after:$cursor) {
      nodes { id project { id number title url } }
      pageInfo { hasNextPage endCursor }
    }
  } }
}
"""


class ArchiveRedirects(HTTPRedirectHandler):
    """Control which archive redirects a reader can follow."""

    def redirect_request(
        self,
        req: Request,
        fp: IO[bytes],
        code: int,
        msg: str,
        headers: HTTPMessage,
        newurl: str,
    ) -> Request | None:
        """Reject a downgrade or embedded credentials before following a redirect."""
        _https_archive_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _https_archive_url(locator: str) -> None:
    """Accept only HTTPS archive URLs with a host and no credentials."""
    url = urlsplit(locator)
    require(
        url.scheme == "https"
        and bool(url.hostname)
        and url.username is None
        and url.password is None,
        "invalid HTTPS archive source",
    )


def _gh(project: RecordsProject, *args: str) -> Any:
    result = subprocess.run(
        ["gh", "api", *args],
        cwd=project.root,
        check=True,
        capture_output=True,
        timeout=30,
    )
    return json.loads(result.stdout)


def _relations(project: RecordsProject, endpoint: str) -> list[dict[str, Any]]:
    """Require complete paginated relationship identities before accepting them."""
    pages = _gh(project, "--paginate", "--slurp", endpoint)
    require(isinstance(pages, list), f"PENDING unavailable relationship: {endpoint}")
    records = []
    for page in pages:
        require(isinstance(page, list), f"PENDING incomplete relationship: {endpoint}")
        for item in page:
            require(
                isinstance(item, dict) and {"node_id", "number", "html_url"} <= item.keys(),
                f"PENDING incomplete relationship identity: {endpoint}",
            )
            records.append({key: item[key] for key in ("node_id", "number", "html_url")})
    ids = {row["node_id"] for row in records}
    require(len(ids) == len(records), f"PENDING repeated relationship page: {endpoint}")
    return sorted(records, key=lambda item: item["node_id"])


def _projects(project: RecordsProject, node_id: str) -> tuple[Any, list[dict[str, Any]]]:
    """Read the parent and all accessible project memberships for an issue."""
    cursor = None
    seen: set[str] = set()
    projects = []
    parent = None
    while True:
        args = ["graphql", "-f", f"query={_GRAPHQL}", "-f", f"id={node_id}"]
        if cursor is not None:
            args.extend(("-f", f"cursor={cursor}"))
        response = _gh(project, *args)
        require(not response.get("errors"), "PENDING incomplete issue project membership")
        issue = response["data"]["node"]
        require(
            isinstance(issue, dict)
            and "parent" in issue
            and isinstance(issue.get("projectItems"), dict),
            "PENDING unavailable parent or project membership",
        )
        if cursor is None:
            parent = issue["parent"]
        require(issue["parent"] == parent, "PENDING issue parent changed during observation")
        items = issue["projectItems"]
        require(
            isinstance(items.get("nodes"), list)
            and all(
                isinstance(row, dict) and isinstance(row.get("project"), dict) and "id" in row
                for row in items["nodes"]
            ),
            "PENDING inaccessible issue project",
        )
        projects.extend(items["nodes"])
        page = items["pageInfo"]
        if page["hasNextPage"] is False:
            return parent, sorted(projects, key=lambda item: item["id"])
        cursor = page["endCursor"]
        require(
            isinstance(cursor, str) and cursor not in seen, "PENDING incomplete project pagination"
        )
        seen.add(cursor)


def _observe_issue(project: RecordsProject, repository: str, number: str) -> bytes:
    """Capture issue facts and relationships as one pinned observation."""
    endpoint = f"repos/{repository}/issues/{number}"
    result = _gh(project, endpoint)
    fields = (
        "node_id",
        "number",
        "html_url",
        "title",
        "body",
        "state",
        "state_reason",
        "updated_at",
        "labels",
        "milestone",
    )
    require(
        isinstance(result, dict) and set(fields) <= result.keys() and "pull_request" not in result,
        f"PENDING incomplete issue {number}",
    )
    observation = {key: result[key] for key in fields}
    observation["labels"] = sorted(observation["labels"], key=lambda item: item["id"])
    observation["parent"], observation["project_items"] = _projects(project, result["node_id"])
    for relation, suffix in {
        "children": "sub_issues",
        "blocked_by": "dependencies/blocked_by",
        "blocking": "dependencies/blocking",
    }.items():
        observation[relation] = _relations(project, f"{endpoint}/{suffix}?per_page=100")
    if observation["milestone"] is not None:
        number = observation["milestone"]["number"]
        milestone = _gh(project, f"repos/{repository}/milestones/{number}")
        keys = ("node_id", "number", "title", "description", "state", "due_on")
        require(
            isinstance(milestone, dict) and set(keys) <= milestone.keys(),
            "PENDING incomplete governing milestone",
        )
        observation["milestone"] = {key: milestone[key] for key in keys}
        observation["milestone"]["membership"] = _relations(
            project, f"repos/{repository}/issues?milestone={number}&state=all&per_page=100"
        )
    return canonical(observation)


def _local_source(locator: str) -> Path:
    value = PurePosixPath(locator)
    require(
        not value.is_absolute()
        and str(value) != "."
        and ".." not in value.parts
        and ":" not in locator
        and "\\" not in locator,
        f"unsafe source locator: {locator}",
    )
    return Path(*value.parts)


def validate_source_ref(source: Any) -> None:
    exact(source, {"locator", "revision", "record_id", "availability"}, "source reference")
    locator, revision = source["locator"], source["revision"]
    require(
        isinstance(locator, str)
        and bool(locator)
        and source["availability"] in ("available", "unavailable", "redacted"),
        "invalid source reference",
    )
    require(
        revision is None
        or (isinstance(revision, str) and bool(re.fullmatch(PATTERNS["revision"], revision))),
        "invalid source revision",
    )
    require(
        source["availability"] != "available" or revision is not None,
        "available source needs a revision",
    )
    require(
        source["record_id"] is None or isinstance(source["record_id"], str),
        "invalid source record identity",
    )


def read_pinned_source(project: RecordsProject, source: SourceRef) -> bytes:
    """Fetch only a named source and verify the declared immutable identity."""
    validate_source_ref(source)
    locator, revision = source["locator"], source["revision"]
    require(source["availability"] == "available", f"PENDING unavailable source {locator}")
    scheme, identity = revision.split(":", 1)
    issue = _ISSUE.fullmatch(locator)
    if scheme == "git-commit":
        relative = _local_source(locator)
        commit = (
            project.git("rev-parse", "--verify", f"{identity}^{{commit}}").stdout.decode().strip()
        )
        require(commit == identity, f"not an exact commit: {locator}")
        raw = project.git("cat-file", "blob", f"{identity}:{relative.as_posix()}").stdout
    elif scheme == "git-blob":
        _local_source(locator)
        raw = project.git("cat-file", "blob", identity).stdout
    elif issue:
        raw = _observe_issue(project, *issue.groups())
    elif locator.startswith("https://"):
        _https_archive_url(locator)
        with build_opener(ArchiveRedirects()).open(locator, timeout=30) as response:
            raw = response.read()
    else:
        raw = read_optional(project.root / _local_source(locator))
    require(raw is not None, f"PENDING unavailable source {locator}")
    assert isinstance(raw, bytes)
    if scheme == "sha256":
        require(sha(raw) == identity, f"STALE source {locator}")
    return raw


def _sources(value: Any) -> Iterator[SourceRef]:
    if isinstance(value, list):
        for item in value:
            yield from _sources(item)
    elif isinstance(value, dict):
        if set(value) == {"locator", "revision", "record_id", "availability"}:
            yield value
        else:
            for item in value.values():
                yield from _sources(item)


def observe_sources(project: RecordsProject, transfer: Transfer) -> SourceObservations:
    """Re-read all declared transfer authorities bound to the reviewed plan."""
    result: SourceObservations = {}
    for source in _sources(transfer):
        if source["availability"] != "available":
            raise ValueError(f"PENDING unavailable transfer source {source['locator']}")
        key = source_key(source)
        if key not in result:
            result[key] = read_pinned_source(project, source)
    return result


def source_key(source: SourceRef) -> str:
    """Key observations by the full source identity rather than an entry range."""
    return canonical([source["locator"], source["revision"]]).decode()


def _reference(ref: Any, snapshot: Snapshot, kind: str | None = None) -> dict[str, Any]:
    exact(ref, {"namespace", "id"}, "transfer destination")
    require(
        ref["namespace"] == snapshot.namespace and isinstance(ref["id"], str),
        "invalid transfer reference",
    )
    row = snapshot.records.get(ref["id"])
    require(
        row is not None and (kind is None or row["type"] == kind), "unresolved transfer reference"
    )
    assert row is not None
    return row


def _pointer(value: Any, pointer: str) -> None:
    """Resolve a mapped field against its candidate record without changing it."""
    require(
        isinstance(pointer, str)
        and pointer.startswith("/")
        and not re.search(r"~(?![01])", pointer),
        "invalid transfer JSON Pointer",
    )
    for segment in pointer[1:].split("/"):
        key = segment.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            require(bool(re.fullmatch(r"0|[1-9][0-9]*", key)), "invalid array JSON Pointer")
            value = value[int(key)]
        else:
            value = value[key]


def _mapped_destination(
    row: dict[str, Any], field: str, destinations: set[tuple[str, str]]
) -> None:
    key = (row["id"], field)
    require(
        key not in destinations
        and not any(
            other_id == row["id"]
            and (other.startswith(field + "/") or field.startswith(other + "/"))
            for other_id, other in destinations
        ),
        "conflicting transfer destination",
    )
    try:
        _pointer(row, field)
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError(f"unresolved destination pointer: {field}") from error
    destinations.add(key)


def validate_transfer(transfer: Any, snapshot: Snapshot) -> None:
    """Validate authority mapping shape and prevent competing field assignments."""
    exact(transfer, {"format", "mappings", "changelog"}, "transfer")
    require(
        transfer["format"] == "gzlite-records-transfer/v1"
        and isinstance(transfer["mappings"], list),
        "invalid transfer format",
    )
    sources: set[tuple[str, str, str | None, str]] = set()
    destinations: set[tuple[str, str]] = set()
    for item in transfer["mappings"]:
        exact(
            item,
            {"source", "source_fields", "destination", "destination_fields", "disposition"},
            "transfer mapping",
        )
        validate_source_ref(item["source"])
        row = _reference(item["destination"], snapshot)
        require(
            isinstance(item["disposition"], str) and bool(item["disposition"].strip()),
            "transfer disposition is required",
        )
        for fields in ("source_fields", "destination_fields"):
            require(
                isinstance(item[fields], list)
                and bool(item[fields])
                and all(isinstance(field, str) and field for field in item[fields]),
                "invalid transfer fields",
            )
        source = item["source"]
        if row["type"] == "work-item" and _ISSUE.fullmatch(source["locator"]):
            require(
                any(
                    origin["availability"] == "available"
                    and source_key(origin) == source_key(source)
                    for origin in row["origins"]
                ),
                "GitHub transfer destination is missing its pinned issue origin",
            )
        for field in item["source_fields"]:
            key = (source["locator"], source["revision"], source["record_id"], field)
            require(key not in sources, "duplicate transfer source fact")
            sources.add(key)
        for field in item["destination_fields"]:
            _mapped_destination(row, field, destinations)
    _validate_changelog_inventory(transfer["changelog"])


def _validate_changelog_inventory(changelog: Any) -> None:
    """Validate the transfer's changelog source and inventory shape."""
    if changelog is None:
        return
    exact(
        changelog,
        {"source", "archive", "entries", "headings", "retained", "insert_at"},
        "changelog transfer",
    )
    validate_source_ref(changelog["source"])
    validate_source_ref(changelog["archive"])
    for field in ("entries", "headings", "retained"):
        require(isinstance(changelog[field], list), f"invalid {field} inventory")
    for entry in changelog["entries"]:
        exact(entry, {"entry", "destination", "release"}, "changelog entry mapping")
        validate_source_ref(entry["entry"])


def byte_range(value: Any, raw: bytes) -> tuple[int, int]:
    """Resolve a half-open UTF-8 range bounded by complete source lines."""
    match = _RANGE.fullmatch(value) if isinstance(value, str) else None
    require(match is not None, "invalid archived byte range")
    assert match is not None
    start, end = map(int, match.groups())
    require(
        0 <= start < end <= len(raw)
        and (not start or raw[start - 1 : start] == b"\n")
        and (end == len(raw) or raw[end - 1 : end] == b"\n"),
        "archive range is not at line boundaries",
    )
    raw[start:end].decode("utf-8")
    return start, end


def _scope(value: Any, snapshot: Snapshot) -> str:
    if isinstance(value, str) and value in ("general", "unreleased"):
        return value
    row = _reference(value, snapshot, "release")
    require(row["state"] == "published", "retained narrative must reference a published release")
    return str(row["version"])


def _retained(
    rows: list[dict[str, Any]],
    snapshot: Snapshot,
    raw: bytes,
) -> dict[tuple[int, int], str]:
    """Verify release context survives beside each retained narrative range."""
    retained: dict[tuple[int, int], str] = {}
    for row in rows:
        exact(row, {"range", "scope", "context"}, "retained narrative")
        interval = byte_range(row["range"], raw)
        require(interval not in retained, "duplicate retained range")
        retained[interval] = _scope(row["scope"], snapshot)
    for row in rows:
        scope = _scope(row["scope"], snapshot)
        if scope == "general":
            require(row["context"] is None, "general narrative has a release context")
            continue
        context = byte_range(row["context"], raw)
        data = raw[slice(*context)].decode().strip()
        visible = re.search(r"(^#{1,6}\s)|\[[^]]+\]\([^)]+\)", data)
        require(
            scope.casefold() in data.casefold()
            and bool(visible)
            and any(
                retained_scope == scope and start <= context[0] < context[1] <= end
                for (start, end), retained_scope in retained.items()
            ),
            f"PENDING retained narrative needs visible context for {scope}",
        )
    return retained


def _entry_ranges(
    entries: list[dict[str, Any]],
    archive: SourceRef,
    raw: bytes,
    snapshot: Snapshot,
) -> list[tuple[int, int]]:
    """Match each imported entry to a unique archive range and release."""
    ranges = []
    destinations: set[str] = set()
    for mapping in entries:
        source = mapping["entry"]
        row = _reference(mapping["destination"], snapshot, "change-entry")
        require(
            source_key(source) == source_key(archive) and row["origin"] == source,
            "changelog origin must point to the retained archive",
        )
        require(
            mapping["release"] == row["release"] and row["id"] not in destinations,
            "ambiguous or duplicate changelog mapping",
        )
        destinations.add(row["id"])
        interval = byte_range(source["record_id"], raw)
        original = raw[slice(*interval)].replace(b"\r\n", b"\n").removesuffix(b"\n").decode()
        require(original == row["summary"], "changelog wording differs from archived entry")
        if row["release"] is not None:
            release = _reference(row["release"], snapshot, "release")
            require(
                release["history"] is not None,
                "published import needs verified historical release grouping",
            )
            heading = release["history"]["source"]
            require(
                source_key(heading) == source_key(archive),
                "release origin must point to the retained archive",
            )
            section = byte_range(heading["record_id"], raw)
            require(
                section[0] <= interval[0] < interval[1] <= section[1],
                "entry is outside its published release section",
            )
        ranges.append(interval)
    imported = {row["id"] for row in snapshot.groups["changelog"] if row["origin"] is not None}
    require(destinations == imported, "incomplete one-to-one changelog inventory")
    return ranges


def migrate_changelog(
    transfer: Transfer, observations: SourceObservations, snapshot: Snapshot
) -> bytes:
    """Replace only approved ranges and keep all surrounding bytes in order."""
    mapping = transfer["changelog"]
    source, archive = mapping["source"], mapping["archive"]
    require(
        source["locator"] == "CHANGELOG.md" and source["revision"].startswith("sha256:"),
        "changelog source must be the live file and its exact digest",
    )
    require(
        archive["revision"].startswith(("git-commit:", "git-blob:"))
        or archive["locator"] != source["locator"],
        "changelog archive must survive replacing the live file",
    )
    original = observations[source_key(source)]
    require(
        original == observations[source_key(archive)],
        "changelog archive does not match the live bytes",
    )
    original.decode("utf-8")
    retained = _retained(mapping["retained"], snapshot, original)
    replaced = _entry_ranges(mapping["entries"], archive, original, snapshot)
    replaced.extend(byte_range(heading, original) for heading in mapping["headings"])
    intervals = sorted([*retained, *replaced])
    cursor = 0
    for start, end in intervals:
        require(start == cursor, "changelog source ranges overlap or leave a gap")
        cursor = end
    require(cursor == len(original), "incomplete changelog inventory")
    insertion = mapping["insert_at"]
    require(
        type(insertion) is int and insertion in {0, *(end for _, end in intervals)},
        "invalid changelog insertion boundary",
    )
    output = bytearray()
    generated = region("changelog", changelog_body(snapshot))
    for start, end in intervals:
        if start == insertion:
            output.extend(generated)
        if (start, end) in retained:
            output.extend(original[start:end])
    if insertion == len(original):
        if output and not output.endswith(b"\n"):
            output.extend(b"\n")
        output.extend(generated)
    return bytes(output)

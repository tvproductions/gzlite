"""Git-backed tracked-file, cutover and source evidence."""

import re
from collections.abc import Sequence
from pathlib import Path

from gzlite.records.project import MANAGED, SIDECARS, RecordsProject, read_optional
from gzlite.records.schema import Snapshot, parse_sidecars, require
from gzlite.records.transfer import _sources, byte_range, read_pinned_source, source_key


def _tree_blob(project: RecordsProject, commit: str, path: Path) -> tuple[bytes, bytes] | None:
    """Read the exact file mode and blob identity at the given commit."""
    entry = project.git("ls-tree", "-z", commit, "--", path.as_posix()).stdout.rstrip(b"\0")
    if not entry:
        return None
    info, _, name = entry.partition(b"\t")
    mode, kind, oid = info.split()
    require(
        name == path.as_posix().encode() and kind == b"blob" and mode in (b"100644", b"100755"),
        f"not an ordinary tracked file: {path}",
    )
    return mode, oid


def verify_tracked(project: RecordsProject, paths: Sequence[Path] = MANAGED) -> None:
    """Check ordinary HEAD and stage-zero blobs against clean worktree bytes."""
    for path in paths:
        expected = _tree_blob(project, "HEAD", path)
        indexed = project.git("ls-files", "--stage", "-z", "--", path.as_posix()).stdout
        entries = indexed.rstrip(b"\0").split(b"\0")
        require(
            expected is not None and len(entries) == 1, f"PENDING untracked records path {path}"
        )
        assert expected is not None
        mode, oid = expected
        require(
            entries[0] == b" ".join((mode, oid, b"0")) + b"\t" + path.as_posix().encode(),
            f"PENDING staged or unmerged records path {path}",
        )
        raw = read_optional(project.root / path)
        require(raw is not None, f"PENDING missing records path {path}")
        live = project.git(
            "hash-object", f"--path={path.as_posix()}", "--stdin", data=raw
        ).stdout.strip()
        require(live == oid, f"PENDING dirty records path {path}")


def _historical(snapshot: Snapshot) -> dict[str, tuple[str, object]]:
    return {
        row["id"]: (row["version"], row["history"])
        for row in snapshot.groups["releases"]
        if row["history"] is not None
    }


def _published_imports(snapshot: Snapshot) -> dict[str, tuple[object, ...]]:
    """Capture fields that must survive unchanged after historical import."""
    return {
        row["id"]: (row["summary"], row["release"], row["origin"])
        for row in snapshot.groups["changelog"]
        if row["release"] is not None
        and snapshot.records[row["release"]["id"]]["history"] is not None
    }


def _commit(project: RecordsProject, governing_ref: str | None) -> str:
    """Resolve the adopter-selected history without guessing from detached HEAD."""
    if governing_ref is None:
        result = project.git("symbolic-ref", "-q", "refs/remotes/origin/HEAD", check=False)
        governing_ref = result.stdout.decode().strip()
    require(
        governing_ref.startswith(("refs/heads/", "refs/remotes/"))
        and project.git("check-ref-format", governing_ref, check=False).returncode == 0,
        "PENDING governing ref for historical verification",
    )
    result = project.git("rev-parse", "--verify", f"{governing_ref}^{{commit}}", check=False)
    require(result.returncode == 0, "PENDING governing commit unavailable")
    return result.stdout.decode().strip()


def _introduced(project: RecordsProject, tip: str) -> str | None:
    """Find the first governing commit with the releases sidecar."""
    releases = SIDECARS["releases"]
    commits = (
        project.git(
            "rev-list",
            "--first-parent",
            "--full-history",
            "--reverse",
            tip,
            "--",
            releases.as_posix(),
        )
        .stdout.decode()
        .splitlines()
    )
    return next(
        (commit for commit in commits if _tree_blob(project, commit, releases) is not None), None
    )


def _at_cutover(project: RecordsProject, revision: str) -> Snapshot:
    """Read only ordinary files from the committed twelve-file layout."""
    require(
        all(_tree_blob(project, revision, path) is not None for path in MANAGED),
        "PENDING cutover snapshot lacks all twelve tracked paths",
    )
    return parse_sidecars(
        {
            path: project.git("cat-file", "blob", f"{revision}:{path.as_posix()}").stdout
            for path in SIDECARS.values()
        }
    )


def verify_cutover(project: RecordsProject, snapshot: Snapshot, governing_ref: str | None) -> None:
    """Reject a later historical release even if its source exists."""
    current = _historical(snapshot)
    if not current and governing_ref is None:
        head = project.git("rev-parse", "--verify", "HEAD", check=False)
        if head.returncode:
            return
        first_local = _introduced(project, head.stdout.decode().strip())
        if first_local is None or not _historical(_at_cutover(project, first_local)):
            return
    governing = _commit(project, governing_ref)
    require(
        project.git("rev-parse", "--is-shallow-repository").stdout.strip() == b"false",
        "PENDING shallow governing history",
    )
    cutover = _introduced(project, governing)
    require(cutover is not None, "PENDING governing cutover snapshot unavailable")
    assert cutover is not None
    require(
        project.git("merge-base", "--is-ancestor", cutover, "HEAD", check=False).returncode == 0,
        "PENDING checked-out commit does not descend from governing cutover",
    )
    prior = _at_cutover(project, cutover)
    require(
        prior.namespace == snapshot.namespace and current == _historical(prior),
        "historical release eligibility differs from the governing cutover",
    )
    require(
        _published_imports(snapshot) == _published_imports(prior),
        "published changelog entries differ from the governing cutover",
    )


def _published_section(raw: bytes, version: str) -> tuple[int, int]:
    """Resolve a unique release heading independently of the supplied byte bounds."""
    label = re.escape(version.encode())
    heading = re.compile(rb"(?:\[v?" + label + rb"\]|v?" + label + rb")(?=[ \t\r\n]|$)")
    start = None
    end = len(raw)
    for marker in re.finditer(rb"(?m)^ {0,3}#{1,2}[ \t]+", raw):
        if start is not None and end == len(raw):
            end = marker.start()
        if marker.group().strip() == b"##" and heading.match(raw, marker.end()):
            require(start is None, f"{version}: ambiguous published section")
            start = marker.start()
    require(start is not None, f"{version}: restore the published section heading")
    assert start is not None
    return start, end


def _verify_publication_tag(
    project: RecordsProject, version: str, revision: str, section: bytes
) -> None:
    """A pinned copy cannot supersede the release tag's own changelog."""
    tag = f"v{version}"
    result = project.git(
        "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}", check=False
    )
    if result.returncode and not revision.startswith("git-commit:"):
        # Some historical releases have only a separately archived publication.
        return
    commit = result.stdout.decode().strip()
    require(
        result.returncode == 0
        and (not revision.startswith("git-commit:") or revision == f"git-commit:{commit}"),
        f"PENDING {version}: restore {tag} and pin the published section to its exact commit",
    )
    tagged = project.git("cat-file", "blob", f"{commit}:CHANGELOG.md", check=False)
    require(tagged.returncode == 0, f"PENDING {tag}: restore the publication changelog")
    first, last = _published_section(tagged.stdout, version)
    require(
        tagged.stdout[first:last].rstrip(b"\r\n") == section,
        f"{version}: archived published section differs from publication at {tag}",
    )


def _verify_release_sections(
    project: RecordsProject, snapshot: Snapshot, cached: dict[str, bytes]
) -> None:
    """Compare each historical claim with the publication before trusting its entries."""
    for release in snapshot.groups["releases"]:
        history = release["history"]
        if history is None:
            continue
        version = release["version"]
        source, publication = history["source"], history["publication"]
        raw = cached[source_key(source)]
        section = byte_range(source["record_id"], raw)
        start, end = _published_section(raw, version)
        require(
            section[0] == start and section[1] <= end and not raw[section[1] : end].strip(),
            f"{version}: reconcile the archived published section with its heading and boundaries",
        )
        claimed = raw[start:end].rstrip(b"\r\n")
        _verify_publication_tag(project, version, publication["revision"], claimed)
        published = cached[source_key(publication)]
        first, last = _published_section(published, version)
        require(
            claimed == published[first:last].rstrip(b"\r\n"),
            f"{version}: archived published section differs from publication",
        )


def _verify_imported_changelog(snapshot: Snapshot, cached: dict[str, bytes]) -> None:
    for row in snapshot.groups["changelog"]:
        release, origin = row["release"], row["origin"]
        if release is None or origin is None:
            continue
        history = snapshot.records[release["id"]]["history"]
        if history is None:
            continue
        raw = cached[source_key(origin)]
        start, end = byte_range(origin["record_id"], raw)
        section = byte_range(history["source"]["record_id"], raw)
        require(
            source_key(origin) == source_key(history["source"])
            and section[0] <= start < end <= section[1],
            f"{row['id']}: archived release association differs",
        )
        normalized = raw[start:end].replace(b"\r\n", b"\n").removesuffix(b"\n").decode()
        require(row["summary"] == normalized, f"{row['id']}: archived published wording differs")


def verify_sources(
    project: RecordsProject,
    snapshot: Snapshot,
    observed: dict[str, bytes] | None = None,
) -> dict[str, bytes]:
    """Verify readable pinned references and locate imported archive ranges."""
    cached = {} if observed is None else observed.copy()
    # Issue origins preserve the observed historical intake. An authorized
    # disposition can change the live issue after a transfer.
    evidence = [
        {key: value for key, value in row.items() if key != "origins"}
        for row in snapshot.records.values()
    ]
    for source in _sources(evidence):
        if source["availability"] != "available":
            continue
        identity = source_key(source)
        if identity not in cached:
            cached[identity] = read_pinned_source(project, source)
        record_id = source["record_id"]
        if isinstance(record_id, str) and record_id.startswith("bytes:"):
            byte_range(record_id, cached[identity])
    _verify_release_sections(project, snapshot, cached)
    _verify_imported_changelog(snapshot, cached)
    return cached

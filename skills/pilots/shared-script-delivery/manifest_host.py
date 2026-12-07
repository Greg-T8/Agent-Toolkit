# ---------------------------------------------------------------------------
# Description   : Authenticate and recover release metadata before verification
# Context       : Agent Toolkit 1.3.62 shared script delivery diagnostic
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Harden cache paths, ZIP inspection, and pre-launch audit
#   2026-12-07 - Initial version
# ---------------------------------------------------------------------------

# This code runs in the host, not from the untrusted candidate archive.
import hashlib
import json
import re
import stat
import sys
import tempfile
import zlib
from pathlib import Path
from time import perf_counter
from zipfile import ZIP_DEFLATED, ZIP_STORED, BadZipFile, ZipFile, ZipInfo

# Accept only the two pilot consumers and their known cache member aliases.
CONSUMERS = {
    "excalidraw-svg": ("1.4.0", "render_scene.py"),
    "editorial-style": ("1.2.1", "editorial_check.py"),
}
VERIFIER = "evidence/verify-and-run.py.txt"
VERIFIER_PATH = "references/verify-and-run.py.txt"
HOST = "evidence/manifest-host.py.txt"
HOST_PATH = "references/manifest-host.py.txt"
LIMIT = 1024 * 1024
AUTHENTICATED_HOST: bytes


# Parse the independently retrieved installed trust anchor.
def inventory(raw: bytes, release: str) -> dict:
    """Return the pinned identities, keyed by exact archive member name."""
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", release) or len(raw) > 2048:
        raise ValueError("invalid release identity or trust record size")
    record = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    if (
        not isinstance(record, dict)
        or set(record) != {"schema", "release", "skills", "verifier", "host"}
        or type(record["schema"]) is not int or record["schema"] != 1
        or record["release"] != release or not isinstance(record["skills"], dict)
        or set(record["skills"]) != set(CONSUMERS)
    ):
        raise ValueError("trust record does not match the installed pilot release")

    # Bind metadata and data to their canonical installed paths and skill versions.
    files = {
        VERIFIER: identity(record["verifier"], VERIFIER_PATH),
        HOST: identity(record["host"], HOST_PATH),
    }
    for skill, (version, name) in CONSUMERS.items():
        item = record["skills"][skill]
        prefix = f"skills/{skill}/scripts/"
        if (
            not isinstance(item, dict) or set(item) != {"version", "manifest", "script"}
            or item["version"] != version
        ):
            raise ValueError("invalid skill identity in trust record")
        files[manifest_member(skill)] = identity(
            item["manifest"], prefix + "release-manifest.json"
        )
        files[script_member(skill)] = identity(item["script"], prefix + name)
    return files


# Use an explicit path for each role; never guess or search by basename.
def manifest_member(skill: str) -> str:
    """Return the exact cache member for the skill's full release manifest."""
    return f"manifests/{skill}/release-manifest.json"


def script_member(skill: str) -> str:
    """Return the exact cache member for the skill's executable."""
    return f"verified/{skill}/{CONSUMERS[skill][1]}"


def unique_object(pairs: list) -> dict:
    """Reject every duplicate JSON key, including nested keys."""
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate trust-record or manifest field")
    return result


def identity(item: dict, path: str) -> dict:
    """Validate the canonical path, bounded length, and digest fields."""
    if (
        not isinstance(item, dict) or set(item) != {"path", "bytes", "sha256"}
        or item["path"] != path
        or type(item["bytes"]) is not int or not 0 < item["bytes"] <= LIMIT
        or not isinstance(item["sha256"], str)
        or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])
    ):
        raise ValueError(f"invalid installed identity: {path}")
    return item


def checked(data: bytes, item: dict) -> bool:
    """Verify exact bytes without normalization or reliance on ZIP metadata."""
    return len(data) == item["bytes"] and hashlib.sha256(data).hexdigest() == item["sha256"]


def read_file(path: Path, item: dict) -> bytes:
    """Read at most the pinned length plus one to detect excess input."""
    with path.open("rb") as stream:
        return stream.read(item["bytes"] + 1)


# Inspect a bounded materialized ZIP before reading any payload.
def inspect_archive(archive: ZipFile) -> dict:
    """Reject ambiguous names, special members, and excessive expansion."""
    members, seen = {}, {}
    listing = archive.infolist()
    if len(listing) > 256 or sum(item.file_size for item in listing) > 4 * LIMIT:
        raise ValueError("archive exceeds metadata bounds")
    for item in listing:
        name = item.orig_filename
        parts = name.rstrip("/").split("/")
        kind = stat.S_IFMT(item.external_attr >> 16)
        key = "/".join(parts).casefold()
        if (
            not re.fullmatch(r"[A-Za-z0-9 ._()-]+(?:/[A-Za-z0-9 ._()-]+)*/?", name)
            or any(part in ("", ".", "..") or part.endswith((".", " ")) for part in parts)
            or key in seen or name != item.filename
            or kind not in (0, stat.S_IFREG, stat.S_IFDIR)
            or (kind != 0 and item.is_dir() != (kind == stat.S_IFDIR))
            or (item.is_dir() and item.file_size)
            or item.file_size > LIMIT or item.flag_bits & 1
            or item.compress_type not in (ZIP_STORED, ZIP_DEFLATED)
        ):
            raise ValueError(f"unsafe or duplicate ZIP member: {name!r}")
        seen[key] = item.is_dir()
        if not item.is_dir():
            members[name] = item
    for name in seen:
        parent = name.rpartition("/")[0]
        while parent:
            if seen.get(parent) is False:
                raise ValueError(f"ZIP file is also a parent directory: {parent!r}")
            parent = parent.rpartition("/")[0]
    return members


# Keep local cache reads and replacements inside the session-owned root.
def private_path(root: Path, path: Path, directory: bool = False) -> None:
    """Refuse links, reparse points, and non-regular entries inside the cache."""
    parts = path.relative_to(root).parts
    current = root
    for index in range(len(parts) + 1):
        try:
            info = current.lstat()
        except FileNotFoundError:
            return
        allowed = stat.S_ISDIR if index < len(parts) or directory else stat.S_ISREG
        if not allowed(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"unexpected entry in private cache: {current}")
        if index < len(parts):
            current = current / parts[index]


# Verify the optional reusable helper before interpreting any of its bytes.
def load_host(
    raw: bytes, release: str, root: Path, archive: Path | None = None,
    installed: Path | None = None,
) -> dict:
    """Load only the independently verified helper into a new namespace."""
    item = inventory(raw, release)[HOST]
    start = perf_counter()
    local = root / "meta" / release / HOST
    private_path(root, local)
    payload, route = b"", "local"
    try:
        payload = read_file(local, item)
    except OSError:
        pass
    if not checked(payload, item) and archive is not None:
        route = "library"
        try:
            with archive.open("rb") as stream:
                if stream.seek(0, 2) > 2 * LIMIT:
                    raise ValueError("ZIP exceeds materialization limit")
                with ZipFile(stream) as source:
                    member = inspect_archive(source).get(HOST)
                    if member is not None and member.file_size == item["bytes"]:
                        payload = source.read(member)
        except (OSError, RuntimeError, ValueError, BadZipFile, zlib.error):
            route = "library_rejected"
    if not checked(payload, item) and installed is not None:
        route = "installed"
        try:
            payload = read_file(installed / HOST, item)
        except OSError:
            route = "installed_unavailable"
    if not checked(payload, item):
        raise ValueError(f"no authenticated host helper: {route}")
    print(json.dumps({
        "phase": "host_bootstrap", "path": route, "identity": item,
        "elapsed_ms": (perf_counter() - start) * 1000,
    }), file=sys.stderr, flush=True)
    namespace = {"__name__": "manifest_host", "AUTHENTICATED_HOST": payload}
    exec(compile(payload, HOST, "exec"), namespace)
    return namespace


# BEGIN INSTALLED HOST HELPER
# Locate the original verifier cache without promoting unverified sidecars.
def script_cache(root: Path, release: str, skill: str, item: dict) -> Path:
    """Return the unchanged verifier's digest-keyed executable path."""
    return root / release / skill / item["sha256"] / CONSUMERS[skill][1]


def collect(
    raw: bytes, release: str, root: Path, archive: Path | None = None,
    installed: Path | None = None,
) -> tuple[dict, list]:
    """Select verified local, authorized archive, then installed candidates by file."""
    files = inventory(raw, release)
    local = {name: root / "meta" / release / name for name in files}
    for skill in CONSUMERS:
        name = script_member(skill)
        local[name] = script_cache(root, release, skill, files[name])
    values, events = {}, []
    if checked(AUTHENTICATED_HOST, files[HOST]):
        values[HOST] = AUTHENTICATED_HOST

    # Time each independent byte check and retain the source and verdict.
    def consider(name: str, route: str, read) -> None:
        start = perf_counter()
        try:
            data = read()
            read_end = perf_counter()
            digest = hashlib.sha256(data).hexdigest()
            item = files[name]
            matches = (len(data), digest) == (item["bytes"], item["sha256"])
            status = "verified" if matches else "mismatch"
            verification_ms = (perf_counter() - read_end) * 1000
        except (OSError, RuntimeError, ValueError, BadZipFile, zlib.error):
            data, digest, status = b"", None, "unavailable"
            read_end, verification_ms = perf_counter(), None
        if status == "verified":
            values[name] = data
        events.append({
            "member": name, "path": route, "status": status, "bytes": len(data),
            "sha256": digest, "read_ms": (read_end - start) * 1000,
            "verification_ms": verification_ms,
        })

    for name, path in local.items():
        if name not in values:
            private_path(root, path)
            consider(name, "local", lambda: read_file(path, files[name]))

    # Use metadata-only inspection, then read only exact missing allowlisted members.
    if archive is not None and files.keys() - values.keys():
        start = perf_counter()
        try:
            with archive.open("rb") as stream:
                if stream.seek(0, 2) > 2 * LIMIT:
                    raise ValueError("ZIP exceeds materialization limit")
                with ZipFile(stream) as source:
                    members = inspect_archive(source)
                    events.append({
                        "path": "library_inspection", "status": "verified_metadata",
                        "elapsed_ms": (perf_counter() - start) * 1000,
                    })
                    for name, item in files.items():
                        if name not in values:
                            member = members.get(name)
                            if member is not None and member.file_size == item["bytes"]:
                                consider(name, "library", lambda: source.read(member))
                            else:
                                events.append({
                                    "member": name, "path": "library",
                                    "status": "missing_or_size_mismatch",
                                })
        except (OSError, RuntimeError, ValueError, BadZipFile) as error:
            events.append({
                "path": "library_inspection", "status": "rejected", "reason": str(error),
                "elapsed_ms": (perf_counter() - start) * 1000,
            })
    elif files.keys() - values.keys():
        events.append({"path": "library_inspection", "status": "not_materialized"})
    if installed is not None:
        for name, item in files.items():
            if name not in values:
                consider(name, "installed", lambda: read_file(installed / name, item))
    return values, events


# Write authenticated metadata atomically in the private invocation environment.
def keep(path: Path, data: bytes, scratch: Path) -> None:
    """Avoid rewriting matching metadata on warm runs."""
    if not matches_local(path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = scratch / path.name
        temporary.write_bytes(data)
        temporary.replace(path)


def matches_local(path: Path, expected: bytes) -> bool:
    """Compare bounded local bytes without assuming the cache is readable."""
    try:
        return read_file(path, {"bytes": len(expected)}) == expected
    except OSError:
        return False


# Authenticate the full manifest and in-memory verifier before calling either.
def run_verified(
    raw: bytes, release: str, skill: str, root: Path, values: dict,
    args: list[str], source: Path | None = None, blocks: Path | None = None,
) -> int:
    """Run the genuine verifier with authenticated metadata and optional fallback."""
    start = perf_counter()
    files = inventory(raw, release)
    version, name = CONSUMERS[skill]
    meta, executable = manifest_member(skill), script_member(skill)
    for member in (meta, VERIFIER, HOST):
        if member not in values or not checked(values[member], files[member]):
            raise ValueError(f"missing or unverified input: {member}")
    full = json.loads(values[meta], object_pairs_hook=unique_object)
    script = files[executable]
    if (
        full["agent_toolkit_version"] != release or full["skill_version"] != version
        or any(full["delivery"][key] != value for key, value in script.items())
    ):
        raise ValueError("full manifest does not bind the pinned consumer")
    if executable not in values and source is None and blocks is None:
        raise ValueError(f"missing authenticated executable or installed fallback: {skill}")
    if executable in values and not checked(values[executable], script):
        raise ValueError("recovered executable does not match the trust record")

    manifest = root / "meta" / release / meta
    verifier = root / "meta" / release / VERIFIER
    helper = root / "meta" / release / HOST
    current = script_cache(root, release, skill, script)
    sidecar = current.with_name("release-manifest.json")
    for path in (manifest, verifier, helper, current, sidecar):
        private_path(root, path)
    if current.parent.is_dir() and set(current.parent.iterdir()) - {current, sidecar}:
        raise ValueError("unexpected files beside the consumer; use a fresh private cache")

    # Keep exact full bytes for the existing block validator and compiler sidecar.
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as directory:
        scratch = Path(directory)
        keep(manifest, values[meta], scratch)
        keep(verifier, values[VERIFIER], scratch)
        keep(helper, values[HOST], scratch)
        options = []
        if executable in values:
            if not matches_local(current, values[executable]):
                candidate = scratch / name
                candidate.write_bytes(values[executable])
                options += ["--library-file", str(candidate)]
        if source is not None:
            options += ["--source", str(source)]
        if blocks is not None:
            options += ["--blocks", str(blocks)]
        if not checked(read_file(manifest, files[meta]), files[meta]):
            raise ValueError("staged manifest no longer matches installed identity")
        print(json.dumps({
            "phase": "host_gate", "release": release, "skill": skill,
            "manifest": files[meta], "verifier": files[VERIFIER],
            "trust_record_sha256": hashlib.sha256(raw).hexdigest(),
            "consumer": script, "consumer_candidate_verified": executable in values,
            "elapsed_ms": (perf_counter() - start) * 1000,
        }), file=sys.stderr, flush=True)
        previous = sys.argv
        sys.argv = [VERIFIER, str(manifest), release, skill, version, str(root),
                    *options, "--", *args]
        try:
            exec(compile(values[VERIFIER], VERIFIER, "exec"), {"__name__": "__main__"})
        except SystemExit as result:
            return result.code
        finally:
            sys.argv = previous
    raise ValueError("verified entry point did not report an exit")


# Generate a minimal cache only when the host has user authorization to retain it.
def create_cache(raw: bytes, release: str, values: dict, output: Path) -> None:
    """Write only the six exact current members, never unrelated diagnostic data."""
    files = inventory(raw, release)
    for name, item in files.items():
        if name not in values or not checked(values[name], item):
            raise ValueError(f"cannot cache unverified or missing member: {name}")
    if output.name != f"agent-toolkit-{release}-delivery-cache.zip":
        raise ValueError("cache filename does not match release")
    with ZipFile(output, "x") as archive:
        for name in sorted(files):
            archive.writestr(ZipInfo(name), values[name], compress_type=ZIP_DEFLATED)

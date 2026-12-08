# ---------------------------------------------------------------------------
# Description   : Authenticate the installed pilot's host helper before loading it
# Context       : Agent Toolkit shared script delivery pilot, Task 04F
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Initial version
# ---------------------------------------------------------------------------

# Use only standard-library operations before authenticating the helper.
import json
import stat
import sys
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from time import perf_counter
from zipfile import ZIP_DEFLATED, ZIP_STORED, BadZipFile, ZipFile
from zlib import error as ZipError

# Pin the installed record and the exact names a cache may expose.
RELEASE = "@RELEASE@"
TRUST_SHA256 = "@TRUST_SHA256@"
HOST = "evidence/manifest-host.py.txt"
MEMBERS = {
    HOST, "evidence/verify-and-run.py.txt",
    "manifests/excalidraw-svg/release-manifest.json",
    "manifests/editorial-style/release-manifest.json",
    "verified/excalidraw-svg/render_scene.py",
    "verified/editorial-style/editorial_check.py",
}
LIMIT = 1 << 20
CANDIDATE_ERRORS = (
    OSError, ValueError, RuntimeError, BadZipFile, ZipError, EOFError, KeyError,
)


# Select one verified byte snapshot; never compile from a path.
def load_host(raw: bytes, release: str, root: Path, archive: Path | None = None,
              installed: Path | None = None) -> dict:
    """Load the exact helper from a private cache, Library ZIP, or installed copy."""
    start = perf_counter()
    if release != RELEASE or len(raw) > 2048 or sha256(raw).hexdigest() != TRUST_SHA256:
        raise ValueError("trust record does not match the installed loader")
    item = json.loads(raw)["host"]
    size = item["bytes"]
    routes = [("local", root / "meta" / release / HOST, root),
              ("library", archive, None),
              ("installed", installed / HOST if installed else None, installed)]
    snapshot = None
    for route, path, base in routes:
        if path is None:
            continue
        try:
            if base is None:
                snapshot = open_cache(path)
                member = snapshot.getinfo(HOST)
                if member.file_size != size:
                    continue
                payload = snapshot.read(member)
            else:
                private_path(base, path)
                with path.open("rb") as stream:
                    payload = stream.read(size + 1)
        except CANDIDATE_ERRORS:
            continue
        if (len(payload), sha256(payload).hexdigest()) == (size, item["sha256"]):
            break
    else:
        if snapshot is not None:
            snapshot.close()
        raise ValueError("no authenticated host helper")

    # Supply the same gate primitives to the authenticated helper.
    namespace = {
        "__name__": "manifest_host", "AUTHENTICATED_HOST": payload,
        "open_cache": open_cache, "private_path": private_path,
        "CANDIDATE_ERRORS": CANDIDATE_ERRORS, "TRUST_SHA256": TRUST_SHA256,
        "CACHE_SNAPSHOT": (archive, snapshot) if snapshot is not None else None,
    }
    auth_ms = (perf_counter() - start) * 1000
    exec(compile(payload, HOST, "exec"), namespace)
    namespace["inventory"](raw, release)
    print(json.dumps({"phase": "host_bootstrap", "path": route, "identity": item,
                      "elapsed_ms": auth_ms}), file=sys.stderr, flush=True)
    return namespace


# Bound the archive snapshot and reject unsafe metadata before any member read.
def open_cache(path: Path) -> ZipFile:
    """Open a bounded ZIP containing only exact pilot member paths."""
    private_path(path.parent, path)
    with path.open("rb") as stream:
        payload = stream.read(2 * LIMIT + 1)
    if len(payload) > 2 * LIMIT:
        raise ValueError("delivery ZIP exceeds 2 MiB")
    archive = ZipFile(BytesIO(payload))
    listing = archive.infolist()
    names = {item.orig_filename for item in listing}
    if (
        len(names) != len(listing) or not names <= MEMBERS
        or sum(item.file_size for item in listing) > 4 * LIMIT
        or any(
            item.filename != item.orig_filename or item.file_size > LIMIT
            or stat.S_IFMT(item.external_attr >> 16) not in (0, stat.S_IFREG)
            or item.external_attr & 0x410 or item.compress_size > 2 * LIMIT
            or item.compress_type not in (ZIP_STORED, ZIP_DEFLATED) or item.flag_bits & 1
            for item in listing
        )
    ):
        archive.close()
        raise ValueError("invalid delivery ZIP member metadata")
    return archive


# Keep candidate reads and cache writes inside regular, private paths.
def private_path(root: Path, path: Path) -> None:
    """Reject links, reparse points, and special files under the trusted parent."""
    entry = root
    for part in (*path.relative_to(root).parts, None):
        try:
            info = entry.lstat()
        except FileNotFoundError:
            return
        allowed = stat.S_ISREG if part is None else stat.S_ISDIR
        if not allowed(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"unexpected candidate path: {entry}")
        if part is not None:
            entry /= part

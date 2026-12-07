# ---------------------------------------------------------------------------
# Description   : Verify and run an installed pilot script
# Context       : Agent Toolkit shared script delivery pilot
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Initial version
# ---------------------------------------------------------------------------

# Load only standard-library code before verifying the consumer.
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from time import perf_counter

# Restrict the pilot to its two known entry points.
FILES = {"excalidraw-svg": "render_scene.py", "editorial-style": "editorial_check.py"}


# Keep audit output separate from consumer stdout.
def main() -> int:
    """Run one attempt and report why it ran or stopped."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("bundle_version")
    parser.add_argument("skill", choices=FILES)
    parser.add_argument("skill_version")
    parser.add_argument("cache", type=Path)
    parser.add_argument("--library-file", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--blocks", type=Path)
    arguments = sys.argv[1:]
    boundary = arguments.index("--") if "--" in arguments else len(arguments)
    args = parser.parse_args(arguments[:boundary])
    start = perf_counter()
    report = {"events": [], "command": None, "exit_code": None, "cwd": str(Path.cwd())}
    try:
        return deliver(args, arguments[boundary + 1:], report)
    except (ValueError, KeyError, TypeError, OSError) as error:
        report["error"] = str(error)
        return 2
    finally:
        report["local_attempt_ms"] = (perf_counter() - start) * 1000
        print(json.dumps(report), file=sys.stderr, flush=True)


# Validate resource identities before opening a candidate executable.
def load_manifest(args: argparse.Namespace) -> tuple[bytes, dict]:
    """Read separately materialized installed metadata, not a cache sidecar."""
    raw = args.manifest.read_bytes()
    manifest = json.loads(raw, object_pairs_hook=unique_fields)
    name = FILES[args.skill]
    entry = manifest["delivery"]
    legacy_key = "compiler" if args.skill == "excalidraw-svg" else "checker"
    identity = {key: entry[key] for key in ("bytes", "sha256")} | {"file": name}
    if (
        not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", args.bundle_version)
        or manifest["agent_toolkit_version"] != args.bundle_version
        or manifest["skill_version"] != args.skill_version
        or entry["schema"] != 1
        or entry["path"] != f"skills/{args.skill}/scripts/{name}"
        or entry["encoding"] != "utf-8-lf-final-lf"
        or not valid_record(entry)
        or manifest[legacy_key] != identity
    ):
        raise ValueError("installed manifest does not match the requested release or script")

    # Reject gaps, overlapping ranges, and noncanonical resource names.
    offset, line = 0, 1
    for number, block in enumerate(entry["blocks"], 1):
        if (
            not valid_record(block)
            or type(block["ordinal"]) is not int or block["ordinal"] != number
            or type(block["offset"]) is not int or block["offset"] != offset
            or type(block["first_line"]) is not int or block["first_line"] != line
            or type(block["last_line"]) is not int
            or not line <= block["last_line"] < line + 64
            or block["resource"] != f"scripts/delivery/block-{number:03}.txt"
        ):
            raise ValueError(f"invalid manifest block {number}")
        offset += block["bytes"]
        line = block["last_line"] + 1
    if offset != entry["bytes"]:
        raise ValueError("manifest block sizes do not cover the script")
    return raw, entry


# Enforce one value per JSON key.
def unique_fields(pairs: list[tuple]) -> dict:
    """Reject ambiguous metadata rather than accepting the last duplicate."""
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate manifest field")
    return fields


# Validate the shape before using a digest or length.
def valid_record(record: dict) -> bool:
    """Check the fields required to verify bytes."""
    return (
        type(record["bytes"]) is int
        and record["bytes"] > 0
        and re.fullmatch(r"[0-9a-f]{64}", record["sha256"]) is not None
    )


# Count and hash the exact bytes without text normalization.
def verify(data: bytes, record: dict) -> bool:
    """Match both integrity fields, not either one in isolation."""
    return (
        len(data) == record["bytes"]
        and hashlib.sha256(data).hexdigest() == record["sha256"]
    )


# Record local phase status without assuming a hosted transfer occurred.
def record(report: dict, phase: str, start: float, **details: object) -> None:
    """Record one observed stage of this attempt."""
    report["events"].append(
        {"phase": phase, "elapsed_ms": (perf_counter() - start) * 1000, **details}
    )


# Verify any existing file before it can supply bytes to the launcher.
def read_candidate(
    path: Path | None, entry: dict, report: dict, phase: str
) -> bytes | None:
    """Return verified bytes or diagnose why this delivery path cannot be used."""
    start = perf_counter()
    try:
        data = path.read_bytes() if path is not None else None
    except FileNotFoundError:
        record(report, phase, start, status="missing")
        return None
    except OSError as error:
        record(report, phase, start, status="unavailable", reason=str(error))
        return None
    status = "not supplied" if data is None else "mismatch"
    size = len(data) if data is not None else None
    digest = hashlib.sha256(data).hexdigest() if data is not None else None
    if size == entry["bytes"] and digest == entry["sha256"]:
        status = "verified"
    record(report, phase, start, status=status, bytes=size, sha256=digest)
    return data if status == "verified" else None


# Assemble verified fragments without guessing or repairing their bytes.
def assemble(args: argparse.Namespace, entry: dict, report: dict) -> bytes:
    """Use addressed replacements first, then corresponding full-text line ranges."""
    start = perf_counter()
    lines = args.source.read_bytes().split(b"\n") if args.source else []
    blocks = entry["blocks"]
    if args.blocks and {
        path.name for path in args.blocks.glob("block-*.txt")
    } - {Path(block["resource"]).name for block in blocks}:
        raise ValueError("unexpected block in staging directory")
    if args.source and (len(lines) != blocks[-1]["last_line"] + 1 or lines[-1]):
        record(report, "full_text", start, status="line count or ending mismatch")
        lines = []
    record(report, "staged_source_read", start)

    # Keep the existing staged files intact so a retry can replace just failed blocks.
    start = perf_counter()
    parts, failed = [], []
    for block in blocks:
        replacement = args.blocks / Path(block["resource"]).name if args.blocks else None
        if replacement and replacement.is_file():
            data = replacement.read_bytes()
        elif lines:
            data = b"\n".join(lines[block["first_line"] - 1:block["last_line"]]) + b"\n"
        else:
            data = b""
        if not verify(data, block):
            failed.append(block["ordinal"])
        parts.append(data)
    record(report, "block_verification", start, failed_blocks=failed)
    if failed:
        raise ValueError("missing or mismatched blocks; no consumer command ran")
    return b"".join(parts)


# Publish only verified bytes into a private cache owned by this execution host.
def publish(path: Path, data: bytes) -> None:
    """Replace a completed file atomically and never expose a partial write."""
    with tempfile.TemporaryDirectory(dir=path.parent.parent) as directory:
        staged = Path(directory) / path.name
        staged.write_bytes(data)
        staged.replace(path)


# Verify the final path immediately before launching the unchanged consumer.
def deliver(args: argparse.Namespace, consumer_args: list[str], report: dict) -> int:
    """Reuse, recover, or assemble, then execute only if verification succeeds."""
    start = perf_counter()
    raw, entry = load_manifest(args)
    record(report, "manifest_validation", start, status="verified_identity")
    report.update(
        source_bytes=entry["bytes"], sha256=entry["sha256"],
        bundle_version=args.bundle_version, skill=args.skill,
        skill_version=args.skill_version, distributed_path=entry["path"],
    )
    cache = args.cache / args.bundle_version / args.skill / entry["sha256"]
    script = cache.resolve() / FILES[args.skill]
    data = read_candidate(script, entry, report, "warm_cache")
    path = "warm_cache"
    if data is None:
        data = read_candidate(args.library_file, entry, report, "library_file")
        path = "library_file"
        if data is None:
            path = "installed_blocks" if args.blocks else "installed_text"
            if args.blocks and args.source:
                path = "mixed"
            report["delivery_path"] = path
            data = assemble(args, entry, report)
        start = perf_counter()
        if not verify(data, entry):
            record(report, "assembly_verification", start, status="mismatch")
            raise ValueError("whole-file assembly does not match installed manifest")
        record(report, "assembly_verification", start, status="verified")
        start = perf_counter()
        script.parent.mkdir(parents=True, exist_ok=True)
        publish(script, data)
        record(report, "cache_publication", start, status="written")
    report["delivery_path"] = path

    # Give the unchanged compiler a sidecar from the independently read manifest.
    if args.skill == "excalidraw-svg":
        sidecar = script.with_name("release-manifest.json")
        if not sidecar.is_file() or sidecar.read_bytes() != raw:
            publish(sidecar, raw)
    if read_candidate(script, entry, report, "pre_execution_verification") is None:
        raise ValueError("final file verification failed")
    command = [sys.executable, str(script), *consumer_args]
    start = perf_counter()
    process = subprocess.run(command, check=False)
    report.update(command=command, exit_code=process.returncode)
    record(report, "execution", start, status="finished")
    return process.returncode


# Run the verifier when invoked as a script or through the verified loader.
if __name__ == "__main__":
    sys.exit(main())

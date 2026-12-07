# ---------------------------------------------------------------------------
# Description   : Build the two-consumer pilot from the accepted plugin archive
# Context       : Agent Toolkit shared script delivery pilot
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Initial version
# ---------------------------------------------------------------------------

# Use only the standard library so the pilot build needs no new dependencies.
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

# Base the overlay on released bytes rather than a reconstructed dirty checkout.
BASE_VERSION = "1.3.60"
VERSION = "1.3.61"
BASE_HASH = "bd97b1fa71b38966a4c6ce85b7f37d7d0d2bd10238dc7535360ac8449356f473"
CONSUMERS = {
    "excalidraw-svg": ("1.4.0", "render_scene.py", "compiler"),
    "editorial-style": ("1.2.1", "editorial_check.py", "checker"),
}
HOST_MANIFESTS = ("manifest.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json")
PILOT_DIR = Path(__file__).resolve().parent
CHUNK_LINES = 64


# Build and verify a new archive without replacing historical releases.
def main() -> None:
    """Read the accepted package and publish a verified, local-only candidate."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.name != f"agent-toolkit-{VERSION}.plugin.zip":
        parser.error(f"output must be agent-toolkit-{VERSION}.plugin.zip")
    if args.output.exists():
        parser.error("output already exists; use a separate output directory for a rebuild")
    expected = create_entries(args.baseline)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as directory:
        candidate = Path(directory) / args.output.name
        with ZipFile(candidate, "w") as archive:
            for path, data in sorted(expected.items()):
                info = ZipInfo(path)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(candidate) as archive:
            if archive.namelist() != sorted(expected) or archive.testzip():
                raise ValueError("candidate entries or CRCs did not match")
            for path, data in expected.items():
                if archive.read(path) != data:
                    raise ValueError(f"candidate bytes did not match: {path}")
        # Publish without replacement on either platform.
        if os.name == "nt":
            os.rename(candidate, args.output)
        else:
            os.link(candidate, args.output)
    print(f"Packaged {len(expected)} entries: {args.output}")
    print(f"SHA-256 {sha256(args.output.read_bytes())}")


# Centralize metadata serialization and byte identity.
def json_bytes(value: dict) -> bytes:
    """Serialize release metadata with deterministic UTF-8 and LF endings."""
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def sha256(data: bytes) -> str:
    """Calculate the SHA-256 of the exact bytes."""
    return hashlib.sha256(data).hexdigest()


def integrity(data: bytes) -> dict:
    """Return the byte count and digest of the distributed payload."""
    return {"bytes": len(data), "sha256": sha256(data)}


# Keep text canonical before dividing it into complete source lines.
def canonical(data: bytes) -> str:
    """Require UTF-8 without a BOM or CR and with a final LF."""
    text = data.decode("utf-8")
    if text.startswith("\ufeff") or "\r" in text or not text.endswith("\n"):
        raise ValueError("expected canonical UTF-8 source with LF and final LF")
    return text


def add_delivery(
    entries: dict[str, bytes], skill: str, version: str, name: str, legacy_key: str
) -> None:
    """Generate a manifest and addressable text blocks beside the original script."""
    prefix = f"skills/{skill}/"
    source_path = prefix + "scripts/" + name
    data = entries[source_path]
    lines = canonical(data)[:-1].split("\n")
    manifest_path = prefix + "scripts/release-manifest.json"
    manifest = json.loads(entries.get(manifest_path, b"{}"))
    identity = {"file": name, **integrity(data)}
    if manifest and (
        manifest["agent_toolkit_version"] != BASE_VERSION
        or manifest["skill_version"] != version or manifest[legacy_key] != identity
    ):
        raise ValueError(f"baseline release metadata is inconsistent for {skill}")

    # Assign stable ordinals and compute offsets from the exact UTF-8 blocks.
    index, offset = [], 0
    for ordinal, start in enumerate(range(0, len(lines), CHUNK_LINES), 1):
        group = lines[start:start + CHUNK_LINES]
        block = ("\n".join(group) + "\n").encode("utf-8")
        resource = f"scripts/delivery/block-{ordinal:03}.txt"
        entries[prefix + resource] = block
        index.append({
            "ordinal": ordinal, "offset": offset, "first_line": start + 1,
            "last_line": start + len(group), "resource": resource, **integrity(block),
        })
        offset += len(block)
    if b"".join(entries[prefix + item["resource"]] for item in index) != data:
        raise ValueError(f"block reconstruction failed for {source_path}")
    manifest.update({
        "agent_toolkit_version": VERSION, "skill_version": version, legacy_key: identity,
        "delivery": {
            "schema": 1, "path": source_path, "encoding": "utf-8-lf-final-lf",
            **integrity(data), "blocks": index,
        },
    })
    entries[manifest_path] = json_bytes(manifest)


# Modify only the hosted delivery instructions in each installed entry point.
def link_protocol(text: str, skill: str) -> str:
    """Redirect installed script use, leaving the local examples and rules intact."""
    newline = "\r\n" if "\r\n" in text else "\n"
    link = "[verified script delivery](references/script-delivery.md)"
    if skill == "excalidraw-svg":
        start = text.index("Before executing a staged compiler,")
        end = text.index("```shell", start)
        note = (
            f"For installed or staged use, follow {link} before every run.\n"
            + "Use the current installed release manifest, and keep its verified copy\n"
            + "beside the compiler. The commands below show the consumer arguments.\n\n"
        )
        return text[:start] + note.replace("\n", newline) + text[end:]
    anchor = "   the checker on every Markdown or text draft"
    start = text.index(newline * 2 + "   ```bash", text.index(anchor))
    note = (
        f"\n   For installed or staged use, follow {link} before each run."
        + "\n   Pass the draft path and any options as consumer arguments."
    )
    return text[:start] + note.replace("\n", newline) + text[start:]


# Preserve all baseline entries outside the documented overlay.
def create_entries(baseline: Path) -> dict[str, bytes]:
    """Create the versioned overlay and regenerate its complete file inventory."""
    if sha256(baseline.read_bytes()) != BASE_HASH:
        raise ValueError("baseline archive is not the accepted Agent Toolkit 1.3.60 ZIP")
    with ZipFile(baseline) as archive:
        entries = {name: archive.read(name) for name in archive.namelist()}
    manifest = json.loads(entries["bundle-manifest.json"])
    if manifest["version"] != BASE_VERSION:
        raise ValueError("unexpected baseline version")
    paths = {item["path"] for item in manifest["files"]}
    for item in manifest["files"]:
        if sha256(entries[item["path"]]) != item["sha256"]:
            raise ValueError(f'baseline inventory did not match: {item["path"]}')
    verifier = (PILOT_DIR / "verify_and_run.py").read_bytes()
    canonical(verifier)
    protocol = canonical((PILOT_DIR / "protocol.md").read_bytes())
    for skill, (version, name, legacy_key) in CONSUMERS.items():
        add_delivery(entries, skill, version, name, legacy_key)
        prefix = f"skills/{skill}/"
        skill_entry = prefix + "SKILL.md"
        text = entries[skill_entry].decode("utf-8")
        entries[skill_entry] = link_protocol(text, skill).encode("utf-8")
        entries[prefix + "references/verify-and-run.py.txt"] = verifier
        guide = protocol.replace("@BUNDLE@", VERSION).replace("@SKILL@", skill)
        guide = guide.replace("@SKILL_VERSION@", version).replace("@SCRIPT@", name)
        guide = guide.replace("@VERIFIER_HASH@", sha256(verifier))
        guide = guide.replace("@VERIFIER_BYTES@", str(len(verifier)))
        entries[prefix + "references/script-delivery.md"] = guide.encode("utf-8")
        paths.update(path for path in entries if path.startswith(prefix))

    # Retain the base build provenance and identify the exact versioned overlay.
    for path in HOST_MANIFESTS:
        host = json.loads(entries[path])
        host["version"] = VERSION
        entries[path] = json_bytes(host)
    manifest.update({
        "version": VERSION,
        "pilot": {
            "base_version": BASE_VERSION,
            "base_sha256": BASE_HASH,
            "status": "local-candidate",
            "consumers": list(CONSUMERS),
            "inputs": {
                path.name: integrity(path.read_bytes())
                for path in sorted(PILOT_DIR.glob("*"))
                if path.name in {"build_candidate.py", "verify_and_run.py", "protocol.md"}
            },
        },
        "files": [{"path": path, "sha256": sha256(entries[path])} for path in sorted(paths)],
    })
    manifest.pop("generatedUtc", None)
    entries["bundle-manifest.json"] = json_bytes(manifest)
    return entries


# Keep import side effects out of local validation.
if __name__ == "__main__":
    main()

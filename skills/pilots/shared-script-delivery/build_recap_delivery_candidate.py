# ---------------------------------------------------------------------------
# Description   : Build the local corrective recap delivery candidate
# Context       : Agent Toolkit shared script delivery pilot, Task 05E-4
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-08
# Revision History:
#   2026-12-08 - Apply the recap delivery overlay to verified Task 05D inputs
# ---------------------------------------------------------------------------

# Reuse the deterministic ZIP writer, delivery paths, and manifest serializers.
import argparse
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from build_candidate import HOST_MANIFESTS, integrity, json_bytes, sha256
from build_recap_candidate import (
    CONFIG,
    CONSUMERS,
    GUIDE,
    LOADER,
    MANIFEST,
    RECAP,
    SOURCE,
    SVG,
    TRUST,
    VERSION as BASE_VERSION,
    build_archive,
    replace_once,
)

# Pin the retained Task 05D candidate independently of its internal inventory.
VERSION = "1.3.66"
BASE_HASH = "134dcc6530c4290bd72a67b67152b48cf6ab03bb7b43aeebc4b2c7db3804e84c"
RECAP_MEMBER = "skills/recap/SKILL.md"


def main() -> None:
    """Build a new candidate from the pinned ZIP and local installed records."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("installed", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.name != f"agent-toolkit-{VERSION}.plugin.zip" or args.output.exists():
        parser.error(f"Choose a new path named agent-toolkit-{VERSION}.plugin.zip")
    build_archive(create_entries(args.baseline, args.installed), args.output)


def create_entries(baseline: Path, installed: Path) -> dict[str, bytes]:
    """Keep the baseline inventory and overlay recap guidance and release metadata."""
    raw = baseline.read_bytes()
    config = CONFIG.read_bytes()
    if sha256(raw) != BASE_HASH or json.loads(config)["version"] != VERSION:
        raise ValueError("Expected the pinned Task 05D ZIP and the 1.3.66 config")
    with ZipFile(BytesIO(raw)) as archive:
        entries = {name: archive.read(name) for name in archive.namelist()}
    bundle = json.loads(entries["bundle-manifest.json"])
    for item in bundle["files"]:
        if sha256(entries[item["path"]]) != item["sha256"]:
            raise ValueError(f'Baseline inventory mismatch: {item["path"]}')

    # Use actual installed records, not an archive's claim about its own bytes.
    check_installed(entries, installed)
    compiler = (SOURCE / "scripts/render_scene.py").read_bytes()
    source_manifest = json.loads((SOURCE / MANIFEST).read_bytes())
    installed_manifest = json.loads(entries[SVG + MANIFEST])
    installed_manifest.pop("delivery")
    installed_manifest["agent_toolkit_version"] = VERSION
    if (
        compiler != entries[SVG + "scripts/render_scene.py"]
        or source_manifest != installed_manifest
    ):
        raise ValueError("Source renderer or version does not match the candidate")

    # Preserve prior overlay history and record only this candidate's inputs.
    binding = rebind_delivery(entries)
    entries[RECAP_MEMBER] = RECAP.read_bytes()
    for name in HOST_MANIFESTS:
        host_manifest = json.loads(entries[name])
        entries[name] = json_bytes(host_manifest | {"version": VERSION})
    bundle["version"] = VERSION
    bundle["recap_delivery_candidate"] = {
        "status": "local-candidate",
        "base_version": BASE_VERSION,
        "base_sha256": BASE_HASH,
        "inputs": {
            "builder": integrity(Path(__file__).read_bytes()),
            "config": integrity(config),
            "recap": integrity(entries[RECAP_MEMBER]),
            "source-release-manifest": integrity((SOURCE / MANIFEST).read_bytes()),
        },
        **binding,
    }
    for item in bundle["files"]:
        item["sha256"] = sha256(entries[item["path"]])
    entries["bundle-manifest.json"] = json_bytes(bundle)
    return entries


def check_installed(entries: dict[str, bytes], installed: Path) -> None:
    """Match both consumers and their peer guidance to installed Task 05D bytes."""
    prefixes = (*CONSUMERS, "skills/recap/", "skills/diagram-design/",
                "skills/google-workspace-design/")
    for name, expected in entries.items():
        if name.startswith(prefixes) and (installed / name).read_bytes() != expected:
            raise ValueError(f"Installed input does not match Task 05D: {name}")


def rebind_delivery(entries: dict[str, bytes]) -> dict:
    """Refresh only the two installed manifests, guides, records, and loader pins."""
    previous = entries[SVG + TRUST]
    trust = json.loads(previous)
    trust["release"] = VERSION
    for prefix in CONSUMERS:
        skill = prefix.split("/")[1]
        manifest_path = prefix + MANIFEST
        manifest = json.loads(entries[manifest_path])
        entries[manifest_path] = json_bytes(
            manifest | {"agent_toolkit_version": VERSION},
        )
        trust["skills"][skill]["manifest"] = {
            "path": manifest_path, **integrity(entries[manifest_path]),
        }
        guide_path = prefix + GUIDE
        guide = entries[guide_path].replace(BASE_VERSION.encode(), VERSION.encode())
        entries[guide_path] = replace_once(
            guide,
            b"A 1.3.64 dedicated cache can supply the compiler,",
            f"A {BASE_VERSION} dedicated cache can supply the compiler,".encode(),
        )

    # Change only the independent loader's release and trust digest constants.
    raw = (json.dumps(trust, sort_keys=True, separators=(",", ":")) + "\n").encode()
    page = replace_once(
        entries[SVG + LOADER],
        f'RELEASE = "{BASE_VERSION}"'.encode(),
        f'RELEASE = "{VERSION}"'.encode(),
    )
    page = replace_once(page, sha256(previous).encode(), sha256(raw).encode())
    loader = page.split(b"```python\n", 1)[1].split(b"```", 1)[0]
    for prefix in CONSUMERS:
        entries[prefix + TRUST] = raw
        entries[prefix + LOADER] = page
    return {"loader": integrity(loader), "trust_record": integrity(raw)}


if __name__ == "__main__":
    main()

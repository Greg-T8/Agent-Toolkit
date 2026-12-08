# ---------------------------------------------------------------------------
# Description   : Build the local Word recap publication candidate
# Context       : Agent Toolkit shared script delivery pilot, Task 05D
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-08
# Revision History:
#   2026-12-08 - Overlay recap guidance and regenerate release bindings
# ---------------------------------------------------------------------------

# Reuse the pilot serializers, identity generation, and installed routing.
import argparse
import json
import os
import tempfile
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_candidate import HOST_MANIFESTS, PILOT_DIR, integrity, json_bytes
from build_candidate import link_protocol, sha256
from build_flattened_candidate import BASE_VERSION as PREVIOUS_BASE_VERSION
from build_flattened_candidate import VERSION as BASE_VERSION
from build_flattened_candidate import (
    CONFIG,
    CONSUMERS,
    GUIDE,
    HOST,
    LOADER,
    MANIFEST,
    SOURCE,
    SVG,
    TRUST,
    replace_once,
    source_manifest,
)

# Only the verified local 1.3.64 candidate is a valid release input.
VERSION = "1.3.65"
BASE_HASH = "303c6825b75b82a4b5105c853aa782109c6f3a6deaca8ed5b538b5736c783756"
RECAP = PILOT_DIR.parents[1] / "personal/productivity/recap/SKILL.md"
MIGRATION_BEFORE = (
    f"individual resources. A {PREVIOUS_BASE_VERSION} dedicated cache can supply the unchanged\n"
    "checker and verifier if their exact bytes match. Obtain the new compiler,\n"
    "both current manifests, and the helper from the current installation."
).encode()
MIGRATION_AFTER = (
    f"individual resources. A {BASE_VERSION} dedicated cache can supply the compiler,\n"
    "checker, verifier, and helper only if their exact bytes match. Obtain both\n"
    "current manifests from the current installation. Read the current loader\n"
    "and trust record from the installation as usual."
).encode()


def main() -> None:
    """Refresh source metadata or build a separate, deterministic candidate ZIP."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("source-manifest")
    bundle = commands.add_parser("bundle")
    bundle.add_argument("baseline", type=Path)
    bundle.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "source-manifest":
        template = json.loads((SOURCE / MANIFEST).read_bytes())
        (SOURCE / MANIFEST).write_bytes(make_source_manifest(template))
    else:
        if args.output.name != f"agent-toolkit-{VERSION}.plugin.zip" or args.output.exists():
            parser.error(f"Choose a new path named agent-toolkit-{VERSION}.plugin.zip")
        entries = create_entries(args.baseline)
        build_archive(entries, args.output)


def make_source_manifest(template: dict) -> bytes:
    """Carry the standalone compiler identity into the new bundle version."""
    compiler = (SOURCE / "scripts/render_scene.py").read_bytes()
    return json_bytes(source_manifest(compiler, template) | {"agent_toolkit_version": VERSION})


def create_entries(baseline: Path) -> dict[str, bytes]:
    """Overlay only recap guidance and metadata on the pinned local ZIP."""
    config = CONFIG.read_bytes()
    base = baseline.read_bytes()
    if json.loads(config)["version"] != VERSION or sha256(base) != BASE_HASH:
        raise ValueError("Expected the 1.3.65 configuration and the pinned local 1.3.64 ZIP")
    with ZipFile(BytesIO(base)) as archive:
        entries = {name: archive.read(name) for name in archive.namelist()}

    # Confirm the prior inventory and exact compiler before making the overlay.
    bundle = json.loads(entries["bundle-manifest.json"])
    for item in bundle["files"]:
        if sha256(entries[item["path"]]) != item["sha256"]:
            raise ValueError(f'Baseline inventory mismatch: {item["path"]}')
    svg_manifest = (SOURCE / MANIFEST).read_bytes()
    baseline_manifest = json.loads(entries[SVG + MANIFEST])
    if (
        bundle["version"] != BASE_VERSION
        or (SOURCE / "scripts/render_scene.py").read_bytes()
        != entries[SVG + "scripts/render_scene.py"]
        or svg_manifest != make_source_manifest(baseline_manifest)
    ):
        raise ValueError("Source compiler or manifest does not match the release inputs")

    # Leave consumer scripts, blocks, helper, and verifier untouched.
    entries["skills/recap/SKILL.md"] = RECAP.read_bytes()
    renderer_guidance = (SOURCE / "SKILL.md").read_text(encoding="utf-8")
    entries[SVG + "SKILL.md"] = link_protocol(renderer_guidance, "excalidraw-svg").encode()
    binding = rebind_delivery(entries)
    for name in HOST_MANIFESTS:
        manifest = json.loads(entries[name])
        entries[name] = json_bytes(manifest | {"version": VERSION})

    # Preserve historical overlay provenance and add exact inputs for this overlay.
    bundle["version"] = VERSION
    bundle["recap_candidate"] = {
        "status": "local-candidate",
        "base_version": BASE_VERSION,
        "base_sha256": BASE_HASH,
        "inputs": {
            path.name: integrity(path.read_bytes())
            for path in (Path(__file__), CONFIG)
        } | {
            "recap/SKILL.md": integrity(RECAP.read_bytes()),
            "excalidraw-svg/SKILL.md": integrity((SOURCE / "SKILL.md").read_bytes()),
            "source-release-manifest.json": integrity(svg_manifest),
        },
        **binding,
    }
    bundle["files"] = [
        {"path": item["path"], "sha256": sha256(entries[item["path"]])}
        for item in bundle["files"]
    ]
    entries["bundle-manifest.json"] = json_bytes(bundle)
    return entries


def rebind_delivery(entries: dict[str, bytes]) -> dict:
    """Derive both installed manifests, trust records, and loader pins."""
    prior_trust = entries[SVG + TRUST]
    trust = json.loads(prior_trust)
    trust["release"] = VERSION
    for prefix in CONSUMERS:
        skill = prefix.split("/")[1]
        path = prefix + MANIFEST
        manifest = json.loads(entries[path])
        entries[path] = json_bytes(manifest | {"agent_toolkit_version": VERSION})
        trust["skills"][skill]["manifest"] = {"path": path, **integrity(entries[path])}
        guide = entries[prefix + GUIDE].replace(BASE_VERSION.encode(), VERSION.encode())
        entries[prefix + GUIDE] = replace_once(guide, MIGRATION_BEFORE, MIGRATION_AFTER)

    # Bind the unchanged helper and verifier through the new installed record.
    raw = (json.dumps(trust, sort_keys=True, separators=(",", ":")) + "\n").encode()
    page = replace_once(
        entries[SVG + LOADER],
        f'RELEASE = "{BASE_VERSION}"'.encode(),
        f'RELEASE = "{VERSION}"'.encode(),
    )
    page = replace_once(page, sha256(prior_trust).encode(), sha256(raw).encode())
    loader = page.split(b"```python\n", 1)[1].split(b"```", 1)[0]
    with tempfile.TemporaryDirectory() as directory:
        installed = Path(directory).resolve()
        helper_path = installed / "evidence/manifest-host.py.txt"
        helper_path.parent.mkdir()
        helper_path.write_bytes(entries[SVG + HOST])
        boot = {}
        exec(compile(loader, LOADER, "exec"), boot)
        host = boot["load_host"](raw, VERSION, installed / "cache", installed=installed)
        if set(host["inventory"](raw, VERSION)) != boot["MEMBERS"]:
            raise ValueError("Installed loader and authenticated inventory disagree")
    for prefix in CONSUMERS:
        entries[prefix + TRUST] = raw
        entries[prefix + LOADER] = page
    return {"loader": integrity(loader), "trust_record": integrity(raw)}


def build_archive(entries: dict[str, bytes], output: Path) -> None:
    """Write and read back the deterministic ZIP without replacing prior output."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        staged = Path(directory) / output.name
        with ZipFile(staged, "w") as archive:
            for name, data in sorted(entries.items()):
                info = ZipInfo(name)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(staged) as archive:
            if archive.namelist() != sorted(entries) or archive.testzip():
                raise ValueError("Candidate entries or CRCs did not match")
            for name, data in entries.items():
                if archive.read(name) != data:
                    raise ValueError(f"Candidate readback mismatch: {name}")
        if os.name == "nt":
            os.rename(staged, output)
        else:
            os.link(staged, output)
    print(f"Packaged {len(entries)} entries: {output}")
    print(f"SHA-256 {sha256(output.read_bytes())}")


if __name__ == "__main__":
    main()

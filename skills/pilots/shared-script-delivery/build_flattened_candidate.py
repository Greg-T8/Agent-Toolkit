# ---------------------------------------------------------------------------
# Description   : Package and verify the local flattened PNG candidate
# Context       : Agent Toolkit shared script delivery pilot, Task 05
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-08
# Revision History:
#   2026-12-08 - Generate publication compiler identities and release overlay
# ---------------------------------------------------------------------------

# Reuse the pilot's serialization, block indexing, and installed skill routing.
import argparse
import json
import os
import tempfile
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_candidate import (
    HOST_MANIFESTS,
    PILOT_DIR,
    add_delivery,
    canonical,
    integrity,
    json_bytes,
    link_protocol,
    sha256,
)

# Pin the verified local package, not an inferred hosted import.
BASE_VERSION = "1.3.63"
BASE_SHA256 = "6c7cba1add5243c61115f66e69ef4fabd1a3442db1e665a29bd139d622654f77"
VERSION = "1.3.64"
SVG_VERSION = "1.5.0"
SOURCE = PILOT_DIR.parents[1] / "personal/design/excalidraw-svg"
CONFIG = PILOT_DIR.parents[1] / "bundles/agent-toolkit/agent-toolkit.json"
SVG = "skills/excalidraw-svg/"
EDITORIAL = "skills/editorial-style/"
CONSUMERS = {SVG: ("render_scene.py", SVG_VERSION), EDITORIAL: ("editorial_check.py", "1.2.1")}
MANIFEST = "scripts/release-manifest.json"
HOST = "references/manifest-host.py.txt"
VERIFIER = "references/verify-and-run.py.txt"
TRUST = "references/release-trust.json"
LOADER = "references/manifest-host.md"
GUIDE = "references/script-delivery.md"
FEATURE = "opt-in flattened PNG with zero-alpha RGB normalization"
HOST_VERSION_OLD = b'"excalidraw-svg": ("1.4.0", "render_scene.py")'
HOST_VERSION_NEW = f'"excalidraw-svg": ("{SVG_VERSION}", "render_scene.py")'.encode()


# Regenerate both the standalone identity and the existing delivery block format.
def source_manifest(compiler: bytes, template: dict) -> dict:
    """Update the standalone compiler identity and preserve the feature inventory."""
    canonical(compiler)
    result = {key: value for key, value in template.items() if key != "delivery"}
    features = list(result["supported_features"])
    if FEATURE not in features:
        features.append(FEATURE)
    result.update({
        "agent_toolkit_version": VERSION,
        "skill_version": SVG_VERSION,
        "compiler": {"file": "render_scene.py", **integrity(compiler)},
        "supported_features": features,
    })
    return result


def rebuild_compiler(entries: dict[str, bytes], overlay: dict[str, bytes]) -> None:
    """Replace compiler blocks using the established line/offset generator."""
    script = SVG + "scripts/render_scene.py"
    compiler = (SOURCE / "scripts/render_scene.py").read_bytes()
    old = json.loads(entries[SVG + MANIFEST])
    manifest = source_manifest(compiler, old)
    standalone = (SOURCE / MANIFEST).read_bytes()
    if json.loads(standalone) != manifest:
        raise ValueError("Refresh the standalone manifest with source-manifest first")
    for block in old["delivery"]["blocks"]:
        del entries[SVG + block["resource"]]

    # Generate the index in isolation; the release overlay owns final metadata.
    overlay[script] = compiler
    add_delivery(overlay, "excalidraw-svg", SVG_VERSION, "render_scene.py", "compiler")
    manifest["delivery"] = json.loads(overlay[SVG + MANIFEST])["delivery"]
    overlay[SVG + MANIFEST] = json_bytes(manifest)
    instructions = (SOURCE / "SKILL.md").read_text(encoding="utf-8")
    if f'  version: "{SVG_VERSION}"' not in instructions:
        raise ValueError("Update the SVG skill's own version before packaging")
    overlay[SVG + "SKILL.md"] = link_protocol(instructions, "excalidraw-svg").encode()


# Make generation fail if an expected release-scoped substitution drifts.
def replace_once(content: bytes, old: bytes, new: bytes) -> bytes:
    """Replace exactly one occurrence of a pinned release value."""
    if content.count(old) != 1:
        raise ValueError(f"Expected one release substitution for {old!r}")
    return content.replace(old, new, 1)


def update_delivery(entries: dict[str, bytes], overlay: dict[str, bytes]) -> dict:
    """Rebind the exact installed manifests, helper, and loader to the new release."""
    previous = json.loads(entries[SVG + TRUST])
    host = replace_once(entries[SVG + HOST], HOST_VERSION_OLD, HOST_VERSION_NEW)
    verifier = entries[SVG + VERIFIER]
    trust = {
        "schema": previous["schema"],
        "release": VERSION,
        "skills": {},
        "host": {"path": HOST, **integrity(host)},
        "verifier": {"path": VERIFIER, **integrity(verifier)},
    }
    for prefix, (name, version) in CONSUMERS.items():
        skill = prefix.split("/")[1]
        if entries[prefix + HOST] != entries[SVG + HOST]:
            raise ValueError("Baseline helper copies differ")
        if entries[prefix + VERIFIER] != verifier or entries[prefix + TRUST] != entries[SVG + TRUST]:
            raise ValueError("Baseline verifier or trust copies differ")
        if prefix == EDITORIAL:
            manifest = json.loads(entries[prefix + MANIFEST])
            manifest["agent_toolkit_version"] = VERSION
            overlay[prefix + MANIFEST] = json_bytes(manifest)
        script = prefix + "scripts/" + name
        trust["skills"][skill] = {
            "version": version,
            "manifest": {"path": prefix + MANIFEST, **integrity(overlay[prefix + MANIFEST])},
            "script": {"path": script, **integrity(overlay.get(script, entries[script]))},
        }
        overlay[prefix + HOST] = host
        overlay[prefix + GUIDE] = release_guide(entries[prefix + GUIDE])

    # Derive the new independent loader pin from the complete trust record.
    raw = (json.dumps(trust, sort_keys=True, separators=(",", ":")) + "\n").encode()
    page = replace_once(
        entries[SVG + LOADER],
        f'RELEASE = "{BASE_VERSION}"'.encode(),
        f'RELEASE = "{VERSION}"'.encode(),
    )
    page = replace_once(page, sha256(entries[SVG + TRUST]).encode(), sha256(raw).encode())
    loader = page.split(b"```python\n", 1)[1].split(b"```", 1)[0]
    with tempfile.TemporaryDirectory() as directory:
        installed = Path(directory).resolve()
        helper_path = installed / "evidence/manifest-host.py.txt"
        helper_path.parent.mkdir()
        helper_path.write_bytes(host)
        boot = {}
        exec(compile(loader, LOADER, "exec"), boot)
        namespace = boot["load_host"](raw, VERSION, installed / "cache", installed=installed)
        if set(namespace["inventory"](raw, VERSION)) != boot["MEMBERS"]:
            raise ValueError("Installed loader and authenticated inventory disagree")
    for prefix in CONSUMERS:
        overlay[prefix + LOADER] = page
        overlay[prefix + TRUST] = raw
    return {"loader": integrity(loader), "trust_record": integrity(raw)}


def release_guide(previous: bytes) -> bytes:
    """Keep the installed protocol and update only its release and migration terms."""
    before = (
        b"Only after the installed identities match may a prior artifact supply\n"
        b"individual resources. A 1.3.62 dedicated cache can supply the compiler,\n"
        b"checker, and verifier if their exact bytes match. It cannot supply either\n"
        b"current manifest or the current helper. Stage those three resources from the\n"
        b"current installation before invoking either consumer. Do not relabel or\n"
        b"modify the prior cache."
    )
    after = (
        b"Only after the installed identities match may a prior artifact supply\n"
        b"individual resources. A 1.3.63 dedicated cache can supply the unchanged\n"
        b"checker and verifier if their exact bytes match. Obtain the new compiler,\n"
        b"both current manifests, and the helper from the current installation.\n"
        b"Do not relabel or modify the prior cache."
    )
    current = previous.replace(BASE_VERSION.encode(), VERSION.encode())
    return replace_once(current, before, after)


# Keep original ZIP members outside the explicit overlay byte-identical.
def create_entries(baseline: Path) -> dict[str, bytes]:
    """Overlay the exact verified base ZIP and regenerate its member inventory."""
    config = CONFIG.read_bytes()
    if json.loads(config)["version"] != VERSION:
        raise ValueError("Candidate version does not match the Agent Toolkit configuration")
    base = baseline.read_bytes()
    if sha256(base) != BASE_SHA256:
        raise ValueError(f"Not the pinned local Agent Toolkit {BASE_VERSION} ZIP")
    with ZipFile(BytesIO(base)) as archive:
        entries = {name: archive.read(name) for name in archive.namelist()}
    bundle = json.loads(entries["bundle-manifest.json"])
    if bundle["version"] != BASE_VERSION:
        raise ValueError("Unexpected baseline bundle version")
    tracked = {item["path"] for item in bundle["files"]}
    for item in bundle["files"]:
        if sha256(entries[item["path"]]) != item["sha256"]:
            raise ValueError(f'Baseline inventory mismatch: {item["path"]}')
    old_blocks = {
        name for name in entries if name.startswith(SVG + "scripts/delivery/")
    }
    overlay = {}
    rebuild_compiler(entries, overlay)
    binding = update_delivery(entries, overlay)
    for name in HOST_MANIFESTS:
        manifest = json.loads(entries[name])
        manifest["version"] = VERSION
        overlay[name] = json_bytes(manifest)
    entries.update(overlay)

    # Preserve original provenance and identify this build's overlay by exact bytes.
    bundle["version"] = VERSION
    bundle["flattened_png_candidate"] = {
        "status": "local-candidate",
        "base_version": BASE_VERSION,
        "base_sha256": BASE_SHA256,
        "inputs": {
            "build_flattened_candidate.py": integrity(Path(__file__).read_bytes()),
            "build_candidate.py": integrity((PILOT_DIR / "build_candidate.py").read_bytes()),
            "agent-toolkit.json": integrity(config),
            "source-release-manifest.json": integrity((SOURCE / MANIFEST).read_bytes()),
            "compiler": integrity(entries[SVG + "scripts/render_scene.py"]),
            "packaged_skill_guidance": integrity(entries[SVG + "SKILL.md"]),
        },
        **binding,
    }
    bundle["files"] = [
        {"path": path, "sha256": sha256(entries[path])}
        for path in sorted((tracked - old_blocks) | (set(overlay) - set(HOST_MANIFESTS)))
    ]
    entries["bundle-manifest.json"] = json_bytes(bundle)
    return entries


# Use the established deterministic member order, ZIP attributes, and readback.
def build_archive(baseline: Path, output: Path) -> None:
    """Write and verify a deterministic archive without overwriting prior builds."""
    entries = create_entries(baseline)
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


# Require a versioned, separate local output location.
def main() -> None:
    """Refresh standalone metadata or build the local publication candidate."""
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("source-manifest", help="Refresh the standalone compiler identity")
    bundle = sub.add_parser("bundle", help="Build a separate release overlay")
    bundle.add_argument("baseline", type=Path)
    bundle.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "source-manifest":
        path = SOURCE / MANIFEST
        compiler = (SOURCE / "scripts/render_scene.py").read_bytes()
        path.write_bytes(json_bytes(source_manifest(compiler, json.loads(path.read_bytes()))))
    else:
        if args.output.name != f"agent-toolkit-{VERSION}.plugin.zip" or args.output.exists():
            parser.error(f"Choose a new path named agent-toolkit-{VERSION}.plugin.zip")
        build_archive(args.baseline, args.output)


if __name__ == "__main__":
    main()


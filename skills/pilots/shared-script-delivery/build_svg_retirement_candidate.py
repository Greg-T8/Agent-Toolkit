# ---------------------------------------------------------------------------
# Description   : Build the authenticated Agent Toolkit SVG-only candidate
# Context       : Agent Toolkit Excalidraw consolidation, Task 05J
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-11
# Revision History:
#   2026-12-11 - Initial version
# ---------------------------------------------------------------------------

# Reuse the pilot's exact-byte serializers and deterministic ZIP writer.
import argparse
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

# Use the established delivery paths, canonical template, and entry-point overlay.
from build_candidate import (
    HOST_MANIFESTS, PILOT_DIR, canonical, integrity, json_bytes, link_protocol, sha256,
)
from build_flattened_candidate import (
    CONFIG, CONSUMERS, GUIDE, HOST, LOADER, MANIFEST, SOURCE, SVG, TRUST, VERIFIER, replace_once,
)
from build_recap_candidate import build_archive

# Pin the accepted local baseline; only the four maintained entry points are overlaid.
BASE_VERSION = "1.3.66"
BASE_HASH = "b109e195ffbcc547acc322feebe888d358b4ebfe3388fb3ec0717e5e8d98a9de"
VERSION = "1.3.67"
RETIRED = {"excalidraw-lite", "excalidraw-full"}
GUIDANCE = {"diagram-design", "editorial-style", "excalidraw-svg", "recap"}


# Keep the command's only output away from the immutable baseline.
def main() -> None:
    """Build a local candidate from the pinned 1.3.66 ZIP and current guidance."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.name != f"agent-toolkit-{VERSION}.plugin.zip" or args.output.exists():
        parser.error(f"Choose a new path named agent-toolkit-{VERSION}.plugin.zip")
    build_archive(create_entries(args.baseline), args.output)


# Keep only the exact configured subset of the pinned inventory.
def create_entries(baseline: Path) -> dict[str, bytes]:
    """Filter retired paths, overlay active source guidance, and bind the release."""
    raw = baseline.read_bytes()
    if sha256(raw) != BASE_HASH:
        raise ValueError(f"Expected the verified Agent Toolkit {BASE_VERSION} ZIP")
    with ZipFile(BytesIO(raw)) as archive:
        entries = {name: archive.read(name) for name in archive.namelist()}
    bundle = json.loads(entries["bundle-manifest.json"])
    config_bytes = CONFIG.read_bytes()
    config = json.loads(config_bytes)
    skills = [item for item in bundle["skills"] if item["Name"] not in RETIRED]
    if (bundle["name"], bundle["version"], config["name"], config["version"]) != (
        "agent-toolkit", BASE_VERSION, "agent-toolkit", VERSION,
    ) or config["skills"] != [item["Path"] for item in skills]:
        raise ValueError("Configured selection must match the baseline minus the two retired skills")

    # Verify all indexed bytes before selecting the retained payload.
    indexed = {item["path"]: item["sha256"] for item in bundle["files"]}
    if set(indexed) != {name for name in entries if name.startswith("skills/")} or any(
        sha256(entries[name]) != digest for name, digest in indexed.items()
    ):
        raise ValueError("Baseline inventory does not match its skill files")
    prefixes = tuple(f'skills/{item["Name"]}/' for item in skills)
    entries = {name: data for name, data in entries.items()
               if name not in indexed or name.startswith(prefixes)}

    # Preserve the old provenance chain and record exact new source inputs separately.
    inputs = {"builder": integrity(Path(__file__).read_bytes()), "config": integrity(config_bytes)}
    for item in skills:
        # Add only the maintained routing entry points, never loose resources or overlays.
        skill = item["Name"]
        if skill not in GUIDANCE:
            continue
        source = PILOT_DIR.parents[1] / item["Path"]
        guidance = (source / "SKILL.md").read_bytes()
        inputs[item["Path"] + "/SKILL.md"] = integrity(guidance)
        if skill in ("editorial-style", "excalidraw-svg"):
            guidance = link_protocol(guidance.decode("utf-8"), skill).encode("utf-8")
        entries[f"skills/{skill}/SKILL.md"] = guidance

    # Verify standalone source identity against the immutable packaged compiler.
    source_manifest = (SOURCE / MANIFEST).read_bytes()
    expected = json.loads(entries[SVG + MANIFEST])
    expected.pop("delivery")
    expected["agent_toolkit_version"] = VERSION
    if (
        json.loads(source_manifest) != expected
        or (SOURCE / "scripts/render_scene.py").read_bytes() != entries[SVG + "scripts/render_scene.py"]
    ):
        raise ValueError("Source SVG manifest or compiler does not match the candidate")
    inputs["source-release-manifest"] = integrity(source_manifest)

    # Derive discovery lists from the same inventory on all packaging surfaces.
    for name in HOST_MANIFESTS:
        # Codex and Claude retain their existing directory discovery mechanisms.
        host = json.loads(entries[name])
        host["version"] = VERSION
        if name == "manifest.json":
            host["agentSkills"] = [{"folder": "./" + prefix.rstrip("/")} for prefix in prefixes]
        entries[name] = json_bytes(host)
    bundle["version"] = VERSION
    bundle["skills"] = skills
    binding = rebind_delivery(entries, inputs)
    bundle["svg_retirement_candidate"] = {
        "status": "local-candidate",
        "base_version": BASE_VERSION,
        "base_sha256": BASE_HASH,
        "inputs": inputs,
        **binding,
    }
    bundle["files"] = [
        {"path": name, "sha256": sha256(entries[name])}
        for name in sorted(indexed.keys() & entries.keys())
    ]
    entries["bundle-manifest.json"] = json_bytes(bundle)
    return entries


# Use the genuine loader template and authenticate the retained helper and consumers.
def rebind_delivery(entries: dict[str, bytes], inputs: dict) -> dict:
    """Regenerate installed records and the two independent loader pins."""
    prior_trust = entries[SVG + TRUST]
    trust = json.loads(prior_trust)
    trust["release"] = VERSION
    for prefix, (filename, version) in CONSUMERS.items():
        # Keep the compiler, checker, helper, verifier, and their source blocks unchanged.
        skill = prefix.split("/")[1]
        path = prefix + MANIFEST
        manifest = json.loads(entries[path])
        script = trust["skills"][skill]["script"]
        resources = (
            (prefix + "scripts/" + filename, script),
            (prefix + HOST, trust["host"]),
            (prefix + VERIFIER, trust["verifier"]),
        )
        if (manifest["skill_version"], manifest["agent_toolkit_version"]) != (
            version, BASE_VERSION,
        ) or any(integrity(entries[member]) != {"bytes": record["bytes"], "sha256": record["sha256"]}
                 for member, record in resources):
            raise ValueError(f"Unexpected retained consumer or delivery identity: {skill}")
        entries[path] = json_bytes(manifest | {"agent_toolkit_version": VERSION})
        trust["skills"][skill]["manifest"] = {"path": path, **integrity(entries[path])}
        guide = entries[prefix + GUIDE].replace(BASE_VERSION.encode(), VERSION.encode())
        entries[prefix + GUIDE] = replace_once(
            guide, b"A 1.3.65 dedicated cache", f"A {BASE_VERSION} dedicated cache".encode(),
        )

    # Reuse the existing pinning mechanism and require the baseline loader to match its template.
    raw = (json.dumps(trust, sort_keys=True, separators=(",", ":")) + "\n").encode()
    template = (PILOT_DIR / "manifest_loader.py").read_bytes()
    inputs["manifest_loader.py"] = integrity(template)
    previous = canonical(template).replace("@RELEASE@", BASE_VERSION).replace(
        "@TRUST_SHA256@", sha256(prior_trust),
    ).encode()
    loader = canonical(template).replace("@RELEASE@", VERSION).replace(
        "@TRUST_SHA256@", sha256(raw),
    ).encode()
    for prefix in CONSUMERS:
        # Update the installed copies without changing their prose or executable logic.
        entries[prefix + LOADER] = replace_once(entries[prefix + LOADER], previous, loader)
        entries[prefix + TRUST] = raw
    return {"loader": integrity(loader), "trust_record": integrity(raw)}


# Run only when explicitly invoked from the command line.
if __name__ == "__main__":
    main()

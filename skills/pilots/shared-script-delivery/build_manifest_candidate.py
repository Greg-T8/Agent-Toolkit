# ---------------------------------------------------------------------------
# Description   : Build the compact-manifest candidate from the 1.3.61 pilot
# Context       : Agent Toolkit shared script delivery pilot, Task 04C
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Validate and overlay the same pinned baseline byte snapshot
#   2026-12-07 - Initial version
# ---------------------------------------------------------------------------

# Retain the existing pilot serialization and distributed byte conventions.
import argparse
import json
import os
import tempfile
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_candidate import (
    HOST_MANIFESTS, PILOT_DIR, canonical, integrity, json_bytes, sha256,
)
from manifest_host import CONSUMERS, HOST_PATH, VERIFIER_PATH, inventory

# Accept only the validated 1.3.61 pilot archive as the overlay input.
BASE_VERSION = "1.3.61"
BASE_HASH = "6ecc0c72f91a9e60ea7b32be33d0a8e0e122fc9ef8990dae0243904f526c62f7"
VERSION = "1.3.62"
TRUST_PATH = "references/release-trust.json"


# Publish only after readback and do not replace either pilot archive.
def main() -> None:
    """Build a deterministic local candidate from the exact prior pilot ZIP."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.name != f"agent-toolkit-{VERSION}.plugin.zip" or args.output.exists():
        parser.error(f"choose a new path named agent-toolkit-{VERSION}.plugin.zip")
    entries = create_entries(args.baseline)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as directory:
        staged = Path(directory) / args.output.name
        with ZipFile(staged, "w") as archive:
            for name, data in sorted(entries.items()):
                info = ZipInfo(name)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(staged) as archive:
            if archive.namelist() != sorted(entries) or archive.testzip():
                raise ValueError("candidate entries or CRCs did not match")
            for name, data in entries.items():
                if archive.read(name) != data:
                    raise ValueError(f"candidate readback mismatch: {name}")
        if os.name == "nt":
            os.rename(staged, args.output)
        else:
            os.link(staged, args.output)
    print(f"Packaged {len(entries)} entries: {args.output}")
    print(f"SHA-256 {sha256(args.output.read_bytes())}")


# Bind complete final manifests and unchanged executable bytes without hash cycles.
def create_entries(baseline: Path) -> dict[str, bytes]:
    """Overlay release identities and instructions without altering the source blocks."""
    baseline_bytes = baseline.read_bytes()
    if sha256(baseline_bytes) != BASE_HASH:
        raise ValueError("baseline is not the validated Agent Toolkit 1.3.61 pilot ZIP")
    with ZipFile(BytesIO(baseline_bytes)) as archive:
        entries = {name: archive.read(name) for name in archive.namelist()}
    bundle = json.loads(entries["bundle-manifest.json"])
    if bundle["version"] != BASE_VERSION:
        raise ValueError("unexpected pilot baseline version")
    paths = {item["path"] for item in bundle["files"]}
    for item in bundle["files"]:
        if sha256(entries[item["path"]]) != item["sha256"]:
            raise ValueError(f'baseline file digest mismatch: {item["path"]}')
    guide = canonical((PILOT_DIR / "manifest_protocol.md").read_bytes())
    host = canonical((PILOT_DIR / "manifest_host.py").read_bytes())
    bootstrap, marker, _ = host.partition("# BEGIN INSTALLED HOST HELPER\n")
    if not marker:
        raise ValueError("the host source lacks the bootstrap boundary")
    host_bytes = host.encode("utf-8")
    host_page = (
        "# Host-Side Release Authentication\n\n"
        "Run this independent check in a trusted Python execution tool. "
        "It must come from the installed skill, not from Library.\n\n"
        "```python\n" + bootstrap + "```\n"
    ).encode("utf-8")
    trust = {
        "schema": 1, "release": VERSION, "skills": {},
        "host": {"path": HOST_PATH, **integrity(host_bytes)},
    }
    for skill, (version, name) in CONSUMERS.items():
        prefix = f"skills/{skill}/"
        manifest_path = prefix + "scripts/release-manifest.json"
        script_path = prefix + "scripts/" + name
        manifest = json.loads(entries[manifest_path])
        payload = {"path": script_path, **integrity(entries[script_path])}
        if (
            manifest["agent_toolkit_version"] != BASE_VERSION
            or manifest["skill_version"] != version
            or any(manifest["delivery"][key] != value for key, value in payload.items())
        ):
            raise ValueError(f"unexpected baseline script binding for {skill}")
        manifest["agent_toolkit_version"] = VERSION
        entries[manifest_path] = json_bytes(manifest)
        trust["skills"][skill] = {
            "version": version,
            "manifest": {"path": manifest_path, **integrity(entries[manifest_path])},
            "script": payload,
        }
        verifier = {"path": VERIFIER_PATH, **integrity(entries[prefix + VERIFIER_PATH])}
        if "verifier" in trust and trust["verifier"] != verifier:
            raise ValueError("the two installed verifier copies differ")
        trust["verifier"] = verifier
        entries[prefix + "references/script-delivery.md"] = guide.replace(
            "@BUNDLE@", VERSION
        ).encode("utf-8")
        entries[prefix + "references/manifest-host.md"] = host_page
        entries[prefix + HOST_PATH] = host_bytes
        paths.add(prefix + "references/manifest-host.md")
        paths.add(prefix + HOST_PATH)

    # Serialize once and distribute identical records under both installed skills.
    compact = (json.dumps(trust, sort_keys=True, separators=(",", ":")) + "\n").encode()
    inventory(compact, VERSION)
    for skill in CONSUMERS:
        path = f"skills/{skill}/{TRUST_PATH}"
        entries[path] = compact
        paths.add(path)

    # Preserve baseline provenance while describing the versioned overlay.
    for path in HOST_MANIFESTS:
        config = json.loads(entries[path])
        config["version"] = VERSION
        entries[path] = json_bytes(config)
    bundle["version"] = VERSION
    bundle["manifest_delivery_pilot"] = {
        "base_version": BASE_VERSION,
        "base_sha256": BASE_HASH,
        "status": "local-candidate",
        "inputs": {
            name: integrity((PILOT_DIR / name).read_bytes())
            for name in ("build_manifest_candidate.py", "manifest_host.py", "manifest_protocol.md")
        },
    }
    bundle["files"] = [{"path": path, "sha256": sha256(entries[path])} for path in sorted(paths)]
    entries["bundle-manifest.json"] = json_bytes(bundle)
    return entries


# Run packaging only on explicit invocation.
if __name__ == "__main__":
    main()

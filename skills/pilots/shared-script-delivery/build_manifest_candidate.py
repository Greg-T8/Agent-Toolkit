# ---------------------------------------------------------------------------
# Description   : Build the independent-loader candidate from the 1.3.62 pilot
# Context       : Agent Toolkit shared script delivery pilot
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Pin the 1.3.62 baseline and distribute a release-bound loader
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
import manifest_host

# Accept only the final validated 1.3.62 pilot archive as the overlay input.
BASE_VERSION = "1.3.62"
BASE_HASH = "e421169c1e479aa0d1557c3e6dbfa4d8ee8551c4f729ddf540f43d9e924b6f11"
VERSION = "1.3.63"
TRUST_PATH = "references/release-trust.json"
LOADER_PATH = "references/manifest-host.md"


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
        raise ValueError(f"baseline is not the validated Agent Toolkit {BASE_VERSION} ZIP")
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
    host = canonical((PILOT_DIR / "manifest_host.py").read_bytes()).encode("utf-8")
    trust = {
        "schema": 1, "release": VERSION, "skills": {},
        "host": {"path": manifest_host.HOST_PATH, **integrity(host)},
    }
    for skill, (version, name) in manifest_host.CONSUMERS.items():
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
        verifier_path = manifest_host.VERIFIER_PATH
        verifier = {"path": verifier_path, **integrity(entries[prefix + verifier_path])}
        if "verifier" in trust and trust["verifier"] != verifier:
            raise ValueError("the two installed verifier copies differ")
        trust["verifier"] = verifier
        entries[prefix + "references/script-delivery.md"] = guide.replace(
            "@BUNDLE@", VERSION
        ).encode("utf-8")
        entries[prefix + manifest_host.HOST_PATH] = host

    # Pin the exact record in the separate installed loader without a hash cycle.
    compact = (json.dumps(trust, sort_keys=True, separators=(",", ":")) + "\n").encode()
    manifest_host.TRUST_SHA256 = sha256(compact)
    files = manifest_host.inventory(compact, VERSION)
    loader = canonical((PILOT_DIR / "manifest_loader.py").read_bytes())
    loader = loader.replace("@RELEASE@", VERSION).replace("@TRUST_SHA256@", sha256(compact))
    namespace = {}
    exec(compile(loader, LOADER_PATH, "exec"), namespace)
    if namespace["MEMBERS"] != set(files):
        raise ValueError("installed loader and trust record disagree on cache members")
    host_page = (
        "# Host-Side Release Authentication\n\n"
        "Run this loader in a trusted Python tool. Read it from the installed skill, "
        "not from Library.\n\n"
        "```python\n" + loader + "```\n"
    ).encode("utf-8")
    for skill in manifest_host.CONSUMERS:
        prefix = f"skills/{skill}/"
        entries[prefix + TRUST_PATH] = compact
        entries[prefix + LOADER_PATH] = host_page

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
        "loader": integrity(loader.encode("utf-8")),
        "trust_record": integrity(compact),
        "inputs": {
            name: integrity((PILOT_DIR / name).read_bytes())
            for name in (
                "build_manifest_candidate.py", "manifest_host.py",
                "manifest_loader.py", "manifest_protocol.md",
            )
        },
    }
    bundle["files"] = [{"path": path, "sha256": sha256(entries[path])} for path in sorted(paths)]
    entries["bundle-manifest.json"] = json_bytes(bundle)
    return entries


# Run packaging only on explicit invocation.
if __name__ == "__main__":
    main()

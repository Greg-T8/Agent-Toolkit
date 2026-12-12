# ---------------------------------------------------------------------------
# Description   : Preview the rights-remediation package entries without
#                 building a ZIP
# Context       : Agent Toolkit redistribution remediation, Task 05Q
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-12
# Revision History:
#   2026-12-12 - Initial version
# ---------------------------------------------------------------------------
"""Apply the tracked rights overlay to a pinned candidate in memory.

The preview reads the verified 1.3.67 candidate, adds the planned notice
files, removes the planned optional members, and reports the entry changes.
It also checks skill selection, retired payloads, protected resources,
notice coverage, and dangling references. It never writes an archive.
"""

#region IMPORTS
import argparse
import hashlib
import json
import re
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
#endregion

#region CONSTANTS
REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PLAN = REPO_ROOT / "skills/bundles/agent-toolkit/rights-overlay.json"
CONFIG = REPO_ROOT / "skills/bundles/agent-toolkit/agent-toolkit.json"
RETIRED = ("excalidraw-lite", "excalidraw-full", "excalidraw-diagram")
HOST_MANIFESTS = (
    "manifest.json",
    ".codex-plugin/plugin.json",
    ".claude-plugin/plugin.json",
)
NOTICE_NAME = re.compile(
    r"(^|/)(\d+-)?(LICENSE|LICENCE|COPYING|NOTICE)([.-][^/]*)?$",
    re.IGNORECASE,
)
TEXT_SUFFIXES = (
    ".md", ".txt", ".js", ".json", ".py", ".sh", ".yaml", ".yml", ".mdc",
)
#endregion

#region MAIN WORKFLOW
def main() -> None:
    """Preview the overlay and exit nonzero when any check fails."""
    args = get_arguments()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    base = get_base_entries(args.candidate, plan["base"])
    preview = create_preview(base, plan)
    report = check_preview(base, preview, plan)
    show_report(report, args.report)
    sys.exit(0 if report["passed"] else 1)
#endregion

#region HELPER FUNCTIONS
def get_arguments() -> argparse.Namespace:
    """
    Parse the candidate, plan, and optional report paths.

    Returns:
        argparse.Namespace: Parsed command-line arguments
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--report", type=Path)
    return parser.parse_args()


def get_digest(data: bytes) -> str:
    """
    Hash bytes with SHA-256.

    Args:
        data: Bytes to hash

    Returns:
        str: Lowercase hexadecimal digest
    """
    return hashlib.sha256(data).hexdigest()


def get_base_entries(candidate: Path, expected: dict) -> dict[str, bytes]:
    """
    Read the pinned candidate into memory after checking its identity.

    Args:
        candidate: Path to the candidate ZIP
        expected: Pinned version, byte count, and SHA-256

    Returns:
        dict[str, bytes]: Archive members by path
    """
    raw = candidate.read_bytes()
    if (len(raw), get_digest(raw)) != (expected["bytes"], expected["sha256"]):
        raise ValueError(f"Candidate is not the pinned {expected['version']} ZIP")
    with ZipFile(BytesIO(raw)) as archive:
        return {name: archive.read(name) for name in archive.namelist()}


def create_preview(base: dict[str, bytes], plan: dict) -> dict[str, bytes]:
    """
    Apply the planned additions and removals to a copy of the entries.

    Args:
        base: Pinned candidate members
        plan: Tracked rights overlay

    Returns:
        dict[str, bytes]: Previewed package members
    """
    preview = dict(base)
    for path in plan["remove"]:
        # Remove only members that exist, so a stale plan fails the checks.
        preview.pop(path, None)
    for item in plan["add"]:
        # Read each notice from its tracked source in this checkout.
        preview[item["path"]] = (REPO_ROOT / item["source"]).read_bytes()
    return preview


def check_preview(base: dict, preview: dict, plan: dict) -> dict:
    """
    Run the selection, identity, notice, and reference checks.

    Args:
        base: Pinned candidate members
        preview: Previewed package members
        plan: Tracked rights overlay

    Returns:
        dict: Report with per-check results and the entry diff
    """
    checks = {
        "plan_paths": check_plan_path(base, plan),
        "skills": check_skill(preview),
        "retired_absent": check_retired(preview),
        "protected_unchanged": check_protected(base, preview, plan),
        "trust_records": check_trust(preview),
        "notices": check_notice(preview, plan),
        "dangling_references": check_reference(preview, plan),
    }
    return {
        "base": plan["base"],
        "passed": all(item["passed"] for item in checks.values()),
        "checks": checks,
        "entries": get_entry_diff(base, preview, plan),
    }


def check_plan_path(base: dict, plan: dict) -> dict:
    """
    Confirm that removals exist, stay in scope, and spare notices.

    Args:
        base: Pinned candidate members
        plan: Tracked rights overlay

    Returns:
        dict: Check result and any problems
    """
    problems = []
    scope = tuple(plan["remove_scope"])
    for path in plan["remove"]:
        # Trimming is limited to the approved optional community scope.
        if path not in base:
            problems.append(f"remove target absent: {path}")
        if not path.startswith(scope):
            problems.append(f"remove target outside scope: {path}")
        if NOTICE_NAME.search(path) or path.endswith("/SKILL.md"):
            problems.append(f"remove target is a notice or entry point: {path}")
    for item in plan["add"]:
        # Additions must be new members backed by tracked sources.
        if item["path"] in base:
            problems.append(f"add target already present: {item['path']}")
        if not (REPO_ROOT / item["source"]).is_file():
            problems.append(f"add source missing: {item['source']}")
    return {"passed": not problems, "problems": problems}


def check_skill(preview: dict) -> dict:
    """
    Confirm that exactly the ten configured skills remain.

    Args:
        preview: Previewed package members

    Returns:
        dict: Check result with the discovered skill names
    """
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    expected = sorted(path.rsplit("/", 1)[-1] for path in config["skills"])
    found = sorted(
        path.split("/")[1]
        for path in preview
        if re.fullmatch(r"skills/[^/]+/SKILL\.md", path)
    )
    return {
        "passed": found == expected and len(found) == 10,
        "skills": found,
    }


def check_retired(preview: dict) -> dict:
    """
    Confirm that no retired Excalidraw payload is present.

    Args:
        preview: Previewed package members

    Returns:
        dict: Check result and any retired paths found
    """
    found = [
        path for path in preview
        if any(f"skills/{name}/" in path for name in RETIRED)
    ]
    return {"passed": not found, "found": found}


def check_protected(base: dict, preview: dict, plan: dict) -> dict:
    """
    Confirm that the plan leaves protected members byte-identical.

    Args:
        base: Pinned candidate members
        preview: Previewed package members
        plan: Tracked rights overlay

    Returns:
        dict: Check result with the protected member count
    """
    prefixes = tuple(plan["protected_prefixes"])
    protected = [
        path for path in base
        if path.startswith(prefixes) or path in plan["protected_paths"]
    ]
    changed = [path for path in protected if preview.get(path) != base[path]]
    return {
        "passed": not changed,
        "protected_members": len(protected),
        "changed": changed,
    }


def check_trust(preview: dict) -> dict:
    """
    Recheck the installed trust records against the previewed members.

    Args:
        preview: Previewed package members

    Returns:
        dict: Check result and any mismatched records
    """
    problems = []
    for skill in ("excalidraw-svg", "editorial-style"):
        # Each consumer carries the same trust record for both scripts.
        prefix = f"skills/{skill}/"
        trust = json.loads(preview[prefix + "references/release-trust.json"])
        records = [
            (prefix + trust["host"]["path"], trust["host"]),
            (prefix + trust["verifier"]["path"], trust["verifier"]),
        ]
        records += [
            (item[kind]["path"], item[kind])
            for item in trust["skills"].values()
            for kind in ("script", "manifest")
        ]
        for path, record in records:
            # Compare byte counts and digests without executing any member.
            data = preview.get(path, b"")
            if (len(data), get_digest(data)) != (record["bytes"], record["sha256"]):
                problems.append(f"{skill}: {path}")
    return {"passed": not problems, "problems": problems}


def check_notice(preview: dict, plan: dict) -> dict:
    """
    Confirm notice coverage for the package root and each community skill.

    Args:
        preview: Previewed package members
        plan: Tracked rights overlay

    Returns:
        dict: Check result with notice members by location
    """
    problems = []
    found = {}
    for path in plan["required_notices"]:
        # Root notices must ship in the previewed package.
        if path not in preview:
            problems.append(f"required notice missing: {path}")
    for skill in plan["community_skills"]:
        # Every community skill must keep at least one license file.
        notices = sorted(
            path for path in preview
            if path.startswith(f"skills/{skill}/") and NOTICE_NAME.search(path)
        )
        found[skill] = notices
        if not notices:
            problems.append(f"no notice for community skill: {skill}")
    index = preview.get("THIRD-PARTY-NOTICES.md", b"").decode("utf-8")
    for path in re.findall(r"`(skills/[^`]+)`", index):
        # Each member or folder that the notice index names must ship.
        exists = (
            any(name.startswith(path) for name in preview)
            if path.endswith("/")
            else path in preview
        )
        if not exists:
            problems.append(f"notice index names a missing member: {path}")
    return {"passed": not problems, "problems": problems, "notices": found}


def check_reference(preview: dict, plan: dict) -> dict:
    """
    Find remaining members that still name a removed member.

    Args:
        preview: Previewed package members
        plan: Tracked rights overlay

    Returns:
        dict: Check result with references grouped by kind
    """
    runtime = tuple(plan["runtime_members"])
    reviewed = plan["reviewed_references"]
    hits = {"runtime": [], "reviewed": [], "documentation": [], "index": []}
    for removed in plan["remove"]:
        # Match the skill-relative path, and the file name in runtime code,
        # because require() and import use paths relative to the caller.
        relative = removed.split("/", 2)[2]
        basename = relative.rsplit("/", 1)[-1]
        if any(name.endswith("/" + basename) for name in preview):
            # A name that another member still uses can't identify the target.
            basename = relative
        for path, data in preview.items():
            # Search text members only; binary members cannot hold links.
            if not path.endswith(TEXT_SUFFIXES):
                continue
            text = data.decode("utf-8", errors="replace")
            needle = basename if path in runtime else relative
            if needle not in text:
                continue
            hit = f"{path} -> {relative}"
            if path == "bundle-manifest.json":
                kind = "index"
            elif path not in runtime:
                kind = "documentation"
            else:
                kind = "reviewed" if hit in reviewed else "runtime"
            hits[kind].append(hit)
    unused = sorted(set(reviewed) - set(hits["reviewed"]))
    return {
        "passed": not hits["runtime"] and not unused,
        "unused_reviews": unused,
        **hits,
    }


def get_entry_diff(base: dict, preview: dict, plan: dict) -> dict:
    """
    Summarize added, removed, and unchanged members.

    Args:
        base: Pinned candidate members
        preview: Previewed package members
        plan: Tracked rights overlay

    Returns:
        dict: Entry counts, member identities, and index effects
    """
    added = sorted(preview.keys() - base.keys())
    removed = sorted(base.keys() - preview.keys())
    indexed = {
        item["path"]
        for item in json.loads(base["bundle-manifest.json"])["files"]
    }
    return {
        "base_entries": len(base),
        "preview_entries": len(preview),
        "unchanged": sum(
            1 for path in base if preview.get(path) == base[path]
        ),
        "added": [
            {
                "path": path,
                "bytes": len(preview[path]),
                "sha256": get_digest(preview[path]),
            }
            for path in added
        ],
        "removed": [
            {
                "path": path,
                "bytes": len(base[path]),
                "sha256": get_digest(base[path]),
            }
            for path in removed
        ],
        "removed_bytes": sum(len(base[path]) for path in removed),
        "index_entries_dropped": len(indexed & set(removed)),
        "added_outside_index": [path for path in added if path not in indexed],
    }


def show_report(report: dict, destination: Path | None) -> None:
    """
    Print a summary and optionally save the full JSON report.

    Args:
        report: Preview report
        destination: Optional JSON report path
    """
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if destination:
        destination.write_text(text, encoding="utf-8", newline="\n")
    entries = report["entries"]
    print(
        f"Preview of {report['base']['version']}: "
        f"{entries['base_entries']} -> {entries['preview_entries']} entries, "
        f"{len(entries['added'])} added, {len(entries['removed'])} removed, "
        f"{entries['unchanged']} unchanged"
    )
    for name, check in report["checks"].items():
        print(f"{'PASS' if check['passed'] else 'FAIL'} {name}")
    print("No archive was written.")
#endregion

# -------------------------------------------------------------------------
# Script Entry Point
# -------------------------------------------------------------------------

if __name__ == "__main__":
    main()

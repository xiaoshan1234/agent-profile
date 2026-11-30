#!/usr/bin/env python3
"""Promote a staged skill into skills/ and mount it in a role.

Staging exists so `skills/` only ever contains skills an agent actually loads.
Nothing is promote-able without a destination role and a one-line reason.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from rebuild_catalog import rebuild
from repo_lib import (
    RepoError,
    load_json,
    promote_skill,
    repo_root_from_script,
    role_manifest,
    skill_id_of,
    staging_manifest,
    utc_stamp,
    validate_skill_id,
    write_json_atomic,
)

PROVENANCE = Path("catalog") / "skill-sources.jsonl"


def _append_sources(root: Path, record: Dict[str, Any]) -> None:
    path = root / PROVENANCE
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def _mount(root: Path, role: str, skill_id: str, why: str) -> None:
    role_json = root / "roles" / role / "role.json"
    role_dir, manifest = role_manifest(root, role)
    if role_dir.name != role:
        raise RepoError(f"Role name does not match directory: {role_dir}")
    entries = manifest.get("skills", [])
    if any(skill_id_of(value) == skill_id for value in entries):
        raise RepoError(f"{role} already mounts {skill_id}")
    entries.append({"id": skill_id, "why": why})
    manifest["skills"] = entries
    write_json_atomic(role_json, manifest)


def _add_common(root: Path, skill_id: str) -> None:
    path = root / "catalog" / "common.json"
    data = load_json(path)
    skills = [str(value) for value in data.get("skills", [])]
    if skill_id in skills:
        raise RepoError(f"catalog/common.json already lists {skill_id}")
    skills.append(skill_id)
    data["skills"] = skills
    write_json_atomic(path, data)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Promote staged skills into skills/ and mount them.")
    parser.add_argument("--id", dest="skill_ids", action="append", default=[],
                        help="Staged skill id (<domain>/<name>); repeatable")
    parser.add_argument("--role", help="Role that should mount the skill")
    parser.add_argument("--why", default="", help="One-line reason shown in the role index")
    parser.add_argument("--common", action="store_true", help="Mount for every role instead of --role")
    parser.add_argument("--list", action="store_true", help="List staged skills and exit")
    args = parser.parse_args(argv)

    root = repo_root_from_script(__file__)
    try:
        if args.list:
            staged = staging_manifest(root)["skills"]
            if not staged:
                print("staging is empty")
                return 0
            for skill_id, entry in sorted(staged.items()):
                print(f"{skill_id:<52} {entry.get('state', '?'):<8} {entry.get('note', '')}")
            print(f"\n{len(staged)} staged skills")
            return 0

        if not args.skill_ids:
            parser.error("--id is required (or use --list)")
        if not args.common and not args.role:
            parser.error("choose a destination: --role <name> or --common")
        if args.role and args.common:
            parser.error("--role and --common are mutually exclusive")
        if args.role and not args.why.strip():
            parser.error("--why is required when mounting into a role")

        for raw in args.skill_ids:
            _, _, skill_id = validate_skill_id(raw)
            entry = staging_manifest(root)["skills"].get(skill_id)
            if entry is None:
                raise RepoError(f"Not staged: {skill_id} (run with --list)")
            promote_skill(root, skill_id)
            if args.common:
                _add_common(root, skill_id)
                destination = "common"
            else:
                _mount(root, args.role, skill_id, args.why.strip())
                destination = args.role
            _append_sources(root, {
                "at": utc_stamp(),
                "skill_id": skill_id,
                "decision": "promoted",
                "role": destination,
                "why": args.why.strip(),
                "source": (entry.get("origin") or {}).get("via") or (entry.get("origin") or {}).get("type"),
                "note": entry.get("note", ""),
            })
            print(f"promoted {skill_id} -> {destination}")

        rebuild(root, check=False)
        return 0
    except RepoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

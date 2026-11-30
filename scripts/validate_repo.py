#!/usr/bin/env python3
"""Validate the role catalog and every deployable skill source."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from rebuild_catalog import rebuild
from repo_lib import (
    MAX_ROLE_SKILLS,
    MAX_SOUL_CHARS,
    PROFILE_RE,
    RepoError,
    STAGING_DIR,
    STAGING_STATES,
    bundled_names,
    catalog_skills,
    common_skill_ids,
    ensure_unique_installed_names,
    repo_root_from_script,
    resolve_catalog_entry,
    role_manifest,
    safe_repo_path,
    selected_skill_ids,
    skill_id_of,
    staging_manifest,
)


def validate(root: Path, *, check_generated: bool) -> int:
    errors: List[str] = []
    catalog = catalog_skills(root)
    common = common_skill_ids(root)
    builtin = bundled_names(root)
    if len(common) != len(set(common)):
        errors.append("catalog/common.json contains duplicate skill ids")

    for skill_id, raw in sorted(catalog.items()):
        try:
            entry = resolve_catalog_entry(root, catalog, skill_id)
            if entry["source"] == "hermes" and raw.get("installed_as") is None:
                errors.append(f"{skill_id}: Hermes registry skills should set installed_as")
        except RepoError as exc:
            errors.append(str(exc))

    role_count = 0
    mounted = set(common)
    for role_json in sorted((root / "roles").glob("*/role.json")):
        role_count += 1
        role = role_json.parent.name
        try:
            role_dir, manifest = role_manifest(root, role)
            if not PROFILE_RE.fullmatch(role):
                errors.append(f"{role}: invalid profile id")
            for value in manifest.get("skills", []):
                skill_id = skill_id_of(value)
                mounted.add(skill_id)
                if skill_id not in catalog:
                    errors.append(f"{role}: unknown skill id {skill_id}")
                if manifest.get("schema") == 2 and "/" not in skill_id:
                    errors.append(f"{role}: schema-v2 skill ids must be <domain>/<name>")
                entry = catalog.get(skill_id) or {}
                installed_as = str(entry.get("installed_as") or skill_id.split("/")[-1])
                if installed_as in builtin:
                    errors.append(
                        f"{role}: {skill_id} duplicates Hermes built-in skill "
                        f"'{installed_as}'; drop the repo copy and rely on Hermes"
                    )
            if len(manifest.get("skills", [])) > MAX_ROLE_SKILLS:
                errors.append(
                    f"{role}: {len(manifest['skills'])} skills mounted; "
                    f"a role keeps at most {MAX_ROLE_SKILLS}"
                )
            selected = selected_skill_ids(root, role)
            entries = [
                (skill_id, resolve_catalog_entry(root, catalog, skill_id))
                for skill_id in selected
                if skill_id in catalog
            ]
            ensure_unique_installed_names(entries)
            soul = manifest.get("soul", {})

            def check_soul(target: Path, label: str) -> None:
                if not target.is_file():
                    errors.append(f"{role}: missing SOUL {label} {target}")
                    return
                chars = len(target.read_text(encoding="utf-8", errors="ignore"))
                if chars > MAX_SOUL_CHARS:
                    errors.append(
                        f"{role}: {target.name} is {chars} chars; keep a SOUL under "
                        f"{MAX_SOUL_CHARS}"
                    )

            if isinstance(soul, str):
                check_soul(role_dir / soul, "file")
            elif not isinstance(soul, dict):
                errors.append(f"{role}: soul must be a path string or legacy object")
            elif soul.get("mode") == "file":
                check_soul(role_dir / str(soul.get("file", "")), "file")
            elif soul.get("mode") == "compose":
                for file_value in soul.get("files", []):
                    check_soul(role_dir / str(file_value), "input")
        except RepoError as exc:
            errors.append(str(exc))

    # Every deployable skill must have an owner; anything else waits in staging/.
    skills_root = root / "skills"
    if skills_root.is_dir():
        for domain_dir in sorted(path for path in skills_root.iterdir() if path.is_dir()):
            if domain_dir.name in {"local", "vendor"}:
                continue
            for skill_dir in sorted(path for path in domain_dir.iterdir() if path.is_dir()):
                if not (skill_dir / "SKILL.md").is_file():
                    continue
                skill_id = f"{domain_dir.name}/{skill_dir.name}"
                if skill_id not in mounted:
                    errors.append(
                        f"{skill_id}: no role mounts this skill; move it to {STAGING_DIR}/ "
                        "or mount it in a role.json"
                    )

    try:
        staged = staging_manifest(root)["skills"]
    except RepoError as exc:
        errors.append(str(exc))
        staged = {}
    staging_root = root / STAGING_DIR
    on_disk = set()
    if staging_root.is_dir():
        for domain_dir in sorted(path for path in staging_root.iterdir() if path.is_dir()):
            for skill_dir in sorted(path for path in domain_dir.iterdir() if path.is_dir()):
                on_disk.add(f"{domain_dir.name}/{skill_dir.name}")
    for skill_id, entry in sorted(staged.items()):
        state = str(entry.get("state", "")).strip()
        if state not in STAGING_STATES:
            errors.append(f"staging {skill_id}: state must be one of {sorted(STAGING_STATES)}")
        if skill_id not in on_disk:
            errors.append(f"staging {skill_id}: entry has no directory under {STAGING_DIR}/")
        path_value = str(entry.get("path", "")).strip()
        if path_value:
            try:
                if not (safe_repo_path(root, path_value) / "SKILL.md").is_file():
                    errors.append(f"staging {skill_id}: missing SKILL.md at {path_value}")
            except RepoError as exc:
                errors.append(str(exc))
        if "/" not in skill_id:
            errors.append(f"staging {skill_id}: ids must be <domain>/<name>")
        if skill_id in catalog:
            errors.append(f"staging {skill_id}: also present in skills/ catalog")
        if skill_id in mounted:
            errors.append(f"staging {skill_id}: mounted by a role; promote it to skills/")
        if skill_id.split("/")[-1] in builtin:
            errors.append(f"staging {skill_id}: duplicates Hermes built-in; delete the copy")
    for skill_id in sorted(on_disk - set(staged)):
        errors.append(f"staging {skill_id}: directory has no catalog/staging.json entry")

    if check_generated and not errors:
        return rebuild(root, check=True)

    if errors:
        print("Validation failed:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(
        f"Validated {role_count} roles, {len(set(catalog) & mounted)} mounted skills, "
        f"{len(staged)} staged skills, and {len(common)} shared skills."
    )
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Validate roles, catalog entries, and skill sources.")
    parser.add_argument(
        "--check-generated",
        action="store_true",
        help="Also fail if catalog/skills.json or role SKILLS.md files are stale",
    )
    args = parser.parse_args(argv)
    try:
        return validate(repo_root_from_script(__file__), check_generated=args.check_generated)
    except RepoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

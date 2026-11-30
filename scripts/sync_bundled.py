#!/usr/bin/env python3
"""Snapshot the skill names Hermes ships with, so this repo never re-imports them.

A deployed role profile already contains every bundled Hermes skill; a repo copy
with the same name is pure duplication (and drifts from upstream).

Usage:
    python3 scripts/sync_bundled.py            # rewrite catalog/bundled-names.json
    python3 scripts/sync_bundled.py --check     # fail when the snapshot is stale
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

from repo_lib import RepoError, repo_root_from_script, write_json_atomic

INTERESTING = ("bundled", "desktop", "nous")


def _manifest_candidates() -> List[Path]:
    home = Path(os.environ.get("HERMES_HOME") or Path.home() / ".hermes")
    roots = [home, Path.home() / ".hermes"]
    found: List[Path] = []
    for root in roots:
        found.append(root / "skills" / ".bundled_manifest")
        found.append(root / ".bundled_manifest")
        profiles = root / "profiles"
        if profiles.is_dir():
            found.extend(sorted(profiles.glob("*/skills/.bundled_manifest")))
    seen = set()
    unique: List[Path] = []
    for path in found:
        if path in seen or not path.is_file():
            continue
        seen.add(path)
        unique.append(path)
    return unique


def read_names(path: Path) -> Dict[str, str]:
    names: Dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        name, digest = line.rsplit(":", 1)
        if name:
            names[name.strip()] = digest.strip()
    return names


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Snapshot Hermes bundled skill names.")
    parser.add_argument("--check", action="store_true", help="Fail when the snapshot is stale")
    args = parser.parse_args(argv)

    root = repo_root_from_script(__file__)
    target = root / "catalog" / "bundled-names.json"
    candidates = _manifest_candidates()
    if not candidates:
        print("error: no .bundled_manifest found under HERMES_HOME", file=sys.stderr)
        return 1

    names: Dict[str, str] = {}
    for path in candidates:
        for name, digest in read_names(path).items():
            names.setdefault(name, digest)
    if not names:
        print("error: bundled manifest contained no entries", file=sys.stderr)
        return 1

    payload = {"schema": 1, "generated_from": candidates[0].name, "names": sorted(names)}
    if args.check:
        current = json.loads(target.read_text(encoding="utf-8")) if target.is_file() else {}
        if current.get("names") != payload["names"]:
            print("catalog/bundled-names.json is stale; run scripts/sync_bundled.py")
            return 1
        print(f"bundled snapshot is current ({len(payload['names'])} names)")
        return 0

    changed = write_json_atomic(target, payload)
    print(f"{'updated' if changed else 'unchanged'} {target.relative_to(root)} ({len(payload['names'])} names)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RepoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)

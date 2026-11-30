"""Tests for role entries with reasons and the staging/ invariant."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from repo_lib import (  # noqa: E402
    RepoError,
    demote_skill,
    promote_skill,
    role_manifest,
    selected_skill_ids,
    skill_id_of,
    skill_why,
    staging_manifest,
)
from validate_repo import validate  # noqa: E402
from rebuild_catalog import rebuild  # noqa: E402

SKILL_MD = "---\nname: {name}\ndescription: test skill for {name}\n---\n\n# {name}\n"


class StagingRepoTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for path in ("catalog", "roles/demo", "skills/demo/alpha", "staging"):
            (self.root / path).mkdir(parents=True, exist_ok=True)
        (self.root / "catalog" / "skills.json").write_text(json.dumps({"schema": 1, "skills": {}}))
        (self.root / "catalog" / "common.json").write_text(json.dumps({"schema": 1, "skills": []}))
        self._write_skill(self.root / "skills" / "demo" / "alpha", "alpha")
        (self.root / "roles" / "demo" / "SOUL.md").write_text("# demo\n")
        self._write_role({"schema": 2, "name": "demo", "description": "d", "soul": "SOUL.md",
                          "skills": [{"id": "demo/alpha", "why": "唯一用途"}]})
        rebuild(self.root, check=False)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write_skill(self, directory: Path, name: str) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "SKILL.md").write_text(SKILL_MD.format(name=name))

    def _write_role(self, manifest: dict) -> None:
        (self.root / "roles" / "demo" / "role.json").write_text(json.dumps(manifest))

    def _validate(self) -> tuple[int, str]:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = validate(self.root, check_generated=False)
        return code, stderr.getvalue()

    def test_skill_entries_accept_string_and_object(self) -> None:
        self.assertEqual(skill_id_of("demo/alpha"), "demo/alpha")
        self.assertEqual(skill_id_of({"id": "demo/alpha", "why": "用途"}), "demo/alpha")
        self.assertEqual(skill_why({"id": "demo/alpha", "why": "用途"}), "用途")
        self.assertEqual(skill_why("demo/alpha"), "")
        with self.assertRaises(RepoError):
            skill_id_of({"id": "demo/alpha", "note": "unexpected"})

    def test_role_status_defaults_to_active_and_selected_skills_flatten(self) -> None:
        _, manifest = role_manifest(self.root, "demo")
        self.assertEqual(manifest["status"], "active")
        self.assertEqual(selected_skill_ids(self.root, "demo"), ["demo/alpha"])

    def test_invalid_status_is_rejected(self) -> None:
        self._write_role({"schema": 2, "name": "demo", "description": "d", "soul": "SOUL.md",
                          "status": "paused", "skills": []})
        with self.assertRaises(RepoError):
            role_manifest(self.root, "demo")

    def test_unmounted_skill_fails_validation(self) -> None:
        self._write_skill(self.root / "skills" / "demo" / "beta", "beta")
        code, stderr = self._validate()
        self.assertEqual(code, 1)
        self.assertIn("demo/beta: no role mounts this skill", stderr)

    def test_demote_then_promote_roundtrip(self) -> None:
        code, stderr = self._validate()
        self.assertEqual(code, 0, stderr)
        self._write_role({"schema": 2, "name": "demo", "description": "d", "soul": "SOUL.md", "skills": []})
        demote_skill(self.root, "demo/alpha", state="curated", note="later")
        rebuild(self.root, check=False)
        self.assertFalse((self.root / "skills" / "demo" / "alpha").exists())
        self.assertIn("demo/alpha", staging_manifest(self.root)["skills"])
        code, stderr = self._validate()
        self.assertEqual(code, 0, stderr)
        promote_skill(self.root, "demo/alpha")
        rebuild(self.root, check=False)
        self.assertTrue((self.root / "skills" / "demo" / "alpha" / "SKILL.md").is_file())
        self.assertNotIn("demo/alpha", staging_manifest(self.root)["skills"])
        self._write_role({"schema": 2, "name": "demo", "description": "d", "soul": "SOUL.md",
                          "skills": [{"id": "demo/alpha", "why": "用于测试挂载"}]})
        code, stderr = self._validate()
        self.assertEqual(code, 0, stderr)

    def test_staging_directory_without_manifest_entry_fails(self) -> None:
        self._write_skill(self.root / "staging" / "demo" / "ghost", "ghost")
        code, stderr = self._validate()
        self.assertEqual(code, 1)
        self.assertIn("staging demo/ghost: directory has no catalog/staging.json entry", stderr)

    def test_role_over_ten_skills_fails(self) -> None:
        ids = []
        for index in range(1, 11):
            name = f"extra{index}"
            self._write_skill(self.root / "skills" / "demo" / name, name)
            ids.append({"id": f"demo/{name}", "why": "fill"})
        self._write_role({"schema": 2, "name": "demo", "description": "d", "soul": "SOUL.md",
                          "skills": [{"id": "demo/alpha", "why": "keep"}] + ids})
        rebuild(self.root, check=False)
        code, stderr = self._validate()
        self.assertEqual(code, 1)
        self.assertIn("a role keeps at most 10", stderr)

    def test_soul_over_500_chars_fails(self) -> None:
        (self.root / "roles" / "demo" / "SOUL.md").write_text("x" * 501)
        code, stderr = self._validate()
        self.assertEqual(code, 1)
        self.assertIn("keep a SOUL under 500", stderr)

    def test_bundled_duplicate_fails(self) -> None:
        (self.root / "catalog" / "bundled-names.json").write_text(json.dumps({"schema": 1, "names": ["alpha"]}))
        code, stderr = self._validate()
        self.assertEqual(code, 1)
        self.assertIn("duplicates Hermes built-in skill 'alpha'", stderr)


if __name__ == "__main__":
    unittest.main()

# Hermes Agent Profile Repository

One skill catalog, four role profiles. Deployment is idempotent: it creates a
missing profile, skips an existing one, installs the role's skills, and selects
its SOUL.

## Roles

| Role | Scope | Skills |
|---|---|---|
| `finance-assistant` | 投研（A 股优先）+ 现金流与消费审计 | 10 |
| `office-assistant` | 只补内置 docx/xlsx/pdf 之外：抽取、OCR、合同发票 | 4 |
| `code-assistant` | 只补内置 github/codex/TDD 之外：计划、委派、技能工程 | 6 |
| `life-assistant` | 笔记、训练、游戏、想法 | 10 |

Two hard limits keep a role a kit rather than a dump: **≤10 skills**, **SOUL ≤500 characters**.

Each skill entry carries a one-line reason, so a role explains itself:

```json
{
  "schema": 2,
  "name": "finance-assistant",
  "status": "active",
  "soul": "SOUL.md",
  "skills": [{"id": "finance/dcf-valuation", "why": "DCF 内在价值建模"}]
}
```

`status` is `active` or `draft`; drafts are not deployed, audited, or scouted for.

## The staging rule

`skills/` only ever contains skills a role mounts. Anything else waits in
`staging/` with provenance, and `validate_repo.py` fails if that invariant breaks:

```text
scout / manual import  ->  staging/<domain>/<name>   (state: scout | curated)
promote_skill.py       ->  skills/<domain>/<name>    + role.json entry with why
```

```bash
python3 scripts/promote_skill.py --list
python3 scripts/promote_skill.py --id finance/spending-audit \
  --role finance-assistant --why "流水归类与订阅审计"
```

Staging both ways: `repo_lib.demote_skill()` parks a skill, `promote_skill()`
brings it back. Demoted skills leave the catalog, so they also leave the
skill-audit backlog — audit effort follows real usage.

## Do not duplicate Hermes

Every deployed profile already ships Hermes's bundled skills (`docx`, `xlsx`,
`pdf`, `github`, `codex`, `obsidian`, `himalaya`, `claude-design`, …). A repo copy
under the same name is duplication plus drift, so the repo does not keep one:

```bash
python3 scripts/sync_bundled.py          # snapshot names from .bundled_manifest
python3 scripts/sync_bundled.py --check  # fail when the snapshot is stale
```

`catalog/bundled-names.json` is the snapshot. `validate_repo.py` fails when a role
mounts a name in it or a staged copy carries one, and `role_skill_scout.py`
refuses to stage such candidates. Run `sync_bundled.py` after a Hermes upgrade
and drop anything newly shadowed.

## Directory layout

```text
.
|-- catalog/
|   |-- common.json          Skills every role gets (empty by design)
|   |-- skills.json          Generated inventory of deployable skills
|   |-- staging.json         Every parked skill, with state and provenance
|   |-- bundled-names.json   Names Hermes already ships; never duplicated here
|   |-- scout-queries.json   Per-role search terms for the scout
|   `-- skill-sources.jsonl  Append-only provenance trail
|-- roles/<role>/
|   |-- role.json            SOUL path, status, skills + why
|   |-- SOUL.md              Deployable role identity
|   `-- SKILLS.md            Generated index (includes each why)
|-- skills/<domain>/<name>   Deployable and mounted
|-- staging/<domain>/<name>  Parked, not deployable
|-- assets/                  Non-skill material kept on purpose (design refs)
|-- souls/*.md               Named reusable SOUL options
|-- schemas/                 Role and skill contracts
|-- scripts/                 deploy, import, scout, promote, rebuild, validate, sync-bundled
`-- tests/
```

## Deploy a role

```bash
./scripts/deploy-hermes.sh finance-assistant
./scripts/deploy-hermes.sh code-assistant --parts skills
./scripts/deploy-hermes.sh office-assistant --profile docs --existing-only
./scripts/deploy-hermes.sh life-assistant --soul ./my-soul.md
./scripts/deploy-hermes.sh finance-assistant --dry-run
```

`HERMES_HOME` selects a custom Hermes root, `HERMES_BIN` the executable.
Existing profiles are never recreated; changed skill copies need
`--update-skills` (the old copies are backed up under the profile).

## Add or move skills

```bash
# self-authored
./scripts/import_skill.py --id documents/my-skill --from-dir ./my-skill

# GitHub snapshot with provenance
./scripts/import_skill.py --id documents/example --git owner/repo \
  --git-path path/to/skill --ref main

# Hermes registry pin
./scripts/import_skill.py --id shared/registry-skill \
  --hermes-identifier official/category/registry-skill
```

`import_skill.py` writes straight into `skills/`, so the skill must be mounted in
the same change or `validate_repo.py` will refuse it. Prefer the scout +
promote path for anything you have not vetted yourself.

## Scout

`role_skill_scout.py` searches ClawHub, skills.sh, GitHub and the official
registries using per-role keywords from `catalog/scout-queries.json`, scores
candidates, runs a static security scan, and stages the survivors:

```bash
python3 scripts/role_skill_scout.py                       # dry-run, all roles
python3 scripts/role_skill_scout.py --roles code-assistant --max 2 --apply
```

Nothing is mounted automatically; the report says which role a candidate suits
and promoting stays a human decision. Queries may be plain strings or
`{"q": "...", "domain": "knowledge"}` to route a hit into another domain.

## Verification

```bash
./scripts/rebuild_catalog.py
python3 scripts/sync_bundled.py --check
./scripts/validate_repo.py --check-generated
python3 -m unittest discover -s tests
```

Validation covers: role/skill ids, duplicate install names, SOUL presence and the
500-character cap, the 10-skill cap, `status` values, every `skills/` entry having
an owner, staging entries matching directories on disk, and no copy of a bundled
Hermes skill anywhere in the repo.

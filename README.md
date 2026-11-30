# Hermes Agent Profile Repository

One skill catalog, four role profiles. Deployment is idempotent: it creates a
missing profile, skips an existing one, installs the role's skills, and selects
its SOUL.

## Roles

| Role | Scope | Skills |
|---|---|---|
| `finance-assistant` | 投研为主（A 股/美股/组合）+ 个人现金流与消费审计 | 25 |
| `office-assistant` | 文档、表格、OCR、合同发票、会议行动项、邮件 | 10 |
| `code-assistant` | 读改代码、测试、GitHub 流、委派 codex/opencode | 9 |
| `life-assistant` | 笔记、健身、影音游戏、想法与任务 | 18 |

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

## Directory layout

```text
.
|-- catalog/
|   |-- common.json          Skills every role gets (empty by design)
|   |-- skills.json          Generated inventory of deployable skills
|   |-- staging.json         Every parked skill, with state and provenance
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
|-- scripts/                 deploy, import, scout, promote, rebuild, validate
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
./scripts/validate_repo.py --check-generated
python3 -m unittest discover -s tests
```

Validation covers: role/skill ids, duplicate install names, SOUL presence,
`status` values, every `skills/` entry having an owner, and staging
entries matching directories on disk.

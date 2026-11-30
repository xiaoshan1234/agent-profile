# Roles

Each directory defines one deployable Hermes role.

```text
roles/<role>/
|-- role.json       Canonical SOUL path and skill selection
|-- SOUL.md         Deployable role identity
|-- SKILLS.md       Generated skill index; do not edit manually
`-- references/     Optional non-skill role assets
```

`role.json` is the source of truth for deployment. The common skills in
`catalog/common.json` are merged into every role (currently empty: roles are
explicit), followed by the role-specific `skills` array.

Schema-v2 roles reference their SOUL directly and give every skill a reason:

```json
{
  "schema": 2,
  "name": "life-assistant",
  "status": "active",
  "soul": "SOUL.md",
  "skills": [{"id": "health/workout-logger", "why": "记录每次训练"}]
}
```

Two limits are enforced by `validate_repo.py`: at most 10 skills per role, and a
SOUL of at most 500 characters. Skills Hermes already ships (`catalog/bundled-names.json`)
must not be mounted here.

After changing a role manifest or the skill catalog, regenerate indexes:

```bash
./scripts/rebuild_catalog.py
```

Deploy a role with:

```bash
./scripts/deploy-hermes.sh finance-assistant
```

See the repository [README](../README.md) for deployment options.

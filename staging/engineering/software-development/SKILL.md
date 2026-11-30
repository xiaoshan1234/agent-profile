---
name: software-development
description: "Software dev umbrella: planning, TDD, debug, code review"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [software-development, tdd, debugging, code-review, subagent, planning, spike, hermes-agent, node, python]
    related_skills: []
---

# Software Development

This umbrella skill covers the software development lifecycle: planning, experiments, test-driven development, debugging, code review, and implementation workflows. Use it for any code task where process discipline matters.

## 1. Planning and Experiments

### Spike

Throwaway experiments to validate an idea before committing to a real build. Each spike answers one feasibility question with a small, standalone, runnable prototype and a VERDICT: `VALIDATED`, `PARTIAL`, or `INVALIDATED`.

- Decompose into 2-5 independent feasibility questions
- Order by risk (highest-risk first)
- Build a runnable artifact in `spikes/NNN-name/`
- End with a head-to-head comparison when comparing approaches

See `references/spike.md`.

### Subagent-Driven Development

Execute implementation plans by dispatching fresh subagents per task with two-stage review (spec compliance first, then code quality). Each task is 2-5 minutes of focused work. After all tasks, run a final integration reviewer.

See `references/subagent-driven-development.md`.

## 2. Test-Driven Development (TDD)

The iron law: no production code without a failing test first.

Cycle: RED → GREEN → REFACTOR

1. Write one minimal failing test that describes a behavior
2. Run it to confirm it fails for the expected reason
3. Write the minimal code to pass
4. Run it to confirm it passes
5. Refactor while keeping tests green

Use vertical tracer bullets, not horizontal slices of all tests then all code.

See `references/test-driven-development.md`.

## 3. Systematic Debugging

Find root cause before fixing. The four phases:

1. **Root Cause Investigation** — read errors, build a tight feedback loop, check recent changes, gather evidence, trace data flow
2. **Pattern Analysis** — find working examples, compare against references, identify differences
3. **Hypothesis and Testing** — form ranked falsifiable hypotheses, test minimally
4. **Implementation** — write a failing regression test, apply a single fix, verify, and stop after 3+ failed fixes to question the architecture

See `references/systematic-debugging.md`.

## 4. Code Quality and Review

Pre-commit verification gate:

1. Get the diff
2. Run static security scan on added lines
3. Run baseline tests and lint
4. Self-review for secrets, validation, SQL injection, path traversal, etc.
5. Dispatch an independent reviewer subagent that returns strict JSON
6. Fix issues, then commit

For parallel cleanup, fan out three reviewers (code reuse, code quality, efficiency) and apply the consensus.

See `references/code-quality-assistance.md` for the review checklist.

## 5. Dogfood Web QA

Systematic exploratory QA of web applications using the browser toolset.

Workflow: plan → explore → collect evidence → categorize → report.

- Navigate with `browser_navigate`, capture snapshots with `browser_snapshot`
- Check `browser_console()` after every navigation and significant interaction
- Use `browser_vision(annotate=true)` to identify interactive elements
- Record issues with severity (Critical/High/Medium/Low) and category (Functional/Visual/Accessibility/Console/UX/Content)
- Generate a structured report with screenshots and reproduction steps

See `references/dogfood.md` for the full QA template and taxonomy.

See `references/code-quality-assistance.md` and `github/references/code-review.md`.

## 5. Language-Specific Debuggers

### Python (pdb + debugpy)

| Tool | When |
|------|------|
| `breakpoint()` + pdb | Local, interactive, simplest |
| `python -m pdb` | No source edits |
| `debugpy` | Remote / headless / attach to running process |
| `remote-pdb` | Agent-friendly terminal debugger over netcat |

Key recipes:
- `pytest tests/foo.py::test_bar --pdb -p no:xdist` (xdist breaks pdb)
- `python -m debugpy --listen 127.0.0.1:5678 --wait-for-client script.py`
- `python -m debugpy --listen 127.0.0.1:5678 --pid <pid>` (attach)

See `references/python-debugpy.md`.

### Node.js (node inspect + CDP)

| Tool | When |
|------|------|
| `node inspect` | Quick CLI REPL, no install |
| `node --inspect-brk` | Start paused and wait for debugger |
| `chrome-remote-interface` | Scriptable CDP for automation |

Key recipes:
- `node inspect -p <pid>` (attach to running process after SIGUSR1)
- `node --inspect-brk dist/entry.js` (debug TUI)
- `node --inspect-brk ./node_modules/vitest/vitest.mjs run --no-file-parallelism src/foo.test.tsx`

See `references/node-inspect-debugger.md`.

## 6. Hermes Agent Development

### Working with Hermes Agent

Configure, extend, or contribute to Hermes Agent. Core commands:

- `hermes setup` — interactive setup wizard
- `hermes model` — change model/provider
- `hermes config set KEY VAL` — set config
- `hermes tools` — enable/disable toolsets
- `hermes skills list` — list installed skills
- `hermes cron list` — list scheduled jobs
- `hermes gateway status` — check gateway status

Key paths:
- `~/.hermes/config.yaml` — main configuration
- `~/.hermes/.env` — API keys and secrets
- `~/.hermes/skills/` — installed skills
- `~/.hermes/sessions/` — session store

See `references/hermes-agent.md`.

### In-Repo Skill Authoring

Author skills that ship with the Hermes repository. Required frontmatter:
- `name` — lowercase, hyphens, ≤64 chars
- `description` — ≤1024 chars, trigger-focused
- `version`, `author`, `license`, `metadata.hermes.{tags, related_skills}`

Maximum file size: 100,000 chars. Peer skills are 8-15k. Put bulky reference material in `references/`.

See `references/hermes-agent-skill-authoring.md`.

## 7. Decision Table

| Task | Use |
|------|-----|
| Validate an idea before build | Spike |
| Execute a plan with independent tasks | Subagent-Driven Development |
| Write code with tests first | TDD |
| Fix a bug | Systematic Debugging + TDD |
| Review/clean up local changes | Code Quality Assistance |
| Debug Python | pdb / debugpy / remote-pdb |
| Debug Node.js | node inspect / CDP |
| Configure Hermes | Hermes Agent |
| Author a repo skill | Hermes Agent Skill Authoring |

## Pitfalls

- Don't skip TDD on "simple" changes.
- Don't propose debugging fixes before completing Phase 1 investigation.
- Don't let subagents self-review; always separate implementer and reviewer.
- Don't run pdb under pytest-xdist.
- Don't expose `--inspect=0.0.0.0` to the network.
- Don't forget to remove `breakpoint()` and `set_trace()` before committing.
- Don't treat the Hermes docs as exhaustive; check the live source and docs when in doubt.

## References
- `references/spike.md`
- `references/subagent-driven-development.md`
- `references/test-driven-development.md`
- `references/systematic-debugging.md`
- `references/code-quality-assistance.md`
- `github/references/code-review.md`
- `references/python-debugpy.md`
- `references/node-inspect-debugger.md`
- `references/hermes-agent.md`
- `references/hermes-agent-skill-authoring.md`

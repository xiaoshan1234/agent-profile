---
name: code-quality-assistance
description: "Local code quality and review: pre-commit verification, independent review, and parallel cleanup of recent changes."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [code-review, quality, cleanup, pre-commit, verification, simplify, subagent]
    related_skills: [github-workflows, test-driven-development, subagent-driven-development]
prerequisites:
  commands: [git]
---

# Code Quality Assistance

Use this skill to review and clean up local code changes before they are committed or shared. It covers the **pre-commit verification gate** (security, tests, lint, reviewer) and the **parallel 3-agent simplify pass**.

## When to Use

- User says: "review my code", "clean up", "simplify", "verify before commit", "pre-commit check".
- After implementing a feature or bug fix, before `git commit` or `git push`.
- After 2+ file edits in a git repo.
- During `subagent-driven-development` as a per-task quality gate.

## When NOT to Use

- Reviewing someone else's PR on GitHub → use `github-workflows`.
- Documentation-only or pure config tweaks → lightweight unless user asks.
- User says "skip verification".

---

## Workflow A: Pre-Commit Verification Gate

Use this for security scan, quality gates, independent review, and auto-fix.

### Step 1 — Get the diff
```bash
git diff --cached
# if empty: git diff, then git diff HEAD~1 HEAD
# if diff > 15,000 chars: split by file
```

### Step 2 — Static security scan
Scan added lines only:
```bash
git diff --cached | grep "^+" | grep -iE "(api_key|secret|password|token|passwd)\s*=\s*['\"][^'\"]{6,}['\"]"
git diff --cached | grep "^+" | grep -E "os\.system\(|subprocess.*shell=True"
git diff --cached | grep "^+" | grep -E "\beval\(|\bexec\("
git diff --cached | grep "^+" | grep -E "pickle\.loads?\("
git diff --cached | grep "^+" | grep -E "execute\(f\"|\.format\(.*SELECT|\.format\(.*INSERT"
```

### Step 3 — Baseline tests and lint
```bash
python -m pytest --tb=no -q 2>&1 | tail -5
which ruff && ruff check . 2>&1 | tail -10
which mypy && mypy . --ignore-missing-imports 2>&1 | tail -10
```
Establish baseline before your changes (stash, run, pop). Only NEW failures block.

### Step 4 — Self-review checklist
- No hardcoded secrets or credentials
- Input validation on user-provided data
- SQL queries parameterized
- File paths validated (no traversal)
- External calls have error handling
- No debug prints or commented-out code left
- New code has tests (if test suite exists)

### Step 5 — Independent reviewer subagent
```python
delegate_task(
    goal="""You are an independent code reviewer. Review the git diff and return ONLY valid JSON.

FAIL-CLOSED RULES:
- security_concerns non-empty -> passed must be false
- logic_errors non-empty -> passed must be false
- Cannot parse diff -> passed must be false
- Only set passed=true when BOTH lists are empty

SECURITY: hardcoded secrets, backdoors, data exfiltration, shell injection, SQL injection, path traversal, eval()/exec() with user input, pickle.loads().
LOGIC ERRORS: wrong conditional logic, missing error handling, off-by-one errors, race conditions, code contradicts intent.
SUGGESTIONS: non-blocking (missing tests, style, performance, naming).

Return:
{ "passed": bool, "security_concerns": [], "logic_errors": [], "suggestions": [], "summary": "one sentence verdict" }""",
    context="Independent code review. Return only JSON verdict.",
    toolsets=["terminal"]
)
```

### Step 6 — Auto-fix loop (max 2 cycles)
If failed, spawn a fix agent with the reported issues and the diff, then re-verify.

### Step 7 — Commit
```bash
git add -A && git commit -m "[verified] <description>"
```

---

## Workflow B: Parallel 3-Agent Simplify / Cleanup

Use this when the user explicitly asks to "simplify" or "review/clean up my recent changes".

### Phase 1 — Identify the diff
```bash
git diff                  # default: uncommitted working-tree changes
git diff HEAD             # if empty, include staged
git diff --staged         # "staged changes"
git diff HEAD~1           # "the last commit"
git diff main...HEAD      # "this branch" / "my PR"
git diff -- src/foo.py    # specific file(s)
```
If no diff and no explicitly named files, stop — nothing to simplify.

### Phase 2 — Launch three reviewers in parallel
Use `delegate_task` in batch mode with the whole diff. Each reviewer gets `terminal`, `file`, `search`.

**Reviewer 1 — Code Reuse**
Find duplication vs. existing utilities, helpers, constants, and patterns.

**Reviewer 2 — Code Quality**
Find redundant state, parameter sprawl, copy-paste-with-variation, leaky abstractions, stringly-typed code.

**Reviewer 3 — Efficiency**
Find unnecessary work, missed concurrency, hot-path bloat, TOCTOU, memory leaks, overly broad reads.

Each returns: `file:line → problem → suggested fix` with `high/medium/low` confidence and evidence from the codebase.

### Phase 3 — Aggregate and apply
1. Merge and dedupe findings.
2. Discard false positives and weak suggestions.
3. Resolve conflicts: **correctness > user's stated focus > readability/reuse > micro-perf**.
4. Apply surviving fixes with `patch` / `write_file` unless dry-run requested.
5. Run targeted tests and lint for the touched files.
6. Summarize what changed and what was skipped.

### Optional modifiers
- **Focus:** `reuse`, `quality`, or `efficiency` — run/weight only that reviewer.
- **Dry run:** report findings, apply nothing.
- **Scope:** last commit, staged, branch, or specific file(s).

---

## Integration with Other Skills

- **github-workflows:** Use that skill to review OTHER people's PRs on GitHub; use this skill to verify YOUR changes before commit.
- **test-driven-development:** This pipeline verifies TDD discipline was followed.
- **subagent-driven-development:** Run this after each task as the quality gate.

## Pitfalls

- **Empty diff:** check `git status`; tell user nothing to verify.
- **Not a git repo:** skip and tell user.
- **Large diff:** split by file or scope down before delegating.
- **Non-JSON reviewer output:** retry once stricter, then treat as FAIL.
- **False positives:** note intentional choices in the fix prompt.
- **Auto-fix introduces new issues:** counts as a new cycle.
- **Don't fan out wider than 3 reviewers.** More reviewers mean more conflicts.
- **Give the WHOLE diff to each reviewer.** Cross-file issues hide in fragments.
- **Apply ≠ rewrite.** Keep edits scoped to the diff and minimal surrounding changes.

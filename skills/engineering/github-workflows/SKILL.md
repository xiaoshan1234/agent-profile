---
name: github-workflows
description: "Any GitHub work: auth, repos, issues, PRs, review, CI"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [GitHub, git, gh, CI/CD, Pull-Requests, Issues, Code-Review, Repositories]
    related_skills: [hermes-agent]
prerequisites:
  commands: [git, gh]
---

# GitHub Workflows

Use this skill for any GitHub-related work: authenticating, managing repositories, opening and reviewing pull requests, triaging issues, running CI/CD, and inspecting codebase metrics. Each workflow shows the `gh` way first, then the `git` + `curl` fallback for machines without `gh`.

## Authentication & Environment Detection

Before any GitHub operation, detect the available auth method:

```bash
AUTH="none"
GITHUB_TOKEN="${GITHUB_TOKEN:-}"
GH_USER=""

if command -v gh &>/dev/null && gh auth status &>/dev/null 2>&1; then
    AUTH="gh"
    GH_USER=$(gh api user --jq '.login' 2>/dev/null)
elif [ -n "$GITHUB_TOKEN" ]; then
    AUTH="curl"
elif _hermes_env="${HERMES_HOME:-$HOME/.hermes}/.env"; [ -f "$_hermes_env" ] && grep -q "^GITHUB_TOKEN=" "$_hermes_env" 2>/dev/null; then
    GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" "$_hermes_env" | head -1 | cut -d= -f2 | tr -d '\n\r')
    if [ -n "$GITHUB_TOKEN" ]; then
        AUTH="curl"
    fi
elif [ -f "$HOME/.git-credentials" ]; then
    GITHUB_TOKEN=$(uv run python3 "${HERMES_HOME:-$HOME/.hermes}/skills/software-development/github/scripts/git-credential-token.py")
    if [ -n "$GITHUB_TOKEN" ]; then
        AUTH="curl"
    fi
fi

REMOTE_URL=$(git remote get-url origin)
OWNER_REPO=$(echo "$REMOTE_URL" | sed -E 's|.*github\.com[:/]||; s|\.git$||')
OWNER=$(echo "$OWNER_REPO" | cut -d/ -f1)
REPO=$(echo "$OWNER_REPO" | cut -d/ -f2)
```

If auth is missing, see `references/github-authentication.md` for setup.

---

## 1. Repository Management

Create, clone, fork, and configure repositories.

```bash
# Clone
git clone https://github.com/owner/repo.git
gh repo clone owner/repo

# Create repo
gh repo create my-project --public --clone

# Fork
gh repo fork owner/repo --clone

# Sync fork
git fetch upstream && git checkout main && git merge upstream/main && git push origin main
# or: gh repo sync $USER/repo

# List/view
gh repo list --limit 20
gh repo view owner/repo

# Settings
gh repo edit --enable-wiki=false --enable-issues=true --default-branch main
```

Full details: `references/github-repo-management.md`

---

## 2. Issues

```bash
# List and view
gh issue list --label bug
gh issue view 42

# Create
gh issue create --title "Bug" --body "..." --label bug

# Manage
gh issue edit 42 --add-label "priority:high" --add-assignee @me
gh issue comment 42 --body "Investigating..."
gh issue close 42 --reason "not planned"
```

Templates:
- `templates/bug-report.md`
- `templates/feature-request.md`

Full details: `references/github-issues.md`

---

## 3. Pull Requests

```bash
# Create and push branch
git checkout -b feat/xyz
git push -u origin HEAD

# Open PR
gh pr create --title "feat: xyz" --body "Closes #42"

# Monitor CI
gh pr checks
gh pr checks --watch

# Review
gh pr diff 42
gh pr checkout 42
gh pr review 42 --approve --body "LGTM"
gh pr merge --squash --delete-branch
```

Templates:
- `templates/pr-body-feature.md`
- `templates/pr-body-bugfix.md`

Full details: `references/github-pr-workflow.md`

---

## 4. Code Review

Pre-push (local) review:

```bash
git diff main...HEAD --stat
git diff main...HEAD
git diff main...HEAD | grep -n "TODO\|FIXME\|console\.log\|debugger"
```

PR review on GitHub:

```bash
gh pr view 42
gh pr diff 42
gh pr checkout 42
# inspect, then:
gh pr review 42 --request-changes --body "See inline comments."
```

Review output template: `references/review-output-template.md`

Full details: `references/github-code-review.md`

---

## 5. CI/CD and Actions

```bash
gh workflow list
gh run list --limit 10
gh run view <RUN_ID>
gh run view <RUN_ID> --log-failed
gh run rerun <RUN_ID>
gh workflow run ci.yml --ref main
```

CI troubleshooting guide: `references/ci-troubleshooting.md`
Conventional commits guide: `references/conventional-commits.md`

---

## 6. Codebase Metrics

Quick language/LOC breakdown with `pygount`:

```bash
pygount --format=summary \
  --folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,.eggs,*.egg-info" \
  .
```

Always exclude dependency/build directories or `pygount` may hang.

Full details: `references/codebase-inspection.md`

---

## Support Files

- `references/github-authentication.md`
- `references/github-repo-management.md`
- `references/github-issues.md`
- `references/github-pr-workflow.md`
- `references/github-code-review.md`
- `references/codebase-inspection.md`
- `references/github-api-cheatsheet.md`
- `references/ci-troubleshooting.md`
- `references/conventional-commits.md`
- `references/review-output-template.md`
- `templates/bug-report.md`
- `templates/feature-request.md`
- `templates/pr-body-feature.md`
- `templates/pr-body-bugfix.md`
- `scripts/gh-env.sh`

---
name: autonomous-coding-agents
description: "Delegate coding tasks to autonomous CLI agents: Claude Code, OpenAI Codex, and OpenCode."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Coding-Agent, Claude, Codex, OpenCode, Delegation, Automation]
    related_skills: [hermes-agent]
prerequisites:
  commands: [claude, codex, opencode]
---

# Autonomous Coding Agents

Use this skill when the user wants to delegate coding, refactoring, code review, or bug-fixing work to an external autonomous CLI agent rather than doing it inline. The three supported agents are **Claude Code**, **OpenAI Codex**, and **OpenCode**.

## When to Use

- The user explicitly asks to use Claude Code, Codex, or OpenCode.
- A task is large enough that a dedicated agent can work autonomously while you monitor progress.
- You need parallel work on multiple issues or PRs in isolated workdirs/worktrees.
- You want an external review of a diff or PR.

## When NOT to Use

- Small, single-step edits that are faster to do with `patch`/`write_file`.
- Tasks that require interactive user clarification mid-stream (unless you can handle prompts via `process(action="submit")`).
- Work the user asked you to do directly without delegation.

## General Orchestration Pattern

1. **Check prerequisites:** verify the chosen CLI is installed and authenticated.
2. **Scope the workdir:** use a real git repo, or create a temp repo for scratch work.
3. **Start the task:** one-shot (`-p` / `run` / `exec`) for bounded tasks; background PTY/tmux for open-ended work.
4. **Monitor:** use `process(action="poll"|"log")` for background sessions.
5. **Interact:** if the agent asks for input, respond via `process(action="submit")`.
6. **Review results:** inspect `git diff`, run tests, and summarize changes.
7. **Clean up:** kill tmux sessions or remove temp workdirs when done.

### Safety Rules
- Always keep work inside a git repository so changes can be reviewed and reverted.
- Prefer one-shot modes (`claude -p`, `codex exec`, `opencode run`) for automation; use interactive/PTY mode only for multi-turn work.
- Cap autonomous loops with `--max-turns` or equivalent flags when available.
- Run `git status`/`git diff` after the agent finishes before committing.
- Never blindly commit broad changes; verify with the user.

---

## Claude Code

Install: `npm install -g @anthropic-ai/claude-code`

Auth: `claude auth login` (browser OAuth), or `ANTHROPIC_API_KEY` / `claude auth login --console`.

### One-shot (preferred)
```bash
claude -p 'Add error handling to all API calls in src/' --allowedTools 'Read,Edit' --max-turns 10
```

### Interactive (tmux)
```bash
tmux new-session -d -s claude-work -x 140 -y 40
tmux send-keys -t claude-work 'cd /project && claude' Enter
sleep 5 && tmux send-keys -t claude-work 'Refactor the auth module to use JWT tokens' Enter
# monitor
tmux capture-pane -t claude-work -p -S -50
# exit
tmux send-keys -t claude-work '/exit' Enter
```

### Key flags
- `-p` / `--print` — one-shot, non-interactive, no dialog handling.
- `--max-turns N` — cap agentic loops.
- `--max-budget-usd N` — cost cap.
- `--allowedTools ...` — restrict tools (e.g. `Read,Edit`, `Read,Write,Bash`).
- `--dangerously-skip-permissions` — auto-approve (use with care; in tmux the dialog defaults to "No, exit", so send Down then Enter).
- `--bare` — skip plugins/MCP/hooks for fast scripting.

See the full guide: `references/claude-code.md`

---

## OpenAI Codex

Install: `npm install -g @openai/codex`

Auth: `OPENAI_API_KEY` or Codex OAuth (`~/.codex/auth.json`). For Hermes-managed OAuth, use `hermes auth add openai-codex`.

Codex **requires a git repo** and an interactive PTY (`pty=true`).

### One-shot
```bash
codex exec 'Add dark mode toggle to settings'
```

### Background
```bash
codex exec --full-auto 'Refactor the auth module'
# poll with process tool
process(action="poll", session_id="<id>")
process(action="submit", session_id="<id>", data="yes")
```

### Key flags
- `exec "prompt"` — one-shot, exits when done.
- `--full-auto` — auto-approve file changes within the sandbox.
- `--yolo` — no sandbox, no approvals (fastest, most dangerous).
- `--sandbox danger-full-access` — bypass sandbox; useful when gateway contexts break bubblewrap.

See the full guide: `references/codex.md`

---

## OpenCode

Install: `npm i -g opencode-ai@latest` or `brew install anomalyco/tap/opencode`

Auth: `opencode auth login` or provider env vars (`OPENROUTER_API_KEY`, etc.).

### One-shot
```bash
opencode run 'Add retry logic to API calls and update tests'
opencode run 'Review this config for security issues' -f config.yaml -f .env.example
opencode run 'Debug why tests fail in CI' --thinking
```

### Interactive (background PTY)
```bash
opencode
# send prompts via process(action="submit")
# exit with Ctrl+C (process action write \x03) or kill
```

### Key flags
- `run 'prompt'` — one-shot, no PTY needed.
- `--continue` / `-c` — resume last session.
- `--model provider/model` — force a model.
- `--file <path>` / `-f` — attach context files.
- `--thinking` — show reasoning.

See the full guide: `references/opencode.md`

---

## Comparison at a Glance

| Concern | Claude Code | Codex | OpenCode |
|---------|-------------|-------|----------|
| One-shot mode | `claude -p` | `codex exec` | `opencode run` |
| Needs PTY | only interactive | always | only interactive |
| Needs git repo | recommended | mandatory | recommended |
| Auth | OAuth / API key | OAuth / API key | OAuth / provider API key |
| Permission bypass | `--dangerously-skip-permissions` | `--yolo` / `--full-auto` | implicit in `run` |
| Session resume | `--continue`, `-r` | limited | `-c`, `-s` |
| Multi-agent | custom agents | limited | build/plan agents |

## References
- `references/claude-code.md` — full Claude Code orchestration guide
- `references/codex.md` — full Codex CLI guide
- `references/opencode.md` — full OpenCode CLI guide

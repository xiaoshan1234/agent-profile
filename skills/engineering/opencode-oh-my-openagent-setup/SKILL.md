---
name: opencode-oh-my-openagent-setup
description: "Install OpenCode and oh-my-openagent (OMO) coding harness"
version: 1.1.0
author: jws
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [OpenCode, oh-my-openagent, OMO, oh-my-opencode, coding-agent, CLI, devops]
    related_skills: [multi-machine-environment-maintenance, github-repo-management]
---

# OpenCode & oh-my-openagent Setup

Install and configure OpenCode and the oh-my-openagent (OMO/Oh My OpenCode) plugin for enhanced AI coding workflows.

## Overview

- **OpenCode**: Terminal AI coding agent (similar to Claude Code)
- **oh-my-openagent** (原名 oh-my-opencode): 63.6k+ stars popular plugin/harness for OpenCode and Codex CLI
  - Ultimate Edition: Full experience with 11 agents, 54+ hooks, Team Mode
  - Light Edition: Portable components for Codex CLI

**Note**: The package name is transitioning from `oh-my-opencode` to `oh-my-openagent`. Both names work during the transition period.

## Prerequisites Check

```bash
# Check OpenCode
opencode --version
# Required: >= 1.0.150

# Check Bun (for Ultimate edition)
bun --version

# Check Node.js/npm (for Light edition)
node --version
npm --version

# Check Codex CLI (for Light edition)
codex --version
```

**System Requirements:**

| OS | Architecture | Notes |
|----|-------------|-------|
| macOS | ARM64 (M1/M2/M3), x64 (Intel) | - |
| Linux | x64, ARM64, Alpine/musl | - |
| Windows | x64 | Windows Terminal recommended |

**Terminal Requirements:** Windows Terminal, WezTerm, Alacritty, or system default terminal.

**Good news**: 
- OpenCode CLI installer includes standalone binaries, **no Node.js or Bun runtime required** for basic OpenCode installation.
- For oh-my-openagent plugin installation, **both Bun and npm/npx work** - use whichever you have available:
  - `bunx oh-my-opencode install` (if you have Bun)
  - `npx oh-my-opencode install` (if you only have npm/Node.js)

## Installation Methods

### Step 1: Install OpenCode

**Method A: Official Script (Recommended)**

```bash
# macOS / Linux
curl -fsSL https://opencode.ai/install | bash

# Windows (PowerShell)
Invoke-WebRequest -Uri https://opencode.ai/install -UseBasicParsing | Invoke-Expression
```

**Method B: Package Manager**

```bash
# npm
npm install -g opencode-ai

# Homebrew (macOS)
brew install anomalyco/tap/opencode
```

**Verify Installation:**
```bash
opencode --version
# Should show 1.0.150 or higher
```

### Step 2: Install oh-my-openagent (Ultimate Edition)

**Recommended: Let an AI agent install it**

Paste this prompt into your AI assistant (Claude Code, Cursor, etc.):
```
Install and configure oh-my-opencode by following the instructions here:
https://raw.githubusercontent.com/code-yeongyu/oh-my-opencode/refs/heads/master/docs/guide/installation.md
```

**Method A: Interactive Installation (TUI)**
```bash
bunx oh-my-opencode install
# or
npx oh-my-opencode install   # works with npm too
# or
bunx oh-my-openagent install
```

**Method B: Non-Interactive Installation**

Subscription options:

| Flag | Options | Description |
|------|---------|-------------|
| `--claude` | yes / no / max20 | Claude Pro/Max subscription. max20 = 20x mode |
| `--openai` | yes / no | OpenAI/ChatGPT Plus |
| `--gemini` | yes / no | Google Gemini |
| `--copilot` | yes / no | GitHub Copilot |
| `--opencode-zen` | yes / no | OpenCode Zen |
| `--zai-coding-plan` | yes / no | Z.ai Coding Plan |

**Common Installation Combinations (using Bun or npx):**

```bash
# All examples work with both bunx and npx:
# Just replace "bunx" with "npx" if you don't have Bun

# 🔥 Flagship (All native subscriptions + Max20)
bunx oh-my-opencode install --no-tui \
  --claude=max20 --openai=yes --gemini=yes \
  --copilot=yes --opencode-zen=yes --zai-coding-plan=yes

# 💎 Standard (Claude + OpenAI)
npx oh-my-opencode install --no-tui \
  --claude=yes --openai=yes --gemini=no --copilot=no

# 💧 Light (Claude only)
npx oh-my-opencode install --no-tui \
  --claude=yes --openai=no --gemini=no --copilot=no

# 🐙 GitHub Copilot only
bunx oh-my-opencode install --no-tui \
  --claude=no --openai=no --gemini=no --copilot=yes

# ☁️ OpenCode Zen only
npx oh-my-opencode install --no-tui \
  --claude=no --openai=no --gemini=no --copilot=no --opencode-zen=yes

# 🇨🇳 Z.ai version (Librarian uses GLM-4.7)
bunx oh-my-opencode install --no-tui \
  --claude=yes --openai=no --gemini=no --copilot=no --zai-coding-plan=yes

# 🆓 No subscription (free tier)
npx oh-my-opencode install --no-tui \
  --claude=no --openai=no --gemini=no --copilot=no
```

### Step 3: Authentication

**Anthropic (Claude) Authentication:**
```bash
opencode auth login
```
1. Provider → Select `Anthropic`
2. Login method → Select `Claude Pro/Max`
3. Complete OAuth in browser
4. Wait for authentication

**Google Gemini Authentication (Antigravity OAuth):**

Requires `opencode-antigravity-auth` plugin.

Step 1: Add plugin to `~/.config/opencode/opencode.json`:
```json
{
  "plugin": [
    "oh-my-opencode",
    "opencode-antigravity-auth@latest"
  ]
}
```

Step 2: Configure models (see plugin docs)

Step 3: Authenticate:
```bash
opencode auth login
```
1. Provider → Select `Google`
2. Login method → Select `OAuth with Google (Antigravity)`
3. Complete login in browser
4. (Optional) Add multiple Google accounts for load balancing (up to 10)

**GitHub Copilot Authentication:**
```bash
opencode auth login
```
1. Select `GitHub`
2. Select `Authenticate via OAuth`
3. Complete GitHub authorization

### Step 4: Verify Installation

```bash
# Check OpenCode version
opencode --version
# Should show 1.0.150 or higher

# Check plugin loaded
cat ~/.config/opencode/opencode.json | grep "oh-my-opencode"
# Should see "oh-my-opencode" in plugin array
```

## Core Agents

Oh My OpenCode builds an AI agent team, each with different responsibilities.

### Four Core Agents

| Agent | Role | Core Duty | Working Style |
|-------|------|-----------|---------------|
| **Sisyphus** | Main agent / Team lead | Task orchestration, delegation, continuous push | Never stops until task 100% complete |
| **Prometheus** | Planner | Task decomposition, detailed planning | Strategic planning before execution |
| **Hephaestus** | Autonomous deep worker | Goal-oriented code implementation | Autonomous exploration, precise execution |
| **Atlas** | Heavy task carrier | Large codebase handling | Manages heavy context and long-running tasks |

### Sisyphus (Main Agent)

> *In Greek mythology, Sisyphus never stops pushing a boulder up a mountain.*

**Recommended Model**: Opus 4.5 (strongly recommended, other models may significantly reduce experience)

**Core Features:**
- ✅ **Continuous push**: Constrained by TODO list, won't stop until task is complete
- ✅ **Smart delegation**: UI tasks to Gemini, hard problems to Oracle
- ✅ **Context trimming**: Parallel sub-agent scouting to keep main context lean
- ✅ **Clean code**: Comment Checker ensures code is indistinguishable from human-written

### Prometheus (Planner)

> *In Greek mythology, Prometheus is the Titan who foresees the future.*

**Core Features:**
- 📋 Task decomposition: Breaks complex requirements into executable steps
- 🔮 Requirement interview: Deep understanding through dialogue
- 🎯 Plan generation: Outputs structured implementation plans
- 📝 Metis review: Plan advisor optimizes the plan

**Usage**: Press `Tab` to enter plan mode → Complete interview → `/start-work` to execute

### Hephaestus (Autonomous Deep Worker)

> *In Greek mythology, Hephaestus is the god of forging, crafting weapons for the gods.*

**Core Features:**
- 🎯 Goal-oriented: Give him goals, not steps, he decides how to achieve them
- 🔍 Explore before action: Launches 2-5 exploration agents before writing code
- ✅ End-to-end completion: Only stops with verification evidence of 100% completion
- 🎨 Pattern matching: Matches existing code style, no AI traces
- ⚡ Precise minimalism: Code is precise, minimal, does only what's needed

### Atlas (Heavy Task Carrier)

> *In Greek mythology, Atlas is the Titan who carries the entire sky.*

**Core Features:**
- 💪 Large-scale processing: Handles ultra-large codebases and complex projects
- 🧠 Context carrying: Manages and maintains large amounts of context
- 🔄 Persistent work: Long-running task processing
- 📊 Global vision: Maintains macro understanding of entire project

### Other Auxiliary Agents

| Agent | Default Model | Duty |
|-------|-------------|------|
| Oracle | GPT 5.2 | Design decisions, debugging, strategic support |
| Librarian | Claude Sonnet 4.5 | Official docs, open source implementation search |
| Explore | Claude Haiku 4.5 | Ultra-fast codebase grep |
| Frontend UI/UX | Gemini 3 Pro | Frontend development, multimodal processing |
| Metis | - | Plan advisor, optimizes Prometheus's plans |
| Multimodal Looker | Gemini Flash | Image/visual content processing |

## Model Configuration (Without OpenAI/Claude Subscriptions)

**Before configuring models, check available models:**
```bash
# List all configured models and providers
opencode models

# Check specific provider availability
opencode models list

# Verify model can be reached (test API call)
opencode models test <model-name>
```

**Tip**: Run `opencode models` first to see what's already configured. The OMO config references models by `<provider>/<model-name>` — these must match the names shown in `opencode models` output.

**Key providers without OpenAI/Claude subscriptions:**
- `kimi-for-coding` - Kimi K2.7/K2.6/K2.5 series (strongest open-source coding models)
- `minimax-cn` - MiniMax M3/M2.5 series (high cost-performance, 1M context)
- `opencode` - OpenCode Zen/Go models
- `zai-coding-plan` - Z.ai GLM series

**See `references/omo-kimi-minimax-config.json` for a complete reference configuration** using Kimi and MiniMax models without OpenAI/Claude subscriptions.

### Model Selection Strategy (No OpenAI/Claude)

| Task Type | Recommended Model | Reason |
|-----------|-------------------|--------|
| Critical (scheduling, building, review) | Kimi K2.7 | Strongest open-source coding model |
| Complex coding/multi-file | Kimi K2.7 or MiniMax M3 | M3 has 1M context advantage |
| Planning/analysis/reasoning | Kimi K2-Thinking | Dedicated reasoning model |
| Medium complexity | Kimi K2.6 or MiniMax M3 | Balanced performance |
| Fast response/search | MiniMax M2.5-highspeed | Best cost-performance |
| Simple tasks | MiniMax M2.5 or M2.5-highspeed | Cheap and fast |
| Long context | MiniMax M3 | 1M context, sparse attention |
| Visual/multimodal | Kimi K2.7 | Best visual-to-code |

**Not recommended:** MiniMax M2.7 (verbosity tax, 4x output tokens, slower than M3)

### Agent-to-Model Mapping (Kimi + MiniMax)

| Agent | Model | Role |
|-------|-------|------|
| Sisyphus (main) | Kimi K2.7 | Task orchestration, never stops until done |
| Hephaestus (builder) | Kimi K2.7 max | Code implementation |
| Prometheus (planner) | Kimi K2-Thinking | Strategic planning, task decomposition |
| Oracle (reviewer) | Kimi K2.7 max | Code review, verification |
| Atlas (executor) | Kimi K2.6 | Medium complexity tasks |
| Librarian (docs) | MiniMax M3 | Long context document search |
| Explore (search) | MiniMax M2.5-highspeed | Fast codebase grep |
| Multimodal Looker | Kimi K2.7 high | Image/visual analysis |
| Metis (advisor) | Kimi K2-Thinking | Analysis, consultation |
| Momus (critic) | Kimi K2.7 | Code criticism |
| Sisyphus-junior | Kimi K2.6 | Light scheduling |

### Category Routing (Kimi + MiniMax)

| Category | Model | Use Case |
|----------|-------|----------|
| visual-engineering | Kimi K2.7 max | Image-to-code |
| deep | Kimi K2.7 max | Complex tasks |
| writing | Kimi K2.7 high | Chinese content |
| quick | MiniMax M2.5-highspeed | Fast responses |
| git | MiniMax M2.5-highspeed | Git operations |
| search | MiniMax M2.5-highspeed | Code search |
| analysis | Kimi K2-Thinking | Reasoning tasks |
| code-generation | Kimi K2.7 max | Writing code |
| code-review | Kimi K2.7 max | Reviewing code |
| documentation | MiniMax M3 | Long docs |
| testing | MiniMax M3 | Test generation |
| long-context | MiniMax M3 max | Large codebases |

### Concurrency Configuration

```json
{
  "background_task": {
    "providerConcurrency": {
      "kimi-for-coding": 10,
      "minimax-cn": 15
    },
    "modelConcurrency": {
      "kimi-for-coding/k2p7": 5,
      "kimi-for-coding/k2p6": 5,
      "minimax-cn/MiniMax-M3": 5,
      "minimax-cn/MiniMax-M2.5-highspeed": 15
    }
  }
}
```

## Model Mappings by Provider (Official Defaults)

### GitHub Copilot Mapping

| Agent | Model |
|-------|-------|
| Sisyphus | github-copilot/claude-opus-4.5 |
| Oracle | github-copilot/gpt-5.2 |
| Explore | opencode/gpt-5-nano |
| Librarian | zai-coding-plan/glm-4.7 (if available) or fallback |

### OpenCode Zen Mapping

| Agent | Model |
|-------|-------|
| Sisyphus | opencode/claude-opus-4-5 |
| Oracle | opencode/gpt-5.2 |
| Explore | opencode/gpt-5-nano |
| Librarian | opencode/big-pickle |

### Z.ai Coding Plan Mapping

> When Z.ai is enabled, **Librarian always uses `zai-coding-plan/glm-4.7`**.

If Z.ai is the only provider:

| Agent | Model |
|-------|-------|
| Sisyphus | zai-coding-plan/glm-4.7 |
| Oracle | zai-coding-plan/glm-4.7 |
| Explore | zai-coding-plan/glm-4.7-flash |
| Librarian | zai-coding-plan/glm-4.7 |

## Basic Usage

**Start OpenCode:**
```bash
cd your-project
opencode
```

### Two Usage Modes

**🚀 Lazy Mode: UltraWork**

Just include `ultrawork` (or shorthand `ulw`) in your prompt, and the agent will automatically complete everything:

```
ulw Add a fully functional REST API for User management
```

The agent will automatically: Analyze codebase → Read docs → Create plan → Execute implementation → Verify completion

**🎯 Precise Mode: Prometheus Planner**

1. Press `Tab` to enter Prometheus (planner) mode
2. Complete requirement interview through dialogue to generate detailed plan
3. Input `/start-work` to execute the plan

### Common Commands

| Command | Function |
|---------|----------|
| `/init` | Initialize project, generate AGENTS.md |
| `/undo` | Undo last code modification |
| `/share` | Generate share link |
| `/compact` | Compress context, save tokens |
| `/start-work` | Execute plan created by Prometheus |
| `Tab` | Toggle Plan/Build mode |

## Post-Installation Verification

```bash
# Check OpenCode version
opencode --version
# Should show 1.0.150 or higher

# Check plugin loaded
cat ~/.config/opencode/opencode.json | grep "oh-my-opencode"
# Should see "oh-my-opencode" in plugin array

# Or check with doctor command
bunx oh-my-openagent doctor --json
# Or for Light edition
npx lazycodex-ai doctor

# Verify config integrity after edits (see scripts/verify-opencode-config.py)
python3 ~/.hermes/skills/devops/opencode-oh-my-openagent-setup/scripts/verify-opencode-config.py ~/.config/opencode/opencode.json
```

## Key Features

| Feature | Description |
|---------|-------------|
| `ultrawork` | Auto-complete complex tasks until finished |
| `ulw-loop` | Work loop optimization |
| Team Mode | Multi-model collaboration (e.g., Kimi + GPT) |
| 11 Discipline Agents | Specialized agents for different tasks |
| 54+ Lifecycle Hooks | Extensive workflow automation |
| Hashline Edits | Optimized code editing |
| Built-in MCPs | Multiple MCP servers included |

## Uninstall

**Method A: Using jq**
```bash
jq '.plugin = [.plugin[] | select(. != "oh-my-opencode")]' \
  ~/.config/opencode/opencode.json > /tmp/oc.json && \
  mv /tmp/oc.json ~/.config/opencode/opencode.json
```

**Method B: Manual Edit**
Edit `~/.config/opencode/opencode.json`, remove `"oh-my-opencode"` from `plugin` array.

**Clean Residual Files:**
```bash
# Remove user config
rm -f ~/.config/opencode/oh-my-opencode.json

# Remove project config
rm -f .opencode/oh-my-opencode.json
```

**Verify:**
```bash
opencode --version
# Plugin should no longer load
```

## Telemetry & Privacy

Anonymous telemetry is enabled by default (DAU/WAU/MAU tracking).

**Opt-out:**
```bash
# Ultimate edition
export OMO_DISABLE_POSTHOG=1
# or
export OMO_SEND_ANONYMOUS_TELEMETRY=0

# Light edition
export OMO_CODEX_DISABLE_POSTHOG=1
# or
export OMO_CODEX_SEND_ANONYMOUS_TELEMETRY=0
```

## Troubleshooting

**Important:** When editing opencode configuration files, preserve existing API keys and provider settings. Only modify the specific fields being changed (e.g., plugin array, model mappings). Do not alter `apiKey`, `baseURL`, or other provider authentication fields unless explicitly requested.

**Pitfall - Accidentally overwriting apiKey when modifying plugins:**
When using `patch` or `write_file` to modify the `plugin` array, the tool may rewrite the entire file. Always:
1. Read the full file first to capture all existing values (especially `apiKey`)
2. Use targeted `patch` with `old_string`/`new_string` instead of full `write_file` when possible
3. If full rewrite is necessary, preserve the exact `apiKey` value from the original file
4. Verify after edit: confirm `apiKey` matches the original, not a placeholder or truncated value

### Issue: OpenCode Startup Slow

**Symptom**: opencode takes several seconds to start, shows "Update Available" prompt.

**Root Cause**: 
1. Version update check (network request to opencode.ai ~1.37s)
2. Plugin loading (oh-my-openagent has 11 agents and 54+ hooks)
3. TUI initialization

**Solution - Skip Update Check (Verified Working):**

**Option A: Remove @latest from plugin config (Recommended - Best)**

Edit `~/.config/opencode/opencode.json`, use `"oh-my-openagent"` instead of `"oh-my-openagent@latest"`:
```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugin": [
    "oh-my-openagent",
    "@spoons-and-mirrors/subtask2"
  ]
}
```

**Important:** Only remove the `@latest` suffix, do NOT delete the entire plugin entry. Preserve all existing plugins and their order.

This avoids version check on every startup. The plugin loads the installed version without checking for updates.

**Option B: Environment variable**
```bash
# Temporary
export OPENCODE_SKIP_UPDATE_CHECK=1
opencode

# Permanent - add to shell rc
echo 'export OPENCODE_SKIP_UPDATE_CHECK=1' >> ~/.bashrc
# or for zsh
echo 'export OPENCODE_SKIP_UPDATE_CHECK=1' >> ~/.zshrc
```

**Effect**: Eliminates ~1.37s network delay from version check. Verified working - reduces startup time significantly.

### Issue: SSH Connection Without sshpass/expect

**Symptom**: SSH fails with "ssh_askpass: No such file or directory" or "Permission denied" when password auth needed.

**Cause**: PTY mode fails without graphical password input; sshpass/expect not installed.

**Solution - Use Python Paramiko:**
```python
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(
    hostname='HOST',
    username='USER',
    password='PASS',
    timeout=30,
    allow_agent=False,
    look_for_keys=False
)
stdin, stdout, stderr = client.exec_command('whoami')
output = stdout.read().decode()
client.close()
```

**Install paramiko if missing:**
```bash
python3 -m pip install paramiko
```

### Issue: Bun not found in WSL
```bash
# Install Linux version of Bun explicitly
curl -fsSL https://bun.sh/install | bash
# Add to PATH
export PATH="$HOME/.bun/bin:$PATH"
```

### Issue: Windows UNC path errors
```bash
# Avoid running from \\wsl.localhost\ paths
# Use /mnt/c/ or WSL native paths instead
cd /home/$USER
```

### Issue: OpenCode proxy errors
```bash
# Set proxy for shell
export HTTP_PROXY=http://proxy:port
export HTTPS_PROXY=http://proxy:port

# Pre-install into OpenCode prefix
npm install oh-my-openagent@latest --prefix "%APPDATA%\opencode"
```

### Issue: Codex hook approval after upgrade
```bash
# Re-approve hooks after plugin upgrade
codex plugin marketplace upgrade sisyphuslabs
# Restart codex and approve modified hooks
```

## Multi-Machine Deployment

When deploying to remote machines (e.g., shanclaw):

1. **Check prerequisites** on target machine:
   ```bash
   ssh user@host "which opencode bun node codex"
   ```

2. **Install Bun** if needed:
   ```bash
   ssh user@host "curl -fsSL https://bun.sh/install | bash"
   ```

3. **Run installer**:
   ```bash
   ssh user@host "export PATH=\$HOME/.bun/bin:\$PATH && bunx oh-my-openagent install --no-tui --platform=opencode"
   ```

4. **Verify installation**:
   ```bash
   ssh user@host "bunx oh-my-openagent doctor --json"
   ```

## Quick Start Summary

```bash
# 1. Install OpenCode (standalone binary, no Node/Bun needed)
curl -fsSL https://opencode.ai/install | bash

# 2. Install Oh My OpenCode
# Option A: If you have Bun
bunx oh-my-opencode install --no-tui --claude=yes --openai=yes --gemini=no --copilot=no

# Option B: If you only have npm/Node.js
npx oh-my-opencode install --no-tui --claude=yes --openai=yes --gemini=no --copilot=no

# 3. Complete authentication
opencode auth login

# 4. Start using
cd your-project && opencode

# 5. Enter task with ultrawork
ulw Implement user authentication system
```

Type `ulw` + your requirement, grab a coffee, task completes automatically. ☕

## References

- Official docs: https://omo.vibetip.help/docs
- GitHub: https://github.com/code-yeongyu/oh-my-openagent
- OpenCode: https://opencode.ai
- Codex CLI: https://github.com/openai/codex
- LazyCodex: https://lazycodex.ai
- Installation Guide: https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/refs/heads/dev/docs/guide/installation.md
- Antigravity Auth: https://github.com/NoeFabris/opencode-antigravity-auth

## Session History

- **2026-06-25**: Learned installation methods from zhihu article and official GitHub repo. Documented Ultimate/Light edition installation, subscription options, agent descriptions, and multi-machine deployment.
- **2026-06-25**: Updated with detailed agent descriptions (Sisyphus, Prometheus, Hephaestus, Atlas), model mappings by provider, and usage modes from zhihu article.
- **2026-06-25**: Added Kimi + MiniMax model configuration guide without OpenAI/Claude subscriptions. Included complete reference config in `references/omo-kimi-minimax-config.json`. Documented model selection strategy, agent mapping, category routing, and concurrency settings.
- **2026-06-25**: Added troubleshooting for OpenCode slow startup - `OPENCODE_SKIP_UPDATE_CHECK=1` environment variable verified working.
- **2026-06-25**: Added user preferences: preserve API keys when editing configs, remove only `@latest` suffix (not entire plugins), and document plugin preservation rules.

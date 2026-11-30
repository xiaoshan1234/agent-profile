# Shanclaw Installation Status

## Machine Info
- Hostname: shanclaw
- OS: Debian GNU/Linux 13 (trixie)
- Kernel: Linux 6.18.15+deb13-amd64
- CPU: 4 cores
- Memory: 3.7Gi total
- Disk: 55G total, 45% used
- IP: 10.0.100.158 (local)

## SSH Access
- User: openclaw
- Password: 2495declaw
- SSH key auth: ✅ Configured (local id_ed25519.pub deployed)
- Connection: paramiko or native SSH

## Prerequisites Status

| Tool | Status | Path | Notes |
|------|--------|------|-------|
| OpenCode | ❌ Not installed | - | Needs installation |
| Bun | ❌ Not installed | - | Required for Ultimate edition |
| Codex CLI | ❌ Not installed | - | Required for Light edition |
| Node.js | ✅ Installed | /usr/bin/node | v18.19.0+ |
| npm | ✅ Installed | /usr/bin/npm | Available |
| Python | ✅ Installed | /usr/bin/python3 | 3.13.5 |
| UV | ✅ Installed | /usr/local/bin/uv | Python package manager |
| Docker | ✅ Installed | /usr/bin/docker | Available |
| Hermes | ✅ Installed | ~/.hermes/hermes-agent/ | 20 skills (4 active) |

## Installation Recommendation

For shanclaw, **Light Edition** is easier because:
- Node.js/npm already installed
- No need to install Bun
- One-line install: `npx lazycodex-ai install`

If Ultimate Edition is needed:
1. Install Bun: `curl -fsSL https://bun.sh/install | bash`
2. Install OpenCode first (check https://opencode.ai/docs)
3. Then: `bunx oh-my-openagent install`

## Post-Install Checklist
- [ ] Verify installation: `npx lazycodex-ai doctor` (Light) or `bunx oh-my-openagent doctor --json` (Ultimate)
- [ ] Configure model providers (API keys)
- [ ] Test `ultrawork` command
- [ ] Document any issues

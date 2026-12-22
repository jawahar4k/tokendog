---
name: audit
description: Audit token spend for the current session (or a given session id), broken down by tool.
argument-hint: "[--session <id>]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py audit *)
disable-model-invocation: true
---

# TokenDog — audit

!`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py audit`

Arguments typed after the command: `$ARGUMENTS`

If that is not empty, the output above ignored it. Run the same command again with
them, each one quoted, and answer from that output instead: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py audit …`.

Review the per-tool breakdown above to see where this session's tokens went. Figures are
local approximations for Claude Code; Glitch rows are authoritative.

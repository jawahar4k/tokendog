---
name: floor
description: What rides in every turn before you type — MCP schemas, skills, instruction files — sized, with what you never use.
argument-hint: "[--project <name>]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py floor *)
disable-model-invocation: true
---

# TokenDog — floor

!`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py floor`

Arguments typed after the command: `$ARGUMENTS`

If that is not empty, the output above ignored it. Run the same command again with
them, each one quoted, and answer from that output instead: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py floor …`.

This is the part of the window `/clear` and `/compact` cannot remove: it is re-sent on every
turn until something is disabled. Name the largest items that were not used in the window
shown, and how to turn each off (`/mcp` for a connector, `/plugin` for a plugin's skills).
Do not disable anything without asking.

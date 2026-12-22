---
name: init
description: Install TokenDog's canonical CLAUDE.md + settings.json into this repo (preserves your org section).
argument-hint: "[--force]"
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py init *)
disable-model-invocation: true
---

# TokenDog — init

!`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py init`

Arguments typed after the command: `$ARGUMENTS`

If that is not empty, the output above ignored it. Run the same command again with
them, each one quoted, and answer from that output instead: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py init …`.

The frugal defaults are written above the `TOKENDOG_EXTENSION_MARKER`; anything below it is your
org's and is preserved on re-run. Add `--force` to also overwrite `.claude/settings.json`.

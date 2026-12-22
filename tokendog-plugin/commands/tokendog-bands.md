---
name: bands
description: Show where your tokens actually are — context-size bands, concentration, and peak context.
argument-hint: ""
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py bands *)
disable-model-invocation: true
---

# TokenDog — bands

!`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py bands`

Arguments typed after the command: `$ARGUMENTS`

If that is not empty, the output above ignored it. Run the same command again with
them, each one quoted, and answer from that output instead: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py bands …`.

Roll-ups by runtime/tool/session/model answer "who spent it". This answers "how big was the
context when it was spent" — usually the more actionable number, because every token in a
context is re-read on every later turn of that session.

Read the headline line first: if a small share of turns carries most of your context tokens,
the win is in splitting or scoping those turns, not in trimming everywhere.

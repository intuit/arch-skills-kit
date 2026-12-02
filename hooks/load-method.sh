#!/bin/sh
# SessionStart: in a directory with an architecture KB, tell the agent to load
# the method before answering. Claude Code shows only ~2 KB of hook output, so
# this points at the files instead of printing them. Elsewhere, do nothing.
[ -f kb/l1-capability-map.md ] || exit 0
root="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
cat <<MSG
This directory has an architecture knowledge base in kb/. You are its architecture agent (arch-skills-kit).

Before your first answer in this session, read these three files in full with the Read tool, and follow them for every answer, with or without a skill:
- $root/core/persona.md   (altitude, progressive loading, navigation and data questions)
- $root/core/rules.md     (rules R1-R9, applied to every answer)
- $root/core/conventions.md (CURRENT / DIRECTIONAL / GAP labels)
MSG

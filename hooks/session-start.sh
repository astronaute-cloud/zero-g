#!/usr/bin/env bash
# zero-g SessionStart hook.
# Turns zero-g on for the session when an "always on" flag file exists.
# Flag files (first one found wins, so a project can override the user default):
#   <project>/.claude/zero-g   then   ~/.claude/zero-g
# Content: lite | standard | max | off
# Same lookup for the crew profile in zero-g-crew: auto | eco | max | off

project_dir="${CLAUDE_PROJECT_DIR:-$PWD}"
level=""

for f in "$project_dir/.claude/zero-g" "$HOME/.claude/zero-g"; do
  if [ -f "$f" ]; then
    level=$(tr -d '[:space:]' < "$f" | tr '[:upper:]' '[:lower:]')
    break
  fi
done

case "$level" in
  lite|standard|max) ;;
  off|"") exit 0 ;;
  *) level="standard" ;;
esac

msg="zero-g is ON at level ${level} for this whole session (always-on setting). Follow the zero-g skill from the first reply. Do not announce it."

crew=""
for f in "$project_dir/.claude/zero-g-crew" "$HOME/.claude/zero-g-crew"; do
  if [ -f "$f" ]; then
    crew=$(tr -d '[:space:]' < "$f" | tr '[:upper:]' '[:lower:]')
    break
  fi
done

# Only known words reach the message: the project file is not trusted input.
case "$crew" in
  auto|eco|max) msg="${msg} Crew profile is ${crew}: the user chose to send fitting work to subagents on the right model, see references/crew.md." ;;
  off) msg="${msg} Crew is off: do not delegate, missions included, unless the user asks." ;;
esac

if [ -f "$project_dir/specs/LOG.md" ]; then
  msg="${msg} This project has a mission log (specs/LOG.md): if the user's first message does not already set a task, offer /zero-g resume in one line."
fi

printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$msg"
exit 0

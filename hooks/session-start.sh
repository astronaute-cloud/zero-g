#!/usr/bin/env bash
# zero-g SessionStart hook.
# Turns zero-g on for the session when an "always on" flag file exists.
# Flag files (first one found wins, so a project can override the user default):
#   <project>/.claude/zero-g   then   ~/.claude/zero-g
# Content: lite | standard | max | off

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

if [ -f "$project_dir/specs/LOG.md" ]; then
  msg="${msg} This project has a mission log (specs/LOG.md): if the user's first message does not already set a task, offer /zero-g resume in one line."
fi

printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$msg"
exit 0

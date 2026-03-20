#!/bin/bash
# Security hook — runs before every Bash tool call
# Exit 0 = allow   Exit 2 = block

COMMAND="$1"

# Block dangerous delete commands
if echo "$COMMAND" | grep -qE "rm\s+-rf|rm\s+-fr"; then
  echo "BLOCKED: rm -rf is not allowed"
  exit 2
fi

# Block sudo
if echo "$COMMAND" | grep -qE "^\s*sudo\s"; then
  echo "BLOCKED: sudo is not allowed"
  exit 2
fi

# Block force git push
if echo "$COMMAND" | grep -qE "git push.*--force|git push.*-f"; then
  echo "BLOCKED: force push is not allowed"
  exit 2
fi

# Block writing to .env files
if echo "$COMMAND" | grep -qE ">\s*\.env|tee\s+\.env"; then
  echo "BLOCKED: writing to .env is not allowed"
  exit 2
fi

# Block curl piping to shell (except install scripts)
if echo "$COMMAND" | grep -qE "curl.*\|\s*(bash|sh)"; then
  echo "BLOCKED: curl pipe to shell is not allowed"
  exit 2
fi

# All checks passed — allow the command
exit 0
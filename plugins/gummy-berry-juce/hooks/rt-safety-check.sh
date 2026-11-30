#!/usr/bin/env bash
# gummy-berry-juce: RT-safety scan on every edited C++ file.
# Delegates to the same scanner the template's pre-commit hook uses
# (template/scripts/rt-check.py), so there is one banned-operation list.
# Exit 2 = blocking feedback to the agent. Accepts Claude Code (snake_case)
# and VS Code (camelCase) hook input; VS Code ignores matchers, so the tool
# name is filtered here.
set -u

FILE_PATH="$(python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(0)
if (d.get("tool_name") or d.get("toolName") or "") not in ("Edit", "Write", "MultiEdit"):
    sys.exit(0)
ti = d.get("tool_input") or d.get("toolInput") or {}
print(ti.get("file_path") or ti.get("filePath") or "")
' 2>/dev/null)"

[ -n "${FILE_PATH:-}" ] && [ -f "$FILE_PATH" ] || exit 0
case "$FILE_PATH" in
  */build*/*|*_artefacts/*|*/JuceLibraryCode/*|*/JUCE/*|*/tests/*) exit 0 ;;
  *.cpp|*.h|*.hpp|*.cc|*.cxx) ;;
  *) exit 0 ;;
esac

if ! python3 "$(dirname "$0")/../template/scripts/rt-check.py" "$FILE_PATH"; then
  echo "Fix with an approved pattern (preallocate in prepareToPlay, atomics, SPSC FIFO, release pool), or state why a match is a false positive." >&2
  exit 2
fi
exit 0

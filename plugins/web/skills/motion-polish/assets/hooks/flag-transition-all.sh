#!/usr/bin/env bash
# Report a written stylesheet that transitions every property: `transition: all ...` or
# `transition-property: all`, vendor-prefixed forms included. Properties added later, layout ones included, are then animated
# without anyone deciding to. Deterministic: standard tools only, no network, no secrets,
# nothing run from the file.
#
# What it checks. For a written file whose path ends in .css or .scss, the file is read from
# disk at tool_input.file_path, so an Edit is judged on the whole file and not on its
# fragment. A line with a transition or transition-property declaration whose value holds the
# word all is a finding, and the hook exits 2 with the file and line of up to five of them,
# with a fixed message and no text from the file.
#
# Known limits.
#   - PostToolUse: the write has already happened. Exit 2 only feeds stderr back to the
#     model, which can fix the file; the hook cannot undo anything.
#   - A declaration is read as one line. A value split across lines, a shorthand that names
#     no property (which also means all), and a value set through a custom property are not
#     judged. A declaration inside a comment is judged.
#   - Only the file on disk after the write is judged, never a shell command that creates
#     one. A file over 1 MiB is refused, not scanned.
set -Eeuo pipefail
export LC_ALL=C

input="$(cat)"
file=""
# Either parser prints nothing, and the hook allows, for input it cannot read a path from:
# invalid JSON, a non-object, a missing tool_input or a path that is not a string.
if command -v jq >/dev/null 2>&1; then
  file="$(printf '%s' "$input" | jq -r \
    'if type=="object" and (.tool_input|type)=="object" then (.tool_input.file_path | if type=="string" then . else empty end) else empty end' \
    2>/dev/null || true)"
elif command -v python3 >/dev/null 2>&1; then
  file="$(printf '%s' "$input" | python3 -I -c \
    'import json, sys
try:
    data = json.load(sys.stdin)
except ValueError:
    data = None
tool = data.get("tool_input") if isinstance(data, dict) else None
value = tool.get("file_path") if isinstance(tool, dict) else None
print(value if isinstance(value, str) else "")' || true)"
fi

# Neither parser present, or no path: allow, because a hook that blocks everything on a
# missing tool is worse than no hook.
[ -n "$file" ] || exit 0

case "$file" in
  *.css | *.scss) ;;
  *) exit 0 ;;
esac
[ -f "$file" ] || exit 0

# From here the file is judged, and a hook that cannot read it must say so rather than let it
# through. A missing tool is exit 127 in a command substitution, which `set -e` would turn
# into a silent failure, so check for each tool by name first.
for tool in awk wc tr; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "blocked: $tool is not installed, so this hook cannot read this stylesheet and did not judge it. Install $tool (any POSIX version), or check for transition: all yourself." >&2
    exit 2
  fi
done

# The path comes from the event and is printed back to a model, so every message uses a copy with
# ASCII control characters (newline, CR, escape, DEL) replaced by ?. The sentinel x keeps a
# trailing newline from being stripped by the command substitution. The real path is still what
# is read, with the shell's own redirection error discarded because it would print the raw path.
shown="$(printf '%sx' "$file" | tr '[:cntrl:]' '?')"
shown="${shown%x}"

# The file is only ever a redirection source, never an argument, so a name starting with a
# dash cannot be read as an option.
rc=0
size="$(wc -c 2>/dev/null <"$file")" || rc=$?
size="${size##* }"
if [ "$rc" -ne 0 ] || [ -z "$size" ]; then
  echo "blocked: could not read $shown to check it for transition: all. Check the file is readable, then retry." >&2
  exit 2
fi
# No hand-written stylesheet is near this size. The scan below is linear, so the limit bounds
# the work; a hook that outlasts its timeout fails open.
if [ "$size" -gt 1048576 ]; then
  echo "blocked: $shown is larger than 1 MiB, which this hook will not scan. Check what was written to it, or check it for transition: all yourself." >&2
  exit 2
fi

# One awk pass, one match per line, no backtracking. The leading group makes "view-transition" or
# "xtransition" a different property; the trailing semicolon added to the line stands in for an
# end-of-line anchor. awk prints a last line, @@done, so that an awk that did not run (killed,
# or the redirection failed) is told from one that found nothing wrong.
rc=0
verdict="$(
  awk '
    {
      line = tolower($0)
      gsub(/\r/, "", line)
      line = line ";"
      if (match(line, /(^|[^a-z0-9_-])(-(webkit|moz|ms|o)-)?transition(-property)?[ \t]*:([^;{}]*[ \t,])?all[ \t,;!}]/)) {
        if (++n <= 5) printf "%d:transition covers all properties\n", NR
      }
    }
    END { print "@@done" }
  ' 2>/dev/null <"$file"
)" || rc=$?
if [ "$rc" -ne 0 ] || [ "${verdict##*$'\n'}" != "@@done" ]; then
  echo "blocked: could not scan $shown for transition: all (awk status $rc), so it was not judged. Retry; if it repeats, check free space in the temporary directory." >&2
  exit 2
fi
findings="${verdict%@@done}"
findings="${findings%$'\n'}"

if [ -n "$findings" ]; then
  {
    echo "blocked: $shown transitions all properties, so layout properties are animated by accident. The write already happened; fix it now."
    printf '%s\n' "$findings" | while IFS= read -r row; do
      printf '%s:%s\n' "$shown" "$row"
    done
    echo "Name the properties instead, for example: transition: opacity 150ms ease-out, transform 150ms ease-out."
  } >&2
  exit 2
fi
exit 0

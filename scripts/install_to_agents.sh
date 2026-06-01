#!/usr/bin/env sh
set -eu

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
REPO_ROOT="$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)"

SKILL_NAME="qa-checklist"
SRC_DIR="$REPO_ROOT/skill/$SKILL_NAME"
DST_DIR="$HOME/.agents/skills/$SKILL_NAME"

if [ ! -d "$SRC_DIR" ]; then
  echo "Source skill directory not found: $SRC_DIR" >&2
  exit 1
fi

mkdir -p "$HOME/.agents/skills"
rm -rf "$DST_DIR"
cp -R "$SRC_DIR" "$DST_DIR"

echo "Installed: $DST_DIR"

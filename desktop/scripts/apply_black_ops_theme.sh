#!/usr/bin/env bash
# WAQAR OS BLACK OPS theme apply helper ? USER-SCOPE ONLY
# REVIEW BEFORE RUNNING. Requires explicit user approval before execution.
# Does not modify disks/boot/SELinux/firewalld. Does not use sudo.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
echo "WAQAR OS BLACK OPS theme helper"
echo "Repo: $REPO_ROOT"
echo "This script copies user-scope KDE/Konsole theme files only."
echo "It will NOT run without explicit confirmation."
read -r -p "Type APPLY to continue: " confirm
if [[ "${confirm}" != "APPLY" ]]; then
  echo "Aborted. No changes made."
  exit 1
fi

mkdir -p "$HOME/.local/share/konsole" "$HOME/.local/share/color-schemes"
cp -v "$REPO_ROOT/desktop/konsole/BlackOps.profile" "$HOME/.local/share/konsole/"
cp -v "$REPO_ROOT/desktop/konsole/BlackOps.colorscheme" "$HOME/.local/share/konsole/"
echo "Konsole profile/colorscheme copied to user profile."
echo "Plasma color scheme/wallpaper/SDDM require manual reviewed steps (see desktop/BLACK_OPS_KDE_PLAN.md)."

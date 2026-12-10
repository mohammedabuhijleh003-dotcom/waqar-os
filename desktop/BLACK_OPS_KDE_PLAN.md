# BLACK OPS KDE Customization Plan (Safe, Reversible)

## Scope
KDE Plasma look-and-feel, colors, icons, wallpaper, Konsole, SDDM theme assets. Applied only on target Fedora KDE with user approval.

## Files to produce
- desktop/plasma/colors/BlackOps.colors
- desktop/konsole/BlackOps.profile
- desktop/wallpaper/ (asset source)
- desktop/sddm/ theme templates
- desktop/scripts/apply_black_ops_theme.sh (review-required; no auto-run)

## Safety
- No execution on host without approval.
- Script must be idempotent, user-scoped where possible, and include backup of prior KDE settings.
- No root required for user theme; SDDM/system changes require explicit approval.

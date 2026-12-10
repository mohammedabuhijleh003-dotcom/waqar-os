# Scripts (Safety Rules)

- Scripts here are **review-first**. No script is run automatically by WAQAR OS.
- Any script that can modify a host must be clearly marked and requires explicit approval before execution.
- Destructive disk/boot/encryption scripts are **prohibited** unless a separate explicit per-action approval is given after FINAL INSTALLATION APPROVAL.

Files:
- safe_local_audit.sh — READ-ONLY Fedora audit (requires explicit approval before running on host).
- edora_post_install_template.sh — TEMPLATE for post-install configuration; review/edit; do not run blindly.
- waqar_kickstart_template.ks — TEMPLATE ONLY; contains storage placeholders. **DO NOT USE** without replacing placeholders and obtaining FINAL INSTALLATION APPROVAL.

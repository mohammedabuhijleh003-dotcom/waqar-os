#!/usr/bin/env bash
# WAQAR OS post-install template (Fedora KDE) — REVIEW REQUIRED
# DOES NOT perform disk/boot/encryption operations.
# Run only after Fedora is installed and after explicit user approval for package/config changes.
set -euo pipefail

echo "This is a TEMPLATE. Review before use. It will make system changes if executed."
echo "Requires explicit approval. Press Ctrl+C to abort."
sleep 5

# Example safe-ish admin steps (review each line):
# sudo dnf upgrade --refresh -y
# sudo dnf install -y git python3 python3-pip python3-virtualenv podman libvirt qemu-kvm virt-install virt-manager
# sudo systemctl enable --now firewalld
# sudo getenforce

# WAQAR COMMAND (user-space)
# python3 -m venv ~/.local/share/waqar-os/venv
# ~/.local/share/waqar-os/venv/bin/pip install -e /path/to/waqar-os[gui]

echo "Template finished (no actions executed by default)."

#!/usr/bin/env bash
# SAFE READ-ONLY LOCAL AUDIT (Fedora target) — DO NOT RUN WITHOUT EXPLICIT APPROVAL
# This script is provided for review. It performs read-only inspection commands only.
# It does NOT modify disks, boot, packages, services, firewall, SELinux, or files.
set -euo pipefail

echo "=== WAQAR OS READ-ONLY AUDIT ==="
echo "Date: "
echo
echo "## OS"
uname -a || true
cat /etc/os-release || true
echo
echo "## CPU/RAM"
lscpu || true
free -h || true
echo
echo "## Disks (read-only)"
lsblk -o NAME,MODEL,SERIAL,SIZE,TYPE,FSTYPE,TRAN,ROTA,MOUNTPOINTS,UUID || true
echo
echo "## GPU/Network hardware"
lspci -nnk | grep -A3 -E 'VGA|3D|Network' || true
echo
echo "## Security status (read-only)"
getenforce 2>/dev/null || echo "getenforce unavailable"
systemctl is-active firewalld 2>/dev/null || echo "firewalld state unavailable"
echo
echo "## No changes made."

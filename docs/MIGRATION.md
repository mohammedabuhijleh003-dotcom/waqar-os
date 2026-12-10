# WAQAR OS Migration Guide (Fedora KDE)

## Goal
Move the WAQAR OS project from this Windows workspace to a Fedora KDE Plasma system and continue development natively.

## Package contents
The migration zip contains the full `waqar-os/` project: source, docs, division manifests, CTF/AI components, BLACK OPS assets, packaging, scripts, tests.

## Safety
- Do NOT use the project USB transfer as a bootable Fedora installer USB.
- A bootable Fedora installer may erase the USB.
- No disk/boot/partition actions are performed by this project.

## Transfer options
1. Copy `dist/waqar-os-migration-*.zip` and its `.sha256` file to a USB/folder manually.
2. On Fedora, verify checksum:
   ```bash
   sha256sum -c waqar-os-migration-*.sha256
   ```
3. Extract:
   ```bash
   unzip waqar-os-migration-*.zip -d ~/Projects
   cd ~/Projects/waqar-os
   ```

## Fedora native setup (after user approval for package installs)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[gui,dev]
python -m pytest -q
python -m command_center.app.cli status
waqar-command
```

## What must be validated on Fedora only
- PySide6 GUI runtime behavior on KDE/Wayland/X11.
- SELinux enforcing behavior and any policy denials.
- firewalld/nftables integration.
- Podman rootless and libvirt/KVM/QEMU.
- Intel Iris Xe + NVIDIA MX330 hybrid graphics and external 144Hz monitor.
- Steam/Proton/Vulkan/gaming performance.
- RPM packaging install/remove.
- SDDM/Plasma theme application.

## Do not
- Do not format/partition/encrypt disks or modify bootloader/EFI without separate explicit approval after hardware audit.
- Do not disable SELinux/Firewalld to bypass issues.

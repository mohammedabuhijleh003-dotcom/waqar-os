# VM Isolation (KVM/QEMU/libvirt)

## Policy
- Use VMs for malware analysis, untrusted samples, separate OS labs.
- No shared folders by default.
- No host device passthrough by default.
- Isolated/libvirt NAT network per risk profile; no bridged exposure unless approved.
- Store VM images on encrypted HDD data partition (planned).
- Snapshot before risky tests.

## Risk profiles
- lab-low: normal lab VM, updates allowed.
- lab-high: untrusted code, no clipboard/share, isolated network.
- malware-defensive: defensive analysis only, no internet unless required, no personal data mounts.

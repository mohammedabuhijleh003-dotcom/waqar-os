# Container Isolation (Podman)

## Policy
- Rootless Podman preferred.
- No host secret mounts by default (~/.ssh, ~/.gnupg, browser profiles, keyrings, /etc/shadow etc).
- Read-only mounts where possible.
- Explicit per-container network policy (none/slirp4netns/pasta/restricted).
- No privileged containers unless separately approved.

## Example (review only; do not run without approval)
`ash
podman run --rm -it --network=none --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,size=256m \
  -v "C:\Users\AbuHijleh\OneDrive\Documents\Default Project":/work:ro,Z \
  registry.fedoraproject.org/fedora:latest bash
`

# WAQAR OS Kickstart TEMPLATE — DO NOT USE AS-IS
# DANGER: Kickstart can partition/erase disks automatically.
# This file is intentionally incomplete and contains placeholders.
# REQUIRED BEFORE ANY USE:
# 1) Read-only hardware audit with exact disk model/serial/UUID.
# 2) Verified backups + restore test.
# 3) FINAL INSTALLATION APPROVAL REQUIRED with exact disk identities.
# 4) Replace ALL __PLACEHOLDER__ values manually after approval.
# 5) Explicit per-action approval for storage/boot/encryption changes.

# === PLACEHOLDERS (MUST BE REPLACED AFTER APPROVAL) ===
# __SSD_DEVICE__=/dev/disk/by-id/<VERIFIED-SSD-ID>
# __HDD_DEVICE__=/dev/disk/by-id/<VERIFIED-HDD-ID>
# __LUKS_PASSPHRASE_HANDLING__=prompt-or-approved-method

text
lang en_US.UTF-8
keyboard us
timezone UTC --utc

# SECURITY: do not embed real passwords/secrets in repo.
rootpw --lock
# user --name=waqar --groups=wheel --password=__REDACTED__ --iscrypted

# NETWORK/FIREWALL defaults (review on Fedora)
firewall --enabled
selinux --enforcing

# STORAGE — PLACEHOLDERS ONLY. DO NOT EXECUTE.
# clearpart --drives=__SSD_DEVICE__ --all --initlabel   # REQUIRES APPROVAL
# part /boot/efi --fstype=efi --size=1024 --ondisk=__SSD_DEVICE__
# part btrfs.01 --fstype=btrfs --grow --ondisk=__SSD_DEVICE__ --encrypted --luks-version=luks2
# btrfs / --label=waqar-ssd btrfs.01
# btrfs /home --subvol --name=@home LABEL=waqar-ssd
# btrfs /var/log --subvol --name=@var_log LABEL=waqar-ssd

%packages
@^kde-desktop-environment
@development-tools
python3
python3-pip
git
firewalld
podman
%end

%post
echo "WAQAR OS post-install placeholder. No secrets. No destructive actions beyond approved install." >> /root/waqar-install.log
%end

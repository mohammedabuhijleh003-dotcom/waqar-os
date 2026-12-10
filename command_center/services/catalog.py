from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AppEntry:
    name: str
    purpose: str
    source: str
    install_method: str
    category: str
    risk: str


APPS: list[AppEntry] = [
    AppEntry("Firefox", "Web browser", "Fedora repos / Flathub", "dnf/flatpak (approved)", "daily", "low"),
    AppEntry("Chromium", "Alternate browser profile", "Fedora/Flathub", "flatpak (approved)", "daily", "low"),
    AppEntry("LibreOffice", "Documents", "Fedora repos", "dnf (approved)", "daily", "low"),
    AppEntry("VLC", "Media playback", "Fedora/Flathub", "dnf/flatpak (approved)", "daily", "low"),
    AppEntry("Discord", "Communication", "Flathub official", "flatpak (approved)", "daily", "medium"),
    AppEntry("Steam", "Gaming platform", "RPM Fusion/Steam official package (reviewed)", "dnf/flatpak (approved)", "gaming", "medium"),
    AppEntry("MangoHud", "Gaming overlay/metrics", "Fedora repos", "dnf (approved)", "gaming", "low"),
    AppEntry("GOverlay", "MangoHud config", "Fedora/Flathub", "dnf/flatpak (approved)", "gaming", "low"),
    AppEntry("Podman Desktop", "Container management GUI", "Official", "flatpak/dnf (approved)", "dev", "medium"),
    AppEntry("Virt-Manager", "VM management", "Fedora repos", "dnf (approved)", "isolation", "medium"),
    AppEntry("VS Code / VSCodium", "Editor", "Official/VSCodium", "rpm/flatpak (approved)", "dev", "medium"),
]


def get_apps() -> list[AppEntry]:
    return list(APPS)

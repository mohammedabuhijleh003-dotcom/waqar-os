Name:           waqar-command
Version:        0.1.0
Release:        1%{?dist}
Summary:        WAQAR COMMAND control center for WAQAR OS
License:        Proprietary
URL:            https://local.waqar-os.invalid/
Source0:        waqar-os-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  python3-devel
Requires:       python3
Requires:       python3-pyyaml

%description
WAQAR COMMAND is the modular control center for WAQAR OS (CYBER WARDEN EDITION).
It runs unprivileged by default and uses verified-only status reporting.

%prep
%autosetup -n waqar-os-%{version}

%build
%pyproject_wheel

%install
%pyproject_install
install -Dm644 packaging/waqar-command.desktop %{buildroot}%{_datadir}/applications/waqar-command.desktop

%files
%license LICENSE
%doc README.md
%{python3_sitelib}/command_center*
%{python3_sitelib}/waqar_os_command_center*dist-info/
%{_bindir}/waqar-command
%{_bindir}/waqar-cli
%{_datadir}/applications/waqar-command.desktop

%changelog
* Wed May 13 2026 WAQAR <waqar@local> - 0.1.0-1
- Initial package skeleton

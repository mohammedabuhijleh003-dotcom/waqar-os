from __future__ import annotations

import json
from pathlib import Path

from PySide6 import QtCore, QtGui, QtWidgets  # type: ignore

from command_center.core.ctf import Challenge
from command_center.core.modules import get_modules
from command_center.core.policy import ActionClass, ActionRequest, evaluate
from command_center.core.registry import load_all_divisions
from command_center.integrations.fedora_readonly import probe_security
from command_center.integrations.linux_readonly import probe_hardware, probe_network, probe_storage
from command_center.services.ctf_db import CTFStore
from command_center.services.ctf_service import create_challenge_workspace, create_competition_workspace
from command_center.services.system_probe import probe_basic_environment
from command_center.services.tool_registry import scan_tools
from command_center.services.workspace_service import create_division_workspace
from command_center.services.audit_service import read_audit_events, log_action
from command_center.services.catalog import get_apps
from command_center.services.vault_service import VaultEntry, VaultIndex
from command_center.services.backup_service import BackupChecklistStore

BLACK_OPS_QSS = """
QWidget { background: #0a0c0e; color: #e7e7e2; font-family: 'Segoe UI', 'Noto Sans', sans-serif; font-size: 13px; }
#Header { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #070809, stop:0.5 #111316, stop:1 #12090a); border-bottom: 2px solid #7f1d24; }
#Title { color: #f5f5f0; font-size: 22px; font-weight: 800; letter-spacing: 3px; }
#Subtitle { color: #c44a52; font-size: 11px; font-weight: 700; letter-spacing: 4px; }
#Badge { color: #8fbf9a; font-size: 10px; font-weight: 700; letter-spacing: 2px; }
QListWidget { background: #0d1012; border: 1px solid #24282c; padding: 6px; min-width: 260px; }
QListWidget::item { padding: 10px; border-radius: 3px; margin: 1px; }
QListWidget::item:selected { background: #2a1215; color: #f5f5f0; border-left: 4px solid #b03a42; }
QTextBrowser, QTableWidget, QPlainTextEdit, QLineEdit, QComboBox { background: #121619; border: 1px solid #2a2f33; selection-background-color: #5a1a20; }
QPushButton { background: #171b1f; border: 1px solid #3a3f44; padding: 7px 12px; border-radius: 3px; font-weight: 600; }
QPushButton:hover { border-color: #b03a42; background: #1d1416; }
QHeaderView::section { background: #15191c; color: #d7d7d2; padding: 7px; border: 0px; border-bottom: 1px solid #7f1d24; font-weight: 700; }
QStatusBar { background: #070809; color: #8fbf9a; border-top: 1px solid #2a2f33; }
QLabel#section { color: #f5f5f0; font-size: 16px; font-weight: 800; letter-spacing: 1px; }
QLabel#muted { color: #9aa0a6; }
QGroupBox { border: 1px solid #31363a; margin-top: 10px; padding-top: 12px; font-weight: 700; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 6px; color: #d7d7d2; }
QTabWidget::pane { border: 1px solid #2a2f33; }
"""

STATE_COLORS = {"VERIFIED": "#3FAF6C", "UNKNOWN": "#D0A84A", "DEGRADED": "#D06A4A", "NOT_INSTALLED": "#9AA0A6", "PLANNED": "#7EA6D0"}


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("WAQAR COMMAND — CYBER WARDEN")
        self.resize(1440, 900)
        self.setStyleSheet(BLACK_OPS_QSS)
        self.repo_root = Path(__file__).resolve().parents[2]
        self.divisions = self._load_divisions()

        root = QtWidgets.QWidget()
        self.setCentralWidget(root)
        outer = QtWidgets.QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        header = QtWidgets.QFrame()
        header.setObjectName("Header")
        hl = QtWidgets.QVBoxLayout(header)
        t = QtWidgets.QLabel("WAQAR COMMAND")
        t.setObjectName("Title")
        s = QtWidgets.QLabel("CYBER WARDEN  //  BLACK OPS  //  NATIONAL CYBER OPERATIONS CONSOLE")
        s.setObjectName("Subtitle")
        b = QtWidgets.QLabel("MODE: UNPRIVILEGED  |  STATUS: VERIFIED-ONLY  |  DATA: LOCAL")
        b.setObjectName("Badge")
        hl.addWidget(t)
        hl.addWidget(s)
        hl.addWidget(b)
        outer.addWidget(header)

        body = QtWidgets.QHBoxLayout()
        body.setContentsMargins(10, 10, 10, 10)
        outer.addLayout(body)
        self.nav = QtWidgets.QListWidget()
        body.addWidget(self.nav)
        self.stack = QtWidgets.QStackedWidget()
        body.addWidget(self.stack, 1)

        self.status = QtWidgets.QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Unprivileged. No system changes. UNKNOWN = not verified. RED actions require separate explicit approval.")

        for m in get_modules():
            self.nav.addItem(m.name)
            self.stack.addWidget(ModulePage(m.key, m.name, m.description, self.repo_root, self.divisions, self.status))
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav.setCurrentRow(0)

    def _load_divisions(self):
        try:
            return load_all_divisions(self.repo_root / "divisions")
        except Exception:
            return []


class ModulePage(QtWidgets.QWidget):
    def __init__(self, key: str, name: str, desc: str, repo_root: Path, divisions, statusbar):
        super().__init__()
        self.key = key
        self.name = name
        self.desc = desc
        self.repo_root = repo_root
        self.divisions = divisions
        self.statusbar = statusbar
        self.layout = QtWidgets.QVBoxLayout(self)
        title = QtWidgets.QLabel(name)
        title.setObjectName("section")
        self.layout.addWidget(title)
        desc_label = QtWidgets.QLabel(desc)
        desc_label.setObjectName("muted")
        desc_label.setWordWrap(True)
        self.layout.addWidget(desc_label)
        self.body = QtWidgets.QVBoxLayout()
        self.layout.addLayout(self.body, 1)
        self._build()

    def _build(self):
        builders = {
            "overview": self._build_overview,
            "security": self._build_security,
            "arsenal": self._build_arsenal,
            "ctf": self._build_ctf,
            "offensive_ops": self._build_offensive_ops,
            "recon_scanning": self._build_recon_scanning,
            "defense_ops": self._build_defense_ops,
            "workspace": self._build_workspace,
            "vault": self._build_simple_vault,
            "network": self._build_network,
            "storage": self._build_storage,
            "gaming": self._build_gaming,
            "privacy": self._build_privacy,
            "apps": self._build_apps,
            "maintenance": self._build_maintenance,
            "logs": self._build_logs,
            "backup": self._build_backup,
            "policy": self._build_policy,
            "audit": self._build_audit,
            "docs": self._build_docs,
        }
        builders.get(self.key, self._build_generic)()

    def _text(self):
        t = QtWidgets.QTextBrowser()
        t.setOpenExternalLinks(False)
        self.body.addWidget(t)
        return t

    def _table(self, headers):
        t = QtWidgets.QTableWidget(0, len(headers))
        t.setHorizontalHeaderLabels(headers)
        t.horizontalHeader().setStretchLastSection(True)
        t.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        t.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.body.addWidget(t)
        return t

    def _fill_status_table(self, table, items):
        table.setRowCount(0)
        for item in items:
            r = table.rowCount()
            table.insertRow(r)
            for c, v in enumerate([item.name, item.state.value, item.detail, item.source]):
                it = QtWidgets.QTableWidgetItem(str(v))
                if c == 1:
                    it.setForeground(QtGui.QBrush(QtGui.QColor(STATE_COLORS.get(str(v), "#D0D0D0"))))
                table.setItem(r, c, it)

    def _build_overview(self):
        self.info = self._text()
        self.table = self._table(["Item", "State", "Detail", "Source"])
        btn = QtWidgets.QPushButton("Refresh read-only status")
        btn.clicked.connect(self._refresh_overview)
        self.body.addWidget(btn)
        self._refresh_overview()

    def _refresh_overview(self):
        items = probe_basic_environment()
        self._fill_status_table(self.table, items)
        self.info.setHtml(
            "<b>System Overview</b><p>Read-only local probe. No system changes performed. UNKNOWN means not verified.</p>"
            f"<p>Modules: 20 | Divisions loaded: {len(self.divisions)}</p>"
        )

    def _build_security(self):
        self.info = self._text()
        self.info.setHtml(
            "<h3>Security Center</h3><p>Verified-only security posture. No SELinux/Firewalld disabling. "
            "LUKS/Secure Boot/TPM require target Fedora audit.</p>"
        )
        self.table = self._table(["Control", "State", "Detail", "Source"])
        btn = QtWidgets.QPushButton("Refresh security probes (read-only)")
        btn.clicked.connect(self._refresh_security)
        self.body.addWidget(btn)
        self._refresh_security()

    def _refresh_security(self):
        items = [i for i in probe_basic_environment() if i.name in {"selinux", "firewalld", "luks2", "btrfs", "secure_boot", "tpm", "fedora_target"}]
        items.extend(probe_security())
        seen = {}
        for i in items:
            seen[i.name] = i
        self._fill_status_table(self.table, list(seen.values()))

    def _build_arsenal(self):
        self.info = self._text()
        self.info.setHtml("<h3>Cyber Arsenal</h3><p>Curated registry from all 16 divisions. Read-only PATH detection only. No installs performed.</p>")
        sel = QtWidgets.QHBoxLayout()
        sel.addWidget(QtWidgets.QLabel("Division drill-down:"))
        self.div_select = QtWidgets.QComboBox(); self.div_select.addItems([d.id for d in self.divisions])
        self.div_select.currentTextChanged.connect(self._show_division)
        sel.addWidget(self.div_select); sel.addStretch(1)
        self.body.addLayout(sel)
        self.div_detail = self._text()
        self.table = self._table(["Tool", "Division", "Status", "Detail"])
        btn = QtWidgets.QPushButton("Scan local PATH (read-only)")
        btn.clicked.connect(self._scan_tools)
        self.body.addWidget(btn)
        if self.divisions: self._show_division(self.divisions[0].id)

    def _show_division(self, division_id: str):
        div = next((d for d in self.divisions if d.id == division_id), None)
        if not div: return
        tools = "".join([f"<li><b>{t.name}</b> ? {t.purpose} <br/><small>source: {t.source} | license: {t.license} | install: {t.install_method} | isolation: {t.isolation} | status: {t.status}</small></li>" for t in div.tool_registry])
        ws = "".join([f"<li><code>{w}</code></li>" for w in div.workspace_template])
        docs = "".join([f"<li>{d}</li>" for d in div.docs])
        pol = div.isolation_policy
        self.div_detail.setHtml(f"<h3>{div.name}</h3><p>{div.description}</p><p><b>Risk:</b> {div.risk_level}</p>"
                                f"<p><b>Isolation policy:</b> default_network={pol.get('default_network')}, host_mounts={pol.get('host_mounts')}, secrets_mounts={pol.get('secrets_mounts')}, requires_explicit_approval_for_host_access={pol.get('requires_explicit_approval_for_host_access')}</p>"
                                f"<p><b>Workspace template</b></p><ul>{ws}</ul><p><b>Tools</b></p><ul>{tools}</ul><p><b>Docs</b></p><ul>{docs}</ul>")

    def _scan_tools(self):
        results = scan_tools(self.repo_root)
        self.table.setRowCount(0)
        found = 0
        for r in results:
            row = self.table.rowCount()
            self.table.insertRow(row)
            if r.status.value == "VERIFIED":
                found += 1
            for c, v in enumerate([r.name, r.division, r.status.value, r.detail]):
                it = QtWidgets.QTableWidgetItem(str(v))
                if c == 2:
                    it.setForeground(QtGui.QBrush(QtGui.QColor(STATE_COLORS.get(str(v), "#D0D0D0"))))
                self.table.setItem(row, c, it)
        self.statusbar.showMessage(f"Tool scan complete: {found}/{len(results)} found (read-only).", 5000)

    def _build_ctf(self):
        box = QtWidgets.QGroupBox("Local CTF workspace manager (no network/share)")
        form = QtWidgets.QFormLayout(box)
        self.ctf_root = QtWidgets.QLineEdit(str(Path.home() / "WAQAR-CTF"))
        self.ctf_name = QtWidgets.QLineEdit("Example-Competition")
        self.ctf_category = QtWidgets.QComboBox()
        self.ctf_category.addItems(["Web", "Crypto", "Forensics", "OSINT", "Pwn", "Reverse", "Misc", "Programming", "Network"])
        self.ctf_chal = QtWidgets.QLineEdit("Example-Challenge")
        self.ctf_diff = QtWidgets.QComboBox()
        self.ctf_diff.addItems(["easy", "medium", "hard", "insane", "unknown"])
        self.ctf_filter_cat = QtWidgets.QComboBox(); self.ctf_filter_cat.addItems(["(all)"] + ["Web","Crypto","Forensics","OSINT","Pwn","Reverse","Misc","Programming","Network"])
        self.ctf_filter_status = QtWidgets.QComboBox(); self.ctf_filter_status.addItems(["(all)","open","in_progress","solved","blocked","archived"])
        form.addRow("CTF root", self.ctf_root)
        form.addRow("Competition", self.ctf_name)
        form.addRow("Category", self.ctf_category)
        form.addRow("Challenge", self.ctf_chal)
        form.addRow("Difficulty", self.ctf_diff)
        row = QtWidgets.QHBoxLayout()
        b1 = QtWidgets.QPushButton("Create competition")
        b2 = QtWidgets.QPushButton("Add challenge")
        b3 = QtWidgets.QPushButton("Refresh table/stats")
        b1.clicked.connect(self._ctf_create_comp); b2.clicked.connect(self._ctf_add_chal); b3.clicked.connect(self._ctf_refresh)
        for b in (b1,b2,b3): row.addWidget(b)
        form.addRow(row)
        filter_row = QtWidgets.QHBoxLayout(); filter_row.addWidget(QtWidgets.QLabel("Filter category")); filter_row.addWidget(self.ctf_filter_cat); filter_row.addWidget(QtWidgets.QLabel("status")); filter_row.addWidget(self.ctf_filter_status)
        bfilter = QtWidgets.QPushButton("Apply filter"); bfilter.clicked.connect(self._ctf_refresh); filter_row.addWidget(bfilter)
        form.addRow(filter_row)
        self.body.addWidget(box)

        self.ctf_table = self._table(["ID","Competition","Category","Challenge","Difficulty","Status","Workspace"])
        self.ctf_table.cellClicked.connect(self._ctf_select_row)
        status_row = QtWidgets.QHBoxLayout()
        self.ctf_status = QtWidgets.QComboBox(); self.ctf_status.addItems(["open","in_progress","solved","blocked","archived"])
        bset = QtWidgets.QPushButton("Set selected status"); bset.clicked.connect(self._ctf_set_status)
        status_row.addWidget(QtWidgets.QLabel("Selected challenge status:")); status_row.addWidget(self.ctf_status); status_row.addWidget(bset); status_row.addStretch(1)
        self.body.addLayout(status_row)
        self.ctf_out = self._text()
        self.ctf_out.setPlainText("CTF actions are local-only. Flags are redacted by default and never auto-shared.")
        self._ctf_refresh()

    def _ctf_db(self, root: Path) -> CTFStore:
        return CTFStore(root / ".waqar" / "ctf.db")

    def _ctf_create_comp(self):
        root = Path(self.ctf_root.text()).expanduser()
        comp = self.ctf_name.text().strip()
        try:
            p = create_competition_workspace(root, comp)
            db = self._ctf_db(root)
            from command_center.core.ctf import Competition
            db.add_competition(Competition(name=comp))
            stats = db.stats(); db.close()
            log_action(self.repo_root, "ctf.create_competition", "ok", {"competition": comp, "path": str(p)})
            self.ctf_out.setPlainText(f"Created: {p}\nStats: {json.dumps(stats, indent=2)}")
            self._ctf_refresh()
        except Exception as e:
            log_action(self.repo_root, "ctf.create_competition", "error", {"competition": comp, "error": str(e)})
            self.ctf_out.setPlainText(f"Error: {e}")

    def _ctf_add_chal(self):
        root = Path(self.ctf_root.text()).expanduser()
        comp = self.ctf_name.text().strip(); name = self.ctf_chal.text().strip()
        try:
            create_competition_workspace(root, comp)
            chal = Challenge(competition=comp, name=name, category=self.ctf_category.currentText(), difficulty=self.ctf_diff.currentText())
            p = create_challenge_workspace(root, chal)
            chal.workspace_path = str(p)
            db = self._ctf_db(root)
            from datetime import datetime, timezone
            cid = db.add_challenge(chal, datetime.now(timezone.utc).isoformat())
            stats = db.stats(); db.close()
            log_action(self.repo_root, "ctf.add_challenge", "ok", {"competition": comp, "name": name, "category": chal.category, "id": cid})
            self.ctf_out.setPlainText(f"Created challenge #{cid}: {p}\nStats: {json.dumps(stats, indent=2)}")
            self._ctf_refresh()
        except Exception as e:
            log_action(self.repo_root, "ctf.add_challenge", "error", {"competition": comp, "name": name, "error": str(e)})
            self.ctf_out.setPlainText(f"Error: {e}")

    def _ctf_refresh(self):
        root = Path(self.ctf_root.text()).expanduser(); dbp=root/".waqar"/"ctf.db"
        if not dbp.exists():
            self.ctf_table.setRowCount(0); self.ctf_out.setPlainText("No CTF DB found at selected root yet. Create a competition first."); return
        db = CTFStore(dbp)
        cat = self.ctf_filter_cat.currentText(); status = self.ctf_filter_status.currentText()
        rows = db.list_challenges(category=None if cat=="(all)" else cat, status=None if status=="(all)" else status)
        stats = db.stats(); comps = db.list_competitions(); db.close()
        self.ctf_table.setRowCount(0)
        for ch in rows:
            r=self.ctf_table.rowCount(); self.ctf_table.insertRow(r)
            for c,v in enumerate([ch.get("id"), ch.get("competition"), ch.get("category"), ch.get("name"), ch.get("difficulty"), ch.get("status"), ch.get("workspace_path")]):
                self.ctf_table.setItem(r,c,QtWidgets.QTableWidgetItem(str(v)))
        self.ctf_out.setPlainText(json.dumps({"stats": stats, "competitions": comps, "shown": len(rows)}, indent=2, ensure_ascii=False))

    def _ctf_select_row(self, row, _col):
        item = self.ctf_table.item(row, 0)
        if not item: return
        self._selected_ctf_id = int(item.text())
        root = Path(self.ctf_root.text()).expanduser(); dbp=root/".waqar"/"ctf.db"
        if not dbp.exists(): return
        db=CTFStore(dbp); ch=db.get_challenge(self._selected_ctf_id); notes=db.list_notes(self._selected_ctf_id); db.close()
        if not ch: return
        # show details + notes; keep flags redacted
        ch_view = dict(ch); ch_view["flag_redacted"] = True
        self.ctf_out.setPlainText(json.dumps({"challenge": ch_view, "notes_count": len(notes), "notes": notes[:5]}, indent=2, ensure_ascii=False))

    def _ctf_set_status(self):
        cid = getattr(self, "_selected_ctf_id", None)
        if not cid:
            self.ctf_out.setPlainText("Select a challenge row first."); return
        root = Path(self.ctf_root.text()).expanduser(); dbp=root/".waqar"/"ctf.db"
        if not dbp.exists(): return
        status = self.ctf_status.currentText()
        db=CTFStore(dbp); db.update_status(cid, status); db.close()
        log_action(self.repo_root, "ctf.update_status", "ok", {"challenge_id": cid, "status": status})
        self._ctf_refresh()

    def _build_offensive_ops(self):
        self.info = self._text()
        self.info.setHtml("<h3>Offensive Operations / ???????? ?????</h3><p>Authorized penetration-testing workspace. <b>No automatic attacks. No unauthorized use.</b> All actions require explicit approval and legal scope.</p>")
        self._build_division_tools(["offensive", "web", "binary", "reverse", "malware_analysis", "cloud"])

    def _build_recon_scanning(self):
        self.info = self._text()
        self.info.setHtml("<h3>Recon & Scanning / ????? ?????</h3><p>General scanning and enumeration registry. <b>Read-only inventory here.</b> Scans require explicit approval and authorized targets.</p>")
        self._build_division_tools(["network", "osint", "web", "threat_intelligence"])

    def _build_defense_ops(self):
        self.info = self._text()
        self.info.setHtml("<h3>Defense Operations / ??????</h3><p>Defensive monitoring, hardening, detection, and response workflows. <b>No fake 'secure' status.</b></p>")
        self._build_division_tools(["defense", "forensics", "privacy", "threat_intelligence"]) 

    def _build_division_tools(self, division_ids):
        table = self._table(["Tool","Division","Status","Purpose","Source","Install method"])
        for d in self.divisions:
            if d.id in division_ids:
                for t in d.tool_registry:
                    r = table.rowCount(); table.insertRow(r)
                    for c,v in enumerate([t.name, d.id, t.status, t.purpose, t.source, t.install_method]):
                        table.setItem(r,c,QtWidgets.QTableWidgetItem(str(v)))

    def _build_workspace(self):
        self.info = self._text()
        self.info.setHtml("<h3>Workspace Manager</h3><p>Creates local division workspaces from manifests. No host config changes.</p>")
        box = QtWidgets.QGroupBox("Create division workspace")
        form = QtWidgets.QFormLayout(box)
        self.ws_root = QtWidgets.QLineEdit(str(Path.home() / "WAQAR-Workspaces"))
        self.ws_div = QtWidgets.QComboBox()
        self.ws_div.addItems([d.id for d in self.divisions])
        btn = QtWidgets.QPushButton("Create workspace")
        btn.clicked.connect(self._create_workspace)
        form.addRow("Base path", self.ws_root)
        form.addRow("Division", self.ws_div)
        form.addRow(btn)
        self.body.addWidget(box)
        self.ws_out = self._text()

    def _create_workspace(self):
        try:
            p = create_division_workspace(Path(self.ws_root.text()).expanduser(), self.ws_div.currentText(), self.repo_root)
            self.ws_out.setPlainText(f"Created: {p}")
        except Exception as e:
            self.ws_out.setPlainText(f"Error: {e}")

    def _build_simple_vault(self):
        self.info = self._text(); self.info.setHtml("<h3>Encrypted Vault</h3><p>Metadata/index only. <b>No secrets/keys/passwords stored.</b> Mount/unlock actions require target Fedora + explicit approval.</p>")
        box = QtWidgets.QGroupBox("Vault index entry (local metadata)"); form = QtWidgets.QFormLayout(box)
        self.v_name = QtWidgets.QLineEdit(); self.v_path = QtWidgets.QLineEdit(str(Path.home()/"WAQAR-Vault")); self.v_purpose = QtWidgets.QLineEdit("CTF/Research data")
        self.v_enc = QtWidgets.QComboBox(); self.v_enc.addItems(["unknown","planned","yes","no"])
        form.addRow("Name", self.v_name); form.addRow("Path", self.v_path); form.addRow("Purpose", self.v_purpose); form.addRow("Encrypted", self.v_enc)
        row = QtWidgets.QHBoxLayout(); badd=QtWidgets.QPushButton("Add/Update"); bdel=QtWidgets.QPushButton("Remove selected"); bref=QtWidgets.QPushButton("Refresh")
        badd.clicked.connect(self._vault_add); bdel.clicked.connect(self._vault_remove); bref.clicked.connect(self._vault_refresh)
        for b in (badd,bdel,bref): row.addWidget(b)
        form.addRow(row); self.body.addWidget(box)
        self.vault_table = self._table(["Name","Path","Purpose","Encrypted","Notes"])
        self._vault_refresh()

    def _vault_store(self): return VaultIndex(self.repo_root/".waqar"/"vault-index.json")
    def _vault_refresh(self):
        items = self._vault_store().list(); self.vault_table.setRowCount(0)
        for it in items:
            r=self.vault_table.rowCount(); self.vault_table.insertRow(r)
            for c,v in enumerate([it.get("name",""),it.get("path",""),it.get("purpose",""),it.get("encrypted",""),it.get("notes","")]):
                self.vault_table.setItem(r,c,QtWidgets.QTableWidgetItem(str(v)))
    def _vault_add(self):
        entry = VaultEntry(name=self.v_name.text().strip() or "vault", path=self.v_path.text().strip(), purpose=self.v_purpose.text().strip(), encrypted=self.v_enc.currentText())
        self._vault_store().add(entry); log_action(self.repo_root, "vault.index_add", "ok", {"name": entry.name, "path": entry.path, "encrypted": entry.encrypted})
        self._vault_refresh()
    def _vault_remove(self):
        row = self.vault_table.currentRow()
        if row < 0: return
        name = self.vault_table.item(row,0).text(); path = self.vault_table.item(row,1).text()
        self._vault_store().remove(name, path); log_action(self.repo_root, "vault.index_remove", "ok", {"name": name, "path": path}); self._vault_refresh()

    def _build_network(self):
        self.info = self._text()
        self.info.setHtml("<h3>Network Status</h3><p>Read-only probes. No firewall/network config changes.</p>")
        self.table = self._table(["Item", "State", "Detail", "Source"])
        btn = QtWidgets.QPushButton("Refresh (read-only)")
        btn.clicked.connect(lambda: self._fill_status_table(self.table, probe_network()))
        self.body.addWidget(btn)
        self._fill_status_table(self.table, probe_network())



    def _build_storage(self):
        self.info = self._text()
        self.info.setHtml("<h3>Storage Monitor</h3><p>Read-only usage/mount visibility only. <b>No partitioning, formatting, encryption, or boot changes.</b></p>")
        self.table = self._table(["Item", "State", "Detail", "Source"])
        btn = QtWidgets.QPushButton("Refresh (read-only)")
        btn.clicked.connect(lambda: self._fill_status_table(self.table, probe_storage()))
        self.body.addWidget(btn)
        self._fill_status_table(self.table, probe_storage())

    def _build_gaming(self):
        self._simple("Gaming Center", "Steam/Proton/Vulkan/MangoHud compatibility planning for Dell Vostro 3500 (Intel Iris Xe + NVIDIA MX330). No driver installs performed. Intel default; NVIDIA offload only after verified setup. 27\" 144Hz external monitor support to be validated on Fedora.")

    def _build_privacy(self):
        self._simple("Privacy Center", "Local-first defaults, minimal telemetry, DNS/browser isolation guidance, metadata hygiene. No external sharing without explicit approval. No hidden telemetry.")

    def _build_apps(self):
        self.info = self._text()
        self.info.setHtml("<h3>Application Manager</h3><p>Curated catalog. <b>No automatic installs.</b> Every install/remove is YELLOW and requires explicit approval.</p>")
        table = self._table(["App","Category","Purpose","Source","Install method","Risk"])
        for a in get_apps():
            r=table.rowCount(); table.insertRow(r)
            for c,v in enumerate([a.name,a.category,a.purpose,a.source,a.install_method,a.risk]):
                table.setItem(r,c,QtWidgets.QTableWidgetItem(str(v)))

    def _build_maintenance(self):
        t = self._text()
        t.setHtml("<h3>System Maintenance</h3><p>Update/cleanup actions are <b>YELLOW</b> (explicit approval required). No automatic system changes.</p>")
        checks = ["dnf upgrade --refresh (requires approval)", "flatpak update (requires approval)", "journal vacuum (requires approval)", "rpm-ostree status (read-only)"]
        t.append("<ul>" + "".join([f"<li>{c}</li>" for c in checks]) + "</ul>")

    def _build_logs(self):
        self._simple("Logs and Diagnostics", "WAQAR COMMAND local audit/app logs (JSONL) will appear here. System journal integration is read-only on Fedora target. No secrets logged.")

    def _build_backup(self):
        self.info = self._text(); self.info.setHtml("<h3>Backup and Recovery</h3><p>Checklist/status tracker only. <b>No backup overwrite/delete. No disk encryption/decryption actions.</b></p>")
        self.backup_table = self._table(["ID","Item","Status","Note"])
        row = QtWidgets.QHBoxLayout()
        self.backup_status = QtWidgets.QComboBox(); self.backup_status.addItems(["pending","in_progress","done","blocked"])
        self.backup_note = QtWidgets.QLineEdit(); self.backup_note.setPlaceholderText("note (optional)")
        bset = QtWidgets.QPushButton("Update selected"); bset.clicked.connect(self._backup_update)
        bref = QtWidgets.QPushButton("Refresh"); bref.clicked.connect(self._backup_refresh)
        row.addWidget(QtWidgets.QLabel("Status")); row.addWidget(self.backup_status); row.addWidget(self.backup_note); row.addWidget(bset); row.addWidget(bref)
        self.body.addLayout(row)
        self.backup_summary = self._text(); self._backup_refresh()

    def _backup_store(self): return BackupChecklistStore(self.repo_root/".waqar"/"backup-checklist.json")
    def _backup_refresh(self):
        store=self._backup_store(); data=store.load(); self.backup_table.setRowCount(0)
        for item in data.get("items",[]):
            r=self.backup_table.rowCount(); self.backup_table.insertRow(r)
            for c,v in enumerate([item.get("id"), item.get("label"), item.get("status"), item.get("note","")]):
                self.backup_table.setItem(r,c,QtWidgets.QTableWidgetItem(str(v)))
        self.backup_summary.setPlainText(json.dumps(store.summary(), indent=2))
    def _backup_update(self):
        row=self.backup_table.currentRow()
        if row < 0: return
        item_id = self.backup_table.item(row,0).text()
        status = self.backup_status.currentText(); note=self.backup_note.text().strip()
        ok = self._backup_store().set_status(item_id, status, note)
        if ok: log_action(self.repo_root, "backup.checklist_update", "ok", {"id": item_id, "status": status})
        self._backup_refresh()

    def _build_policy(self):
        t = self._text()
        t.setHtml(
            "<h3>Policy Manager</h3>"
            "<p><b>GREEN</b>: safe local/reversible actions inside approved workspace.</p>"
            "<p><b>YELLOW</b>: explicit approval required (host installs/config/network/privileged/external data transmission).</p>"
            "<p><b>RED</b>: separate explicit approval per action; never automatic. Includes disk format/partition/encrypt/decrypt, bootloader/EFI changes, Windows deletion, destructive commands, keyslot/header changes.</p>"
        )
        demo = [
            ActionRequest("read-status", "Read local status", ActionClass.GREEN),
            ActionRequest("install-tool", "Install package on host", ActionClass.YELLOW, affects_host=True),
            ActionRequest("format-disk", "Format disk", ActionClass.RED, affects_disk=True, reversible=False),
        ]
        table = self._table(["Action", "Class", "Decision", "Reason"])
        for a in demo:
            d = evaluate(a)
            r = table.rowCount()
            table.insertRow(r)
            for c, v in enumerate([a.description, a.action_class.value, d.decision.value, d.reason]):
                table.setItem(r, c, QtWidgets.QTableWidgetItem(str(v)))

    def _build_audit(self):
        self.info = self._text()
        self.info.setHtml("<h3>Audit Center</h3><p>Local JSONL audit trail. No secrets logged. Path: <code>.waqar/audit.jsonl</code></p>")
        self.audit_table = self._table(["Timestamp","Type","Action","Result","Detail"])
        btn = QtWidgets.QPushButton("Refresh audit log"); btn.clicked.connect(self._refresh_audit); self.body.addWidget(btn)
        self._refresh_audit()

    def _refresh_audit(self):
        events = read_audit_events(self.repo_root)
        self.audit_table.setRowCount(0)
        for ev in reversed(events[-200:]):
            r=self.audit_table.rowCount(); self.audit_table.insertRow(r)
            detail = json.dumps(ev.get("detail",{}), ensure_ascii=False)[:200]
            for c,v in enumerate([ev.get("timestamp",""), ev.get("event_type",""), ev.get("action",""), ev.get("result",""), detail]):
                self.audit_table.setItem(r,c,QtWidgets.QTableWidgetItem(str(v)))

    def _build_integrations(self):
        self._simple("Integration Hub", "Read-only integration status. No services started/installed/modified.")

    def _build_docs(self):
        docs = sorted((self.repo_root / "docs").glob("*.md"))
        box = QtWidgets.QGroupBox("Documentation viewer")
        layout = QtWidgets.QVBoxLayout(box)
        self.docs_select = QtWidgets.QComboBox(); self.docs_select.addItems([d.name for d in docs])
        self.docs_select.currentTextChanged.connect(self._load_doc)
        layout.addWidget(self.docs_select)
        self.doc_view = QtWidgets.QPlainTextEdit(); self.doc_view.setReadOnly(True)
        layout.addWidget(self.doc_view)
        self.body.addWidget(box)
        if docs:
            self._load_doc(docs[0].name)

    def _load_doc(self, name: str):
        p = self.repo_root / "docs" / name
        if not p.exists() or p.parent != (self.repo_root / "docs"):
            self.doc_view.setPlainText("Document not found.")
            return
        try:
            self.doc_view.setPlainText(p.read_text(encoding="utf-8", errors="ignore"))
        except Exception as e:
            self.doc_view.setPlainText(f"Error reading document: {e}")

from __future__ import annotations

import sys


def main() -> int:
    """Launch WAQAR COMMAND GUI if PySide6 is available, else safe fallback."""
    try:
        from PySide6 import QtWidgets  # type: ignore
    except Exception as e:
        print("WAQAR COMMAND GUI unavailable: PySide6 is not installed.")
        print(f"Detail: {e}")
        print("Safe fallback: run python -m command_center.app.cli status")
        print("No system changes were made.")
        return 0

    from command_center.ui.main_window import MainWindow

    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("WAQAR COMMAND")
    app.setOrganizationName("WAQAR OS")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())

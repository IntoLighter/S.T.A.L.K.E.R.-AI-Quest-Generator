from PySide6.QtCore import QFile, QIODevice

import app.resources.rc_main  # noqa: F401


def read_resource(path: str) -> str:
    file = QFile(path)

    if not file.open(QIODevice.OpenModeFlag.ReadOnly | QIODevice.OpenModeFlag.Text):
        msg = f"Failed to open resource: {path}"
        raise RuntimeError(msg)

    try:
        return bytes(file.readAll().data()).decode("utf-8")
    finally:
        file.close()

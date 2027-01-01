from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLayout,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.config.constants.main import constants_config
from app.ui.dialog import CloseOnlyDialog
from app.ui.windows.main.banner import WorkspaceBanner
from app.utils.translation import ui


def project_link(title: str, url: str) -> QLabel:
    link = QLabel(f'<a href="{url}">{title}</a>')
    link.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
    link.setOpenExternalLinks(True)
    link.setToolTip(url)
    return link


class AboutDialog(CloseOnlyDialog):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent, size=None)
        self.setWindowTitle(ui("About"))
        app = constants_config.app

        layout = QVBoxLayout(self)
        layout.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(16)

        banner = WorkspaceBanner()
        banner.setMinimumWidth(490)
        banner.setFixedHeight(116)
        layout.addWidget(banner)

        details = QHBoxLayout()
        version = QLabel(ui("Version {version}").format(version=app.version))
        version.setObjectName("aboutVersion")
        details.addWidget(version)
        details.addStretch()
        details.addWidget(QLabel("© 2026 Intolighter"))
        details.addSpacing(10)
        details.addWidget(
            project_link(ui("MIT License"), f"{app.repository}/blob/HEAD/LICENSE")
        )
        layout.addLayout(details)

        description = QLabel(
            ui(
                "Describe a quest for your S.T.A.L.K.E.R. mod. The generator uses AI "
                "to develop the story, write dialogue and create an icon. It also "
                "prepares XML files for your mod."
            )
        )
        description.setWordWrap(True)
        layout.addWidget(description)

        links = QHBoxLayout()
        links.setSpacing(20)
        links.addWidget(project_link("GitHub", app.repository))
        links.addWidget(
            project_link(
                ui("Report a bug"), f"{app.repository}/issues/new?template=bug.yaml"
            )
        )
        links.addStretch()
        layout.addLayout(links)

        actions = QHBoxLayout()
        support = QPushButton(ui("Support the project"))
        support.setObjectName("primaryDialogAction")
        support.setAutoDefault(False)
        support.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(app.support)))
        actions.addWidget(support)
        actions.addStretch()
        self.add_close_button(actions)
        layout.addLayout(actions)

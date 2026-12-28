from pathlib import Path

from PySide6.QtCore import Qt, QUrl, Slot
from PySide6.QtGui import QAction, QCloseEvent, QDesktopServices, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QSystemTrayIcon,
)

from app.config.constants.main import constants_config
from app.config.preferences.main import PreferencesConfig
from app.config.preferences.repository import PreferencesRepository
from app.config.prompt_templates.repository import PromptTemplateRepository
from app.ui.tray import Tray
from app.ui.utils.retranslate import RetranslateMixin
from app.ui.windows.configurator.main import ConfiguratorDialog
from app.ui.windows.main.widget import MainWidget
from app.ui.windows.preferences.main import PreferencesDialog
from app.utils.translation import ui


class MainWindow(RetranslateMixin, QMainWindow):
    def __init__(
        self,
        preferences_config: PreferencesConfig,
        preferences_repository: PreferencesRepository,
        prompt_template_repository: PromptTemplateRepository,
    ) -> None:
        super().__init__()
        self.resize(*constants_config.ui.window_size)
        self.setWindowTitle(constants_config.app.name)
        self.preferences_config = preferences_config
        self.preferences_repository = preferences_repository
        self.prompt_template_repository = prompt_template_repository
        self.close_requested = False

        self.tray = Tray()
        self.tray.open_requested.connect(self.open)
        self.tray.quit_requested.connect(self.quit)
        self.tray.messageClicked.connect(self.on_tray_message_clicked)
        self.tray_message_quest_path: Path | None = None

        self.main_widget = MainWidget(
            self.preferences_config, self.prompt_template_repository
        )
        self.main_widget.status_update_signal.connect(self.show_status)
        self.main_widget.generation_started.connect(self.on_generation_started)
        self.main_widget.generation_completed.connect(self.on_generation_completed)
        self.setCentralWidget(self.main_widget)

        self.status_label = QLabel()
        self.status_label.setContentsMargins(20, 0, 0, 0)
        self.statusBar().setMinimumHeight(26)
        self.statusBar().addWidget(self.status_label)

        version_label = QLabel(f"v{constants_config.app.version}")
        version_label.setObjectName("statusVersion")
        self.statusBar().addPermanentWidget(version_label)

        self.set_menubar()
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.file_menu.setTitle(ui("File"))
        self.configurator_action.setText(ui("Configurator"))
        self.settings_action.setText(ui("Settings"))
        self.help_menu.setTitle(ui("Help"))
        self.about_action.setText(ui("About"))
        self.tray.retranslate_ui()
        if not self.main_widget.is_generating:
            self.set_parameters_unspecified_restrictions()

    def set_menubar(self) -> None:
        menubar = self.menuBar()

        self.file_menu = menubar.addMenu("")
        self.configurator_action = self.get_configurator()
        self.file_menu.addAction(self.configurator_action)
        self.settings_action = self.get_settings()
        self.file_menu.addAction(self.settings_action)

        self.help_menu = menubar.addMenu("")
        self.about_action = self.get_about()
        self.help_menu.addAction(self.about_action)

    def get_configurator(self) -> QAction:
        action = QAction(self)
        action.setShortcuts(
            (QKeySequence("Ctrl+Shift+G"), QKeySequence("Ctrl+Shift+п"))
        )
        action.triggered.connect(self.show_configurator)
        return action

    @Slot()
    def show_configurator(self) -> None:
        dialog = ConfiguratorDialog(
            parent=self,
            preferences_config=self.preferences_config,
            prompt_template_repository=self.prompt_template_repository,
        )
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return

            parameters = dialog.parameters
        finally:
            dialog.deleteLater()

        self.main_widget.prompt_editor.prompt = parameters.prompt
        self.main_widget.generate_quest_configurator(parameters)

    def get_settings(self) -> QAction:
        action = QAction(self)
        action.setMenuRole(QAction.MenuRole.PreferencesRole)
        action.setShortcuts((QKeySequence("Ctrl+,"), QKeySequence("Ctrl+б")))
        action.triggered.connect(self.open_settings)
        return action

    @Slot()
    def open_settings(self) -> None:
        dialog = PreferencesDialog(
            parent=self,
            preferences_config=self.preferences_config,
            preferences_repository=self.preferences_repository,
        )
        result = dialog.exec()
        dialog.deleteLater()

        if result == QDialog.DialogCode.Accepted:
            self.set_parameters_unspecified_restrictions()

    @Slot()
    def on_generation_started(self) -> None:
        self.configurator_action.setEnabled(False)

    @Slot(object)
    def on_generation_completed(self, quest_path: Path | None) -> None:
        if self.close_requested:
            QApplication.quit()
            return

        self.configurator_action.setEnabled(True)
        self.tray_message_quest_path = quest_path
        if self.preferences_config.general.show_notifications:
            self.show_generation_complete_tray_message()
        self.set_parameters_unspecified_restrictions()

    @Slot()
    def on_tray_message_clicked(self) -> None:
        if self.tray_message_quest_path is None:
            return

        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.tray_message_quest_path)))

    def show_generation_complete_tray_message(self) -> None:
        if self.tray_message_quest_path is None:
            message = ui("Quest generation finished")
        else:
            message = ui("Quest generation finished. Click to open the folder")

        self.tray.showMessage(
            constants_config.app.name,
            message,
            QSystemTrayIcon.MessageIcon.Information,
            constants_config.ui.quest_generated_tray_message_msecs,
        )

    def set_parameters_unspecified_restrictions(self) -> None:
        if not self.preferences_config.model.selected_text_model:
            self.show_status(ui("Text model is not set"))
        elif not self.preferences_config.general.save_path:
            self.show_status(ui("Save path is not set"))
        else:
            self.show_status(ui("Ready to generate"))

    @Slot(str)
    def show_status(self, status: str) -> None:
        self.status_label.setText(status)

    def get_about(self) -> QAction:
        about_action = QAction(self)
        about_action.triggered.connect(self.show_about)
        return about_action

    @Slot()
    def show_about(self) -> None:
        repo = constants_config.app.repository
        version = ui("Version")
        repository = ui("Repository")

        QMessageBox.about(
            self,
            ui("About"),
            f"""
<h3>{constants_config.app.name}</h3>
<p>{version} {constants_config.app.version}</p>
<p>{repository}: <a href="{repo}">{repo}</a></p>
            """,
        )

    @Slot()
    def open(self) -> None:
        self.show()
        self.setWindowState(self.windowState() & ~Qt.WindowState.WindowMinimized)
        self.raise_()
        self.activateWindow()

    @Slot()
    def quit(self) -> None:
        if self.close_requested:
            return

        self.close_requested = True
        if self.main_widget.is_generating:
            self.statusBar().showMessage(
                ui("Waiting for generation to stop before quitting…")
            )
            self.main_widget.stop_generate()
        else:
            QApplication.quit()

    def closeEvent(self, event: QCloseEvent) -> None:
        if not (self.close_requested or __debug__):
            self.hide()
            event.ignore()
        elif self.main_widget.is_generating:
            event.ignore()
            self.quit()
        else:
            event.accept()

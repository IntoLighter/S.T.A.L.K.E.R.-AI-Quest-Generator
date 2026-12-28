import pathlib

from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from app.config.preferences.sections.general import GeneralConfig
from app.config.preferences.sections.types import InterfaceTheme, Language
from app.ui.utils.layout import add_checkbox_row
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.utils.translation import ui

LANGUAGE_NAMES = {
    Language.EN: "English",
    Language.RU: "Русский",
}


class GeneralTab(PreferencesTab):
    def __init__(self, general_config: GeneralConfig) -> None:
        super().__init__()
        self.general_config = general_config

        self.main_layout = QVBoxLayout(self)

        self.add_theme_editor()
        self.add_language_editor()
        self.add_notifications_editor()
        self.add_save_path_editor()

        self.main_layout.addStretch()

    def add_theme_editor(self) -> None:
        group = QGroupBox(ui("Interface"))
        group_layout = QVBoxLayout(group)

        self.interface_theme_editor = self.add_choice_row(
            group_layout,
            ui("Theme"),
            {InterfaceTheme.DARK: ui("Dark"), InterfaceTheme.LIGHT: ui("Light")},
            self.general_config.interface_theme,
        )

        self.main_layout.addWidget(group)

    def add_language_editor(self) -> None:
        group = QGroupBox(ui("Language"))
        group_layout = QVBoxLayout(group)

        self.interface_language_editor = self.add_choice_row(
            group_layout,
            ui("Interface"),
            LANGUAGE_NAMES,
            self.general_config.interface_language,
        )
        self.generation_language_editor = self.add_choice_row(
            group_layout,
            ui("Generation"),
            LANGUAGE_NAMES,
            self.general_config.generation_language,
        )

        self.main_layout.addWidget(group)

    @staticmethod
    def add_choice_row[T](
        layout: QBoxLayout, text: str, choices: dict[T, str], current: T
    ) -> QComboBox:
        row = QHBoxLayout()
        layout.addLayout(row)
        label = QLabel(text)
        row.addWidget(label)

        editor = QComboBox()
        for value, name in choices.items():
            editor.addItem(name, value)
        editor.setCurrentIndex(editor.findData(current))
        row.addWidget(editor)
        row.addStretch()

        return editor

    def add_notifications_editor(self) -> None:
        group = QGroupBox(ui("Notifications"))
        group_layout = QVBoxLayout(group)

        self.show_notifications_editor = add_checkbox_row(
            group_layout,
            ui("Show notifications"),
            checked=self.general_config.show_notifications,
        )

        self.main_layout.addWidget(group)

    def add_save_path_editor(self) -> None:
        row = QHBoxLayout()
        self.main_layout.addLayout(row)

        label = QLabel(ui("Save path"))
        row.addWidget(label)

        self.save_path_editor = QLineEdit()
        self.save_path_editor.setReadOnly(True)

        if self.general_config.save_path:
            self.save_path_editor.setText(str(self.general_config.save_path))

        row.addWidget(self.save_path_editor, stretch=1)

        browse_btn = QPushButton(ui("Browse..."))
        browse_btn.clicked.connect(self.select_save_path)
        row.addWidget(browse_btn)

        reset_button = QPushButton(ui("Reset"))
        reset_button.clicked.connect(self.reset_save_path)
        row.addWidget(reset_button)

    @Slot()
    def reset_save_path(self) -> None:
        self.save_path_editor.setText("")

    @Slot()
    def select_save_path(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            ui("Select folder"),
            str(pathlib.Path.home()),
            QFileDialog.Option.ShowDirsOnly,
        )
        if folder:
            self.save_path_editor.setText(folder)

    def save(self) -> None:
        self.general_config.interface_theme = InterfaceTheme(
            self.interface_theme_editor.currentData()
        )
        self.general_config.interface_language = Language(
            self.interface_language_editor.currentData()
        )
        self.general_config.generation_language = Language(
            self.generation_language_editor.currentData()
        )

        self.general_config.show_notifications = (
            self.show_notifications_editor.isChecked()
        )

        save_path_str = self.save_path_editor.text()
        save_path = pathlib.Path(save_path_str) if save_path_str else None
        self.general_config.save_path = save_path

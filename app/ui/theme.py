from string import Template

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

from app.config.preferences.sections.types import InterfaceTheme

# Each color pair contains the dark and light values, in that order.
THEME_COLORS = {
    "chrome": ("#171a17", "#fffefa"),
    "chrome_border": ("#30352d", "#d9d8cd"),
    "menu_selection": ("#373429", "#f7e8d0"),
    "accent_text": ("#ffd58a", "#704215"),
    "menu": ("#22261f", "#fffefa"),
    "menu_border": ("#3c4437", "#d0cec1"),
    "disabled_text": ("#8c9387", "#6f7369"),
    "separator": ("#353c31", "#dcdad0"),
    "status_text": ("#b6bdad", "#555d50"),
    "muted_text": ("#a1a99a", "#62695c"),
    "panel": ("#1c201b", "#ffffff"),
    "panel_border": ("#343b31", "#d8d9cf"),
    "text": ("#edece2", "#252920"),
    "button": ("#292f26", "#f4f3ec"),
    "button_border": ("#414a3b", "#c7c9bd"),
    "button_hover": ("#343b30", "#eae9df"),
    "button_hover_border": ("#68735e", "#8d9583"),
    "button_pressed": ("#1c211a", "#dedfd4"),
    "focus": ("#e3b266", "#9a5c18"),
    "disabled_button": ("#232720", "#efeee8"),
    "primary": ("#e9b86d", "#e9b86d"),
    "primary_text": ("#201a10", "#201a10"),
    "primary_hover": ("#ffd28b", "#f1c57f"),
    "primary_pressed": ("#cd9950", "#dba657"),
    "primary_focus": ("#fff3d0", "#734611"),
    "stop_button": ("#452b25", "#f6e1d9"),
    "stop_border": ("#ac6552", "#bb7462"),
    "stop_text": ("#ffcebd", "#7d2f21"),
    "stop_hover": ("#5a332b", "#f2d4c9"),
    "stop_pressed": ("#35221e", "#eac0b4"),
    "disabled_primary": ("#2a2d25", "#eeece4"),
    "disabled_primary_border": ("#41483b", "#d4d2c7"),
    "input": ("#141713", "#fffefa"),
    "input_border": ("#353d31", "#d7d9ce"),
    "input_focus": ("#be9559", "#a46a26"),
    "group_title": ("#e9b86d", "#734717"),
    "tab": ("#191d18", "#f4f3ed"),
    "tab_text": ("#c1c6b8", "#535c4e"),
    "tab_selected": ("#2b2c22", "#fff0d6"),
    "tab_accent": ("#e9b86d", "#a96921"),
    "window": ("#151814", "#f6f5f0"),
    "tooltip": ("#262a22", "#fff8eb"),
}

STYLESHEET = Template("""
QMenuBar, QStatusBar {
    background: $chrome;
}
QMenuBar {
    padding: 3px 14px;
    border-bottom: 1px solid $chrome_border;
}
QMenuBar::item {
    padding: 5px 10px;
    border-radius: 4px;
}
QMenuBar::item:selected, QMenu::item:selected {
    background: $menu_selection;
    color: $accent_text;
}
QMenu {
    background: $menu;
    border: 1px solid $menu_border;
    padding: 4px;
}
QMenu::item {
    padding: 6px 24px;
}
QMenu::item:disabled {
    color: $disabled_text;
}
QMenu::separator {
    height: 1px;
    margin: 4px 7px;
    background: $separator;
}
QStatusBar {
    border-top: 1px solid $chrome_border;
    padding: 3px 18px;
    color: $status_text;
}
QStatusBar::item {
    border: none;
}
QLabel#statusVersion {
    color: $muted_text;
}

QFrame#questBrief, QFrame#questResults {
    background: $panel;
    border: 1px solid $panel_border;
    border-radius: 10px;
}
QLabel#bannerTitle {
    color: #f3ead4;
    font-size: 38px;
    font-weight: 800;
}
QLabel#bannerSubtitle {
    color: #e9b86d;
    font-size: 15px;
    font-weight: 600;
}
QLabel#promptLabel, QLabel#resultsHeading, QLabel#aboutVersion {
    font-size: 16px;
    font-weight: 600;
}

QPushButton, QToolButton {
    color: $text;
    background: $button;
    border: 1px solid $button_border;
    border-radius: 5px;
    padding: 6px 12px;
    min-height: 18px;
}
QPushButton:hover, QToolButton:hover {
    background: $button_hover;
    border-color: $button_hover_border;
}
QPushButton:pressed, QToolButton:pressed {
    background: $button_pressed;
}
QPushButton:focus, QToolButton:focus, QPushButton:default {
    border-color: $focus;
}
QPushButton:disabled, QToolButton:disabled {
    color: $disabled_text;
    background: $disabled_button;
    border-color: $separator;
}
QPushButton#generateQuest, QPushButton#primaryDialogAction {
    background: $primary;
    border-color: $primary;
    color: $primary_text;
    font-weight: 700;
}
QPushButton#generateQuest {
    min-height: 30px;
}
QPushButton#primaryDialogAction {
    min-width: 90px;
}
QPushButton#generateQuest:hover, QPushButton#primaryDialogAction:hover {
    background: $primary_hover;
}
QPushButton#generateQuest:pressed, QPushButton#primaryDialogAction:pressed {
    background: $primary_pressed;
}
QPushButton#generateQuest:focus, QPushButton#primaryDialogAction:focus {
    border-color: $primary_focus;
}
QPushButton#generateQuest[running="true"] {
    background: $stop_button;
    border-color: $stop_border;
    color: $stop_text;
}
QPushButton#generateQuest[running="true"]:hover {
    background: $stop_hover;
}
QPushButton#generateQuest[running="true"]:pressed {
    background: $stop_pressed;
}
QPushButton#generateQuest[running="true"]:focus {
    border-color: $stop_text;
}
QPushButton#generateQuest:disabled, QPushButton#primaryDialogAction:disabled {
    background: $disabled_primary;
    border-color: $disabled_primary_border;
    color: $muted_text;
}

QCheckBox, QRadioButton {
    spacing: 7px;
}

QLineEdit, QPlainTextEdit, QTextEdit, QListWidget, QLabel#imagePreview {
    background: $input;
    border: 1px solid $input_border;
    border-radius: 5px;
    padding: 7px;
}
QPlainTextEdit, QTextEdit {
    padding-bottom: 0;
}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QListWidget:focus {
    border-color: $input_focus;
}
QScrollArea {
    border: none;
}
QGroupBox {
    border: 1px solid $input_border;
    border-radius: 6px;
    margin-top: 10px;
    padding: 8px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
    color: $group_title;
}

QTabWidget::pane {
    border: 1px solid $input_border;
    border-radius: 5px;
}
QTabWidget#resultTabs::pane {
    border: none;
}
QTabBar::tab {
    background: $tab;
    color: $tab_text;
    border: 1px solid $input_border;
    border-bottom: 2px solid $input_border;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    padding: 8px 14px;
}
QTabBar::tab:hover {
    background: $button;
}
QTabBar::tab:selected {
    background: $tab_selected;
    border-bottom-color: $tab_accent;
    color: $accent_text;
}
QTabBar::tab:focus {
    border-top-color: $tab_accent;
}
QTabBar > QToolButton {
    padding: 0;
}
""")


def apply_theme(theme: InterfaceTheme) -> None:
    app = QApplication.instance()
    if not isinstance(app, QApplication):
        msg = "An active QApplication is required"
        raise TypeError(msg)

    is_light = theme is InterfaceTheme.LIGHT
    app.styleHints().setColorScheme(
        Qt.ColorScheme.Light if is_light else Qt.ColorScheme.Dark
    )
    colors = {name: pair[int(is_light)] for name, pair in THEME_COLORS.items()}

    palette = app.style().standardPalette()
    roles = {
        QPalette.ColorRole.Window: "window",
        QPalette.ColorRole.WindowText: "text",
        QPalette.ColorRole.Base: "input",
        QPalette.ColorRole.AlternateBase: "button",
        QPalette.ColorRole.Text: "text",
        QPalette.ColorRole.Button: "button",
        QPalette.ColorRole.ButtonText: "text",
        QPalette.ColorRole.PlaceholderText: "muted_text",
        QPalette.ColorRole.Highlight: "primary",
        QPalette.ColorRole.HighlightedText: "primary_text",
        QPalette.ColorRole.Link: "accent_text",
        QPalette.ColorRole.ToolTipBase: "tooltip",
        QPalette.ColorRole.ToolTipText: "text",
    }
    for role, name in roles.items():
        palette.setColor(role, QColor(colors[name]))

    for role in (
        QPalette.ColorRole.Text,
        QPalette.ColorRole.WindowText,
        QPalette.ColorRole.ButtonText,
    ):
        palette.setColor(
            QPalette.ColorGroup.Disabled, role, QColor(colors["disabled_text"])
        )

    app.setPalette(palette)
    app.setStyleSheet(STYLESHEET.substitute(colors))

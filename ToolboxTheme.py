"""Shared palette for the gallery and the existing Qt tool pages."""

from PyQt5.QtGui import QColor, QFont, QFontDatabase, QPalette


NAVY = '#263c60'


def apply_workbench_theme(app, theme_color=None):
    accent = QColor(theme_color or NAVY)
    if not accent.isValid() or accent.name() == '#ffff00':
        accent = QColor(NAVY)
    while accent.lightness() > 112:
        accent = accent.darker(108)
    app.setStyle('Fusion')
    for family in ('Microsoft YaHei UI', 'Microsoft YaHei', 'Segoe UI'):
        if family in QFontDatabase().families():
            app.setFont(QFont(family, 10))
            break
    palette = app.palette()
    for role, color in (
        (QPalette.Window, '#f1f4f9'), (QPalette.WindowText, NAVY),
        (QPalette.Text, NAVY), (QPalette.ButtonText, NAVY),
        (QPalette.Base, '#ffffff'), (QPalette.AlternateBase, '#f5f8fc'),
        (QPalette.Button, '#eef4fb'), (QPalette.Highlight, accent.name()),
        (QPalette.HighlightedText, '#ffffff'),
        (QPalette.PlaceholderText, '#62748f'),
    ):
        palette.setColor(role, QColor(color))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        palette.setColor(QPalette.Disabled, role, QColor('#738198'))
    app.setPalette(palette)
    app.setStyleSheet(STYLE.replace('@accent@', accent.name()))


STYLE = """
QMainWindow, QWidget#homeBody, QWidget#workArea { background: #f1f4f9; }
QFrame#card, QFrame#topBar, QFrame#rail, QFrame#pageHeading, QFrame#panel {
    background: #ffffff; border: 1px solid #dbe5f2; border-radius: 18px;
}
QFrame#card[tint="blue"] { background: #f5f9ff; }
QFrame#card[tint="pink"] { background: #fff9f9; }
QFrame#card[tint="tape"] { background: #fcfdff; }
QFrame#divider { background: #e0e8f2; border: none; }
QLabel { color: #263c60; }
QLabel[look="muted"] { color: #596e8d; }
QLabel[look="badge"] { background: #eaf1fb; color: #405c84; border-radius: 10px; padding: 3px 8px; }
QLabel[look="green"] { background: #e6f3ed; color: #2b624e; border-radius: 10px; padding: 3px 8px; }
QLabel[look="pink"] { background: #fae9eb; color: #8a515e; border-radius: 10px; padding: 3px 8px; }
QLabel[look="tag"] { background: #f4f7fc; color: #526987; border: 1px solid #e1e9f5; border-radius: 8px; padding: 2px 5px; }
QLabel[look="icon"] { background: #eaf1fb; border: 1px solid #dce7f7; border-radius: 12px; }
QPushButton {
    background: #eef4fb; color: #263c60; border: 1px solid #d7e3f3;
    border-radius: 8px; padding: 5px 9px; min-height: 22px;
}
QPushButton:hover { background: #e3edfb; border-color: #b9cde9; }
QPushButton:pressed { background: #d7e5f8; }
QPushButton:focus { border-color: @accent@; }
QPushButton:disabled { background: #f2f5f9; color: #71809a; border-color: #e1e7ef; }
QPushButton[look="primary"], QPushButton[look="iconButton"] { background: @accent@; color: white; border-color: @accent@; }
QPushButton[look="primary"]:hover, QPushButton[look="iconButton"]:hover { background: #4d6a99; border-color: #4d6a99; }
QPushButton[look="primary"]:disabled, QPushButton[look="iconButton"]:disabled { background: #e0e7f0; color: #72839b; border-color: #dfe6ef; }
QPushButton[look="hero"] { background: #263c60; color: white; border-color: #263c60; border-radius: 12px; padding: 8px 14px; }
QPushButton[look="hero"]:hover { background: #405b83; }
QPushButton[look="nav"], QPushButton[look="rail"], QPushButton[look="brand"], QPushButton[look="link"] {
    background: transparent; border: 1px solid transparent; color: #405c84;
}
QPushButton[look="nav"] { border-radius: 15px; padding: 4px 11px; }
QPushButton[look="rail"] { text-align: left; padding: 7px 9px; }
QPushButton[look="brand"] { text-align: left; color: #263c60; }
QPushButton[look="nav"]:hover, QPushButton[look="rail"]:hover,
QPushButton[look="brand"]:hover, QPushButton[look="link"]:hover { background: #eaf1fb; }
QPushButton[look="nav"]:focus, QPushButton[look="rail"]:focus,
QPushButton[look="brand"]:focus, QPushButton[look="link"]:focus,
QPushButton[look="hero"]:focus { border-color: #7996bf; }
QPushButton[look="nav"]:checked { background: #202f4f; color: white; }
QPushButton[look="rail"]:checked { background: #e4eefc; color: #202f4f; font-weight: bold; }
QPushButton[look="filter"] { border-radius: 14px; background: white; padding: 3px 9px; }
QPushButton[look="filter"]:checked { color: white; background: #263c60; border-color: #263c60; }
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateTimeEdit {
    background: #ffffff; color: #263c60; border: 1px solid #d8e3f2;
    border-radius: 8px; padding: 4px 7px;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus, QDateTimeEdit:focus { border-color: @accent@; }
QLineEdit:disabled, QTextEdit:disabled, QPlainTextEdit:disabled,
QComboBox:disabled { background: #f4f6fa; color: #6d7f97; }
QComboBox QAbstractItemView { background: white; color: #263c60; border: 1px solid #d8e3f2; }
QTabWidget::pane { background: white; border: 1px solid #dbe5f2; border-radius: 12px; }
QTabWidget::tab-bar { alignment: left; left: 0; }
QTabBar::tab {
    background: #eaf1fa; color: #405c84; border: 1px solid #dbe5f2;
    border-radius: 8px; padding: 7px 9px; margin: 0 4px 5px 0;
}
QTabBar::tab:selected { background: @accent@; color: white; border-color: @accent@; }
QTabBar::tab:!selected:hover { background: #dde9fa; }
QTabBar::tab:focus { border-color: #8ca7cd; }
QGroupBox {
    background: #fafcff; border: 1px solid #dce6f3; border-radius: 10px;
    margin-top: 11px; padding-top: 8px;
}
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; color: #263c60; }
QTableWidget, QTableView, QTreeView { border: 1px solid #dce6f3; gridline-color: #e9eff8; }
QHeaderView::section { background: #eaf1fa; color: #263c60; padding: 5px; border: 0; }
QScrollArea#homeScroll, QScrollArea#toolScroll { background: transparent; border: none; }
QToolTip { background: #263c60; color: white; border: 1px solid #405c84; padding: 4px; }
"""

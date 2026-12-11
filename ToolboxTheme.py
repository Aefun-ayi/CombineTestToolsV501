"""Shared light and dark styles for the gallery and its tool pages."""

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QFontDatabase, QPainter, QPainterPath, QPalette, QPen
from PyQt5.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QStyle, QStyleOptionButton, QStyleOptionComboBox,
)


NAVY = '#263c60'

# (Light, dark) color pairs. Keep control shapes and spacing in a single stylesheet.
COLORS = {
    'window': ('#f1f4f9', '#141e2e'),
    'text': ('#263c60', '#dbe8fc'),
    'muted': ('#596e8d', '#a8bad4'),
    'secondary_text': ('#405c84', '#afc8ec'),
    'placeholder': ('#62748f', '#98adc9'),
    'disabled_text': ('#71809a', '#8a9cb6'),
    'panel': ('#ffffff', '#1d2a3e'),
    'alternate': ('#f5f8fc', '#24334b'),
    'blue_card': ('#f5f9ff', '#22344e'),
    'pink_card': ('#fff9f9', '#342937'),
    'subtle': ('#fcfdff', '#202e43'),
    'border': ('#dbe5f2', '#3c506d'),
    'input_border': ('#d8e3f2', '#50698b'),
    'divider': ('#e0e8f2', '#34455e'),
    'badge': ('#eaf1fb', '#2a405e'),
    'green_bg': ('#e6f3ed', '#214636'),
    'green_text': ('#2b624e', '#a2e3c3'),
    'pink_bg': ('#fae9eb', '#503345'),
    'pink_text': ('#8a515e', '#f2bbcc'),
    'button': ('#eef4fb', '#2a3d59'),
    'hover': ('#e3edfb', '#344d70'),
    'pressed': ('#d7e5f8', '#3b567d'),
    'hover_border': ('#b9cde9', '#6988b1'),
    'disabled_bg': ('#f4f6fa', '#242e3e'),
    'disabled_border': ('#e1e7ef', '#38465a'),
    'accent': ('#315c8e', '#345c94'),
    'accent_hover': ('#456da2', '#466fa7'),
    'focus': ('#527eb4', '#8bb9f7'),
    'on_accent': ('#ffffff', '#ffffff'),
    'rail_selected': ('#e4eefc', '#324969'),
    'rail_text': ('#202f4f', '#e1ecff'),
    'tooltip': ('#263c60', '#253856'),
    'status_partial': ('#8d5b12', '#e8ba77'),
    'status_error': ('#ad3535', '#ffb2b2'),
}


def theme_color(role, mode):
    return COLORS[role][int(mode == 'dark')]


def apply_workbench_theme(app, mode='light'):
    if app.style().objectName().lower() != 'fusion':
        app.setStyle('Fusion')
    for family in ('Microsoft YaHei UI', 'Microsoft YaHei', 'Segoe UI'):
        if family in QFontDatabase().families():
            app.setFont(QFont(family, 10))
            break
    palette = app.style().standardPalette()
    for role, color in (
        (QPalette.Window, 'window'), (QPalette.WindowText, 'text'),
        (QPalette.Text, 'text'), (QPalette.ButtonText, 'text'),
        (QPalette.Base, 'panel'), (QPalette.AlternateBase, 'alternate'),
        (QPalette.Button, 'button'), (QPalette.Highlight, 'accent'),
        (QPalette.HighlightedText, 'on_accent'),
        (QPalette.PlaceholderText, 'placeholder'),
        (QPalette.ToolTipBase, 'tooltip'), (QPalette.ToolTipText, 'on_accent'),
        (QPalette.Link, 'focus'), (QPalette.BrightText, 'on_accent'),
    ):
        palette.setColor(role, QColor(theme_color(color, mode)))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        palette.setColor(QPalette.Disabled, role, QColor(theme_color('disabled_text', mode)))
    app.setPalette(palette)
    style = STYLE
    for role in COLORS:
        style = style.replace(f'@{role}@', theme_color(role, mode))
    app.setStyleSheet(style)


class ChevronComboBox(QComboBox):
    """Use a themed chevron and leave space between the field and its menu."""

    def showPopup(self):
        view = self.view()
        font = self.font()
        # The popup is a separate window. Make inherited font properties
        # explicit so it uses the combo box's font instead of window defaults.
        font.setFamily(font.family())
        if font.pixelSize() > 0:
            font.setPixelSize(font.pixelSize())
        else:
            font.setPointSizeF(font.pointSizeF())
        view.setFont(font)
        # Qt's opening animation keeps the actual popup hidden until it ends.
        # Skip it for this popup so we can size and position the visible list.
        animate = QApplication.isEffectEnabled(Qt.UI_AnimateCombo)
        if animate:
            QApplication.setEffectEnabled(Qt.UI_AnimateCombo, False)
        try:
            super().showPopup()
        finally:
            if animate:
                QApplication.setEffectEnabled(Qt.UI_AnimateCombo, True)
        popup = view.window()
        if popup.windowType() != Qt.Popup or not popup.isVisible():
            return

        screen = QApplication.screenAt(self.mapToGlobal(self.rect().center())) or self.screen()
        if screen is None:
            return
        available = screen.availableGeometry()
        gap = 6
        field_top = self.mapToGlobal(self.rect().topLeft()).y()
        below_top = field_top + self.height() + gap
        above_bottom = field_top - gap
        below_height = available.bottom() + 1 - below_top
        above_height = above_bottom - available.top()

        # Qt's initial popup height can omit some of the space taken by
        # the container margins and the view frame, clipping the last row.
        visible_rows = min(self.count(), self.maxVisibleItems())
        rows_height = sum(view.sizeHintForRow(row) for row in range(visible_rows))
        frame_height = popup.height() - view.viewport().height()
        height = max(popup.height(), rows_height + frame_height)
        if height <= below_height or below_height >= above_height:
            height = min(height, below_height)
            top = below_top
        else:
            height = min(height, above_height)
            top = above_bottom - height
        if height > 0:
            popup.setGeometry(popup.x(), top, popup.width(), height)
            if view.currentIndex().isValid():
                view.scrollTo(view.currentIndex(), view.EnsureVisible)

    def paintEvent(self, event):
        super().paintEvent(event)
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        arrow_rect = self.style().subControlRect(QStyle.CC_ComboBox, option, QStyle.SC_ComboBoxArrow, self)
        center = QRectF(arrow_rect).center()

        path = QPainterPath(center + QPointF(-4, -2))
        path.lineTo(center + QPointF(0, 2))
        path.lineTo(center + QPointF(4, -2))
        color = option.palette.color(QPalette.ButtonText)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QPen(color, 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPath(path)


class ThemedCheckBox(QCheckBox):
    """Draw a check mark over the shared theme's checkbox indicator."""

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.checkState() != Qt.Checked:
            return
        option = QStyleOptionButton()
        self.initStyleOption(option)
        indicator = self.style().subElementRect(QStyle.SE_CheckBoxIndicator, option, self)
        center = QRectF(indicator).center()
        mark = QPainterPath(center + QPointF(-4, 0))
        mark.lineTo(center + QPointF(-1, 3))
        mark.lineTo(center + QPointF(4, -3))
        color = option.palette.color(QPalette.HighlightedText)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QPen(color, 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPath(mark)


STYLE = """
QMainWindow, QWidget#homeBody, QWidget#workArea { background: @window@; }
QFrame#card, QFrame#topBar, QFrame#rail, QFrame#pageHeading, QFrame#panel {
    background: @panel@; border: 1px solid @border@; border-radius: 18px;
}
QFrame#card[tint="blue"] { background: @blue_card@; }
QFrame#card[tint="pink"] { background: @pink_card@; }
QFrame#card[tint="tape"] { background: @subtle@; }
QFrame#divider { background: @divider@; border: none; }
QLabel { color: @text@; }
QLabel[deviceStatus="enabled"] { color: @green_text@; }
QLabel[deviceStatus="partial"] { color: @status_partial@; }
QLabel[deviceStatus="disabled"], QLabel[look="warning"] { color: @status_error@; }
QLabel[look="muted"] { color: @muted@; }
QLabel[look="badge"] { background: @badge@; color: @secondary_text@; border-radius: 10px; padding: 3px 8px; }
QLabel[look="green"] { background: @green_bg@; color: @green_text@; border-radius: 10px; padding: 3px 8px; }
QLabel[look="pink"] { background: @pink_bg@; color: @pink_text@; border-radius: 10px; padding: 3px 8px; }
QLabel[look="tag"] { background: @subtle@; color: @muted@; border: 1px solid @border@; border-radius: 8px; padding: 2px 5px; }
QLabel[look="icon"] { background: @badge@; border: 1px solid @border@; border-radius: 12px; }
QPushButton {
    background: @button@; color: @text@; border: 1px solid @border@;
    border-radius: 8px; padding: 5px 9px; min-height: 22px;
}
QPushButton:hover { background: @hover@; border-color: @hover_border@; }
QPushButton:pressed { background: @pressed@; }
QPushButton:focus { border-color: @focus@; }
QPushButton:disabled { background: @disabled_bg@; color: @disabled_text@; border-color: @disabled_border@; }
QPushButton[look="primary"], QPushButton[look="iconButton"] { background: @accent@; color: @on_accent@; border-color: @accent@; }
QPushButton[look="primary"]:hover, QPushButton[look="iconButton"]:hover { background: @accent_hover@; border-color: @accent_hover@; }
QPushButton[look="primary"]:disabled, QPushButton[look="iconButton"]:disabled { background: @disabled_bg@; color: @disabled_text@; border-color: @disabled_border@; }
QPushButton[look="hero"] { background: @accent@; color: @on_accent@; border-color: @accent@; border-radius: 12px; padding: 8px 14px; }
QPushButton[look="hero"]:hover { background: @accent_hover@; }
QPushButton[look="nav"], QPushButton[look="rail"], QPushButton[look="brand"], QPushButton[look="link"] {
    background: transparent; border: 1px solid transparent; color: @secondary_text@;
}
QPushButton[look="nav"] { border-radius: 15px; padding: 4px 11px; }
QPushButton[look="rail"] { text-align: left; padding: 7px 9px; }
QPushButton[look="brand"] { text-align: left; color: @text@; }
QPushButton[look="nav"]:hover, QPushButton[look="rail"]:hover,
QPushButton[look="brand"]:hover, QPushButton[look="link"]:hover { background: @badge@; }
QPushButton[look="nav"]:focus, QPushButton[look="rail"]:focus,
QPushButton[look="brand"]:focus, QPushButton[look="link"]:focus,
QPushButton[look="hero"]:focus { border-color: @focus@; }
QPushButton[look="nav"]:checked { background: @accent@; color: @on_accent@; }
QPushButton[look="rail"]:checked { background: @rail_selected@; color: @rail_text@; font-weight: bold; }
QPushButton[look="filter"] { border-radius: 14px; background: @panel@; padding: 3px 9px; }
QPushButton[look="filter"]:checked { color: @on_accent@; background: @accent@; border-color: @accent@; }
QPushButton[look="appAction"] { border-radius: 5px; padding: 2px 6px; min-height: 20px; }
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateTimeEdit {
    background: @panel@; color: @text@; border: 1px solid @input_border@;
    border-radius: 8px; padding: 4px 7px;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus, QDateTimeEdit:focus { border-color: @focus@; }
QPushButton#EyeButton:checked {
    background: @badge@; border-color: @focus@;
}
QCheckBox, QRadioButton { color: @text@; }
ThemedCheckBox { spacing: 7px; }
ThemedCheckBox::indicator {
    width: 14px; height: 14px; border: 1px solid @input_border@;
    background: @panel@; border-radius: 4px;
}
ThemedCheckBox::indicator:focus, ThemedCheckBox::indicator:hover {
    border-color: @focus@;
}
ThemedCheckBox::indicator:checked {
    background: @accent@; border-color: @accent@;
}
ThemedCheckBox::indicator:checked:focus, ThemedCheckBox::indicator:checked:hover {
    background: @accent_hover@; border-color: @focus@;
}
QCheckBox:disabled, QRadioButton:disabled { color: @disabled_text@; }
QLineEdit:disabled, QTextEdit:disabled, QPlainTextEdit:disabled,
QComboBox:disabled { background: @disabled_bg@; color: @disabled_text@; }
ChevronComboBox { padding-right: 30px; combobox-popup: 0; }
ChevronComboBox:hover:enabled:!focus { border-color: @hover_border@; }
ChevronComboBox::drop-down {
    subcontrol-origin: border; subcontrol-position: top right; width: 30px;
    border: none; background: transparent;
}
ChevronComboBox::down-arrow { image: none; }
QComboBox QAbstractItemView { background: @panel@; color: @text@; border: 1px solid @input_border@; }
QTabWidget::pane { background: @panel@; border: 1px solid @border@; border-radius: 12px; }
QTabWidget::tab-bar { alignment: left; left: 0; }
QTabBar::tab {
    background: @badge@; color: @secondary_text@; border: 1px solid @border@;
    border-radius: 8px; padding: 7px 9px; margin: 0 4px 5px 0;
}
QTabBar[fillTabs="true"]::tab { margin-right: 0; }
QTabBar::tab:selected { background: @accent@; color: @on_accent@; border-color: @accent@; }
QTabBar::tab:!selected:hover { background: @hover@; }
QTabBar::tab:focus { border-color: @focus@; }
QGroupBox {
    background: @subtle@; border: 1px solid @border@; border-radius: 10px;
    margin-top: 11px; padding-top: 8px;
}
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; color: @text@; }
QTableWidget, QTableView, QTreeView { border: 1px solid @border@; gridline-color: @divider@; }
QHeaderView::section { background: @badge@; color: @text@; padding: 5px; border: 0; }
QTableWidget#AppList {
    background-color: @panel@; alternate-background-color: @alternate@; border-color: @divider@;
}
QTableWidget#AppList QHeaderView::section:vertical {
    background: @subtle@; color: @muted@;
}
QTableWidget#AppList QTableCornerButton::section { background: @subtle@; border: 0; }
QScrollArea#homeScroll, QScrollArea#toolScroll { background: transparent; border: none; }
QToolTip { background: @tooltip@; color: @on_accent@; border: 1px solid @secondary_text@; padding: 4px; }
"""

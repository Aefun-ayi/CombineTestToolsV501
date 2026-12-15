"""Shared light and dark styles for the workspace."""

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QFontDatabase, QPainter, QPainterPath, QPalette, QPen
from PyQt5.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QStyle, QStyleOptionButton, QStyleOptionComboBox,
)


# (Light, dark) color pairs.
COLORS = {
    'window': ('#f2f0f8', '#1c1926'),
    'text': ('#2b2633', '#f7f2f8'),
    'muted': ('#5e566c', '#c8bfd4'),
    'placeholder': ('#70657d', '#b9adc8'),
    'disabled_text': ('#746a81', '#a498b0'),
    'panel': ('#fffdfa', '#282332'),
    'alternate': ('#ebe6f6', '#332b41'),
    'border': ('#dad3e8', '#494056'),
    'input_border': ('#9589ac', '#857499'),
    'button': ('#fcf9ff', '#30293e'),
    'hover': ('#e9e0fb', '#423451'),
    'accent': ('#6245ba', '#ba9bff'),
    'accent_hover': ('#4f339f', '#d2b8ff'),
    'focus': ('#7b55d6', '#c9adff'),
    'on_accent': ('#ffffff', '#241736'),
    'warm_surface': ('#f6e8e1', '#47343c'),
    'warm_ink': ('#814c50', '#f2bcbd'),
    'tooltip': ('#342646', '#eee3fa'),
    'tooltip_text': ('#ffffff', '#241736'),
    'hero_start': ('#e0d7f7', '#392c54'),
    'hero_end': ('#faf6ff', '#2c243a'),
    'hero_text': ('#2e2540', '#fcf7ff'),
    'hero_muted': ('#594a70', '#e0d2f2'),
    'badge': ('#ddd2f6', '#4d3d66'),
    'badge_text': ('#473176', '#f2e7ff'),
}


def theme_color(role, mode):
    return COLORS[role][int(mode == 'dark')]


def current_workbench_theme():
    return QApplication.instance().property('workbenchTheme') or 'light'


def apply_workbench_theme(app, mode='light'):
    app.setProperty('workbenchTheme', mode)
    if app.style().objectName().lower() != 'fusion':
        app.setStyle('Fusion')
    for family in ('Microsoft YaHei UI', 'Microsoft YaHei', 'Segoe UI'):
        if family in QFontDatabase().families():
            app.setFont(QFont(family, 9))
            break
    palette = app.style().standardPalette()
    for role, color in (
        (QPalette.Window, 'window'), (QPalette.WindowText, 'text'),
        (QPalette.Text, 'text'), (QPalette.ButtonText, 'text'),
        (QPalette.Base, 'panel'), (QPalette.AlternateBase, 'alternate'),
        (QPalette.Button, 'button'), (QPalette.Highlight, 'accent'),
        (QPalette.Mid, 'input_border'),
        (QPalette.HighlightedText, 'on_accent'),
        (QPalette.PlaceholderText, 'placeholder'),
        (QPalette.ToolTipBase, 'tooltip'), (QPalette.ToolTipText, 'tooltip_text'),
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
QWidget#workspace, QWidget#homeBody { background: @window@; }
QFrame#masthead, QFrame#navigation { background: @panel@; }
QFrame#navigation { border-bottom: 1px solid @border@; }
QLabel[look="wordmark"] { color: @text@; }
QLabel[look="version"] { color: @muted@; padding: 2px 8px; }
QPushButton[look="navigation"] {
    color: @muted@; background: transparent; padding: 7px 13px;
    border: 0; border-bottom: 3px solid transparent; border-radius: 0;
}
QPushButton[look="navigation"]:hover { color: @accent@; background: @alternate@; }
QPushButton[look="navigation"]:checked { color: @accent@; border-bottom-color: @accent@; }
QPushButton[look="navigation"]:focus { border-bottom-color: @focus@; background: @alternate@; }
QFrame#loginIntro {
    background: qlineargradient(x1:0, y1:1, x2:1, y2:0, stop:0 @hero_start@, stop:1 @hero_end@);
    border-radius: 15px;
}
QLabel[look="heroText"] { color: @hero_text@; }
QLabel[look="heroMuted"] { color: @hero_muted@; }
QFrame#hero QLabel[look="heroText"] { color: #fffcf0; }
QFrame#hero QLabel[look="heroMuted"] { color: #ebf1e8; }
QFrame#hero QLabel[look="deviceBadge"] { color: #f4f7ec; background: #304b42; }
QLabel[look="deviceBadge"] {
    color: @badge_text@; background: @badge@; border-radius: 11px; padding: 4px 9px;
}
QWidget#buildWorkspace QLabel, QWidget#buildWorkspace QPushButton,
QWidget#buildWorkspace QLineEdit, QWidget#buildWorkspace QTextBrowser { font: 9pt; }
QWidget#buildWorkspace QLabel[look="resultTitle"] { font-weight: bold; }
QFrame#toolHeading { border-bottom: 1px solid @border@; }
QFrame#moduleEntry, QFrame#surface { background: @panel@; border: 1px solid @border@; border-radius: 12px; }
QFrame#actionBar { background: @alternate@; border: 1px solid @border@; border-radius: 10px; }
QFrame#panel { background: @window@; }
QLabel[look="muted"] { color: @muted@; }
QLabel[look="icon"], QLabel[look="warmIcon"] { background: @hover@; border-radius: 9px; }
QLabel[look="warmIcon"] { background: @warm_surface@; }
QPushButton {
    color: @text@; background: @button@; border: 1px solid @border@;
    border-radius: 7px; padding: 5px 9px; min-height: 20px;
}
QPushButton:hover { background: @hover@; border-color: @input_border@; }
QPushButton:pressed { background: @hover@; border-color: @focus@; }
QPushButton:focus { border-color: @focus@; }
QPushButton:disabled { color: @disabled_text@; background: @alternate@; border-color: @border@; }
QPushButton[look="themeSwitch"] { border-radius: 15px; padding: 4px 10px; }
QPushButton[look="hero"] { color: @on_accent@; background: @accent@; border: 2px solid @accent@; padding: 6px 13px; font-weight: bold; }
QPushButton[look="hero"]:hover { background: @accent_hover@; border-color: @accent_hover@; }
QPushButton[look="hero"]:focus { border-color: @hero_text@; }
QPushButton[look="primary"] { background: @accent@; border-color: @accent@; color: @on_accent@; }
QPushButton[look="primary"]:hover { background: @accent_hover@; }
QPushButton[look="primary"]:focus { border-color: @text@; }
QPushButton[look="primary"]:disabled { color: @disabled_text@; background: @alternate@; border-color: @border@; }
QPushButton[look="link"] { color: @accent@; background: transparent; border-color: transparent; padding: 3px 7px; font-weight: bold; }
QPushButton[look="link"]:hover { background: @hover@; }
QPushButton[look="link"]:focus { border-color: @focus@; }
QLineEdit, QTextEdit, QTextBrowser, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateTimeEdit {
    color: @text@; background: @panel@; border: 1px solid @input_border@;
    border-radius: 7px; padding: 4px 7px;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus, QDateTimeEdit:focus { border-color: @focus@; }
QLineEdit:disabled, QTextEdit:disabled, QPlainTextEdit:disabled, QComboBox:disabled {
    background: @alternate@; color: @disabled_text@;
}
QPushButton#EyeButton:checked { background: @hover@; border-color: @focus@; }
QCheckBox, QRadioButton { color: @text@; spacing: 6px; }
QCheckBox:disabled, QRadioButton:disabled { color: @disabled_text@; }
QRadioButton#MapRuleV1::indicator, QRadioButton#MapRuleV2::indicator {
    width: 16px; height: 16px; border: 1px solid @input_border@;
    border-radius: 8px; background: @panel@;
}
QRadioButton#MapRuleV1::indicator:checked, QRadioButton#MapRuleV2::indicator:checked {
    border-color: @accent@;
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5,
                                stop:0.52 @accent@, stop:0.64 @panel@);
}
QRadioButton#MapRuleV1::indicator:focus, QRadioButton#MapRuleV2::indicator:focus { border-color: @focus@; }
ThemedCheckBox::indicator {
    width: 14px; height: 14px; border: 1px solid @input_border@;
    background: @panel@; border-radius: 3px;
}
ThemedCheckBox::indicator:focus, ThemedCheckBox::indicator:hover { border-color: @focus@; }
ThemedCheckBox::indicator:checked { background: @accent@; border-color: @accent@; }
ChevronComboBox { padding-right: 28px; combobox-popup: 0; }
ChevronComboBox::drop-down {
    subcontrol-origin: border; subcontrol-position: top right; width: 28px; border: none;
}
ChevronComboBox::down-arrow { image: none; }
QComboBox QAbstractItemView { background: @panel@; color: @text@; border: 1px solid @input_border@; }
QTabWidget::pane { border: 0; }
QTabBar::tab {
    color: @muted@; background: @panel@; padding: 6px 12px;
    border: 1px solid @border@; border-radius: 7px; margin: 1px 3px 3px 0;
}
QTabBar::tab:selected { background: @hover@; border-color: @input_border@; color: @accent@; font-weight: bold; }
QTabBar::tab:!selected:hover { background: @alternate@; }
QTabBar::tab:focus { border-color: @focus@; }
QGroupBox { border: 1px solid @border@; border-radius: 6px; margin-top: 11px; padding-top: 8px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }
QTableWidget, QTableView, QTreeView { border: 1px solid @border@; gridline-color: @border@; }
QHeaderView::section { background: @alternate@; color: @text@; padding: 5px; border: 0; }
QSplitter#installPanels::handle:horizontal {
    margin: 0 5px;
    background: @input_border@;
    border-radius: 1px;
}
QSplitter#installPanels::handle:horizontal:hover,
QSplitter#installPanels::handle:horizontal:pressed { background: @accent@; }
QScrollArea#homeScroll, QScrollArea#toolScroll { background: transparent; border: none; }
QScrollArea#homeScroll QScrollBar:vertical, QScrollArea#toolScroll QScrollBar:vertical {
    width: 11px; background: @alternate@; border: none;
}
QScrollArea#homeScroll QScrollBar::handle:vertical, QScrollArea#toolScroll QScrollBar::handle:vertical {
    min-height: 30px; background: @input_border@; margin: 0 2px; border-radius: 3px;
}
QScrollArea#homeScroll QScrollBar::add-line:vertical, QScrollArea#homeScroll QScrollBar::sub-line:vertical,
QScrollArea#toolScroll QScrollBar::add-line:vertical, QScrollArea#toolScroll QScrollBar::sub-line:vertical {
    height: 0; background: transparent;
}
QScrollArea#homeScroll QScrollBar::add-page:vertical, QScrollArea#homeScroll QScrollBar::sub-page:vertical,
QScrollArea#toolScroll QScrollBar::add-page:vertical, QScrollArea#toolScroll QScrollBar::sub-page:vertical {
    background: transparent;
}
QDialog#loadingDialog { background: @panel@; border: 1px solid @input_border@; }
QProgressBar { border: 0; background: @alternate@; }
QProgressBar::chunk { background: @accent@; }
QLabel#toolToast { color: @tooltip_text@; background: @tooltip@; border-radius: 5px; padding: 8px 12px; }
QToolTip { background: @tooltip@; color: @tooltip_text@; border: 1px solid @border@; padding: 4px; }
"""

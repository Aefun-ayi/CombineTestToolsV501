"""Window and taskbar icon for both source and one-file Windows builds."""

from PyQt5.QtGui import QIcon, QPixmap

from ToolboxIllustration import ICON_SIZES, render_mark


def app_icon():
    icon = QIcon()
    for size in ICON_SIZES:
        icon.addPixmap(QPixmap.fromImage(render_mark(size)))
    return icon

"""Shared progress dialog for tool operations."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QDialog, QProgressBar

from ToolboxShell import box, button, label


class LoadingDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.Dialog | Qt.CustomizeWindowHint | Qt.FramelessWindowHint | Qt.WindowCloseButtonHint)
        self.setObjectName('loadingDialog')
        self.setModal(True)
        self.setFixedWidth(280)

        layout = box(self, margin=16, spacing=12)
        heading = box(horizontal=True)
        self.label = label('正在处理…', bold=True)
        heading.addWidget(self.label, 1)
        self.closeButton = button('关闭', self.close)
        heading.addWidget(self.closeButton)
        layout.addLayout(heading)
        progress = QProgressBar(self)
        progress.setAccessibleName('操作进度')
        progress.setRange(0, 0)
        progress.setTextVisible(False)
        progress.setFixedHeight(6)
        layout.addWidget(progress)

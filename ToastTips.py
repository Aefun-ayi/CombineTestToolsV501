# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import QTimer, Qt


class ToastLabel(QLabel):
    """ToastLabel 的业务处理类。"""
    def __init__(self, message, parent=None, duration=2000):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint)
        self.setStyleSheet("background-color: rgba(0, 0, 0, 160); color: white; border-radius: 5px; padding: 5px; font: 12pt '微软雅黑';")
        self.setText(message)
        self.adjustSize()
        QTimer.singleShot(duration, self.close)

    def show_at(self, pos):
        """执行 show_at 对应的业务逻辑。"""
        self.move(pos)
        self.show()


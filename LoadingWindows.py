# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

from PyQt5.QtCore import Qt, QSize, QRect
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from PyQt5.QtGui import QMovie
from PyQt5 import QtCore
import LoadingGifQrc

class LoadingDialog(QDialog):
    """LoadingDialog 的业务处理类。"""
    def __init__(self, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super(LoadingDialog, self).__init__(parent)
        self.setWindowFlags(Qt.Dialog | Qt.CustomizeWindowHint | Qt.FramelessWindowHint | Qt.WindowCloseButtonHint)
        self.setModal(True)
        self.setFixedSize(200, 200)
        self.setAttribute(Qt.WA_TranslucentBackground)  # 使窗口透明

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignCenter)  # 居中

        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)

        self.movie = QMovie(":/loading.gif")
        self.movie.setScaledSize(QSize(300, 200))  # 调整动效图大小
        self.label.setMovie(self.movie)
        self.movie.start()

        # Create a custom close button
        self.closeButton = QPushButton('X', self)
        self.closeButton.setGeometry(QRect(170, 10, 20, 20))
        self.closeButton.setStyleSheet("background-color: red; border: none; color: white;")
        self.closeButton.clicked.connect(self.close)
        self.closeButton.setToolTip("Close")

        # Optionally: make the close button round
        self.closeButton.setStyleSheet(
            "background-color: red; border: none; color: white; border-radius: 10px;"
        )

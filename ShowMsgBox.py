# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

from PyQt5.QtWidgets import QMessageBox


def show_message_box(title, text):
    """执行 show_message_box 对应的业务逻辑。"""
    msg_box = QMessageBox(QMessageBox.Information, title, text)
    msg_box.exec_()


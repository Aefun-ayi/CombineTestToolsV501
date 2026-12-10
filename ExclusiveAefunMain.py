# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

import base64
import json
import os
from difflib import SequenceMatcher
from queue import Queue
import ExtractSettingInfo
from FindPathForTools import find_settinginfo_path
from WorkerCreateDirfile import WorkerCreateDirfileMain
from WorkerCreateDirOva import WorkerCreateDirOvaMain
from PyQt5.QtWidgets import QWidget
from ExclusiveAefunFrame import Ui_Form
from ShowMsgBox import show_message_box
from HighLighter import TextDiffHighlighter


class ExclusiveAefunController(QWidget):
    """ExclusiveAefunController 的业务处理类。"""
    def __init__(self):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.ui_components = Ui_Form()
        self.ui_components.setupUi(self)  # 直接设置UI到当前widget
        self.setup_connections()
        self.apk_keep_path = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')['apk_stronge_path'].path
        self.AText_diff_highlighter = TextDiffHighlighter(self.ui_components.AText.document())
        self.BText_diff_highlighter = TextDiffHighlighter(self.ui_components.BText.document())


    def setup_connections(self):
        """执行 setup_connections 对应的业务逻辑。"""
        self.CreateDirQueue = Queue()
        self.CreateDirThread = WorkerCreateDirfileMain(self.CreateDirQueue)
        self.ui_components.CreateDir.clicked.connect(self.CreateDirMain)
        self.CreateDirThread.ProductDirectory.connect(self.ShowMsgBox)
        self.CreateDirThread.ParentDirectory.connect(self.ShowMsgBox)
        self.ui_components.CreateClear.clicked.connect(self.CreateClearDirText)
        self.ui_components.OpenKeepApkDir.clicked.connect(self.OpenDirMain)

        self.CreateDirOvaQueue = Queue()
        self.CreateDirOvaThread = WorkerCreateDirOvaMain(self.CreateDirOvaQueue)
        self.ui_components.CreateDirOva.clicked.connect(self.CreateDirOvaMain)
        self.CreateDirOvaThread.ParentDirectory.connect(self.ShowMsgBox)
        self.ui_components.CreateClearOva.clicked.connect(self.CreateClearDirOvaText)
        self.ui_components.CompareText.clicked.connect(self.CompareTextMain)
        self.ui_components.ClearText.clicked.connect(self.ClearTextMain)
        self.ui_components.OpenKeepApkDirOva.clicked.connect(self.OpenDirOvaMain)
        self.ui_components.ProcessNotificationConfig.clicked.connect(self.ProcessNotificationConfigMain)
        self.ui_components.ClearNotificationConfig.clicked.connect(self.ClearNotificationConfigMain)

    def CreateDirMain(self):
        """执行 CreateDirMain 对应的业务逻辑。"""
        try:
            path = self.ui_components.CreateDirText.toPlainText()
            self.CreateDirQueue.put(path)
            self.CreateDirThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def CreateDirOvaMain(self):
        """执行 CreateDirOvaMain 对应的业务逻辑。"""
        try:
            path = self.ui_components.CreateDirTextOva.toPlainText()
            self.CreateDirOvaQueue.put(path)
            self.CreateDirOvaThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def ShowMsgBox(self, text):
        """执行 ShowMsgBox 对应的业务逻辑。"""
        show_message_box('提示', text)

    def CreateClearDirText(self):
        """执行 CreateClearDirText 对应的业务逻辑。"""
        self.ui_components.CreateDirText.clear()

    def OpenDirMain(self):
        """执行 OpenDirMain 对应的业务逻辑。"""
        ispath = os.path.exists(self.apk_keep_path)
        if not ispath:
            # 如果不存在则创建目录
            # 创建目录操作函数
            os.makedirs(self.apk_keep_path)
            os.startfile(self.apk_keep_path)
        else:
            os.startfile(self.apk_keep_path)

    def CreateClearDirOvaText(self):
        """执行 CreateClearDirOvaText 对应的业务逻辑。"""
        self.ui_components.CreateDirTextOva.clear()

    def OpenDirOvaMain(self):
        """执行 OpenDirOvaMain 对应的业务逻辑。"""
        ispath = os.path.exists(self.apk_keep_path)
        if not ispath:
            # 如果不存在则创建目录
            # 创建目录操作函数
            os.makedirs(self.apk_keep_path)
            os.startfile(self.apk_keep_path)
        else:
            os.startfile(self.apk_keep_path)

    def CompareTextMain(self, checked=False):
        """执行 CompareTextMain 对应的业务逻辑。"""
        a_text = self.ui_components.AText.toPlainText()
        b_text = self.ui_components.BText.toPlainText()
        a_ranges, b_ranges = self._build_diff_ranges(a_text, b_text)
        self.AText_diff_highlighter.setDiffRanges(a_ranges)
        self.BText_diff_highlighter.setDiffRanges(b_ranges)

    def ClearTextMain(self, checked=False):
        """执行 ClearTextMain 对应的业务逻辑。"""
        self.ui_components.AText.clear()
        self.ui_components.BText.clear()
        self.AText_diff_highlighter.clearDiffRanges()
        self.BText_diff_highlighter.clearDiffRanges()

    def ProcessNotificationConfigMain(self, checked=False):
        """执行 ProcessNotificationConfigMain 对应的业务逻辑。"""
        config_fields = [
            ('ol_notify_b64_config', self.ui_components.OlNotifyB64ConfigInput,
             self.ui_components.OlNotifyB64ConfigOutput),
            ('ol_notify_video_cfg', self.ui_components.OlNotifyVideoCfgInput,
             self.ui_components.OlNotifyVideoCfgOutput),
            ('ol_notify_web_cfg', self.ui_components.OlNotifyWebCfgInput,
             self.ui_components.OlNotifyWebCfgOutput),
        ]
        invalid_fields = []
        for field_name, input_widget, output_widget in config_fields:
            raw_json = input_widget.toPlainText().strip()
            if not raw_json:
                continue
            try:
                compressed_json = json.dumps(
                    json.loads(raw_json),
                    ensure_ascii=False,
                    separators=(',', ':'),
                )
            except json.JSONDecodeError:
                invalid_fields.append(field_name)
                continue

            encoded_value = base64.b64encode(
                compressed_json.encode('utf-8')
            ).decode('ascii')
            output_widget.setPlainText(f'{field_name}:{encoded_value}')

        if invalid_fields:
            show_message_box('提示', f"JSON 格式错误：{', '.join(invalid_fields)}")

    def ClearNotificationConfigMain(self, checked=False):
        """执行 ClearNotificationConfigMain 对应的业务逻辑。"""
        self.ui_components.OlNotifyB64ConfigInput.clear()
        self.ui_components.OlNotifyB64ConfigOutput.clear()
        self.ui_components.OlNotifyVideoCfgInput.clear()
        self.ui_components.OlNotifyVideoCfgOutput.clear()
        self.ui_components.OlNotifyWebCfgInput.clear()
        self.ui_components.OlNotifyWebCfgOutput.clear()
    def _build_diff_ranges(self, a_text, b_text):
        """执行 _build_diff_ranges 对应的业务逻辑。"""
        matcher = SequenceMatcher(None, a_text, b_text)
        a_ranges = []
        b_ranges = []
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                continue
            if i2 > i1:
                a_ranges.append((i1, i2))
            if j2 > j1:
                b_ranges.append((j1, j2))
        return a_ranges, b_ranges

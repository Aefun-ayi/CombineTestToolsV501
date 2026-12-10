# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import os
from PyQt5.QtCore import QThread, pyqtSignal, QMutex
from Open_Scrcpy import start_scrcpy
from FindPathForTools import find_scrcpy_path


class WorkerOpenScrcpyMain(QThread):
    """WorkerOpenScrcpyMain 的业务处理类。"""
    ScrcpyInfo = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        # 通过调用父类构造函数并设置初始计数值来初始化工作线程
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        info = self.queue.get()
        # print(info)
        try:
            start_scrcpy(serial=info['id'], path=find_scrcpy_path())
            print(find_scrcpy_path())
        except Exception as e:
            self.ScrcpyInfo.emit(e)



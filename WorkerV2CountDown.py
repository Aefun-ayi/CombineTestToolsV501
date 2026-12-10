# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal, QMutex
import ExtractSettingInfo
from FindPathForTools import find_settinginfo_path



class WorkerV2CountDownMain(QThread):
    """WorkerV2CountDownMain 的业务处理类。"""
    finished = pyqtSignal(str)


    def __init__(self):
        """初始化对象的运行状态和依赖项。"""
        # 通过调用父类构造函数并设置初始计数值来初始化工作线程
        super().__init__()
        onlineTime = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')
        self.m = onlineTime['test_online_time'].time
        self.time_left = int(self.m) * 60
        self.running = True


    def run(self):
        """执行后台任务的主流程。"""
        while self.time_left >= 0 and self.running:
            minutes = self.time_left // 60
            seconds = self.time_left % 60
            self.time_left -= 1
            self.finished.emit('倒计时结束')  # 发送信号
            self.sleep(1)

    def reset_time(self):
        """执行 reset_time 对应的业务逻辑。"""
        self.time_left = int(self.m) * 60

    def stop(self):
        """执行 stop 对应的业务逻辑。"""
        self.running = False

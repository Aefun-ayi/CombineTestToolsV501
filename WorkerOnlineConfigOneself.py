# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import datetime
from PyQt5.QtCore import QThread, pyqtSignal, QMutex, Qt
from OnlineConfigOneself import OnlineConfigOneself


class WorkerOnlineConfigOneselfMain(QThread):
    """WorkerOnlineConfigOneselfMain 的业务处理类。"""
    OnlineCfgLog = pyqtSignal(str)
    ErrorMsg = pyqtSignal(str)

    def __init__(self, queue, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        try:
            appInfo = self.queue.get()
            cha = appInfo['chan']
            pid = appInfo['pid']
            online_info = OnlineConfigOneself(appid=pid[:5], pid=pid, cha=cha)

            filetime = datetime.datetime.now().strftime('%Y/%m/%d %H:%M:%S')
            for i in online_info:
                self.OnlineCfgLog.emit(filetime + '      ' + i)
        except Exception as e:
            self.ErrorMsg.emit(str(e))
            print(e)

# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal, QMutex
from PushAaptForGetAllPackages import AndroidAppManager

class WorkerGetAppName(QThread):
    """WorkerGetAppName 的业务处理类。"""
    PackageNames = pyqtSignal(list)
    ErrorMsg = pyqtSignal(str)
    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        # 通过调用父类构造函数并设置初始计数值来初始化工作线程
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        devices_id = self.queue.get()
        manager = AndroidAppManager(devices_id=devices_id)
        # 获取包名、应用名称和主活动的字典列表
        app_list = manager.get_app_dict()
        self.PackageNames.emit(app_list)



# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import os
from PackageAcitivity import GetPackageName, is_numeric, ProjectIdGetPackageName, extract_package_name
from PyQt5.QtCore import QThread, pyqtSignal, QMutex
from FindPathForTools import find_adb_path

class WorkerPathForUninstallAppMain(QThread):
    """WorkerPathForUninstallAppMain 的业务处理类。"""
    ErrorMsg = pyqtSignal(str)
    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        # 通过调用父类构造函数并设置初始计数值来初始化工作线程
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        infolist = self.queue.get()
        path = infolist['path']
        devices_info = infolist['devices_info']

        if path == '':
            self.ErrorMsg.emit('路径不能为空')
        elif '/' in path:
            package_name = extract_package_name(path)
            os.popen(f'"{find_adb_path()}" -s {devices_info} uninstall {package_name}')
        elif is_numeric(path):
            package_name = ProjectIdGetPackageName(path)
            os.popen(f'"{find_adb_path()}" -s {devices_info} uninstall {package_name}')
        else:
            os.popen(f'"{find_adb_path()}" -s {devices_info} uninstall {path}')
        # else:
        #     package_name = extract_package_name(path)
        #     os.popen(f'"{find_adb_path()}" -s {devices_info} uninstall {package_name}')

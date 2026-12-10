# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import subprocess
from PackageAcitivity import GetPackageName, is_numeric, ProjectIdGetPackageName
from PyQt5.QtCore import QThread, pyqtSignal
from FindPathForTools import find_adb_path

class WorkerClearAppMain(QThread):
    """WorkerClearAppMain 的业务处理类。"""

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        infolist = self.queue.get()
        path = infolist['packageName']
        devices_info = infolist['devices_info']
        adb_path = find_adb_path()
        creationflags = 0x08000000  # CREATE_NO_WINDOW

        if '/' in path:
            package_name = GetPackageName(path)
            command = [adb_path, '-s', devices_info, 'shell', 'pm', 'clear', package_name]

        elif is_numeric(path):
            package_name = ProjectIdGetPackageName(path)
            command = [adb_path, '-s', devices_info, 'shell', 'pm', 'clear', package_name]

        else:
            command = [adb_path, '-s', devices_info, 'shell', 'pm', 'clear', path]

        try:
            process = subprocess.Popen(command, creationflags=creationflags, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            stdout, stderr = process.communicate()
            if process.returncode != 0:
                print(f'Error: {stderr}')
        except Exception as e:
            print(f'Error: {e}')

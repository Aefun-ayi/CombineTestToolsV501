# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import subprocess
from PyQt5.QtCore import QThread, pyqtSignal
from PackageAcitivity import extract_package_name, is_numeric, ProjectIdGetPackageName
from FindPathForTools import find_adb_path


class WorkerPathForStopAppMain(QThread):
    """WorkerPathForStopAppMain 的业务处理类。"""
    ErrorMsg = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        infolist = self.queue.get()
        devices_info = infolist['devices_info']
        apkpath = infolist['path']

        if apkpath == '':
            self.ErrorMsg.emit('路径不能为空')
        elif '/' in apkpath:
            package_name = extract_package_name(apkpath)
            self.stop_app(devices_info, package_name)
        elif is_numeric(apkpath):
            package_name = ProjectIdGetPackageName(apkpath)
            self.stop_app(devices_info, package_name)
        else:
            self.stop_app(devices_info, apkpath)

    def stop_app(self, devices_info, package_name):
        """使用 subprocess 停止应用，避免终端窗口闪烁"""
        cmd = f'"{find_adb_path()}" -s {devices_info} shell am force-stop {package_name}'
        creationflags = 0x08000000  # CREATE_NO_WINDOW
        try:
            subprocess.Popen(cmd, shell=True, creationflags=creationflags)
        except Exception as e:
            self.ErrorMsg.emit(f'Error: {e}')

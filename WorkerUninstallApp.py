# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import subprocess
from PyQt5.QtCore import QThread, pyqtSignal
from PackageAcitivity import is_numeric, ProjectIdGetPackageName
from FindPathForTools import find_adb_path


class WorkerUninstallAppMain(QThread):
    """WorkerUninstallAppMain 的业务处理类。"""
    unintallMsg = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        infolist = self.queue.get()
        path = infolist['path']
        devices_info = infolist['devices_info']

        def run_command(command):
            """执行命令并返回输出"""
            creationflags = 0x08000000  # CREATE_NO_WINDOW
            try:
                process = subprocess.Popen(command, shell=True, creationflags=creationflags, text=True,
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                stdout, stderr = process.communicate()
                if process.returncode == 0:
                    return stdout
                else:
                    return f'Error: {stderr or stdout}'
            except Exception as e:
                return f'Error: {e}'


        package_name = path

        command = f'"{find_adb_path()}" -s {devices_info} uninstall {package_name}'
        result = run_command(command)
        print(result)
        self.unintallMsg.emit(result)

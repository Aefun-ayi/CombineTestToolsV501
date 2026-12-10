# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import subprocess
from PyQt5.QtCore import QThread, pyqtSignal
from FindPathForTools import find_adb_path

class WorkerStartAppMain(QThread):
    """WorkerStartAppMain 的业务处理类。"""
    ErrorMsg = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        infolist = self.queue.get()
        p_name = infolist['path']
        devices_info = infolist['devices_info']
        a_name = infolist['activity_name']

        def run_command(command):
            """执行命令并返回输出"""
            creationflags = 0x08000000  # CREATE_NO_WINDOW
            try:
                process = subprocess.Popen(command, shell=True, creationflags=creationflags, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                stdout, stderr = process.communicate()
                if process.returncode == 0:
                    return stdout
                else:
                    return f'Error: {stderr.decode()}'
            except Exception as e:
                return f'Error: {e}'

        command = f'"{find_adb_path()}" -s {devices_info} shell am start -n {p_name}/{a_name}'
        result = run_command(command)
        if result:
            self.ErrorMsg.emit(result)

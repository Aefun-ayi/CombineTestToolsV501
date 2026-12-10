# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread
import subprocess
from time import sleep
from FindPathForTools import find_adb_path

class WorkerCloseChargeMain(QThread):
    """WorkerCloseChargeMain 的业务处理类。"""
    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        devices_info = self.queue.get()

        # Define the adb commands
        commands = [
            f'shell dumpsys battery unplug',
            f'shell dumpsys battery reset'
        ]

        # Function to execute adb commands
        def execute_command(command):
            """执行 execute_command 对应的业务逻辑。"""
            full_command = [find_adb_path(), '-s', devices_info] + command.split()
            try:
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                process = subprocess.Popen(full_command, startupinfo=startupinfo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                stdout, stderr = process.communicate()
                if process.returncode != 0:
                    print(f'Error executing command: {stderr}')
            except Exception as e:
                print(f'Error: {e}')

        # Execute the commands
        execute_command(commands[0])
        sleep(3)
        execute_command(commands[1])

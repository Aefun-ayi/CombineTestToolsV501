# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal, QMutex
import subprocess
from FindPathForTools import find_adb_path, find_settinginfo_path
import ExtractSettingInfo


class WorkerGBAMain(QThread):
    """WorkerGBAMain 的业务处理类。"""
    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        devices_info = self.queue.get()
        info = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')
        gba_info = info['gba_info'].info
        lines_list = [line for line in gba_info]
        new_commands = [cmd.replace('adb', f'{find_adb_path()} -s {devices_info}') for cmd in lines_list]
        creationflags = 0x08000000

        for cmd in new_commands:
            command = cmd.split()
            try:
                process = subprocess.Popen(command, creationflags=creationflags, stdout=subprocess.PIPE,
                                           stderr=subprocess.PIPE, text=True)
                stdout, stderr = process.communicate()
                if process.returncode != 0:
                    print(f'Error executing command: {stderr}')
            except Exception as e:
                print(f'Error: {e}')

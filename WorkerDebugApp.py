# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import os
import subprocess
import time
from PackageAcitivity import GetPackageName, is_numeric, ProjectIdGetPackageName
from PyQt5.QtCore import QThread, pyqtSignal, QMutex
from FindPathForTools import find_adb_path
import platform


class WorkerDebugAppMain(QThread):
    """WorkerDebugAppMain 的业务处理类。"""
    DebugInfo = pyqtSignal(str)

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
        dirpath = r'D:\CombineTestTools'
        # Ensure the local directory exists
        if not os.path.exists(dirpath):
            os.makedirs(dirpath)

        # Debug the path and devices_info values
        # self.DebugInfo.emit(f"Path: {path}")
        # self.DebugInfo.emit(f"Devices Info: {devices_info}")

        # Determine and validate the package name
        if '/' in path:
            if not self.is_valid_path(path):
                self.DebugInfo.emit(f"无效路径: {path}")
                return

            try:
                package_name = GetPackageName(path)
                self.DebugInfo.emit(f"包名: {package_name}")
            except Exception as e:
                self.DebugInfo.emit(f"获取包名错误: {e}")
                return
        elif is_numeric(path):
            try:
                package_name = ProjectIdGetPackageName(path)
                self.DebugInfo.emit(f"包名: {package_name}")
            except Exception as e:
                self.DebugInfo.emit(f"从项目id获取包名错误: {e}")
                return
        else:
            # Assuming path is a package name
            package_name = path
            self.DebugInfo.emit(f"包名: {package_name}开debug成功")

        # Define CREATE_NO_WINDOW flag for Windows
        CREATE_NO_WINDOW = 0x08000000
        creationflags = CREATE_NO_WINDOW if platform.system() == "Windows" else 0

        # Define the path to ensure
        directory_path = f'/sdcard/Android/data/{package_name}/cache/'
        file_path = f'{directory_path}.debug.on'

        mkdir_command = subprocess.run(
            [find_adb_path(), '-s', devices_info, 'shell', f'mkdir -p {directory_path}'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=creationflags
        )
        mkdir_output = mkdir_command.stdout + mkdir_command.stderr

        touch_command = subprocess.run(
            [find_adb_path(), '-s', devices_info, 'shell', f'touch {file_path}'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=creationflags
        )
        touch_output = touch_command.stdout + touch_command.stderr

        output = mkdir_output + touch_output
        self.DebugInfo.emit(output)

    def is_valid_path(self, path):
        """Check if the path format is valid."""
        # Basic checks for path validity
        if not path or len(path) < 3:
            return False
        # Add more specific checks if needed
        return True

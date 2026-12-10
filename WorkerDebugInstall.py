# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import os
import subprocess
from PyQt5.QtCore import QThread, pyqtSignal
from PackageAcitivity import extract_package_name
from FindPathForTools import find_adb_path
import platform


class WorkerDebugInstallMain(QThread):
    """WorkerDebugInstallMain 的业务处理类。"""
    PutFile = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        infolist = self.queue.get()
        path = infolist['path']
        devices_info = infolist['devices_info']

        if not path:
            self.PutFile.emit('路径不能为空')
            return

        # Extract package name from APK path
        try:
            package_name = extract_package_name(apk_path=path)
        except Exception as e:
            self.PutFile.emit(f'提取包名错误: {e}')
            return

        # Define CREATE_NO_WINDOW flag for Windows
        CREATE_NO_WINDOW = 0x08000000
        creationflags = CREATE_NO_WINDOW if platform.system() == "Windows" else 0

        # Install APK and create .debug.on file
        try:
            # Install APK
            install_command = [find_adb_path(), '-s', devices_info, 'install', '-r', path]
            install_result = subprocess.run(install_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                            creationflags=creationflags)
            install_output = install_result.stdout + install_result.stderr

            # Create the .debug.on file
            directory_path = f'/sdcard/Android/data/{package_name}/cache/'
            file_path = f'{directory_path}.debug.on'

            # Ensure the directory exists
            mkdir_command = [find_adb_path(), '-s', devices_info, 'shell', f'mkdir -p {directory_path}']
            mkdir_result = subprocess.run(mkdir_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                          creationflags=creationflags)
            mkdir_output = mkdir_result.stdout + mkdir_result.stderr

            # Create the file
            touch_command = [find_adb_path(), '-s', devices_info, 'shell', f'touch {file_path}']
            touch_result = subprocess.run(touch_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                          creationflags=creationflags)
            touch_output = touch_result.stdout + touch_result.stderr

            self.PutFile.emit(install_output + '\n' + mkdir_output + '\n' + touch_output)

        except Exception as e:
            self.PutFile.emit(f'安装或创建文件时出现错误： {e}')

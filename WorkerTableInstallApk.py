# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import platform
import subprocess

from PyQt5.QtCore import QThread, pyqtSignal

from FindPathForTools import find_adb_path


class InstallApkThread(QThread):
    """InstallApkThread 的业务处理类。"""
    installFinished = pyqtSignal(bool, str)

    def __init__(self, device, file_path, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.device = device
        self.file_path = file_path

    def run(self):
        """执行后台任务的主流程。"""
        adb_path = find_adb_path()
        try:
            command = [adb_path, '-s', self.device, 'install', self.file_path]
            run_kwargs = {
                'stdout': subprocess.PIPE,
                'stderr': subprocess.PIPE,
                'text': True,
            }
            if platform.system() == 'Windows':
                run_kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
            process = subprocess.run(command, **run_kwargs)
            result = f"{process.stdout or ''}{process.stderr or ''}".strip()

            if process.returncode == 0 and "Success" in result:
                self.installFinished.emit(True, "APK installed successfully")
            else:
                self.installFinished.emit(False, result or "APK install failed")

        except Exception as e:
            print(f"Error installing APK: {e}")
            self.installFinished.emit(False, f'{e}')

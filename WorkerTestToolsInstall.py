# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import platform
import subprocess

from PyQt5.QtCore import QThread, pyqtSignal

import ExtractSettingInfo
from FindPathForTools import find_adb_path, find_settinginfo_path


class WorkerTestToolsInstallMain(QThread):
    """WorkerTestToolsInstallMain 的业务处理类。"""
    InstallInfo = pyqtSignal(str)
    ErrorMsg = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    @staticmethod
    def _run_adb(command):
        """执行 _run_adb 对应的业务逻辑。"""
        run_kwargs = {
            'stdout': subprocess.PIPE,
            'stderr': subprocess.PIPE,
            'text': True,
        }
        if platform.system() == 'Windows':
            run_kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
        process = subprocess.run(command, **run_kwargs)
        return f'{process.stdout or ""}{process.stderr or ""}'

    def run(self):
        """执行后台任务的主流程。"""
        infolist = self.queue.get()
        path = infolist['path']
        devices_info = infolist['devices_info']
        demo = infolist['demo']
        demo_list = ExtractSettingInfo.extract_settings(
            f'{find_settinginfo_path()}'
        )['checkbox_info'].info['demoList']
        if demo == '不模拟来源':
            try:
                command = [find_adb_path(), '-s', devices_info, 'install', path]
                result = self._run_adb(command)
                self.InstallInfo.emit(result)
            except Exception as e:
                self.InstallInfo.emit(str(e))
        else:
            if path == '':
                self.ErrorMsg.emit('路径不能为空')
            else:
                try:
                    command = [
                        find_adb_path(), '-s', devices_info, 'install', '-i',
                        demo_list[demo], path,
                    ]
                    result = self._run_adb(command)
                    self.InstallInfo.emit(result)
                except Exception as e:
                    self.InstallInfo.emit(str(e))

# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import os
import subprocess

from PyQt5.QtCore import QThread, pyqtSignal

from FindPathForTools import find_adb_path, find_disposeRes_path


class WorkerExportApkMain(QThread):
    """WorkerExportApkMain 的业务处理类。"""
    ExportInfo = pyqtSignal(object)

    def __init__(self, device, package_name, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.device = device
        self.package_name = package_name

    def run(self):
        """执行后台任务的主流程。"""
        try:
            adb_path = find_adb_path()
            export_root = find_disposeRes_path()
            if not os.path.exists(adb_path):
                self._emit_failure(f'adb 路径无效：{adb_path}')
                return
            if not os.path.exists(export_root):
                self._emit_failure(f'disposeRes 路径无效：{export_root}')
                return

            base_apk_path = self._get_base_apk_path(adb_path)
            if not base_apk_path:
                self._emit_failure(f'未找到包 {self.package_name} 的 base.apk 路径')
                return

            export_path = os.path.join(export_root, f'{self.package_name}.apk')
            success, pull_message = self._pull_file(
                adb_path, base_apk_path, export_path
            )
            if not success:
                self._emit_failure(pull_message or 'pull base.apk failed')
                return

            self.ExportInfo.emit({
                'success': True,
                'message': f'导出成功：{export_path}',
                'open_path': export_root,
            })
        except Exception as error:
            self._emit_failure(str(error))

    def _get_base_apk_path(self, adb_path):
        """执行 _get_base_apk_path 对应的业务逻辑。"""
        result = self._run_adb(
            [adb_path, '-s', self.device, 'shell', 'pm', 'path', self.package_name]
        )
        if result.returncode != 0:
            return None

        for line in (result.stdout or '').splitlines():
            line = line.strip()
            if not line.startswith('package:'):
                continue
            remote_path = line.split('package:', 1)[1].strip()
            if os.path.basename(remote_path) == 'base.apk':
                return remote_path
        return None

    def _pull_file(self, adb_path, remote_path, local_path):
        """执行 _pull_file 对应的业务逻辑。"""
        result = self._run_adb(
            [adb_path, '-s', self.device, 'pull', remote_path, local_path]
        )
        output = f'{result.stdout or ""}{result.stderr or ""}'.strip()
        return result.returncode == 0, output

    @staticmethod
    def _run_adb(command):
        """执行 _run_adb 对应的业务逻辑。"""
        return subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            errors='replace',
            creationflags=(getattr(subprocess, 'CREATE_NO_WINDOW', 0x08000000) if os.name == 'nt' else 0),
        )

    def _emit_failure(self, detail):
        """执行 _emit_failure 对应的业务逻辑。"""
        self.ExportInfo.emit({
            'success': False,
            'message': f'导出失败：{detail}',
        })

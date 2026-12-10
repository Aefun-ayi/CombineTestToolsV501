# -*- coding: utf-8 -*-
"""Jenkins 平台交互模块，负责构建任务或产物相关操作。"""

import os
import subprocess
from PyQt5.QtCore import QThread, pyqtSignal
import JenkinsGetApk
import shutil
import time


class VMProtectWorker(QThread):
    """VMProtectWorker 的业务处理类。"""
    output_signal = pyqtSignal(str)
    error_signal = pyqtSignal(str)
    finished_signal = pyqtSignal()

    def __init__(self, queue, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.queue = queue
        self.dri_path = None

    def run(self):
        """执行后台任务的主流程。"""
        start_time = time.time()  # 记录开始时间
        ObsInfo = self.queue.get()
        build_names = ObsInfo['build_name']
        build_id = ObsInfo['build_id']

        self.clear_directory(r"D:\Obs")  # 清理文件夹里面的内容

        paths = JenkinsGetApk.main(name=build_names, pro_id=build_id)
        apk_path = paths['APK'][0]
        mapping_path = paths['Mapping'][0]
        self.dri_path = paths['Dri'] + r'\build'

        command = [
            "java",
            "-jar",
            r"E:\android\vm-protect-2024-09-18-1747.jar",
            "apk",
            apk_path,
            r"E:\android\rules.txt",
            mapping_path
        ]

        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW  # 隐藏终端窗口
        )

        try:
            for line in process.stdout:
                self.output_signal.emit(line.strip())
            for line in process.stderr:
                self.error_signal.emit(line.strip())

            process.wait()
            self.finished_signal.emit()
        except Exception as e:
            self.error_signal.emit(f"执行失败: {str(e)}")
        end_time = time.time()  # 记录结束时间
        elapsed_time = end_time - start_time
        self.output_signal.emit(f"命令执行时间: {elapsed_time:.2f} 秒")

    def clear_directory(self, path):
        """执行 clear_directory 对应的业务逻辑。"""
        if os.path.exists(path):
            for filename in os.listdir(path):
                file_path = os.path.join(path, filename)
                try:
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                    self.output_signal.emit(f"已清理  {file_path}")
                except Exception as e:
                    self.error_signal.emit(f"删除失败 {file_path}: {e}")
        else:
            self.error_signal.emit(f"文件夹： {path} 不存在")

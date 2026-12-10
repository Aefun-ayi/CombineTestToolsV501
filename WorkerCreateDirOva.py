# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal
import datetime
import os
import ExtractSettingInfo
from FindPathForTools import find_settinginfo_path


class WorkerCreateDirOvaMain(QThread):
    """WorkerCreateDirOvaMain 的业务处理类。"""
    ParentDirectory = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        input_data = self.queue.get()

        # 获取APK存储路径
        apk_keep_path = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')['apk_stronge_path'].path
        ova_path = f"{apk_keep_path}\\overseas"
        # 确保基础目录存在
        os.makedirs(apk_keep_path, exist_ok=True)

        # 获取当前时间信息
        now = datetime.datetime.now()
        pro_date = now.strftime('%m%d_%H%M')

        # 处理多行数据
        lines = [line.strip() for line in input_data.strip().splitlines() if line.strip()]

        if not lines:
            return

        # 自动组合为每组三行
        combined = []
        temp = []
        for line in lines:
            temp.append(line)
            if len(temp) == 3:
                combined.append(temp)
                temp = []

        if temp:
            self.ParentDirectory.emit(f"[警告] 存在不完整数据（{len(temp)}行），已跳过: {temp}")

        for group in combined:
            prefix = group[0].replace('\t', '').strip()
            name = group[1].replace('\t', '').strip()
            suffix = group[2].replace('\t', '').strip()

            # 组合成目标文件夹名
            folder_name = f"{pro_date}_{prefix}_{suffix}"
            # 拼接目标路径
            full_path = os.path.join(ova_path, folder_name)

            # 创建文件夹（如果目录不存在会自动创建）
            os.makedirs(full_path, exist_ok=True)
            self.ParentDirectory.emit(f"[成功] 创建目录: {full_path}")

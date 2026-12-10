# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal
import datetime
import os
import ExtractSettingInfo
from FindPathForTools import find_settinginfo_path


class WorkerCreateDirfileMain(QThread):
    """WorkerCreateDirfileMain 的业务处理类。"""
    ParentDirectory = pyqtSignal(str)
    ProductDirectory = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        # 获取APK存储路径
        apk_keep_path = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')['apk_stronge_path'].path

        # 确保基础目录存在
        os.makedirs(apk_keep_path, exist_ok=True)

        # 获取当前时间信息
        now = datetime.datetime.now()
        date = now.strftime('%m')
        year_data = now.strftime('%y')
        pro_date = now.strftime('%m%d-%H-%M')

        # 创建年份和月份目录
        yearpath = fr'{apk_keep_path}\{year_data}'
        os.makedirs(yearpath, exist_ok=True)

        month_dir = fr'{apk_keep_path}\{year_data}\{date}_moon'
        if not os.path.exists(month_dir):
            os.makedirs(month_dir)
            self.ParentDirectory.emit(f'{month_dir} 创建成功')

        # 获取并处理队列中的文本数据
        info = self.queue.get()
        # 按行分割并过滤空行
        lines = [line.strip() for line in info.split('\n') if line.strip()]

        # 按11行一组处理数据
        group_count = 0
        for i in range(0, len(lines), 11):
            group = lines[i:i + 11]
            group_count += 1

            # 跳过不足4行的组
            if len(group) < 4:
                print(f"跳过不完整的数据组，行数不足4行")
                continue

            # 获取文件夹名和文件名
            folder_name = group[2]  # 第三列作为文件夹名
            file_name = group[3]  # 第四列作为文件名

            # 创建目录路径（带日期前缀）
            full_dir_path = os.path.join(month_dir, f"{pro_date}_{folder_name}")

            # 如果目录已存在，直接使用，否则创建
            if os.path.exists(full_dir_path):
                print(f"目录已存在，直接使用: {full_dir_path}")
            else:
                os.makedirs(full_dir_path)
                self.ParentDirectory.emit(f'{full_dir_path} 创建成功')

            # 创建txt文件路径（确保文件名唯一）
            base_file_path = os.path.join(full_dir_path, f"{file_name}.txt")
            file_path = base_file_path

            # 如果文件已存在，添加序号后缀
            counter = 1
            while os.path.exists(file_path):
                file_path = os.path.join(full_dir_path, f"{file_name}_{counter}.txt")
                counter += 1

            # 写入文件内容
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(group))

            # 发送信号通知UI
            self.ProductDirectory.emit(f'文件已创建: {os.path.basename(file_path)} 在目录 {full_dir_path}')

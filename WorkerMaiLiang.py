# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import os
import subprocess
from PyQt5.QtCore import QThread, pyqtSignal, QMutex
from FindPathForTools import find_adb_path
from PackageAcitivity import GetPackageName


class WorkerMaiLiangAppMain(QThread):
    """WorkerMaiLiangAppMain 的业务处理类。"""
    DebugInfo = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        infolist = self.queue.get()
        path = infolist['path']
        devices_info = infolist['devices_info']
        if '/' in path:
            try:
                package_name = GetPackageName(path)
                self.create_and_push_file(package_name, devices_info)
            except Exception as e:
                self.DebugInfo.emit(f"获取包名错误: {e}")
        else:
            self.create_and_push_file(path, devices_info)


    def create_and_push_file(self,package_name, devices_info):
        """执行 create_and_push_file 对应的业务逻辑。"""
        # 定义要写入的内容
        file_content = """[AUTO]
isAutomatedTest = true
[DEBUG]
DBflag = 1
testProvince = 广东
testCity = 肇庆
test_buyid = mailiang"""

        # 定义临时文件和目标路径
        temp_file = "clientupdate_server.ini"
        temp_file_local = os.path.join(os.getcwd(), temp_file)  # 本地临时文件路径
        temp_file_device = f"/sdcard/Download/{temp_file}"  # 设备上的临时文件路径
        target_dir = f"/sdcard/Android/data/{package_name}/files/"  # 目标目录
        target_file = f"{target_dir}{temp_file}"  # 目标文件路径

        # 将内容写入本地临时文件
        with open(temp_file_local, "w", encoding="utf-8") as f:
            f.write(file_content)

        # 使用 adb push 将文件推送到设备的临时路径
        adb_push_command = f'{find_adb_path()} -s {devices_info} push {temp_file_local} {temp_file_device}'
        push_result = subprocess.run(adb_push_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     text=True)

        if push_result.returncode != 0:
            self.DebugInfo.emit(f"推送文件失败：{push_result.stderr}")
            return

        # 在设备上创建目标目录（如果不存在）
        adb_mkdir_command = f'{find_adb_path()} -s {devices_info} shell mkdir -p {target_dir}'
        mkdir_result = subprocess.run(adb_mkdir_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                      text=True)

        if mkdir_result.returncode != 0:
            self.DebugInfo.emit(f"创建目录失败：{mkdir_result.stderr}")
            return

        # 将文件从临时路径移动到目标路径
        adb_mv_command = f'{find_adb_path()} -s {devices_info} shell mv {temp_file_device} {target_file}'
        mv_result = subprocess.run(adb_mv_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   text=True)

        if mv_result.returncode != 0:
            self.DebugInfo.emit(f"移动文件失败：{mv_result.stderr}")
            return
        adb_check_file_command = f'{find_adb_path()} -s {devices_info} shell ls {target_file}'
        check_file_result = subprocess.run(adb_check_file_command, shell=True, stdout=subprocess.PIPE,
                                           stderr=subprocess.PIPE, text=True)
        if check_file_result.returncode == 0:
            self.DebugInfo.emit('模拟买量用户打开：success')
        else:
            # 文件不存在
            self.DebugInfo.emit(f"模拟买量用户打开：fail，原因：文件 {target_file} 不存在。")

        # 清理本地临时文件
        os.remove(temp_file_local)


# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import os
import subprocess
from PyQt5.QtCore import QDateTime
from PyQt5.QtWidgets import QMessageBox
from FindPathForTools import find_adb_path, find_scrcpy_path

class ScreenRecorder:
    """ScreenRecorder 的业务处理类。"""
    def __init__(self, device_id, save_folder):
        """初始化对象的运行状态和依赖项。"""
        self.device_id = device_id
        self.save_folder = save_folder
        self.recording_process = None
        self.filename = None
        self.record_start_time = None

    def get_first_app_process_pid(self):
        """执行 get_first_app_process_pid 对应的业务逻辑。"""
        try:
            # 执行 adb 命令
            command = [find_adb_path(), '-s', self.device_id, 'shell', 'ps | grep app_process']
            result = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, shell=True, startupinfo=self._get_startupinfo())
            stdout, stderr = result.communicate()

            # 检查命令是否成功执行
            if result.returncode != 0:
                msg_box = QMessageBox(QMessageBox.Information, '提示', "执行命令失败或无pid")
                msg_box.exec_()
                return []

            # 获取命令输出
            output = stdout.strip()
            # 分割输出的每一行
            lines = output.splitlines()
            # 提取所有 PID (假设 PID 在第二列)
            pids = []
            for line in lines:
                parts = line.split()
                if len(parts) > 1 and parts[1].isdigit():
                    pid = parts[1]
                    # 排除 PID 为 1 的进程
                    if pid != '1':
                        pids.append(pid)
            return pids
        except Exception as e:
            msg_box = QMessageBox(QMessageBox.Information, '提示', f"发生错误：{str(e)}")
            msg_box.exec_()
            return []

    def start_recording(self):
        """开始屏幕录制"""
        current_datetime = QDateTime.currentDateTime().toString('yyyy年MM月dd日 hh时mm分ss秒')
        self.filename = f"录屏文件_{current_datetime}.mp4"
        self.record_start_time = QDateTime.currentDateTime()  # 记录开始录制时间

        # 创建存放视频的文件夹路径
        if not os.path.exists(self.save_folder):
            os.makedirs(self.save_folder)

        command = [find_scrcpy_path(), '-s', self.device_id, "-Nr", fr"{self.save_folder}\{self.filename}"]
        self.recording_process = subprocess.Popen(command, startupinfo=self._get_startupinfo())

    def stop_recording(self):
        """停止屏幕录制"""
        try:
            while True:
                # 获取所有 app_process 的 PID
                pids = self.get_first_app_process_pid()
                # 如果没有 PID，则退出循环
                if not pids:
                    msg_box = QMessageBox(QMessageBox.Information, '提示', "没有更多app_process可杀")
                    msg_box.exec_()
                    break
                for pid in pids:
                    if pid:
                        # 执行 adb shell kill pid 命令
                        command = [find_adb_path(), '-s', self.device_id, 'shell', f'kill {pid}']
                        result = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, shell=True, startupinfo=self._get_startupinfo())
                        stdout, stderr = result.communicate()
                        if result.returncode == 0:
                            return True, self.record_start_time
                        else:
                            msg_box = QMessageBox(QMessageBox.Information, '提示',
                                                  f"使用pid杀死进程失败： {str(pid)}: {str(stderr)}")
                            msg_box.exec_()
                            return False, None
                    # 每次杀死一个进程后重新获取进程列表并跳出当前循环
                    break
        except Exception as e:
            msg_box = QMessageBox(QMessageBox.Information, '提示', f"发生错误: {str(e)}")
            msg_box.exec_()
            return False, None

    def _get_startupinfo(self):
        """获取隐藏窗口的启动信息"""
        if os.name == 'nt':  # Windows系统
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            return startupinfo
        return None

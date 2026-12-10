# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import datetime
import subprocess
from PyQt5.QtCore import QThread, pyqtSignal
from PackageAcitivity import extract_package_name, is_numeric, ProjectIdGetPackageName
from FindPathForTools import find_adb_path

class WorkerCheckProcessMain(QThread):
    """WorkerCheckProcessMain 的业务处理类。"""
    ProcessInfo = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        info = self.queue.get()
        path = info['path']
        devices_info = info['devices_info']

        adb_path = find_adb_path()
        command_base = f'"{adb_path}" -s {devices_info} shell'

        def run_command(command):
            """执行命令并返回输出"""
            creationflags = 0x08000000  # CREATE_NO_WINDOW
            try:
                process = subprocess.Popen(command, shell=True, creationflags=creationflags, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                stdout, stderr = process.communicate()
                if process.returncode == 0:
                    return stdout
                else:
                    return f'Error: {stderr.decode()}'
            except Exception as e:
                return f'Error: {e}'

        def get_device_info():
            """获取设备信息"""
            android_version = run_command(f'{command_base} getprop ro.build.version.release')
            brand = run_command(f'{command_base} getprop ro.product.brand')
            model = run_command(f'{command_base} getprop ro.product.model')
            return android_version.strip(), brand.strip(), model.strip()

        if '/' in path:
            package_name = extract_package_name(path)
            progress = run_command(f'{command_base} ps | findstr {package_name}')
            version, brand, model = get_device_info()
            rtime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if package_name in progress:
                self.ProcessInfo.emit(
                    rtime + f'   设备信息：{brand} {model} {devices_info} 安卓版本 :【{version}】\n' + progress)
            else:
                self.ProcessInfo.emit(
                    rtime + f'   设备信息：{brand} {model} {devices_info} 安卓版本 :【{version}】\n无进程信息\n')

        elif is_numeric(path):
            try:
                package_name = ProjectIdGetPackageName(path)
            except Exception as error:
                self.ProcessInfo.emit(f'项目包名获取失败：{error}')
                return
            progress = run_command(f'{command_base} ps | findstr {package_name}')
            version, brand, model = get_device_info()
            rtime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if package_name in progress:
                self.ProcessInfo.emit(
                    rtime + f'   设备信息：{brand} {model} {devices_info} 安卓版本 :【{version}】\n' + progress)
            else:
                self.ProcessInfo.emit(
                    rtime + f'   设备信息：{brand} {model} {devices_info} 安卓版本 :【{version}】\n无进程信息\n')

        else:
            progress = run_command(f'{command_base} ps | findstr {path}')
            version, brand, model = get_device_info()
            rtime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if path in progress:
                self.ProcessInfo.emit(rtime + f'   设备信息：{brand} {model} 安卓版本:【{version}】\n' + progress)
            else:
                self.ProcessInfo.emit(rtime + f'   设备信息：{brand} {model} 安卓版本:【{version}】\n无进程信息\n')

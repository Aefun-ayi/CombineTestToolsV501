# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import concurrent.futures
import subprocess

from FindPathForTools import find_aapt_arm_pie_path, find_adb_path


class AndroidAppManager:
    """AndroidAppManager 的业务处理类。"""
    def __init__(self, devices_id):
        """初始化对象的运行状态和依赖项。"""
        self.aapt_local_path = find_aapt_arm_pie_path()
        self.devicesId = devices_id

    def upload_aapt(self):
        """将 aapt 工具上传到安卓设备。"""
        aapt_remote_path = '/data/local/tmp/aapt'
        creationflags = 0x08000000  # CREATE_NO_WINDOW
        result_push = subprocess.Popen(
            [find_adb_path(), '-s', self.devicesId, 'push', self.aapt_local_path, aapt_remote_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            creationflags=creationflags)

        stdout_push, stderr_push = result_push.communicate()
        if result_push.returncode != 0:
            return None

        result_chmod = subprocess.Popen(
            [find_adb_path(), '-s', self.devicesId, 'shell', 'chmod', '755', aapt_remote_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            creationflags=creationflags)

        stdout_chmod, stderr_chmod = result_chmod.communicate()
        if result_chmod.returncode != 0:
            return None

        return aapt_remote_path

    def get_installed_packages(self):
        """获取设备上安装的第三方包名。"""
        creationflags = 0x08000000  # CREATE_NO_WINDOW
        result = subprocess.Popen(
            [find_adb_path(), '-s', self.devicesId, 'shell', 'pm', 'list', 'packages', '-3'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            creationflags=creationflags)
        stdout, stderr = result.communicate()
        if result.returncode != 0:
            return []

        packages = []
        for line in stdout.splitlines():
            line = line.strip()
            if line.startswith('package:'):
                packages.append(line.split(':', 1)[1].strip())
        return packages

    def get_package_paths(self, package_name):
        """执行 get_package_paths 对应的业务逻辑。"""
        creationflags = 0x08000000  # CREATE_NO_WINDOW
        result = subprocess.Popen(
            [find_adb_path(), '-s', self.devicesId, 'shell', 'pm', 'path', package_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            creationflags=creationflags)
        stdout, stderr = result.communicate()
        if result.returncode != 0:
            return []

        apk_paths = []
        for line in stdout.splitlines():
            line = line.strip()
            if line.startswith('package:'):
                apk_path = line.split('package:', 1)[1].strip()
                if apk_path:
                    apk_paths.append(apk_path)
        return apk_paths

    def get_app_info(self, package_name, aapt_path):
        """获取给定包名的应用名称和主活动。"""
        creationflags = 0x08000000  # CREATE_NO_WINDOW
        apk_paths = self.get_package_paths(package_name)
        if not apk_paths:
            return package_name, package_name, None

        app_name, main_activity = None, None

        for apk_path in apk_paths:
            result = subprocess.Popen(
                [find_adb_path(), '-s', self.devicesId, 'shell', f'{aapt_path} dump badging {apk_path}'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                creationflags=creationflags)

            stdout, stderr = result.communicate()
            if result.returncode != 0 or not stdout:
                continue

            for line in stdout.splitlines():
                if line.startswith("application-label:") and not app_name:
                    app_name = line.split(":", 1)[1].strip().strip("'")
                elif line.startswith("launchable-activity:") and not main_activity:
                    main_activity = line.split("name=", 1)[1].split(" ")[0].strip().strip("'")

            if app_name and main_activity:
                break

        return package_name, app_name or package_name, main_activity

    def process_package(self, package_name, aapt_path):
        """处理单个包名，获取其应用名称和主活动。"""
        return self.get_app_info(package_name, aapt_path)

    def run(self):
        """运行主要处理逻辑。"""
        aapt_path = self.upload_aapt()
        if not aapt_path:
            return
        packages = self.get_installed_packages()

        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = [executor.submit(self.process_package, package, aapt_path) for package in packages]
            for future in concurrent.futures.as_completed(futures):
                future.result()

    def get_app_dict(self):
        """获取包名、应用名称和主活动的字典列表。"""
        aapt_path = self.upload_aapt()
        if not aapt_path:
            return []

        packages = self.get_installed_packages()
        app_list = []

        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = [executor.submit(self.process_package, package, aapt_path) for package in packages]
            for future in concurrent.futures.as_completed(futures):
                package, app_name, main_activity = future.result()
                app_list.append({
                    'pack': package,
                    'appnames': app_name or package,
                    'main_activity': main_activity or ''
                })

        return app_list

# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import os
import subprocess
import requests
from FindPathForTools import find_aapt_path, find_adb_path
import ctypes


def get_short_path_name(long_name):
    """获取文件的短路径名"""
    buf = ctypes.create_unicode_buffer(512)
    if ctypes.windll.kernel32.GetShortPathNameW(long_name, buf, len(buf)):
        return buf.value
    else:
        raise ctypes.WinError()


def extract_launchable_activity(apk_path):
    """使用 aapt 解包 APK 并提取主活动名"""
    try:
        # 获取短路径名
        short_apk_path = get_short_path_name(apk_path)

        # 使用 os.path.abspath 获取绝对路径
        short_apk_path = os.path.abspath(short_apk_path)

        # 使用 os.path.normpath 规范化路径
        normalized_apk_path = os.path.normpath(short_apk_path)

        # 调用 aapt 解包并提取主活动名
        process = subprocess.Popen(
            [f'{find_aapt_path()}', 'dump', 'badging', normalized_apk_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8'
        )
        stdout, stderr = process.communicate()

        # 提取主活动名
        for line in stdout.split('\n'):
            if line.startswith('launchable-activity:'):
                launchable_activity = line.split("'")[1]
                return launchable_activity

        print("未找到主活动名信息")
        return None

    except Exception as e:
        print(f"Error: {e}")
        return None


def extract_package_name(apk_path):
    """使用 aapt 解包 APK 并提取包名"""
    try:
        # 获取短路径名
        short_apk_path = get_short_path_name(apk_path)

        # 使用 os.path.abspath 获取绝对路径
        short_apk_path = os.path.abspath(short_apk_path)

        # 使用 os.path.normpath 规范化路径
        normalized_apk_path = os.path.normpath(short_apk_path)

        # 调用 aapt 解包并提取包名
        process = subprocess.Popen(
            [f'{find_aapt_path()}', 'dump', 'badging', normalized_apk_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8'
        )
        stdout, stderr = process.communicate()

        # 提取包名
        for line in stdout.split('\n'):
            if line.startswith('package:'):
                package_name = line.split("'")[1]
                return package_name

        print("未找到包名信息")
        return None

    except Exception as e:
        print(f"Error: {e}")
        return None


def is_numeric(text):
    """执行 is_numeric 对应的业务逻辑。"""
    return text.isdigit()


def ProjectIdGetPackageName(singleid):
    """执行 ProjectIdGetPackageName 对应的业务逻辑。"""
    base_url = "http://dnsdk.vimedia.cn:8090/v5/FromConfigInfo"
    url = f"{base_url}?singleid={singleid}"
    response = requests.get(url)
    response.raise_for_status()  # 检查请求是否成功
    try:
        payload = response.json()
    except ValueError as error:
        raise RuntimeError(f'项目包名接口返回不是有效 JSON: {response.text}') from error
    data = payload.get('data') if isinstance(payload, dict) else None
    package_name = data.get('packageName') if isinstance(data, dict) else None
    if not package_name:
        raise RuntimeError(f'项目包名接口未返回 packageName: {payload}')
    return package_name


def GetPackageName(apk_path):
    """
    获取apk包名
    :param apk_path: apk文件路径
    :return: 包名
    """
    # 获取 aapt 路径
    aapt_path = find_aapt_path()
    # 构建命令
    cmd = [aapt_path, "dump", "badging", apk_path]
    # 执行命令并获取输出
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate()
    # 处理编码问题
    output = stdout.decode('utf-8', errors='ignore')
    error_output = stderr.decode('utf-8', errors='ignore')
    # 检查是否有错误输出
    if process.returncode != 0:
        return None
    # 解析包名
    package_start = output.find("package: name='") + len("package: name='")
    package_end = output.find("'", package_start)
    package_name = output[package_start:package_end]
    return package_name


def GetActivityName(apk_path):
    """
    获取apk启动Activity名
    :param apk_path: apk文件路径
    :return: 启动Activity名
    """
    # 获取 aapt 路径
    aapt_path = find_aapt_path()
    # 构建命令
    cmd = [aapt_path, "dump", "badging", apk_path]
    # 执行命令并获取输出
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate()
    # 处理编码问题
    output = stdout.decode('utf-8', errors='ignore')
    error_output = stderr.decode('utf-8', errors='ignore')
    # 检查是否有错误输出
    if process.returncode != 0:
        print(f"Error: {error_output}")
        return None
    # 解析启动Activity名
    activity_start = output.find("launchable-activity: name='") + len("launchable-activity: name='")
    activity_end = output.find("'", activity_start)
    activity_name = output[activity_start:activity_end]
    return activity_name


def GetApkName(apk_path):
    """
    获取apk的名称
    :param apk_path: apk文件路径
    :return: 名称
    """
    # 获取 aapt 路径
    aapt_path = find_aapt_path()
    # 构建命令
    cmd = [aapt_path, "dump", "badging", apk_path]
    # 执行命令并获取输出
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate()
    # 处理编码问题
    output = stdout.decode('utf-8', errors='ignore')
    error_output = stderr.decode('utf-8', errors='ignore')
    # 检查是否有错误输出
    if process.returncode != 0:
        return None
    # 解析APK名称
    start = output.find("application-label:") + len("application-label:")
    end = output.find("\n", start)
    app_name = output[start:end].strip().strip("'")
    return app_name


def get_main_activity(package_name):
    """执行 get_main_activity 对应的业务逻辑。"""
    try:
        # Run the adb command
        process = subprocess.Popen(
            [f'{find_adb_path()}', "shell", "dumpsys", "package", package_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout, stderr = process.communicate()

        if process.returncode == 0:
            lines = stdout.splitlines()
            for i, line in enumerate(lines):
                if "android.intent.action.MAIN" in line:
                    for j in range(i + 1, i + 5):
                        if package_name in lines[j] and "/" in lines[j]:
                            # Extract the main activity name
                            parts = lines[j].split()
                            for part in parts:
                                if package_name in part and "/" in part:
                                    return part.split('/')[-1]
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

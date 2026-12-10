# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import subprocess
import os
from datetime import datetime
import platform


def save_device_log(folder_path):
    """执行 save_device_log 对应的业务逻辑。"""
    # 检查并创建文件夹
    if not os.path.exists(folder_path):
        print(f"路径不存在，正在创建: {folder_path}")
        os.makedirs(folder_path)

    # 创建时间戳
    timestamp = datetime.now().strftime('%Y年%m月%d日_%H时%M分%S秒')
    # 生成日志文件路径
    file_path = os.path.join(folder_path, f'Logcat_{timestamp}.txt')

    print(f"日志文件路径: {file_path}")

    # 执行adb logcat命令并将输出重定向到文件
    try:
        if platform.system() == 'Windows':
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            result = subprocess.run(['adb', 'logcat', '-d'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                    encoding='utf-8', errors='replace', startupinfo=startupinfo)
        else:
            result = subprocess.run(['adb', 'logcat', '-d'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                    encoding='utf-8', errors='replace')

        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(result.stdout)
        if result.returncode != 0:
            print(f"保存日志时出错: {result.stderr}")
    except Exception as e:
        print(f"保存日志时出错: {e}")

    print(f'日志已保存到: {file_path}')

    # 打开目录
    open_directory(folder_path)


def open_directory(folder_path):
    """执行 open_directory 对应的业务逻辑。"""
    # 检查操作系统
    if platform.system() == 'Windows':
        # 使用引号处理路径
        subprocess.Popen(['explorer', folder_path.replace('/', '\\')])
    elif platform.system() == 'Darwin':  # macOS
        subprocess.Popen(['open', folder_path])
    elif platform.system() == 'Linux':
        subprocess.Popen(['xdg-open', folder_path])
    else:
        print("不支持的操作系统")

# 调用函数，传入文件夹路径
# save_device_log('D:/CombineTestTools/LogcatFile')  # 替换为实际的文件夹路径

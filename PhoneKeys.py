# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import subprocess
from FindPathForTools import find_adb_path


def adb_command(device_serial, command):
    """执行 adb_command 对应的业务逻辑。"""
    adb_cmd = [find_adb_path()]
    if device_serial:
        adb_cmd += ['-s', device_serial]
    adb_cmd += command

    creationflags = 0x08000000  # CREATE_NO_WINDOW for Windows to hide terminal window

    try:
        process = subprocess.Popen(adb_cmd, creationflags=creationflags, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   text=True)
        stdout, stderr = process.communicate()
        if process.returncode != 0:
            print(f'Error: {stderr}')
    except Exception as e:
        print(f'Error: {e}')


def reboot_device(device_serial):
    """执行 reboot_device 对应的业务逻辑。"""
    adb_command(device_serial, ["reboot"])


def press_home(device_serial):
    """执行 press_home 对应的业务逻辑。"""
    adb_command(device_serial, ["shell", "input", "keyevent", "KEYCODE_HOME"])


def press_power(device_serial):
    """执行 press_power 对应的业务逻辑。"""
    adb_command(device_serial, ["shell", "input", "keyevent", "KEYCODE_POWER"])


def press_back(device_serial):
    """执行 press_back 对应的业务逻辑。"""
    adb_command(device_serial, ["shell", "input", "keyevent", "KEYCODE_BACK"])

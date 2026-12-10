# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import os
import os
import sys
import winreg


def find_adb_path():
    """执行 find_adb_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "AdbPath")
        winreg.CloseKey(reg_key)
        adb_path = os.path.join(install_path, 'adb.exe')
        if not os.path.exists(adb_path):
            raise FileNotFoundError('adb.exe not found!')
        return adb_path
    except Exception as e:
        return str(e)

def find_logs_path():
    """执行 find_logs_path 对应的业务逻辑。"""

    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "InstallPath")
        winreg.CloseKey(reg_key)
        adb_path = os.path.join(install_path, 'logs.txt')
        if not os.path.exists(adb_path):
            raise FileNotFoundError('logs.txt not found!')
        return adb_path
    except Exception as e:
        return str(e)

def find_scrcpy_path():
    """执行 find_scrcpy_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "ScrcpyPath")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path, 'scrcpy.exe')
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('scrcpy.exe not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)

def find_devices_info_path():
    """执行 find_devices_info_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "ScrcpyPath")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path, 'device_info.json')
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('scrcpy.exe not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)

def find_aapt_path():
    """执行 find_aapt_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "ScrcpyPath")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path, 'aapt.exe')
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('aapt.exe not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)

def find_aapt_arm_pie_path():
    """执行 find_aapt_arm_pie_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "ScrcpyPath")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path, 'aapt_arm_pie')
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('aapt_arm_pie not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)

def find_settinginfo_path():
    """执行 find_settinginfo_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "ScrcpyPath")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path, 'setting_info.json')
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('setting_info.json not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)


def find_java_path():
    """执行 find_java_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "JavaPath")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path, r'jdk-11\bin\java.exe')
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('java.exe not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)


def find_bundletool_path():
    """执行 find_bundletool_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "BundletoolPath")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path, 'bundletool.jar')
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('bundletool.exe not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)

def find_aab_to_apk_outFloder_path():
    """执行 find_aab_to_apk_outFloder_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "AabToApkOutFloderPath")
        # print(install_path)
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path)
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('aab_to_apk_outFloder not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)

def find_disposeRes_path():
    """执行 find_disposeRes_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "DisposeRes")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path)
        os.makedirs(scrcpy_path, exist_ok=True)
        return scrcpy_path
    except Exception as e:
        return str(e)


def find_aab_file_path():
    """执行 find_aab_file_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "AabFilePath")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path, 'aab_file')
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('aab_file not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)


def find_JsonFilesTemp_path():
    """执行 find_JsonFilesTemp_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "JsonFilesTemp")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path)
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('JsonFilesTemp not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)

def find_custom_json_path():
    """执行 find_custom_json_path 对应的业务逻辑。"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\CombinTestInfo")
        install_path, _ = winreg.QueryValueEx(reg_key, "ScrcpyPath")
        winreg.CloseKey(reg_key)
        scrcpy_path = os.path.join(install_path, 'custom_info.json')
        if not os.path.exists(scrcpy_path):
            raise FileNotFoundError('custom_info.json not found!')
        return scrcpy_path
    except Exception as e:
        return str(e)

# print(find_java_path())

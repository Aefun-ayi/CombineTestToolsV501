# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import io
import subprocess
import sys
import requests
from FindPathForTools import find_adb_path, find_devices_info_path
import json


def check_adb_devices():
    """获取设备列表"""
    adb_list = []
    command = [find_adb_path(), 'devices']
    creationflags = 0x08000000  # CREATE_NO_WINDOW

    try:
        process = subprocess.Popen(command, creationflags=creationflags, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        stdout, stderr = process.communicate()

        if process.returncode == 0:
            lines = stdout.splitlines()
            if len(lines) > 1:
                for line in lines[1:]:
                    if '\tdevice' in line:
                        adb = line.split('\tdevice')[0].strip()
                        adb_list.append(adb)
    except Exception as e:
        print(f'Error: {e}')

    return adb_list

def get_connected_device_models():
    """获取连接成功设备的models参数"""
    models = []
    devices = check_adb_devices()
    devices_file = find_devices_info_path()

    # 打开JSON文件
    with open(devices_file, 'r', encoding='utf-8') as file:
        data = json.load(file)
    for device in devices:
        # 获取品牌
        command_brand = [find_adb_path(), '-s', device, 'shell', 'getprop', 'ro.product.brand']
        command_model = [find_adb_path(), '-s', device, 'shell', 'getprop', 'ro.product.model']
        creationflags = 0x08000000  # CREATE_NO_WINDOW

        try:
            process_brand = subprocess.Popen(command_brand, creationflags=creationflags, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            stdout_brand, stderr_brand = process_brand.communicate()

            process_model = subprocess.Popen(command_model, creationflags=creationflags, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            stdout_model, stderr_model = process_model.communicate()

            model = stdout_brand.strip()
            model1 = stdout_model.strip()

            # url = 'http://47.115.42.141:8101/model_name'
            # data = {'model': model1}
            #
            # try:
            #     res = requests.post(url, data)
            #     if res.status_code == 200:
            #         phone_name = res.json().get('phone_name', '无model信息')
            #         if phone_name == '无model信息':
            #             models.append(f"{model} {model1}/{device}")
            #         else:
            #             models.append(f"{model} {phone_name}/{device}")
            #     else:
            #         models.append(f"{model} {model1}/{device}")
            # except requests.RequestException as e:
            #     models.append(f"{model} {model1}/{device}")
            try:
                if devices_file:
                    for i in data['RECORDS']:
                        if i['phone_mobile'] == model1:
                            models.append(f"{model} {i['phone_name']}/{device}")
                            break
                    else:
                        models.append(f"{model} {model1}/{device}")
                else:
                    models.append(f"{model} {model1}/{device}")
            except requests.RequestException as e:
                models.append(f"4{model} {model1}/{device}")
        except Exception as e:
            models.append(f"{model} {model1}/{device}")

    return models

if __name__ == '__main__':
    models = get_connected_device_models()
    print(models)

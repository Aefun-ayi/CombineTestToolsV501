# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import json

class ApkStrongePath:
    """ApkStrongePath 的业务处理类。"""
    def __init__(self, path):
        """初始化对象的运行状态和依赖项。"""
        self.path = path

    def __repr__(self):
        """执行 __repr__ 对应的业务逻辑。"""
        return f"ApkStrongePath(path={self.path})"

class LogcatPath:
    """LogcatPath 的业务处理类。"""
    def __init__(self, path):
        """初始化对象的运行状态和依赖项。"""
        self.path = path

    def __repr__(self):
        """执行 __repr__ 对应的业务逻辑。"""
        return f"LogcatPath(path={self.path})"

class ScreenVideo:
    """ScreenVideo 的业务处理类。"""
    def __init__(self, path):
        """初始化对象的运行状态和依赖项。"""
        self.path = path

    def __repr__(self):
        """执行 __repr__ 对应的业务逻辑。"""
        return f"ScreenVideo(path={self.path})"

class ScreenImg:
    """ScreenImg 的业务处理类。"""
    def __init__(self, path):
        """初始化对象的运行状态和依赖项。"""
        self.path = path

    def __repr__(self):
        """执行 __repr__ 对应的业务逻辑。"""
        return f"ScreenImg(path={self.path})"

class KeyBorad:
    """KeyBorad 的业务处理类。"""
    def __init__(self, key_borad):
        """初始化对象的运行状态和依赖项。"""
        self.key_borad = key_borad

    def __repr__(self):
        """执行 __repr__ 对应的业务逻辑。"""
        return f"KeyBorad(key_borad={self.key_borad})"

class TestOnlineTime:
    """TestOnlineTime 的业务处理类。"""
    def __init__(self, time):
        """初始化对象的运行状态和依赖项。"""
        self.time = time

    def __repr__(self):
        """执行 __repr__ 对应的业务逻辑。"""
        return f"TestOnlineTime(time={self.time})"

class GbaInfo:
    """GbaInfo 的业务处理类。"""
    def __init__(self, info):
        """初始化对象的运行状态和依赖项。"""
        self.info = info

    def __repr__(self):
        """执行 __repr__ 对应的业务逻辑。"""
        return f"GbaInfo(info={self.info})"

class CheckBoxInfo:
    """CheckBoxInfo 的业务处理类。"""
    def __init__(self, info):
        """初始化对象的运行状态和依赖项。"""
        self.info = info

    def __repr__(self):
        """执行 __repr__ 对应的业务逻辑。"""
        return f"CheckboxInfo(info={self.info})"

def extract_settings(json_file_path):
    """执行 extract_settings 对应的业务逻辑。"""
    # 读取 JSON 文件内容
    with open(json_file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    # 封装为对应的类实例
    apk_stronge_path = ApkStrongePath(data['apk_stronge_path'])
    logcat_path = LogcatPath(data['logcat_path'])
    screen_video = ScreenVideo(data['screen_video'])
    screen_img = ScreenImg(data['screen_img'])
    test_online_time = TestOnlineTime(data['test_online_time'])
    checkbox_info = CheckBoxInfo(data['checkbox_info'])
    gba_info = GbaInfo(data['gba_info'])

    return {
        'apk_stronge_path': apk_stronge_path,
        'logcat_path': logcat_path,
        'screen_video': screen_video,
        'screen_img': screen_img,
        'test_online_time': test_online_time,
        'checkbox_info': checkbox_info,
        'gba_info': gba_info
    }

# 调用 extract_settings_from_json 函数
# json_file_path = r'E:\CombineTestToolsApplication\scrcpy\setting_info.json'
# settings = extract_settings(json_file_path)
#
# 打印每个封装类的实例
# print(settings)
# print(settings['logcat_path'])
# print(settings['screen_video'])
# print(settings['screen_img'])
# print(settings['key_borad'])
# print(settings['test_online_time'])
# print(settings['checkbox_info'])
# print(settings['gba_info'])

# # 访问每个封装类的属性
# print(settings['apk_stronge_path'].path)
# print(settings['logcat_path'].path)
# print(settings['screen_video'].path)
# print(settings['screen_img'].path)
# print(settings['key_borad'].key_borad)
# print(settings['test_online_time'].time)
# print(settings['checkbox_info'].info)
# print(settings['gba_info'].info)

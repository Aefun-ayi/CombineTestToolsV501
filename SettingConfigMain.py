# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

from PyQt5.QtWidgets import QWidget
import json
from ShowMsgBox import show_message_box
from ExtractSettingInfo import extract_settings, ApkStrongePath, LogcatPath, ScreenVideo, ScreenImg, TestOnlineTime, GbaInfo, CheckBoxInfo
from FindPathForTools import find_settinginfo_path
from SettingConfigFrame import Ui_Form


class SettingConfigController(QWidget):
    """SettingConfigController 的业务处理类。"""
    def __init__(self):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.ui_components = Ui_Form()
        self.ui_components.setupUi(self)  # 直接设置UI到当前widget
        self.RefreshSettingInfo()
        self.setup_connections()

    def setup_connections(self):
        """执行 setup_connections 对应的业务逻辑。"""
        self.ui_components.ConfirmChange.clicked.connect(self.KeepSettingIinfo)


    def KeepSettingIinfo(self):
        """执行 KeepSettingIinfo 对应的业务逻辑。"""
        try:
            settings = {
                'apk_stronge_path': self.ui_components.ApkStrongePath.toPlainText(),
                'logcat_path': self.ui_components.LogcatPath.toPlainText(),
                'screen_video': self.ui_components.ScreenVideoPath.toPlainText(),
                'screen_img': self.ui_components.ScreenImgPath.toPlainText(),
                'test_online_time': self.ui_components.TestOlineInfoTime.toPlainText(),
                'checkbox_info': json.loads(self.ui_components.CheckBoxParmas.toPlainText()),
                'gba_info': json.loads(self.ui_components.GbaInfo.toPlainText())  # 直接解析JSON列表
            }
            with open(find_settinginfo_path(), 'w', encoding='utf-8') as file:
                json.dump(settings, file, ensure_ascii=False, indent=4)
            show_message_box('成功','保存成功，请重启软件')
        except json.JSONDecodeError as e:
            # JSON解析错误
            show_message_box('错误', f'JSON格式错误: {str(e)}')
        except Exception as e:
            # 其他错误
            show_message_box('错误', f'保存失败: {str(e)}')


    def RefreshSettingInfo(self):
        """执行 RefreshSettingInfo 对应的业务逻辑。"""
        settings_info = extract_settings(find_settinginfo_path())

        self.ui_components.ScreenVideoPath.setText(settings_info.get('screen_video', ScreenVideo("")).path)
        self.ui_components.ScreenImgPath.setText(settings_info.get('screen_img', ScreenImg("")).path)
        self.ui_components.ApkStrongePath.setText(settings_info.get('apk_stronge_path', ApkStrongePath("")).path)
        self.ui_components.LogcatPath.setText(settings_info.get('logcat_path', LogcatPath("")).path)

        gba_info = settings_info.get('gba_info', GbaInfo([])).info
        self.ui_components.GbaInfo.setPlainText(json.dumps(gba_info, ensure_ascii=False, indent=4))

        self.ui_components.TestOlineInfoTime.setText(str(settings_info.get('test_online_time', TestOnlineTime("")).time))

        checkbox_info = settings_info.get('checkbox_info', CheckBoxInfo({'obs': [], 'aab': [], 'rebuild': []}))
        checkbox_info_json = json.dumps(checkbox_info.info, ensure_ascii=False, indent=4)
        self.ui_components.CheckBoxParmas.setText(checkbox_info_json)

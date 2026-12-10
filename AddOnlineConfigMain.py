# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

import json
import urllib.parse
from queue import Queue
import Crypto
from Crypto.Cipher import AES as _CryptoAES
from Crypto.Util.Padding import pad as _crypto_pad, unpad as _crypto_unpad
from PyQt5.QtCore import Qt, QTimer, QStringListModel
import ExtractSettingInfo
from FindPathForTools import find_settinginfo_path, find_custom_json_path
from GetThemeColor import get_primary_color_from_theme
from ShowMsgBox import show_message_box
from PyQt5.QtGui import QCursor, QColor, QFont, QPainter
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLineEdit, QListView, QCompleter, QButtonGroup,
    QStyledItemDelegate, QStyle,
)
from AddOnlineConfigFrame import Ui_Form
from ToastTips import ToastLabel
from WorkerV2ApiAdd import WorkerV2ApiAddMain
from WorkerV2ApiDel import WorkerV2ApiDelMain
from WorkerV2CountDown import WorkerV2CountDownMain
from WorkerDmoApiAdd import WorkerDmoApiAddMain
from WorkerDmoApiDel import WorkerDmoApiDelMain
from WorkerDmoCountDown import WorkerDmoCountDownMain
from WorkerCustomApiAdd import WorkerCustomApiAddMain
from WorkerCustomApiDel import WorkerCustomApiDelMain
from WorkerCustomCountDown import WorkerCustomCountDownMain
from OnlineApi import Api_request
from MultiPlatformAdConfig import OldVigame
from GetGuiyinKeyParams import extract_adjust_token_from_string, extract_adjust_token_from_dict, find_adjust_token
from WorkerDdkQuery import WorkerDdkQuery


DDK_RESULT_FIELDS = (
    ('DdkAppName', 'CopyDdkAppNameButton', ('appName', 'gameName', 'app_name')),
    ('DdkAppId', 'CopyDdkAppIdButton', ('appid', 'appId', 'appID')),
    ('DdkVersionResult', 'CopyDdkVersionButton', ('ddVersion', 'dd_version', 'ddversion')),
    ('DdkPackageName', 'CopyDdkPackageNameButton', ('packageName', 'package_name', 'package')),
    ('DdkAlias', 'CopyDdkAliasButton', ('alias',)),
    ('DdkKeypass', 'CopyDdkKeypassButton', ('keypass',)),
    ('DdkSha1', 'CopyDdkSha1Button', ('sha1', 'SHA1', 'sha1Value')),
    ('DdkSecretKey', 'CopyDdkSecretKeyButton', ('secretKey', 'secret_key', 'ddk', 'key')),
)




class DdkVersionDelegate(QStyledItemDelegate):
    """DdkVersionDelegate 的业务处理类。"""
    def paint(self, painter, option, index):
        """执行 paint 对应的业务逻辑。"""
        painter.save()
        rect = option.rect
        selected = bool(option.state & (QStyle.State_Selected | QStyle.State_MouseOver))
        painter.fillRect(rect, QColor('#FFFF00') if selected else QColor('#000000'))
        painter.setPen(QColor('#000000') if selected else QColor('#FFFF00'))
        font = QFont(option.font)
        font.setPointSize(12)
        painter.setFont(font)
        painter.drawText(rect.adjusted(8, 0, -8, 0), Qt.AlignVCenter | Qt.AlignLeft, index.data())
        painter.restore()


class AddOnlineConfigController(QWidget):
    """AddOnlineConfigController 的业务处理类。"""
    def __init__(self):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.ui_components = Ui_Form()
        self.ui_components.setupUi(self)  # 直接设置UI到当前widget
        # 暂时隐藏“创建DDK”页面。
        ddk_tab_index = self.ui_components.tabWidget_7.indexOf(self.ui_components.createDdkTab)
        if ddk_tab_index >= 0:
            self.ui_components.tabWidget_7.removeTab(ddk_tab_index)
        self.setup_connections()

        self.load_settings()
        self.setup_styles()

    def load_settings(self):
        """Load settings from config file"""
        settings_path = find_settinginfo_path()
        self.test_online_time = ExtractSettingInfo.extract_settings(settings_path)
        color_info = self.test_online_time['checkbox_info'].info
        self.style_color = get_primary_color_from_theme(f"{color_info['color']}.xml")

    def setup_styles(self):
        """Setup styles for line edit widgets"""
        self.ui_components.CustomProject.setView(QListView())
        ddk_combo_style = f"""
            QComboBox {{
                border-radius: 12px;
                font: 12pt "Microsoft YaHei";
                color: {self.style_color};
                background-color: #333333;
                border: 2px solid #555555;
                padding: 4px 10px;
                min-height: 28px;
            }}
            QComboBox QAbstractItemView {{
                font: 12pt "Microsoft YaHei";
                color: {self.style_color};
                background-color: #000000;
                outline: 0px;
                border: 2px solid #555555;
            }}
            QComboBox QAbstractItemView::item {{
                min-height: 28px;
                padding-left: 8px;
                padding-right: 8px;
                color: {self.style_color};
                background-color: #000000;
            }}
            QComboBox QAbstractItemView::item:hover {{
                background-color: #2F2F2F;
                color: {self.style_color};
            }}
            QComboBox QAbstractItemView::item:selected {{
                background-color: #3C3F41;
                color: {self.style_color};
            }}
            QComboBox::drop-down {{
                border: 0px;
                width: 24px;
            }}
        """
        self.ui_components.DdkVersionComboBox.setStyleSheet(ddk_combo_style)
        self.ui_components.DdkVersionComboBox.view().setItemDelegate(DdkVersionDelegate(self.ui_components.DdkVersionComboBox.view()))

        lineedit_style = f"""
                QLineEdit {{
                    border-radius: 10px;
                    font: 14pt "微软雅黑";
                    color: {self.style_color};
                    background-color: #333333;
                    border: 2px solid #555555;
                    padding: 5px;
                }}
                QLineEdit:focus {{
                    border: 2px solid {self.style_color};
                }}
            """
        combobox_style = f"""
                    QComboBox {{
                        border-radius: 20px;
                        font: 12pt "微软雅黑";
                        color: {self.style_color};
                    }}
                    /* 设置下拉列表的样式 */
                    QComboBox QAbstractItemView {{
                        font: 10pt "微软雅黑";
                        color: {self.style_color};
                        background-color: #000000;
                    }}
                    QComboBox QAbstractItemView::item:selected {{
                        background-color: #3C3F41
                    }}
                """
        checkbox_style = f"""
                            QCheckBox {{
                                font: 12pt "微软雅黑";
                                color: {self.style_color};
                                spacing: 8px;
                            }}

                            QCheckBox::indicator {{
                                width: 22px;
                                height: 22px;
                                image: none;
                                border-radius: 4px;
                                border: 2px solid #888888;
                                background-color: #222222;
                            }}

                            QCheckBox::indicator:checked {{
                                image: none;
                                background-color: {self.style_color};
                                border: 2px solid {self.style_color};
                            }}
                            """
        checkboxes = [
            self.ui_components.solar,
            self.ui_components.appsflyer,
            self.ui_components.adjust
        ]

        # List of line edit widgets to style
        line_edits = [
            self.ui_components.TestApiPid,
            self.ui_components.V2FirstLock,
            self.ui_components.V2Nqdt,
            self.ui_components.V2Tafd,
            self.ui_components.V2UnLockInterval,
            self.ui_components.V2HomeInterval,
            self.ui_components.V2HomeAuto,
            self.ui_components.V2TaIt,
            self.ui_components.V2TaAdIt,
            self.ui_components.DmoRate,
            self.ui_components.CustomGuiyinKey,
            self.ui_components.DmoAtTime,
            self.ui_components.DdkAppName,
            self.ui_components.DdkAppId,
            self.ui_components.DdkVersionResult,
            self.ui_components.DdkPackageName,
            self.ui_components.DdkAlias,
            self.ui_components.DdkKeypass,
            self.ui_components.DdkSha1,
            self.ui_components.DdkSecretKey,
        ]
        self.ui_components.CustomProject.setStyleSheet(combobox_style)

        # Apply style to all line edits
        for line_edit in line_edits:
            line_edit.setStyleSheet(lineedit_style)

        for checkbox in checkboxes:
            checkbox.setStyleSheet(checkbox_style)

    def setup_connections(self):
        """执行 setup_connections 对应的业务逻辑。"""
        # 登陆窗口
        self.ui_components.LoginButton.clicked.connect(self.ShowLoginWindow)
        self.ddk_query_worker = None
        self.ui_components.QueryDdkButton.clicked.connect(self.QueryDdkMain)
        self.ui_components.ClearDdkButton.clicked.connect(self.ClearDdkMain)
        for field_name, button_name, _ in DDK_RESULT_FIELDS:
            copy_button = getattr(self.ui_components, button_name)
            copy_button.clicked.connect(
                lambda checked=False, name=field_name: self.CopyDdkField(name)
            )

        # 新增--测试配置
        self.V2AddQueue = Queue()
        self.V2AddThread = WorkerV2ApiAddMain(self.V2AddQueue)
        self.V2AddThread.V2AddInfo.connect(self.ErrorMsgTips)
        self.V2AddThread.V2AddRefreshInfo.connect(self.ErrorMsgTips)
        self.ui_components.V2Add.clicked.connect(self.V2AddMain)
        self.V2DelQueue = Queue()
        self.V2DelThread = WorkerV2ApiDelMain(self.V2DelQueue)
        self.V2DelThread.V2DelInfo.connect(self.ErrorMsgTips)
        self.V2DelThread.V2DelRefreshInfo.connect(self.ErrorMsgTips)
        self.ui_components.V2Del.clicked.connect(self.V2DelMain)
        self.V2CountDownThread = WorkerV2CountDownMain()
        self.V2CountDownThread.finished.connect(self.V2ThreadFinished)

        self.DmoAddQueue = Queue()
        self.DmoAddThread = WorkerDmoApiAddMain(self.DmoAddQueue)
        self.DmoAddThread.DmoAddInfo.connect(self.ErrorMsgTips)
        self.DmoAddThread.DmoAddRefreshInfo.connect(self.ErrorMsgTips)
        self.ui_components.DmoAdd.clicked.connect(self.DmoAddMain)
        self.DmoDelQueue = Queue()
        self.DmoDelThread = WorkerDmoApiDelMain(self.DmoDelQueue)
        self.DmoDelThread.DmoDelInfo.connect(self.ErrorMsgTips)
        self.DmoDelThread.DmoDelRefreshInfo.connect(self.ErrorMsgTips)
        self.ui_components.DmoDel.clicked.connect(self.DmoDelMain)
        self.DmoCountDownThread = WorkerDmoCountDownMain()
        self.DmoCountDownThread.finished.connect(self.DmoThreadFinished)

        self.CustomAddQueue = Queue()
        self.CustomAddThread = WorkerCustomApiAddMain(self.CustomAddQueue)
        self.CustomAddThread.CustomAddInfo.connect(self.ErrorMsgTips)
        self.CustomAddThread.CustomAddRefreshInfo.connect(self.ErrorMsgTips)
        self.ui_components.CustomAdd.clicked.connect(self.CustomAddMain)
        self.CustomDelQueue = Queue()
        self.CustomDelThread = WorkerCustomApiDelMain(self.CustomDelQueue)
        self.CustomDelThread.CustomDelInfo.connect(self.ErrorMsgTips)
        self.CustomDelThread.CustomDelRefreshInfo.connect(self.ErrorMsgTips)
        self.ui_components.CustomDel.clicked.connect(self.CustomDelMain)
        self.CustomCountDownThread = WorkerCustomCountDownMain()
        self.CustomCountDownThread.finished.connect(self.CustomThreadFinished)
        self.ui_components.FindCountry.setPlaceholderText("输入国家名、代码或编号...")
        self.line_edits = {}
        self.username_password = {}
        # 加载 JSON 数据
        self.data = self.load_json(find_custom_json_path())
        self.ui_components.CustomProject.addItems(self.data.keys())
        self.ui_components.CustomProject.currentTextChanged.connect(self.update_textedit)
        # 初始化显示
        if self.ui_components.CustomProject.count() > 0:
            self.update_textedit(self.ui_components.CustomProject.currentText())
        # 创建Completer并配置
        self.completer = QCompleter()
        self.completer.setCaseSensitivity(Qt.CaseInsensitive)
        self.completer.setFilterMode(Qt.MatchContains)
        self.completer.setCompletionMode(QCompleter.PopupCompletion)
        self.completer.setMaxVisibleItems(10)  # 最多显示10个候选项

        # 2. 连接文本变化信号（带防抖）
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.timeout.connect(self.update_completions)
        self.ui_components.FindCountry.textChanged.connect(self.start_search_timer)
        self.ui_components.FindCountry.setCompleter(self.completer)
        # 互斥组
        self.attrb_group = QButtonGroup(self)
        self.attrb_group.setExclusive(True)

        self.attrb_group.addButton(self.ui_components.solar)
        self.attrb_group.addButton(self.ui_components.appsflyer)
        self.attrb_group.addButton(self.ui_components.adjust)

        # 绑定信号
        self.ui_components.solar.toggled.connect(self.on_attrb_checkbox_toggled)
        self.ui_components.appsflyer.toggled.connect(self.on_attrb_checkbox_toggled)
        self.ui_components.adjust.toggled.connect(self.on_attrb_checkbox_toggled)

        # 默认选中「热力」
        self.ui_components.solar.setChecked(True)

        # 提取归因参数
        self.ui_components.CustomGetGuiyinKey.clicked.connect(self.GetGuiyinKey)

    def start_search_timer(self):
        """防抖：延迟300ms触发搜索"""
        self.search_timer.start(300)

    def update_completions(self):
        """根据输入更新补全列表"""
        try:
            country_data = Api_request(pid=self.ui_components.TestApiPid, appid=str(self.ui_components.TestApiPid)[:5],
                                       user=self.username_password['user'],
                                       pwd=self.username_password['pwd']).get_country_list()
            search_text = self.ui_components.FindCountry.text().lower()

            # 匹配三个字段
            matched = [
                f"{item['countryName']} ({item['countryNo']}) - {item['country']}"
                for item in country_data
                if (search_text in item['country'].lower() or
                    search_text in item['countryNo'].lower() or
                    search_text in item['countryName'].lower())
            ]

            # 更新补全模型
            self.completer.setModel(QStringListModel(matched))
            if matched:
                self.completer.complete()  # 显示补全列表
        except Exception as e:
            print(e)

    def ShowLoginWindow(self):
        """执行 ShowLoginWindow 对应的业务逻辑。"""
        import LoginMain

        self.login_window = LoginMain.LoginWindow()
        self.login_window.show()
        self.login_window.login_signal.connect(self.user_info)

    def user_info(self, user, pwd):
        """执行 user_info 对应的业务逻辑。"""
        self.ui_components.LoginButton.setText(f'用户：{user} 登陆成功！！！')
        self.username_password['user'] = user
        self.username_password['pwd'] = pwd

    def QueryDdkMain(self):
        """执行 QueryDdkMain 对应的业务逻辑。"""
        project_id = self.ui_components.TestApiPid.text().strip()
        if not project_id:
            show_message_box('\u63d0\u793a', '\u9879\u76eeid\u4e0d\u80fd\u4e3a\u7a7a')
            return
        if not self.username_password:
            show_message_box('\u63d0\u793a', '\u8bf7\u5148\u767b\u5f55')
            return
        if self.ddk_query_worker is not None and self.ddk_query_worker.isRunning():
            return

        self.ui_components.QueryDdkButton.setEnabled(False)
        self.ddk_query_worker = WorkerDdkQuery(
            self.username_password['user'],
            self.username_password['pwd'],
            project_id,
            self.ui_components.DdkVersionComboBox.currentText(),
            self,
        )
        self.ddk_query_worker.succeeded.connect(self.ShowDdkQueryResult)
        self.ddk_query_worker.failed.connect(self.ShowDdkQueryError)
        self.ddk_query_worker.warning.connect(self.ShowDdkQueryWarning)
        self.ddk_query_worker.finished.connect(self.FinishDdkQuery)
        self.ddk_query_worker.start()

    def ClearDdkMain(self):
        """执行 ClearDdkMain 对应的业务逻辑。"""
        for field_name, _, _ in DDK_RESULT_FIELDS:
            getattr(self.ui_components, field_name).clear()

    def CopyDdkField(self, field_name):
        """执行 CopyDdkField 对应的业务逻辑。"""
        value = getattr(self.ui_components, field_name).text().strip()
        if not value:
            self.show_toast('暂无可复制内容')
            return
        QApplication.clipboard().setText(value)
        self.show_toast('已复制')

    def ShowDdkQueryResult(self, output_text):
        """执行 ShowDdkQueryResult 对应的业务逻辑。"""
        self.ClearDdkMain()
        try:
            response_data = json.loads(output_text)
        except json.JSONDecodeError:
            show_message_box('DDK查询失败', '返回结果不是有效的 JSON 数据')
            return

        ddk_items = self._extract_ddk_items(response_data)
        ddk_item = next(
            (item for item in ddk_items if isinstance(item, dict)),
            None,
        )
        if ddk_item is None:
            show_message_box('提示', '未找到可展示的 DDK 结果')
            return

        has_known_field = False
        for field_name, _, field_names in DDK_RESULT_FIELDS:
            value = next(
                (
                    ddk_item[name]
                    for name in field_names
                    if name in ddk_item and ddk_item[name] not in (None, '')
                ),
                '',
            )
            if field_name == 'DdkVersionResult' and not value:
                value = self.ui_components.DdkVersionComboBox.currentText()
            if value != '':
                has_known_field = True
            getattr(self.ui_components, field_name).setText(str(value))

        if not has_known_field:
            show_message_box('提示', 'DDK 返回结果中未包含可展示字段')

    @staticmethod
    def _extract_ddk_items(response_data):
        """执行 _extract_ddk_items 对应的业务逻辑。"""
        if isinstance(response_data, list):
            return response_data
        if not isinstance(response_data, dict):
            return []
        container = response_data.get('data', response_data)
        if isinstance(container, list):
            return container
        if not isinstance(container, dict):
            return []
        known_keys = {
            'sha1', 'SHA1', 'alias', 'keypass', 'appName', 'gameName', 'app_name',
            'appid', 'appId', 'appID', 'ddVersion', 'dd_version',
            'packageName', 'package_name', 'package', 'secretKey',
            'secret_key', 'ddk', 'key',
        }
        for key in ('list', 'rows', 'records', 'items', 'result', 'data'):
            nested = container.get(key)
            if isinstance(nested, list) and nested:
                return nested
        if known_keys.intersection(container):
            return [container]
        return []

    def ShowDdkQueryError(self, error_text):
        """执行 ShowDdkQueryError 对应的业务逻辑。"""
        show_message_box('DDK\u67e5\u8be2\u5931\u8d25', error_text)

    def ShowDdkQueryWarning(self, warning_text):
        """执行 ShowDdkQueryWarning 对应的业务逻辑。"""
        show_message_box('\u63d0\u793a', warning_text)

    def FinishDdkQuery(self):
        """执行 FinishDdkQuery 对应的业务逻辑。"""
        self.ui_components.QueryDdkButton.setEnabled(True)
        self.ddk_query_worker = None

    def ErrorMsgTips(self, text):
        """执行 ErrorMsgTips 对应的业务逻辑。"""
        self.show_toast(str(text))

    def show_toast(self, message):
        """执行 show_toast 对应的业务逻辑。"""
        toast = ToastLabel(message, self)
        pos = self.mapFromGlobal(QCursor.pos())  # 相对于当前窗口的坐标
        pos.setY(pos.y() - 30)  # 向上偏移
        toast.show_at(self.mapToGlobal(pos))  # 转换回全局坐标

    def disable_button_with_countdown(self, button, seconds, original_text):
        """执行 disable_button_with_countdown 对应的业务逻辑。"""
        button.setEnabled(False)
        self._countdown_time = seconds

        def update_text():
            """执行 update_text 对应的业务逻辑。"""
            if self._countdown_time > 0:
                button.setText(f"冷却中({self._countdown_time}s)")
                self._countdown_time -= 1
            else:
                self._countdown_timer.stop()
                button.setText(original_text)
                button.setEnabled(True)

        self._countdown_timer = QTimer()
        self._countdown_timer.timeout.connect(update_text)
        self._countdown_timer.start(1000)
        update_text()  # 初始化立即调用一次

    def load_json(self, filepath):
        """执行 load_json 对应的业务逻辑。"""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print("读取 JSON 失败:", e)
            return {}

    def update_textedit(self, key):
        """执行 update_textedit 对应的业务逻辑。"""
        value = self.data.get(key, "")
        if isinstance(value, dict):
            text = json.dumps(value, ensure_ascii=False, indent=4)
        else:
            text = str(value)

        self.ui_components.CustomParams.setPlainText(text)

    def V2DataInfo(self):
        """执行 V2DataInfo 对应的业务逻辑。"""
        info = {
            'user': self.username_password['user'],
            'pwd': self.username_password['pwd'],
            'pid': self.ui_components.TestApiPid.text(),
            'firstLock': self.ui_components.V2FirstLock.text(),
            'nqDt': self.ui_components.V2Nqdt.text(),
            'taFd': self.ui_components.V2Tafd.text(),
            'unLockInterval': self.ui_components.V2UnLockInterval.text(),
            'homeInterval': self.ui_components.V2HomeInterval.text(),
            'homeAuto': self.ui_components.V2HomeAuto.text(),
            'taIt': self.ui_components.V2TaIt.text(),
            'taAdIt': self.ui_components.V2TaAdIt.text(),
            'lockSwitch': '1' if self.ui_components.V2LockSwitch.isChecked() else '0',
            'unLockSwitch': '1' if self.ui_components.V2UnlockSwitch.isChecked() else '0',
            'ul_fas': '1' if self.ui_components.V2Ulfas.isChecked() else '0',
            'homeSwitch': '1' if self.ui_components.V2HomeSwitch.isChecked() else '0',
            'h_fas': '1' if self.ui_components.V2Hfas.isChecked() else '0',
            'dianLiangSwitch': '1' if self.ui_components.V2DianliangSwitch.isChecked() else '0',
            'bat_fas': '1' if self.ui_components.V2Batfas.isChecked() else '0',
            'chongdianSwitch': '1' if self.ui_components.V2ChongdianSwitch.isChecked() else '0',
            'power_fas': '1' if self.ui_components.V2Powerfas.isChecked() else '0',
            'wifiSwitch': '1' if self.ui_components.V2WifiSwitch.isChecked() else '0',
            'wf_fas': '1' if self.ui_components.V2Wffas.isChecked() else '0',
            'taSw': '1' if self.ui_components.V2TaSw.isChecked() else '0',
            'ta_fas': '1' if self.ui_components.V2Tafas.isChecked() else '0'
        }
        return info

    def V2AddMain(self):
        """执行 V2AddMain 对应的业务逻辑。"""
        try:
            if self.V2DataInfo()['pid'] == "":
                show_message_box("tips", "项目id不能为空")
            else:

                self.V2AddQueue.put(self.V2DataInfo())
                self.V2AddThread.start()

                # 防连点 + 倒计时按钮文字
                self.disable_button_with_countdown(self.ui_components.V2Add, 2, "新增")

                if self.test_online_time['test_online_time'].time != "-1":
                    self.ui_components.TestApiPid.setEnabled(False)
                    self.ui_components.TestApiPid.setStyleSheet("QLineEdit { border-radius: 20px;\n"
                                                                "font: 14pt \"微软雅黑\";\n"
                                                                "color: rgb(170, 255, 127);background-color: #090808; }")
                    self.setWindowFlag(Qt.WindowCloseButtonHint, False)
                    self.show()

                    if not self.V2CountDownThread.isRunning():
                        self.V2CountDownThread.stop()
                        self.V2CountDownThread.reset_time()
                        self.V2CountDownThread = WorkerV2CountDownMain()
                        self.V2CountDownThread.finished.connect(self.V2ThreadFinished)
                        self.V2CountDownThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def V2DelMain(self):
        """执行 V2DelMain 对应的业务逻辑。"""
        try:
            if self.V2DataInfo()['pid'] == "":
                show_message_box("tips", "项目id不能为空")
            else:
                online_time = self.test_online_time['test_online_time'].time

                if online_time != "-1":
                    self.V2CountDownThread.stop()
                    if self.V2CountDownThread.isRunning():
                        self.V2CountDownThread.terminate()
                        self.V2CountDownThread.wait()
                    self.V2CountDownThread.reset_time()
                    self.ui_components.V2Time.display(f"{online_time}:00")

                self.ui_components.TestApiPid.setEnabled(True)
                self.ui_components.V2Add.setEnabled(True)
                self.ui_components.TestApiPid.setStyleSheet(
                    "QLineEdit { border-radius: 20px;\n"
                    "font: 14pt \"微软雅黑\";\n"
                    "color: rgb(170, 255, 127)}"
                )
                self.setWindowFlag(Qt.WindowCloseButtonHint, True)
                self.show()

                self.disable_button_with_countdown(self.ui_components.V2Del, 2, "删除")

                self.V2DelQueue.put(self.V2DataInfo())
                self.V2DelThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def V2ThreadFinished(self):
        """执行 V2ThreadFinished 对应的业务逻辑。"""
        try:
            online_time = self.test_online_time['test_online_time'].time

            minutes = self.V2CountDownThread.time_left // 60
            seconds = self.V2CountDownThread.time_left % 60
            if minutes < 0 or seconds < 0:
                minutes, seconds = 0, 0
            self.ui_components.V2Time.display(f"{minutes:02}:{seconds:02}")

            if self.V2CountDownThread.time_left < 0 and online_time != "-1":
                self.V2DelMain()
        except Exception as e:
            show_message_box('提示', str(e))

    def DmoDataInfo(self):
        """执行 DmoDataInfo 对应的业务逻辑。"""
        info = {}
        info['user'] = self.username_password['user']
        info['pwd'] = self.username_password['pwd']
        info['pid'] = self.ui_components.TestApiPid.text()
        info['rate'] = self.ui_components.DmoRate.text()
        info['atTime'] = self.ui_components.DmoAtTime.text()
        return info

    def DmoAddMain(self):
        """执行 DmoAddMain 对应的业务逻辑。"""
        try:
            if self.DmoDataInfo()['pid'] == "":
                show_message_box("tips", "项目id不能为空")
            else:
                self.DmoAddQueue.put(self.DmoDataInfo())
                self.DmoAddThread.start()

                self.disable_button_with_countdown(self.ui_components.DmoAdd, 2, "新增")

                if self.test_online_time['test_online_time'].time != "-1":
                    self.ui_components.TestApiPid.setEnabled(False)
                    self.ui_components.TestApiPid.setStyleSheet("QLineEdit { border-radius: 20px;\n"
                                                                "font: 14pt \"微软雅黑\";\n"
                                                                "color: rgb(170, 255, 127);background-color: #090808; }")
                    self.setWindowFlag(Qt.WindowCloseButtonHint, False)
                    self.show()

                    if not self.DmoCountDownThread.isRunning():
                        self.DmoCountDownThread.stop()
                        self.DmoCountDownThread.reset_time()
                        self.DmoCountDownThread = WorkerDmoCountDownMain()
                        self.DmoCountDownThread.finished.connect(self.DmoThreadFinished)
                        self.DmoCountDownThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def DmoDelMain(self):
        """执行 DmoDelMain 对应的业务逻辑。"""
        try:
            if self.DmoDataInfo()['pid'] == "":
                show_message_box("tips", "项目id不能为空")
            else:
                online_time = self.test_online_time['test_online_time'].time

                # 仅在不是 -1 时处理倒计时相关
                if online_time != "-1":
                    self.DmoCountDownThread.stop()
                    if self.DmoCountDownThread.isRunning():
                        self.DmoCountDownThread.terminate()
                        self.DmoCountDownThread.wait()
                    self.DmoCountDownThread.reset_time()
                    self.ui_components.DmoTime.display(f"{online_time}:00")

                # 恢复界面状态，无论是否为 -1 都执行
                self.ui_components.TestApiPid.setEnabled(True)
                self.ui_components.DmoAdd.setEnabled(True)
                self.ui_components.TestApiPid.setStyleSheet(
                    "QLineEdit { border-radius: 20px;\n"
                    "font: 14pt \"微软雅黑\";\n"
                    "color: rgb(170, 255, 127)}"
                )
                self.setWindowFlag(Qt.WindowCloseButtonHint, True)
                self.show()

                self.disable_button_with_countdown(self.ui_components.DmoDel, 2, "删除")

                # 删除操作始终执行
                self.DmoDelQueue.put(self.DmoDataInfo())
                self.DmoDelThread.start()

        except Exception as e:
            show_message_box('提示', str(e))

    def DmoThreadFinished(self):
        """执行 DmoThreadFinished 对应的业务逻辑。"""
        try:
            online_time = self.test_online_time['test_online_time'].time

            minutes = self.DmoCountDownThread.time_left // 60
            seconds = self.DmoCountDownThread.time_left % 60
            if minutes < 0 or seconds < 0:
                minutes, seconds = 0, 0
            self.ui_components.DmoTime.display(f"{minutes:02}:{seconds:02}")

            # 倒计时完成且不是 -1，才执行删除
            if self.DmoCountDownThread.time_left < 0 and online_time != "-1":
                self.DmoDelMain()
        except Exception as e:
            show_message_box('提示', str(e))

    def CustomAddMain(self):
        """执行 CustomAddMain 对应的业务逻辑。"""
        try:
            params_text = self.ui_components.CustomParams.toPlainText()

            if self.ui_components.TestApiPid.text() == '':
                show_message_box("tips", "项目id不能为空")
                return

            try:
                # 解析 params
                self.params = json.loads(params_text)

                # 组装 info
                self.custom_info = {
                    'pwd': self.username_password['pwd'],
                    'user': self.username_password['user'],
                    'pid': self.ui_components.TestApiPid.text(),
                    'params': self.params,
                    'country': self.ui_components.FindCountry.text()
                }
                # 每次提交时读取 token 并生成 JSON
                token = self.ui_components.CustomGuiyinKey.text().strip()
                if token:
                    self.custom_info['guiyin_token'] = json.dumps({
                        "type": getattr(self, "sdk_type", "solar"),  # 默认 solar
                        "app_token": token
                    }, ensure_ascii=False)

                self.CustomAddQueue.put(self.custom_info)
                self.CustomAddThread.start()

                # 防连点 + 倒计时按钮文字
                self.disable_button_with_countdown(self.ui_components.CustomAdd, 2, "新增")

                if self.test_online_time['test_online_time'].time != "-1":
                    self.ui_components.TestApiPid.setEnabled(False)
                    self.ui_components.TestApiPid.setStyleSheet(
                        "QLineEdit { border-radius: 20px;\n"
                        "font: 14pt \"微软雅黑\";\n"
                        "color: rgb(170, 255, 127);background-color: #090808; }"
                    )
                    self.setWindowFlag(Qt.WindowCloseButtonHint, False)
                    self.show()

                    if not self.CustomCountDownThread.isRunning():
                        self.CustomCountDownThread.stop()
                        self.CustomCountDownThread.reset_time()
                        self.CustomCountDownThread = WorkerCustomCountDownMain()
                        self.CustomCountDownThread.finished.connect(self.CustomThreadFinished)
                        self.CustomCountDownThread.start()

            except json.JSONDecodeError as e:
                show_message_box("格式错误", f"输入内容不是合法的 JSON 格式：\n{e}")

        except Exception as e:
            show_message_box('提示', str(e))

    def CustomDelMain(self):
        """执行 CustomDelMain 对应的业务逻辑。"""
        try:
            if self.ui_components.TestApiPid.text() == '':
                show_message_box("tips", "项目id不能为空")
            else:
                online_time = self.test_online_time['test_online_time'].time
                custom_del_info = {
                    'pwd': self.username_password['pwd'],
                    'user': self.username_password['user'],
                    'pid': self.ui_components.TestApiPid.text(),
                }
                # 如果不是 -1，才执行倒计时线程的停止和 UI 时间显示更新
                if online_time != "-1":
                    self.CustomCountDownThread.stop()
                    if self.CustomCountDownThread.isRunning():
                        self.CustomCountDownThread.terminate()
                        self.CustomCountDownThread.wait()
                    self.CustomCountDownThread.reset_time()
                    self.ui_components.CustomTime.display(f"{online_time}:00")

                # 恢复界面状态（无论是否为 -1，都执行）
                self.ui_components.TestApiPid.setEnabled(True)
                self.ui_components.CustomAdd.setEnabled(True)
                self.ui_components.TestApiPid.setStyleSheet(
                    "QLineEdit { border-radius: 20px;\n"
                    "font: 14pt \"微软雅黑\";\n"
                    "color: rgb(170, 255, 127)}"
                )
                self.setWindowFlag(Qt.WindowCloseButtonHint, True)
                self.show()  # 更新窗口属性

                self.disable_button_with_countdown(self.ui_components.CustomDel, 2, "删除")

                # 删除操作始终执行
                self.CustomDelQueue.put(custom_del_info)
                self.CustomDelThread.start()

        except Exception as e:
            show_message_box('提示', str(e))

    def CustomThreadFinished(self):
        """执行 CustomThreadFinished 对应的业务逻辑。"""
        try:
            minutes = self.CustomCountDownThread.time_left // 60
            seconds = self.CustomCountDownThread.time_left % 60
            if minutes < 0 or seconds < 0:
                minutes, seconds = 0, 0
            self.ui_components.CustomTime.display(f"{minutes:02}:{seconds:02}")

            if self.CustomCountDownThread.time_left < 0:
                online_time = self.test_online_time['test_online_time'].time
                if online_time != "-1":
                    self.CustomDelMain()
        except Exception as e:
            show_message_box('提示', str(e))

    def on_attrb_checkbox_toggled(self, checked):
        """执行 on_attrb_checkbox_toggled 对应的业务逻辑。"""
        if not checked:
            return

        sender = self.sender()

        # 互斥：选中一个，其他取消选中
        for cb in (self.ui_components.solar,
                   self.ui_components.appsflyer,
                   self.ui_components.adjust):
            if cb is not sender:
                cb.setChecked(False)

        # 保存当前选中的 sdk_type
        if sender is self.ui_components.solar:
            self.sdk_type = "solar"
        elif sender is self.ui_components.appsflyer:
            self.sdk_type = "appsflyer"
        else:
            self.sdk_type = "adjust"

    def GetGuiyinKey(self):
        """执行 GetGuiyinKey 对应的业务逻辑。"""
        pid = self.ui_components.TestApiPid.text()
        if pid == '':
            show_message_box("tips", "项目id不能为空")
        else:
            OldVigame(pid)
            #  num = ''
            # 方法1: 从moduleData字符串中直接提取
            module_data = OldVigame(pid)['data']['moduleData']
            # 使用更精确的查找方法
            adjust_token = None
            for item in module_data.split('#'):
                parts = item.split(';')
                if len(parts) >= 4 and parts[0] == 'track' and parts[1] == 'adjust' and parts[2] == 'ADJUST_TOKEN':
                    adjust_token = parts[3]
                    break
            self.ui_components.CustomGuiyinKey.setText(adjust_token)
            print(f"ADJUST_TOKEN: {adjust_token}")

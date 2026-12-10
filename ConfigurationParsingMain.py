# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

import base64
import requests
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtGui import QColor, QTextCharFormat, QTextCursor
from PyQt5.QtWidgets import QApplication, QWidget, QTextEdit
import json
from ConfigurationParsing import Ui_Form
from OnlineConfig import OnlineCfg
import MapAndAes
import MushLite
from ShowMsgBox import show_message_box


class MapToPlainTextWorker(QThread):
    result_ready = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, appid, rule_version, parent=None):
        super().__init__(parent)
        self.appid = appid
        self.rule_version = rule_version

    def run(self):
        urls = [
            "https://ttt.careduka.com/rdd/keymaps?cat=cfgapi",
            "https://ttt.careduka.com/rdd/keymaps?cat=launch",
            "https://ttt.careduka.com/rdd/keymaps?cat=rkcol"
        ]
        try:
            mapping_table = MapAndAes.merge_and_map(
                urls, self.appid, self.rule_version, timeout=10
            )
            self.result_ready.emit(mapping_table)
        except requests.RequestException as error:
            self.failed.emit(f"获取映射表失败：{error}")
        except Exception as error:
            self.failed.emit(f"转换明文失败：{error}")

class ConfigurationParsingController(QWidget):
    """ConfigurationParsingController 的业务处理类。"""
    def __init__(self):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.ui_components = Ui_Form()
        self.ui_components.setupUi(self)  # 直接设置UI到当前widget
        self._map_to_plain_worker = None
        self._search_states = {
            "custom_info": {
                "input": self.ui_components.FindCustomInfo,
                "output": self.ui_components.CustomInfo,
                "counter": self.ui_components.CustomInfoSearchCount,
            },
            "map": {
                "input": self.ui_components.FindMapKey,
                "output": self.ui_components.ShowText,
                "counter": self.ui_components.MapSearchCount,
            },
            "aes": {
                "input": self.ui_components.FindAesKey,
                "output": self.ui_components.ForAesText,
                "counter": self.ui_components.AesSearchCount,
            },
            "mush": {
                "input": self.ui_components.FindMush,
                "output": self.ui_components.MushOutput,
                "counter": self.ui_components.MushSearchCount,
            },
        }
        for state in self._search_states.values():
            state["matches"] = []
            state["index"] = -1
        self._apply_map_rule_radio_style()
        self.setup_connections()
        self.ui_components.FindCustomInfo.setPlaceholderText("输入关键字实时搜索...")
        self.ui_components.FindAesKey.setPlaceholderText("输入关键字实时搜索...")
        self.ui_components.FindMapKey.setPlaceholderText("输入关键字实时搜索...")
        self.ui_components.FindMush.setPlaceholderText("输入关键字实时搜索...")
        placeholder_style = (
            "QLineEdit { color: white; }"
            "QLineEdit::placeholder { color: #919314; }"
        )
        self.ui_components.FindCustomInfo.setStyleSheet(
            self.ui_components.FindCustomInfo.styleSheet() + placeholder_style
        )
        self.ui_components.FindAesKey.setStyleSheet(
            self.ui_components.FindAesKey.styleSheet() + placeholder_style
        )
        self.ui_components.FindMapKey.setStyleSheet(
            self.ui_components.FindMapKey.styleSheet() + placeholder_style
        )
        self.ui_components.FindMush.setStyleSheet(
            self.ui_components.FindMush.styleSheet() + placeholder_style
        )

    @staticmethod
    def _apply_map_rule_radio_style():
        """执行 _apply_map_rule_radio_style 对应的业务逻辑。"""
        app = QApplication.instance()
        if app is None or app.property("map_rule_radio_style_applied"):
            return

        app.setStyleSheet(app.styleSheet() + """
QRadioButton#MapRuleV1::indicator:unchecked,
QRadioButton#MapRuleV2::indicator:unchecked {
    width: 16px;
    height: 16px;
    border: 1px solid #B0B0B0;
    border-radius: 8px;
    background-color: white;
}
QRadioButton#MapRuleV1::indicator:checked,
QRadioButton#MapRuleV2::indicator:checked {
    width: 16px;
    height: 16px;
    border: 1px solid #D4A800;
    border-radius: 8px;
    background-color: #FFD700;
}
""")
        app.setProperty("map_rule_radio_style_applied", True)
    def setup_connections(self):
        """执行 setup_connections 对应的业务逻辑。"""
        self.ui_components.GetCustomInfo.clicked.connect(self.GetCustomInfoMain)
        self.ui_components.CustomInfoForMapAndAes.clicked.connect(self.CustomInfoForMapAndAesMain)
        self.ui_components.aesEncode.clicked.connect(self.aesEncodeMain)
        self.ui_components.aesDecode.clicked.connect(self.aesDecodeMain)
        self.ui_components.FormatJsonForAesEncode.clicked.connect(self.FormatJsonForAesEncodeMain)
        self.ui_components.FormatJsonForAesDecode.clicked.connect(self.FormatJsonForAesDecodeMain)
        self.ui_components.TextForMap.clicked.connect(self.TextForMapMain)
        self.ui_components.MapForText.clicked.connect(self.MapForTextMain)
        self.ui_components.FormatJsonForInputMap.clicked.connect(self.FormatJsonForInputMapMain)
        self.ui_components.FormatJsonForShowMap.clicked.connect(self.FormatJsonForShowMapMain)
        self.ui_components.MushDecode.clicked.connect(self.MushDecodeMain)
        self.ui_components.MushEncode.clicked.connect(self.MushEncodeMain)
        self.ui_components.MushFormatJson.clicked.connect(self.MushFormatJsonMain)
        self.ui_components.MushFormatInputJson.clicked.connect(self.MushFormatInputJsonMain)
        self.ui_components.MushRiskControl.clicked.connect(self.MushRiskControlMain)
        for search_key, state in self._search_states.items():
            state["input"].textChanged.connect(
                lambda _text, key=search_key: self._update_search(key)
            )
            state["input"].returnPressed.connect(
                lambda key=search_key: self._find_next_search_match(key)
            )
            state["output"].textChanged.connect(
                lambda key=search_key: self._update_search(key)
            )
            self._update_search(search_key)

    def _update_search(self, search_key):
        """更新搜索匹配、高亮和计数。"""
        state = self._search_states[search_key]
        keyword = state["input"].text()
        document = state["output"].document()
        matches = []
        if keyword:
            start = QTextCursor(document)
            while True:
                match = document.find(keyword, start)
                if match.isNull():
                    break
                matches.append(match)
                start = QTextCursor(match)
                start.setPosition(match.selectionEnd())

        state["matches"] = matches
        state["index"] = 0 if matches else -1
        self._show_search_matches(state)

    def _find_next_search_match(self, search_key):
        """回车时跳转到下一处匹配，并在末尾循环。"""
        state = self._search_states[search_key]
        if not state["matches"]:
            self._update_search(search_key)
            return
        state["index"] = (state["index"] + 1) % len(state["matches"])
        self._show_search_matches(state)

    def _show_search_matches(self, state):
        """显示所有匹配项并突出当前匹配项。"""
        output = state["output"]
        matches = state["matches"]
        current_index = state["index"]
        selections = []
        normal_format = QTextCharFormat()
        normal_format.setBackground(QColor("#FFD700"))
        normal_format.setForeground(QColor("#000000"))
        current_format = QTextCharFormat()
        current_format.setBackground(QColor("#FF8C00"))
        current_format.setForeground(QColor("#000000"))

        for index, cursor in enumerate(matches):
            selection = QTextEdit.ExtraSelection()
            selection.cursor = cursor
            selection.format = current_format if index == current_index else normal_format
            selections.append(selection)

        output.setExtraSelections(selections)
        if matches:
            output.setTextCursor(matches[current_index])
            output.ensureCursorVisible()
            count_text = f"{current_index + 1}/{len(matches)}"
        else:
            count_text = "0/0"
        state["counter"].setText(count_text)



    def PidInfo(self,num):
        """执行 PidInfo 对应的业务逻辑。"""
        old_url = f'http://dnsdk.vimedia.cn:8090/v5/FromConfigInfo?singleid={num}'
        res = requests.get(old_url)
        return res.json()

    def format_params(self, params_json):
        """执行 format_params 对应的业务逻辑。"""
        try:
            # 尝试解析JSON
            params = json.loads(params_json)
            # 使用 json.dumps 进行格式化，indent 参数控制缩进
            formatted = json.dumps(params, indent=2, ensure_ascii=False)
            return formatted
        except json.JSONDecodeError:
            # 如果不是有效的JSON，直接返回原文本
            return params_json
        except Exception as e:
            # 其他异常情况
            return f"格式化参数时出错: {str(e)}\n\n原始数据:\n{params_json}"

    def MushDecodeMain(self):
        """执行 MushDecodeMain 对应的业务逻辑。"""
        try:
            encoded_data = ''.join(self.ui_components.MushInput.toPlainText().split())
            if not encoded_data:
                raise ValueError("请输入需要解密的 Mush Base64 密文")
            encrypted_data = base64.b64decode(encoded_data, validate=True)
            decrypted_data = MushLite.decode(encrypted_data)
            self.ui_components.MushOutput.setPlainText(decrypted_data.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as error:
            show_message_box("tips", f"MUSH 解密失败：{error}")

    def MushEncodeMain(self):
        """执行 MushEncodeMain 对应的业务逻辑。"""
        try:
            raw_data = self.ui_components.MushInput.toPlainText()
            if not raw_data:
                raise ValueError("请输入需要加密的内容")
            encrypted_data = MushLite.encode(raw_data)
            self.ui_components.MushOutput.setPlainText(
                base64.b64encode(encrypted_data).decode("ascii")
            )
        except ValueError as error:
            show_message_box("tips", f"MUSH 加密失败：{error}")

    def MushFormatJsonMain(self):
        """执行 MushFormatJsonMain 对应的业务逻辑。"""
        formatted_info = self.format_params(self.ui_components.MushOutput.toPlainText())
        self.ui_components.MushOutput.setPlainText(formatted_info)

    def MushFormatInputJsonMain(self):
        """格式化MUSH输入框中的JSON。"""
        input_text = self.ui_components.MushInput.toPlainText().strip()
        if not input_text:
            return

        try:
            parsed_json = json.loads(input_text)
        except json.JSONDecodeError:
            try:
                encoded_data = "".join(input_text.split())
                encrypted_data = base64.b64decode(encoded_data, validate=True)
                decoded_text = MushLite.decode(encrypted_data).decode("utf-8")
                parsed_json = json.loads(decoded_text)
            except (ValueError, UnicodeDecodeError) as error:
                show_message_box("tips", f"输入内容不是有效JSON或MUSH Base64 JSON：{error}")
                return

        formatted_info = json.dumps(parsed_json, indent=2, ensure_ascii=False)
        self.ui_components.MushInput.setPlainText(formatted_info)

    def MushRiskControlMain(self):
        """将预设风控配置填入MUSH输入框。"""
        self.ui_components.MushInput.setPlainText(
            "rtz607mYvwDV/pa61PHLX51+gZ4C2kSIwP7A8Yi0jSzNM8PYB8dAjtqDirLa895nmzPV2ATcSsnZtYi2yvDecpU/jpQP3EKOyv7W8d7z1mTcK82CE9YPmv4R7/prri3n"
        )

    def aes_key(self):
        """执行 aes_key 对应的业务逻辑。"""
        pid = self.ui_components.ParsingPid.text()
        chan = self.PidInfo(pid)['data']['channelTag']
        appid = pid[:5]
        key = f"{appid}_{chan}0000"
        return key

    def GetCustomInfoMain(self):
        """执行 GetCustomInfoMain 对应的业务逻辑。"""
        try:
            pid = self.ui_components.ParsingPid.text()
            chan = self.PidInfo(pid)['data']['channelTag']
            appid = pid[:5]
            config = OnlineCfg(appid=appid, cha=chan, pid=pid).custom_pid()
            # 鏍煎紡鍖栧弬鏁颁俊鎭?
            formatted_info = self.format_params(config[0]['params'])
            self.ui_components.CustomInfo.setText(formatted_info)

        except Exception as e:
            show_message_box("tips", str(e))
            # 鍑洪敊鏃舵樉绀哄師濮嬫暟鎹?
            if 'config' in locals() and config:
                self.ui_components.CustomInfo.setText(config[0]['params'])
            else:
                self.ui_components.CustomInfo.setText(f"获取配置失败: {str(e)}")

    def CustomInfoForMapAndAesMain(self):
        """执行 CustomInfoForMapAndAesMain 对应的业务逻辑。"""
        text = self.ui_components.CustomInfo.toPlainText()
        pid = self.ui_components.ParsingPid.text()
        appid = pid[:5]
        mapped_json, key_mapping = MapAndAes.map_json_keys(text, appid)
        self.ui_components.MapJson.setText(json.dumps(mapped_json, indent=2, ensure_ascii=False))
        encrypted_data = MapAndAes.encrypt_json_data(mapped_json, self.aes_key(), self.aes_key())
        self.ui_components.AesCode.setText("fk_test_config:" + encrypted_data)

    def aesEncodeMain(self):
        """执行 aesEncodeMain 对应的业务逻辑。"""
        pid = self.ui_components.ParsingPid.text()
        appid = pid[:5]
        chan = self.PidInfo(pid)['data']['channelTag']
        aes_key = f"{appid}_{chan}0000"
        aes_iv = f"{appid}_{chan}0000"
        mapped_json = self.ui_components.ToAesText.toPlainText()
        # 加密映射后的JSON数据
        encrypted_data =MapAndAes.encrypt_str(mapped_json, aes_key, aes_iv)
        self.ui_components.ForAesText.setText(encrypted_data)

    def aesDecodeMain(self):
        """执行 aesDecodeMain 对应的业务逻辑。"""
        pid = self.ui_components.ParsingPid.text()
        appid = pid[:5]
        chan = self.PidInfo(pid)['data']['channelTag']
        aes_key = f"{appid}_{chan}0000"
        aes_iv = f"{appid}_{chan}0000"
        mapped_json = self.ui_components.ToAesText.toPlainText()
        try:
            crypto = MapAndAes.AESCrypto(aes_key, aes_iv)
            decrypted_data = crypto.decrypt(mapped_json)
            decrypted_json = json.loads(decrypted_data)
            json_str = json.dumps(decrypted_json, ensure_ascii=False)
            self.ui_components.ForAesText.setText(json_str)
        except Exception as e:
            show_message_box("tips", str(e))

    def FormatJsonForAesEncodeMain(self):
        """执行 FormatJsonForAesEncodeMain 对应的业务逻辑。"""
        formatted_info = self.format_params(self.ui_components.ToAesText.toPlainText())
        self.ui_components.ToAesText.setText(formatted_info)

    def FormatJsonForAesDecodeMain(self):
        """执行 FormatJsonForAesDecodeMain 对应的业务逻辑。"""
        formatted_info = self.format_params(self.ui_components.ForAesText.toPlainText())
        self.ui_components.ForAesText.setText(formatted_info)

    def _selected_map_rule_version(self):
        """执行 _selected_map_rule_version 对应的业务逻辑。"""
        return 2 if self.ui_components.MapRuleV2.isChecked() else 1

    def TextForMapMain(self):
        """执行 TextForMapMain 对应的业务逻辑。"""
        text = self.ui_components.InputText.toPlainText()
        pid = self.ui_components.ParsingPid.text()
        appid = pid[:5]
        mapped_json, key_mapping = MapAndAes.map_json_keys(
            text, appid, self._selected_map_rule_version()
        )
        self.ui_components.ShowText.setText(json.dumps(mapped_json, indent=2, ensure_ascii=False))

    def MapForTextMain(self):
        """将映射后的 JSON 转换为明文 JSON。"""
        text = self.ui_components.InputText.toPlainText()
        pid = self.ui_components.ParsingPid.text()
        appid = pid[:5]

        try:
            mapped_json = json.loads(text)
        except Exception:
            self.ui_components.ShowText.setText("输入的JSON格式不正确")
            return

        if not isinstance(mapped_json, dict):
            self.ui_components.ShowText.setText("输入的JSON必须是对象")
            return

        self.ui_components.MapForText.setEnabled(False)
        self.ui_components.MapForText.setText("正在转明文...")
        worker = MapToPlainTextWorker(
            appid, self._selected_map_rule_version(), self
        )
        worker.result_ready.connect(
            lambda mapping_table: self._show_restored_mapping(mapped_json, mapping_table)
        )
        worker.failed.connect(self.ui_components.ShowText.setText)
        worker.finished.connect(self._finish_map_to_plain)
        worker.finished.connect(worker.deleteLater)
        self._map_to_plain_worker = worker
        worker.start()

    def _show_restored_mapping(self, mapped_json, mapping_table):
        restored_json = MapAndAes.reverse_mapped_json_with_table(mapped_json, mapping_table)
        self.ui_components.ShowText.setText(json.dumps(restored_json, indent=2, ensure_ascii=False))

    def _finish_map_to_plain(self):
        self.ui_components.MapForText.setEnabled(True)
        self.ui_components.MapForText.setText("映射后转明文")
        self._map_to_plain_worker = None
    def FormatJsonForInputMapMain(self):
        """执行 FormatJsonForInputMapMain 对应的业务逻辑。"""
        formatted_info = self.format_params(self.ui_components.InputText.toPlainText())
        self.ui_components.InputText.setText(formatted_info)

    def FormatJsonForShowMapMain(self):
        """执行 FormatJsonForShowMapMain 对应的业务逻辑。"""
        formatted_info = self.format_params(self.ui_components.ShowText.toPlainText())
        self.ui_components.ShowText.setText(formatted_info)


# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

from PyQt5.QtWidgets import (
    QWidget,
    QMessageBox,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QFrame,
    QSizePolicy,
    QComboBox,
    QListView,
    QTextEdit,
)
import ExtractSettingInfo
from FindPathForTools import find_settinginfo_path
from GetThemeColor import get_primary_color_from_theme
from MapAndAes import map_json_keys
from OnlineSelectFrame import Ui_Form
from queue import Queue
from PyQt5.QtGui import QTextOption
from PyQt5.QtCore import Qt
from WorkerAdSelect import WorkerAdSelect
from WorkerOnlineConfigOneself import WorkerOnlineConfigOneselfMain
from LoadingWindows import LoadingDialog  # 导入 LoadingDialog 类
from ShowMsgBox import show_message_box
from MultiPlatformAdConfig import OldVigame, get_new_server_info, get_ad_info, get_new_host
import json
import base64
import time
import os
import requests


class OnlineSelectController(QWidget):  # 继承自QWidget
    """在线配置选择窗口的交互控制器。"""

    def __init__(self):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.ui_components = Ui_Form()
        self.ui_components.setupUi(self)  # 直接设置UI到当前widget
        self.loadingDialog = LoadingDialog(self)
        self.mp_v4_controls = {}
        self.mp_global_controls = {}
        # 暂时隐藏旧的“多投放平台广告查询”页面。
        query_tab_index = self.ui_components.tabWidget_2.indexOf(self.ui_components.tab)
        if query_tab_index >= 0:
            self.ui_components.tabWidget_2.removeTab(query_tab_index)
        # 暂时停用“多投放平台广告查询V4”页面，保留全局查询页。
        # self._build_multi_platform_v4_tab()
        self._build_multi_platform_global_tab()
        self.setup_styles()
        self.setup_connections()

    def setup_styles(self):
        """执行 setup_styles 对应的业务逻辑。"""
        color = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')['checkbox_info'].info
        colors = color['color']
        style_color = get_primary_color_from_theme(f'{colors}.xml')
        self.primary_style_color = style_color
        lineedit_style = f"""
                                QLineEdit {{
                                    border-radius: 10px;
                                    font: 10pt "微软雅黑";
                                    color: {style_color};
                                    background-color: #333333;
                                    border: 2px solid #555555;
                                    padding: 5px;
                                }}
                                /* 焦点状态仅改变边框，不影响文字颜色 */
                                QLineEdit:focus {{
                                    border: 2px solid {style_color};
                                }}
                """

        # 公共样式
        combo_style = f"""
                    QComboBox {{
                        border-radius: 20px;
                        font: 12pt "微软雅黑";
                        color: {style_color};
                        background-color: #333333;
                        border: 2px solid #555555;
                        padding: 4px 10px;
                        min-height: 28px;
                        selection-background-color: #3C3F41;
                        selection-color: {style_color};
                    }}
                    QComboBox QAbstractItemView {{
                        font: 12pt "微软雅黑";
                        color: {style_color};
                        background-color: #000000;
                        outline: 0px;
                        border: 2px solid #555555;
                        selection-background-color: #3C3F41;
                        selection-color: {style_color};
                    }}
                    QComboBox QAbstractItemView::item {{
                        min-height: 28px;
                        padding-left: 8px;
                        padding-right: 8px;
                    }}
                    QComboBox QAbstractItemView::item:hover {{
                        background-color: #2F2F2F;
                    }}
                    QComboBox QAbstractItemView::item:selected {{
                        background-color: #3C3F41;
                        color: {style_color};
                    }}
                    QComboBox::drop-down {{
                        border: 0px;
                        width: 24px;
                    }}
                    QComboBox::down-arrow {{
                        width: 12px;
                        height: 12px;
                    }}
                """
        textedit_style = f"""
                    QTextEdit {{
                        border-radius: 20px;
                        font: 12pt "微软雅黑";
                        color: {style_color};
                        background-color: #333333;
                        border: 2px solid #555555;
                        padding: 5px;
                    }}
                    QTextEdit:focus {{
                        border: 2px solid {style_color};
                    }}
                """

        mp_v4_line_edits = []
        mp_v4_combos = []
        if self.mp_v4_controls:
            mp_v4_line_edits = [
                self.mp_v4_controls.get("pid"),
                self.mp_v4_controls.get("channel"),
                self.mp_v4_controls.get("install_time"),
                self.mp_v4_controls.get("request_time"),
            ]
            mp_v4_combos = [
                self.mp_v4_controls.get("aod"),
                self.mp_v4_controls.get("ip"),
            ]

        for line in [
            self.ui_components.SelectPrid,
            self.ui_components.SelectChan,
            self.ui_components.OneselfPid,
            self.ui_components.Oneselfchan,
            self.ui_components.MP_pid,
            self.ui_components.MP_ad_app_id,
            self.ui_components.MP_ad_center,
            self.ui_components.MP_ad_app_key,
            self.ui_components.MP_AOD_value,
            self.ui_components.MP_channel,
            self.ui_components.InstallTime,
            self.ui_components.MP_requess_time
        ] + [line for line in mp_v4_line_edits if line]:
            line.setStyleSheet(lineedit_style)

        # 应用样式
        for combo in [
            self.ui_components.MP_AOD,
            self.ui_components.MP_IP
        ] + [combo for combo in mp_v4_combos if combo]:
            combo.setStyleSheet(combo_style)
        self.multi_lineedit_style = lineedit_style
        self.multi_textedit_style = textedit_style
        self.multi_combo_style = combo_style
        self._apply_v4_styles()
        self._apply_global_styles()

    def _build_multi_platform_v4_tab(self):
        """执行 _build_multi_platform_v4_tab 对应的业务逻辑。"""
        self.mp_v4_tab = QWidget()
        self.mp_v4_tab.setObjectName("mp_v4_tab")
        outer_layout = QVBoxLayout(self.mp_v4_tab)
        outer_layout.setObjectName("mp_v4_outer_layout")

        top_row = QHBoxLayout()
        top_row.setObjectName("mp_v4_top_row")
        top_items = []
        for text, kind in [
            ("项目ID：", "label"),
            ("pid", "line"),
            ("渠道：", "label"),
            ("channel", "line"),
            ("模拟归因渠道：", "label"),
            ("aod", "combo"),
            ("模拟地区：", "label"),
            ("ip", "combo"),
            ("查询", "button"),
            ("清空", "button"),
        ]:
            if kind == "label":
                widget = QLabel(text, self.mp_v4_tab)
                widget.setStyleSheet('font: 12pt "幼圆";')
                widget.setAlignment(Qt.AlignCenter)
            elif kind == "line":
                widget = QLineEdit(self.mp_v4_tab)
                widget.setMinimumSize(0, 40)
                widget.setStyleSheet('border-radius: 20px;\nfont: 14pt "微软雅黑";')
            elif kind == "combo":
                widget = QComboBox(self.mp_v4_tab)
            else:
                widget = QPushButton(text, self.mp_v4_tab)
                widget.setMinimumSize(0, 40)
                widget.setStyleSheet('QPushButton{border-radius:10px;font: 14pt "幼圆";}')
            top_row.addWidget(widget)
            top_items.append(widget)

        top_row.setStretch(0, 1)
        top_row.setStretch(1, 2)
        top_row.setStretch(2, 1)
        top_row.setStretch(3, 2)
        top_row.setStretch(4, 2)
        top_row.setStretch(5, 2)
        top_row.setStretch(6, 2)
        top_row.setStretch(7, 2)
        top_row.setStretch(8, 2)
        top_row.setStretch(9, 2)
        outer_layout.addLayout(top_row)

        second_row = QHBoxLayout()
        second_row.setObjectName("mp_v4_second_row")
        label_install = QLabel("模拟安装时间戳：", self.mp_v4_tab)
        label_install.setStyleSheet('font: 12pt "幼圆";')
        label_install.setAlignment(Qt.AlignCenter)
        second_row.addWidget(label_install)
        install_time_edit = QLineEdit(self.mp_v4_tab)
        install_time_edit.setMinimumSize(0, 40)
        install_time_edit.setStyleSheet('border-radius: 20px;\nfont: 14pt "微软雅黑";')
        second_row.addWidget(install_time_edit)
        new_user_button = QPushButton("模拟新用户", self.mp_v4_tab)
        new_user_button.setMinimumSize(0, 40)
        new_user_button.setStyleSheet('QPushButton{border-radius:10px;font: 14pt "幼圆";}')
        second_row.addWidget(new_user_button)
        all_user_button = QPushButton("模拟全局用户", self.mp_v4_tab)
        all_user_button.setMinimumSize(0, 40)
        all_user_button.setStyleSheet('QPushButton{border-radius:10px;font: 14pt "幼圆";}')
        second_row.addWidget(all_user_button)
        second_row.addStretch(1)
        outer_layout.addLayout(second_row)

        request_row = QHBoxLayout()
        request_row.setObjectName("mp_v4_request_row")
        request_label = QLabel("请求时间戳：", self.mp_v4_tab)
        request_label.setStyleSheet('font: 12pt "幼圆";')
        request_label.setAlignment(Qt.AlignCenter)
        request_row.addWidget(request_label)
        request_time_edit = QLineEdit(self.mp_v4_tab)
        request_time_edit.setMinimumSize(0, 40)
        request_time_edit.setStyleSheet('border-radius: 20px;\nfont: 14pt "微软雅黑";')
        request_row.addWidget(request_time_edit)
        request_row.addStretch(1)
        outer_layout.addLayout(request_row)

        platform_title = QLabel("平台信息", self.mp_v4_tab)
        platform_title.setStyleSheet('font: 12pt "幼圆";')
        outer_layout.addWidget(platform_title)

        platform_scroll = QScrollArea(self.mp_v4_tab)
        platform_scroll.setWidgetResizable(True)
        platform_scroll.setFrameShape(QFrame.NoFrame)
        platform_scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        platform_panel = QWidget()
        platform_layout = QVBoxLayout(platform_panel)
        platform_layout.setObjectName("mp_v4_platform_layout")
        platform_placeholder = QLabel("暂无平台信息", platform_panel)
        platform_placeholder.setAlignment(Qt.AlignCenter)
        platform_placeholder.setStyleSheet('font: 12pt "幼圆";')
        platform_layout.addWidget(platform_placeholder)
        platform_layout.addStretch(1)
        platform_scroll.setWidget(platform_panel)
        outer_layout.addWidget(platform_scroll, 1)

        ad_row = QHBoxLayout()
        ad_row.setObjectName("mp_v4_ad_row")
        ad_slots = {}
        for label_text, key in [
            ("splash广告：", "splash"),
            ("video广告：", "video"),
            ("plaque广告：", "plaque"),
            ("msg广告：", "msg"),
            ("banner广告：", "banner"),
        ]:
            column = QVBoxLayout()
            column_label = QLabel(label_text, self.mp_v4_tab)
            column_label.setStyleSheet('font: 12pt "幼圆";')
            column.addWidget(column_label)
            text_edit = QTextEdit(self.mp_v4_tab)
            text_edit.setMinimumHeight(120)
            column.addWidget(text_edit)
            ad_row.addLayout(column)
            ad_slots[key] = text_edit
        outer_layout.addLayout(ad_row)

        json_label = QLabel("解码后的json：", self.mp_v4_tab)
        json_label.setStyleSheet('font: 12pt "幼圆";')
        outer_layout.addWidget(json_label)
        json_edit = QTextEdit(self.mp_v4_tab)
        json_edit.setMinimumHeight(150)
        outer_layout.addWidget(json_edit)

        old_index = self.ui_components.tabWidget_2.indexOf(self.ui_components.tab)
        self.ui_components.tabWidget_2.insertTab(old_index + 1, self.mp_v4_tab, "多投放平台广告查询V4")

        self.mp_v4_controls = {
            "tab": self.mp_v4_tab,
            "pid": top_items[1],
            "channel": top_items[3],
            "aod": top_items[5],
            "ip": top_items[7],
            "select_button": top_items[8],
            "clear_button": top_items[9],
            "install_time": install_time_edit,
            "new_user_button": new_user_button,
            "all_user_button": all_user_button,
            "platform_panel": platform_panel,
            "platform_layout": platform_layout,
            "platform_placeholder": platform_placeholder,
            "ad_slots": ad_slots,
            "json": json_edit,
            "request_time": request_time_edit,
        }

    def _build_multi_platform_global_tab(self):
        """构建多投放平台广告全局查询页。"""
        tab = QWidget()
        tab.setObjectName("mp_global_tab")
        outer_layout = QVBoxLayout(tab)
        outer_layout.setObjectName("mp_global_outer_layout")

        top_row = QHBoxLayout()
        controls = {}
        for label_text, key, kind in [
            ("项目ID：", "pid", "line"),
            ("渠道：", "channel", "combo"),
        ]:
            label = QLabel(label_text, tab)
            label.setStyleSheet('font: 12pt "幼圆";')
            label.setAlignment(Qt.AlignCenter)
            top_row.addWidget(label)
            if kind == "line":
                widget = QLineEdit(tab)
                widget.setMinimumSize(0, 40)
                widget.setPlaceholderText("输入5位或8位项目ID")
            else:
                widget = QComboBox(tab)
                widget.setMinimumSize(0, 40)
            top_row.addWidget(widget, 2)
            controls[key] = widget

        query_button = QPushButton("查询", tab)
        query_button.setMinimumSize(0, 40)
        clear_button = QPushButton("清空", tab)
        clear_button.setMinimumSize(0, 40)
        top_row.addWidget(query_button)
        top_row.addWidget(clear_button)
        outer_layout.addLayout(top_row)

        platform_title = QLabel("平台信息", tab)
        platform_title.setStyleSheet('font: 12pt "幼圆";')
        outer_layout.addWidget(platform_title)

        platform_scroll = QScrollArea(tab)
        platform_scroll.setWidgetResizable(True)
        platform_scroll.setFrameShape(QFrame.NoFrame)
        platform_scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        platform_panel = QWidget()
        platform_layout = QVBoxLayout(platform_panel)
        platform_layout.setObjectName("mp_global_platform_layout")
        platform_placeholder = QLabel("暂无平台信息", platform_panel)
        platform_placeholder.setAlignment(Qt.AlignCenter)
        platform_placeholder.setStyleSheet('font: 12pt "幼圆";')
        platform_layout.addWidget(platform_placeholder)
        platform_layout.addStretch(1)
        platform_scroll.setWidget(platform_panel)
        outer_layout.addWidget(platform_scroll, 1)

        self.ui_components.tabWidget_2.insertTab(
            self.ui_components.tabWidget_2.indexOf(self.ui_components.tab),
            tab,
            "多投放平台广告全局查询",
        )
        self.mp_global_controls = {
            "tab": tab,
            "pid": controls["pid"],
            "channel": controls["channel"],
            "platform_panel": platform_panel,
            "platform_layout": platform_layout,
            "platform_placeholder": platform_placeholder,
            "select_button": query_button,
            "clear_button": clear_button,
        }

    def _apply_global_styles(self):
        """应用全局查询页的控件样式。"""
        controls = getattr(self, "mp_global_controls", {})
        if not controls:
            return
        controls["pid"].setStyleSheet(self.multi_lineedit_style)
        controls["channel"].setView(QListView())
        controls["channel"].setStyleSheet(self.multi_combo_style)
        for button in (controls["select_button"], controls["clear_button"]):
            button.setStyleSheet('QPushButton{border-radius:10px;font: 12pt "幼圆";}')

    def _render_global_platform_rows(self, records):
        """按V4平台信息卡片样式展示全局配置记录。"""
        controls = self.mp_global_controls
        layout = controls["platform_layout"]
        self._clear_layout(layout)
        if not records:
            placeholder = QLabel("暂无平台信息", controls["platform_panel"])
            placeholder.setAlignment(Qt.AlignCenter)
            placeholder.setStyleSheet('font: 12pt "幼圆";')
            controls["platform_placeholder"] = placeholder
            layout.addWidget(placeholder)
            layout.addStretch(1)
            return

        label_style = 'font: 12pt "幼圆";'
        style_color = getattr(self, "primary_style_color", "#FFFF00")
        field_style = f"""
                    QLineEdit {{
                        border-radius: 10px;
                        font: 10pt "微软雅黑";
                        color: {style_color};
                        background-color: #333333;
                        border: 2px solid #555555;
                        padding: 2px 4px;
                    }}
                    QLineEdit:focus {{ border: 2px solid {style_color}; }}
                """
        for record in records:
            raw_param_json = record.get("param_json") or {}
            try:
                param_json = json.loads(raw_param_json) if isinstance(raw_param_json, str) else raw_param_json
            except (TypeError, ValueError):
                param_json = {}
            if not isinstance(param_json, dict):
                param_json = {}
            platforms = param_json.get("platforms") or []
            platforms = [platform for platform in platforms if isinstance(platform, dict)] if isinstance(platforms, list) else []
            ext = param_json.get("ext") or {}
            if not isinstance(ext, dict):
                ext = {}
            ad_types = [
                ("开屏 splash", "splash"),
                ("视频 video", "video"),
                ("插屏 plaque", "plaque"),
                ("信息流 msg", "msg"),
                ("横幅 banner", "banner"),
            ]
            space_ids = {key: [] for _, key in ad_types}
            spaces = param_json.get("spaces") or []
            if isinstance(spaces, list):
                for space in spaces:
                    if not isinstance(space, dict):
                        continue
                    ad_type = space.get("ad_type")
                    space_id = space.get("space_id")
                    if isinstance(ad_type, str) and ad_type in space_ids and space_id not in (None, ""):
                        space_ids[ad_type].append(str(space_id))

            row_frame = QFrame(controls["platform_panel"])
            row_frame.setFrameShape(QFrame.StyledPanel)
            row_layout = QVBoxLayout(row_frame)
            row_layout.setContentsMargins(4, 4, 4, 4)
            row_layout.setSpacing(8)
            fields_layout = QGridLayout()
            fields_layout.setHorizontalSpacing(6)
            fields_layout.setVerticalSpacing(4)
            for column, label_text in enumerate(["聚合类型", "App ID", "App key", "投放平台", "时间戳"]):
                column_label = QLabel(label_text, row_frame)
                column_label.setStyleSheet(label_style)
                fields_layout.addWidget(column_label, 0, column)
                fields_layout.setColumnStretch(column, 1)

            platform_rows = platforms or [{}]
            for row, platform in enumerate(platform_rows, 1):
                for column, key in enumerate(["platform_name", "appid", "ak"]):
                    field = QLineEdit(row_frame)
                    field.setReadOnly(True)
                    field.setText(str(platform.get(key) or ""))
                    field.setStyleSheet(field_style)
                    field.setFixedHeight(28)
                    field.setMinimumWidth(0)
                    fields_layout.addWidget(field, row, column)

            # 记录级字段跨所有聚合行，值框随聚合数量自动撑高。
            for column, value in enumerate([
                record.get("market_platform", ""),
                ext.get("space_request_id", ""),
            ], 3):
                field = QLineEdit(row_frame)
                field.setReadOnly(True)
                field.setText(str(value or ""))
                field.setStyleSheet(field_style)
                field.setMinimumHeight(28)
                field.setMinimumWidth(0)
                field.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                fields_layout.addWidget(field, 1, column, len(platform_rows), 1)
            row_layout.addLayout(fields_layout)
            ad_row = QHBoxLayout()
            ad_row.setSpacing(6)
            for label_text, key in ad_types:
                column = QVBoxLayout()
                column_label = QLabel(f"{label_text}广告：", row_frame)
                column_label.setStyleSheet(label_style)
                column.addWidget(column_label)
                text_edit = QTextEdit(row_frame)
                text_edit.setReadOnly(True)
                text_edit.setLineWrapMode(QTextEdit.NoWrap)
                text_edit.setStyleSheet(self.multi_textedit_style)
                text_edit.setFixedHeight(120)
                text_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                text_edit.setPlainText("\n".join(space_ids[key]) if space_ids[key] else "暂无配置")
                column.addWidget(text_edit)
                ad_row.addLayout(column, 1)
            row_layout.addLayout(ad_row)
            layout.addWidget(row_frame)
        layout.addStretch(1)

    def _apply_v4_styles(self):
        """执行 _apply_v4_styles 对应的业务逻辑。"""
        if not getattr(self, "mp_v4_controls", None):
            return
        compact_ad_height = 90
        compact_json_height = 125
        style_color = getattr(self, "primary_style_color", "#FFFF00")
        v4_combo_style = f"""
                    QComboBox {{
                        border-radius: 20px;
                        font: 12pt "微软雅黑";
                        color: {style_color};
                        background-color: #333333;
                        border: 2px solid #555555;
                        padding: 4px 10px;
                        min-height: 28px;
                        selection-background-color: #3C3F41;
                        selection-color: {style_color};
                    }}
                    QComboBox QAbstractItemView {{
                        font: 12pt "微软雅黑";
                        color: {style_color};
                        background-color: #000000;
                        outline: 0px;
                        border: 2px solid #555555;
                        selection-background-color: #3C3F41;
                        selection-color: {style_color};
                    }}
                    QComboBox QAbstractItemView::item {{
                        min-height: 28px;
                        padding-left: 8px;
                        padding-right: 8px;
                        color: {style_color};
                    }}
                    QComboBox QAbstractItemView::item:hover {{
                        background-color: #2F2F2F;
                    }}
                    QComboBox QAbstractItemView::item:selected {{
                        background-color: #3C3F41;
                        color: {style_color};
                    }}
                    QComboBox::drop-down {{
                        border: 0px;
                        width: 24px;
                    }}
                    QComboBox::down-arrow {{
                        width: 12px;
                        height: 12px;
                    }}
                """
        for line in [
            self.mp_v4_controls.get("pid"),
            self.mp_v4_controls.get("channel"),
            self.mp_v4_controls.get("install_time"),
            self.mp_v4_controls.get("request_time"),
        ]:
            if line:
                line.setStyleSheet(self.multi_lineedit_style)
        for combo in [
            self.mp_v4_controls.get("aod"),
            self.mp_v4_controls.get("ip"),
        ]:
            if combo:
                combo.setView(QListView())
                combo.setStyleSheet(v4_combo_style)
        for button in [
            self.mp_v4_controls.get("select_button"),
            self.mp_v4_controls.get("clear_button"),
            self.mp_v4_controls.get("new_user_button"),
            self.mp_v4_controls.get("all_user_button"),
        ]:
            if button:
                button.setStyleSheet('QPushButton{border-radius:10px;font: 12pt "幼圆";}')
        for text_edit in list(self.mp_v4_controls.get("ad_slots", {}).values()):
            if text_edit:
                text_edit.setStyleSheet(self.multi_textedit_style)
                text_edit.setMinimumHeight(compact_ad_height)
                text_edit.setMaximumHeight(compact_ad_height)
                text_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        json_edit = self.mp_v4_controls.get("json")
        if json_edit:
            json_edit.setStyleSheet(self.multi_textedit_style)
            json_edit.setMinimumHeight(compact_json_height)
            json_edit.setMaximumHeight(compact_json_height)
            json_edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def _clear_layout(self, layout):
        """执行 _clear_layout 对应的业务逻辑。"""
        if not layout:
            return
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()
            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                self._clear_layout(child_layout)

    def _render_v4_platform_rows(self, platforms, media_platform, request_time=""):
        """执行 _render_v4_platform_rows 对应的业务逻辑。"""
        layout = self.mp_v4_controls.get("platform_layout")
        placeholder = self.mp_v4_controls.get("platform_placeholder")
        if not layout:
            return
        label_style = 'font: 12pt "幼圆";'
        field_style = f"""
                    QLineEdit {{
                        border-radius: 10px;
                        font: 10pt "微软雅黑";
                        color: {getattr(self, "primary_style_color", "#FFFF00")};
                        background-color: #333333;
                        border: 2px solid #555555;
                        padding: 2px 4px;
                    }}
                    QLineEdit:focus {{
                        border: 2px solid {getattr(self, "primary_style_color", "#FFFF00")};
                    }}
                """
        self._clear_layout(layout)
        if not platforms:
            placeholder = QLabel("暂无平台信息", self.mp_v4_controls.get("platform_panel"))
            placeholder.setAlignment(Qt.AlignCenter)
            if label_style:
                placeholder.setStyleSheet(label_style)
            self.mp_v4_controls["platform_placeholder"] = placeholder
            layout.addWidget(placeholder)
            layout.addStretch(1)
            return
        for platform in platforms:
            row_frame = QFrame(self.mp_v4_controls.get("platform_panel"))
            row_frame.setFrameShape(QFrame.StyledPanel)
            row_layout = QVBoxLayout(row_frame)
            row_layout.setContentsMargins(4, 4, 4, 4)
            row_layout.setSpacing(2)

            top_line = QHBoxLayout()
            top_line.setSpacing(6)
            for label_text, value in [
                ("聚合类型", platform.get("platform_name", "")),
                ("App ID", platform.get("appid", "")),
                ("App key", platform.get("ak", "")),
                ("投放平台", media_platform or ""),
            ]:
                item_widget = QWidget(row_frame)
                item_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
                item_layout = QVBoxLayout(item_widget)
                item_layout.setContentsMargins(0, 0, 0, 0)
                item_layout.setSpacing(4)
                column_label = QLabel(label_text, item_widget)
                if label_style:
                    column_label.setStyleSheet(label_style)
                field = QLineEdit(item_widget)
                field.setReadOnly(True)
                field.setText(value or "")
                field.setStyleSheet(field_style)
                field.setMinimumHeight(28)
                field.setMaximumHeight(28)
                item_layout.addWidget(column_label)
                item_layout.addWidget(field)
                top_line.addWidget(item_widget, 1)
            row_layout.addLayout(top_line)

            layout.addWidget(row_frame)
        layout.addStretch(1)

    def _get_multi_platform_controls(self, is_v4=False):
        """执行 _get_multi_platform_controls 对应的业务逻辑。"""
        if is_v4:
            return self.mp_v4_controls
        return {
            "pid": self.ui_components.MP_pid,
            "channel": self.ui_components.MP_channel,
            "aod": self.ui_components.MP_AOD,
            "ip": self.ui_components.MP_IP,
            "install_time": self.ui_components.InstallTime,
            "request_time": self.ui_components.MP_requess_time,
            "platform_name": self.ui_components.MP_ad_center,
            "app_id": self.ui_components.MP_ad_app_id,
            "app_key": self.ui_components.MP_ad_app_key,
            "media_platform": self.ui_components.MP_AOD_value,
            "ad_slots": {
                "splash": self.ui_components.MP_splash,
                "video": self.ui_components.MP_video,
                "plaque": self.ui_components.MP_plaque,
                "msg": self.ui_components.MP_msg,
                "banner": self.ui_components.MP_banner,
            },
            "json": self.ui_components.MP_json,
        }

    def setup_connections(self):
        """执行 setup_connections 对应的业务逻辑。"""
        # 设置文字居中显示
        self.option = QTextOption()
        self.option.setAlignment(Qt.AlignCenter)
        # 查询广告配置的点击连接以及线程连接
        self.SelectAdQueue = Queue()
        self.SelectAdThread = WorkerAdSelect(self.SelectAdQueue)
        self.SelectAdThread.AllGroup.connect(self.SelectAd_All_Group)
        self.SelectAdThread.SplashName.connect(self.SelectAdSplashName)
        self.SelectAdThread.MsgName.connect(self.SelectAdMsgName)
        self.SelectAdThread.VideoName.connect(self.SelectAdVideoName)
        self.SelectAdThread.PlaqueName.connect(self.SelectAdPlaqueName)
        self.SelectAdThread.SplashSources.connect(self.SelectAdSplashSources)
        self.SelectAdThread.MsgSources.connect(self.SelectAdMsgSources)
        self.SelectAdThread.VideoSources.connect(self.SelectAdVideoSources)
        self.SelectAdThread.PlaqueSources.connect(self.SelectAdPlaqueSources)
        self.SelectAdThread.ErrorMsg.connect(self.SelectAdErrorMsg)
        self.ui_components.SelectAd.clicked.connect(self.AdSelectClick)
        self.ui_components.ClearAdText.clicked.connect(self.AdClearClick)


        # 查询在线配置 - 独立的点击连接
        self.OneSelfOnlineCfgQueue = Queue()
        self.OneSelfOnlineCfgThread = WorkerOnlineConfigOneselfMain(self.OneSelfOnlineCfgQueue)
        self.OneSelfOnlineCfgThread.OnlineCfgLog.connect(self.OneSelfOnlineConfigLogUpdate)
        self.OneSelfOnlineCfgThread.ErrorMsg.connect(self.OneSelfOnlineErrorMsg)
        self.ui_components.OneselfSelect.clicked.connect(self.OneSelfOnlineConfigSelect)
        self.ui_components.OneselfClear.clicked.connect(self.OneSelfOnlineConfigClear)
        # 澶氬钩鍙板箍鍛婃煡璇?
        self.ui_components.MP_select.clicked.connect(self.MP_select_main)
        self.ui_components.MP_clean.clicked.connect(self.MP_clean_main)
        self.ui_components.DemoNewUser.clicked.connect(self.DemoNewUserClick)
        self.ui_components.DemoAllUser.clicked.connect(self.DemoAllUserClick)
        if self.mp_v4_controls:
            self.mp_v4_controls["select_button"].clicked.connect(self.MP_select_main_v4)
            self.mp_v4_controls["clear_button"].clicked.connect(self.MP_clean_main_v4)
            self.mp_v4_controls["new_user_button"].clicked.connect(
                lambda: self.DemoNewUserClick(self.mp_v4_controls["install_time"]))
            self.mp_v4_controls["all_user_button"].clicked.connect(
                lambda: self.DemoAllUserClick(self.mp_v4_controls["install_time"]))
        if self.mp_global_controls:
            self.mp_global_controls["select_button"].clicked.connect(self.MP_select_global_main)
            self.mp_global_controls["clear_button"].clicked.connect(self.MP_clean_global_main)
        # 添加多投放平台信息标签
        settings = ExtractSettingInfo.extract_settings(find_settinginfo_path())
        self.obs_check_box_list = settings['checkbox_info'].info
        for combo, items in [
            (self.ui_components.MP_AOD, self.obs_check_box_list['aod']),
        ]:
            combo.addItems(items)
        self.ip_list = settings['checkbox_info'].info['ip']

        for combo_ip, items_ip in [
            (self.ui_components.MP_IP, self.ip_list.keys()),
        ]:
            combo_ip.addItems(items_ip)
        if self.mp_v4_controls:
            self.mp_v4_controls["aod"].addItems(self.obs_check_box_list['aod'])
            self.mp_v4_controls["ip"].addItems(self.ip_list.keys())
            self._apply_v4_styles()
        if self.mp_global_controls:
            channels = self.obs_check_box_list.get("channel", [])
            if isinstance(channels, dict):
                channels = list(channels.keys())
            elif isinstance(channels, str):
                channels = [channels] if channels else []
            if isinstance(channels, (list, tuple)):
                self.mp_global_controls["channel"].addItems([str(value) for value in channels])
            self._apply_global_styles()
    def AdSelectClick(self):
        """执行 AdSelectClick 对应的业务逻辑。"""
        try:
            pid = self.ui_components.SelectPrid.text()
            chan = self.ui_components.SelectChan.text()
            # 输入项目id为空时弹窗提示
            if pid == '':
                show_message_box('提示', '请输入项目id')
            # 输入渠道标识为空时弹窗提示
            if chan == '':
                show_message_box('提示', '请输入渠道')
            else:
                appinfo = {"pid": pid,
                           "chan": chan}
                self.SelectAdQueue.put(appinfo)
                self.loadingDialog.show()
                self.SelectAdThread.start()
        except Exception as e:
            show_message_box('提示', str(e))
            self.loadingDialog.close()

    def SelectAd_All_Group(self, text):
        """执行 SelectAd_All_Group 对应的业务逻辑。"""
        self.ui_components.AllGroupText.append(text)
        self.ui_components.AllGroupText.document().setDefaultTextOption(self.option)
        self.loadingDialog.close()

    def SelectAdSplashName(self, text):
        """执行 SelectAdSplashName 对应的业务逻辑。"""
        self.ui_components.SplashCfgText.append(text)
        self.ui_components.SplashCfgText.document().setDefaultTextOption(self.option)
        self.loadingDialog.close()

    def SelectAdMsgName(self, text):
        """执行 SelectAdMsgName 对应的业务逻辑。"""
        self.ui_components.MsgCfgText.append(text)
        self.ui_components.MsgCfgText.document().setDefaultTextOption(self.option)
        self.loadingDialog.close()

    def SelectAdVideoName(self, text):
        """执行 SelectAdVideoName 对应的业务逻辑。"""
        self.ui_components.VideoCfgText.append(text)
        self.ui_components.VideoCfgText.document().setDefaultTextOption(self.option)
        self.loadingDialog.close()

    def SelectAdPlaqueName(self, text):
        """执行 SelectAdPlaqueName 对应的业务逻辑。"""
        self.ui_components.PlaqueCfgText.append(text)
        self.ui_components.PlaqueCfgText.document().setDefaultTextOption(self.option)
        self.loadingDialog.close()

    def SelectAdSplashSources(self, text):
        """执行 SelectAdSplashSources 对应的业务逻辑。"""
        self.ui_components.SplashSourceText.append(text)
        self.ui_components.SplashSourceText.document().setDefaultTextOption(self.option)
        self.loadingDialog.close()

    def SelectAdMsgSources(self, text):
        """执行 SelectAdMsgSources 对应的业务逻辑。"""
        self.ui_components.MsgSourceText.append(text)
        self.ui_components.MsgSourceText.document().setDefaultTextOption(self.option)
        self.loadingDialog.close()

    def SelectAdVideoSources(self, text):
        """执行 SelectAdVideoSources 对应的业务逻辑。"""
        self.ui_components.VideoSourceText.append(text)
        self.ui_components.VideoSourceText.document().setDefaultTextOption(self.option)
        self.loadingDialog.close()

    def SelectAdPlaqueSources(self, text):
        """执行 SelectAdPlaqueSources 对应的业务逻辑。"""
        self.ui_components.PlaqueSourceText.append(text)
        self.ui_components.PlaqueSourceText.document().setDefaultTextOption(self.option)
        self.loadingDialog.close()

    def SelectAdErrorMsg(self, text):
        """执行 SelectAdErrorMsg 对应的业务逻辑。"""
        show_message_box('提示', text)
        self.loadingDialog.close()

    def AdClearClick(self):
        """执行 AdClearClick 对应的业务逻辑。"""
        self.ui_components.AllGroupText.clear()
        self.ui_components.SplashCfgText.clear()
        self.ui_components.MsgCfgText.clear()
        self.ui_components.PlaqueCfgText.clear()
        self.ui_components.VideoCfgText.clear()
        self.ui_components.SplashSourceText.clear()
        self.ui_components.MsgSourceText.clear()
        self.ui_components.PlaqueSourceText.clear()
        self.ui_components.VideoSourceText.clear()

    def OneSelfOnlineConfigLogUpdate(self, text):
        """执行 OneSelfOnlineConfigLogUpdate 对应的业务逻辑。"""
        self.ui_components.OneselfOnlineCfg.append(text)
        self.loadingDialog.close()  # 关闭loading动画

    def OneSelfOnlineConfigSelect(self):
        """执行 OneSelfOnlineConfigSelect 对应的业务逻辑。"""
        try:
            pid = self.ui_components.OneselfPid.text()
            chan = self.ui_components.Oneselfchan.text()
            appinfo = {"pid": pid,
                       "chan": chan}
            self.OneSelfOnlineCfgQueue.put(appinfo)
            self.loadingDialog.show()  # 显示loading动画
            self.OneSelfOnlineCfgThread.start()
        except Exception as e:
            show_message_box('提示', str(e))
            self.loadingDialog.close()  # 关闭loading动画

    def OneSelfOnlineErrorMsg(self, text):
        """执行 OneSelfOnlineErrorMsg 对应的业务逻辑。"""
        show_message_box('提示', text)
        self.loadingDialog.close()  # 关闭loading动画

    def OneSelfOnlineConfigClear(self):
        """执行 OneSelfOnlineConfigClear 对应的业务逻辑。"""
        self.ui_components.OneselfOnlineCfg.clear()

    def MP_select_main(self):
        """执行 MP_select_main 对应的业务逻辑。"""
        self._run_multi_platform_query(is_v4=False)

    def MP_select_main_v4(self):
        """执行 MP_select_main_v4 对应的业务逻辑。"""
        self._run_multi_platform_query(is_v4=True)

    def MP_select_global_main(self):
        """查询多投放平台广告全局配置。"""
        controls = self.mp_global_controls
        project_id = controls["pid"].text().strip()
        if not project_id.isdigit() or len(project_id) not in (5, 8):
            show_message_box('提示', '项目ID必须是5位或8位数字')
            return
        app_id = int(project_id[:5])
        self._render_global_platform_rows([])
        try:
            endpoint = "https://tide-sea.careduka.com/api/business/oversea/ad/config/page"
            headers = {
                'accept': 'application/json, text/plain, */*',
                'accept-language': 'zh-CN,zh;q=0.9',
                'cache-control': 'no-cache',
                'content-type': 'application/json',
                'origin': 'https://toolsengine.careduka.com',
                'pragma': 'no-cache',
                'priority': 'u=1, i',
                'referer': 'https://toolsengine.careduka.com/',
                'sec-ch-ua': '"Not:A-Brand";v="8", "Chromium";v="156", "Google Chrome";v="156"',
                'sec-ch-ua-mobile': '?0',
                'sec-ch-ua-platform': '"Windows"',
                'sec-fetch-dest': 'empty',
                'sec-fetch-mode': 'cors',
                'sec-fetch-site': 'same-site',
                'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                              '(KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36',
            }
            token = os.environ.get("GLOBAL_AD_API_TOKEN")
            if token:
                headers["token"] = token
            session = requests.Session()
            page_size = 20
            page = 1
            records = []
            total = 0
            while True:
                for attempt in range(3):
                    try:
                        response = session.post(
                            endpoint,
                            params={"page": page, "size": page_size},
                            headers=headers,
                            json={"app_id": app_id, "sub_id": "", "status": 1},
                            timeout=30,
                        )
                        break
                    except (requests.exceptions.SSLError,
                            requests.exceptions.ConnectionError,
                            requests.exceptions.Timeout):
                        if attempt == 2:
                            raise
                        time.sleep(0.5 * (attempt + 1))
                response.raise_for_status()
                result = response.json()
                if result.get("code") != 200:
                    raise ValueError(result.get("message") or "接口查询失败")
                data = result.get("data") or {}
                total = max(0, int(data.get("total", 0) or 0))
                current_records = data.get("list") or []
                records.extend(current_records)
                if len(records) >= total or not current_records or page * page_size >= total:
                    break
                page += 1

            display_records = records[:total]
            display_records.extend({} for _ in range(max(0, total - len(display_records))))
            self._render_global_platform_rows(display_records)
        except Exception as error:
            self._render_global_platform_rows([])
            show_message_box('查询失败', str(error))

    def MP_clean_global_main(self):
        """清空全局查询页的输入和结果。"""
        controls = self.mp_global_controls
        controls["pid"].clear()
        self._render_global_platform_rows([])

    def _run_multi_platform_query(self, is_v4=False):
        """执行 _run_multi_platform_query 对应的业务逻辑。"""
        try:
            controls = self._get_multi_platform_controls(is_v4=is_v4)
            pid = controls["pid"].text()
            network = controls["aod"].currentText()
            turl_campaign_name = controls["channel"].text()
            ip_country = controls["ip"].currentText()
            ip = self.ip_list.get(ip_country)
            install_time = controls["install_time"].text()
            print(ip)
            b = OldVigame(pid)
            data = get_new_server_info(
                response_data=b,
                network=network,
                turl_campaign_name=turl_campaign_name,
                install_time=install_time,
                fw_ver='4' if is_v4 else '3'
            )
            print(data)

            if not data or 'apid' not in data:
                self._set_all_outputs_to_empty(is_v4=is_v4)
                controls["json"].setText(json.dumps(data, indent=2, ensure_ascii=False) if data else "无法获取有效配置")
                return

            mapped_json, key_mapping = map_json_keys(data, data['apid'])
            print(mapped_json)
            url = f"https://{get_new_host(b)['path1']}/enclose"
            print(url)
            result = get_ad_info(url=url, payload=mapped_json, request_ip=ip)
            print(result)

            if not result:
                self._set_all_outputs_to_empty(is_v4=is_v4)
                controls["json"].setText("无法获取有效配置")
                return

            try:
                decoded_bytes = base64.b64decode(result)
                decoded_str = decoded_bytes.decode('utf-8')
                decoded_json = json.loads(decoded_str)

                if not decoded_json:
                    self._set_all_outputs_to_empty(is_v4=is_v4)
                    controls["json"].setText("无法获取有效配置")
                    return

                platforms = decoded_json.get("platforms", [])
                media_platform = decoded_json.get("media_platform", "")
                request_time = decoded_json.get("ext", {}).get("space_request_id", "")

                if is_v4:
                    controls["request_time"].setText(request_time or "")
                    self._render_v4_platform_rows(platforms, media_platform, request_time)
                else:
                    for platform in platforms:
                        controls["platform_name"].setText(platform.get('platform_name', ''))
                        controls["app_id"].setText(platform.get('appid', ''))
                        controls["app_key"].setText(platform.get('ak', ''))
                        controls["media_platform"].setText(media_platform if media_platform else '')
                        controls["request_time"].setText(request_time if request_time else '')

                spaces = decoded_json.get("spaces", [])
                ad_type_mapping = {
                    'splash': controls["ad_slots"]["splash"],
                    'video': controls["ad_slots"]["video"],
                    'plaque': controls["ad_slots"]["plaque"],
                    'msg': controls["ad_slots"]["msg"],
                    'banner': controls["ad_slots"]["banner"]
                }

                ad_type_data = {ad_type: [] for ad_type in ad_type_mapping.keys()}
                for space in spaces:
                    ad_type = space.get("ad_type", "")
                    space_id = space.get("space_id", "")
                    if ad_type in ad_type_data:
                        ad_type_data[ad_type].append(space_id)

                for ad_type, data_list in ad_type_data.items():
                    text_edit = ad_type_mapping[ad_type]
                    if data_list:
                        content = '\n'.join(data_list)
                        text_edit.setText(content)
                    else:
                        text_edit.setText("无法获取有效配置")

                formatted_json = json.dumps(decoded_json, indent=2, ensure_ascii=False)
                controls["json"].setText(formatted_json)

            except Exception as decode_error:
                self._set_all_outputs_to_empty(is_v4=is_v4)
                controls["json"].setText(result if result else "无法获取有效配置")

        except Exception as e:
            self._set_all_outputs_to_empty(is_v4=is_v4)
            controls = self._get_multi_platform_controls(is_v4=is_v4)
            controls["json"].setText(f"错误: {str(e)}")

    def _set_all_outputs_to_empty(self, is_v4=False):
        """执行 _set_all_outputs_to_empty 对应的业务逻辑。"""
        controls = self._get_multi_platform_controls(is_v4=is_v4)
        if is_v4:
            controls["request_time"].setText("无法获取有效配置")
            self._render_v4_platform_rows([], "", "")
        else:
            controls["platform_name"].setText("无法获取有效配置")
            controls["app_id"].setText("无法获取有效配置")
            controls["app_key"].setText("无法获取有效配置")
            controls["media_platform"].setText("无法获取有效配置")
            controls["request_time"].setText("无法获取有效配置")
        for text_edit in controls["ad_slots"].values():
            text_edit.setText("无法获取有效配置")

    def MP_clean_main(self):
        """执行 MP_clean_main 对应的业务逻辑。"""
        self._clear_multi_platform_outputs(is_v4=False)

    def MP_clean_main_v4(self):
        """执行 MP_clean_main_v4 对应的业务逻辑。"""
        self._clear_multi_platform_outputs(is_v4=True)

    def _clear_multi_platform_outputs(self, is_v4=False):
        """执行 _clear_multi_platform_outputs 对应的业务逻辑。"""
        controls = self._get_multi_platform_controls(is_v4=is_v4)
        if is_v4:
            self._render_v4_platform_rows([], "", "")
            controls["request_time"].clear()
        else:
            controls["platform_name"].clear()
            controls["app_id"].clear()
            controls["app_key"].clear()
            controls["media_platform"].clear()
            controls["request_time"].clear()
        for text_edit in controls["ad_slots"].values():
            text_edit.clear()
        controls["json"].clear()

    def DemoNewUserClick(self, target=None):
        """执行 DemoNewUserClick 对应的业务逻辑。"""
        if isinstance(target, bool):
            target = None
        timestamp_seconds = int(time.time())
        if target is None:
            self.ui_components.InstallTime.setText(str(timestamp_seconds))
        else:
            target.setText(str(timestamp_seconds))

    def DemoAllUserClick(self, target=None):
        """执行 DemoAllUserClick 对应的业务逻辑。"""
        if isinstance(target, bool):
            target = None
        current_timestamp = int(time.time())
        future_timestamp = current_timestamp - (25 * 3600)
        if target is None:
            self.ui_components.InstallTime.setText(str(future_timestamp))
        else:
            target.setText(str(future_timestamp))





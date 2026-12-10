# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

import json

from PyQt5.QtGui import QColor, QPalette
from PyQt5.QtWidgets import QWidget

from FormalConfigAcceptanceFrame import Ui_Form
from HighLighter import Highlighter
from ShowMsgBox import show_message_box
from WorkerFormalConfigQuery import FormalConfigQueryWorker


class FormalConfigAcceptanceController(QWidget):
    """FormalConfigAcceptanceController 的业务处理类。"""
    def __init__(self):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.ui_components = Ui_Form()
        self.ui_components.setupUi(self)
        self.username_password = {}
        self.query_worker = None
        self.config_highlighter = Highlighter(self.ui_components.ConfigOutput.document())
        self._apply_input_colors()
        self._setup_connections()

    def _apply_input_colors(self):
        """执行 _apply_input_colors 对应的业务逻辑。"""
        for input_widget in (
            self.ui_components.ProjectId,
            self.ui_components.SearchInput,
        ):
            palette = input_widget.palette()
            palette.setColor(QPalette.Active, QPalette.Text, QColor('yellow'))
            palette.setColor(QPalette.Inactive, QPalette.Text, QColor('yellow'))
            palette.setColor(QPalette.Active, QPalette.PlaceholderText, QColor('#919314'))
            palette.setColor(QPalette.Inactive, QPalette.PlaceholderText, QColor('#919314'))
            palette.setColor(QPalette.Active, QPalette.Highlight, QColor('yellow'))
            palette.setColor(QPalette.Inactive, QPalette.Highlight, QColor('yellow'))
            palette.setColor(QPalette.Active, QPalette.HighlightedText, QColor('black'))
            palette.setColor(QPalette.Inactive, QPalette.HighlightedText, QColor('black'))
            input_widget.setPalette(palette)

    def _setup_connections(self):
        """执行 _setup_connections 对应的业务逻辑。"""
        self.ui_components.LoginButton.clicked.connect(self.show_login_window)
        self.ui_components.GetConfigButton.clicked.connect(self.get_config)
        self.ui_components.SearchInput.textChanged.connect(
            self.config_highlighter.setKeyword
        )

    def show_login_window(self):
        """执行 show_login_window 对应的业务逻辑。"""
        import LoginMain

        self.login_window = LoginMain.LoginWindow()
        self.login_window.login_signal.connect(self.set_login_credentials)
        self.login_window.show()

    def set_login_credentials(self, user, password):
        """执行 set_login_credentials 对应的业务逻辑。"""
        self.username_password = {'user': user, 'pwd': password}
        self.ui_components.LoginButton.setText(f'用户：{user} 登录成功')

    def get_config(self):
        """执行 get_config 对应的业务逻辑。"""
        project_id = self.ui_components.ProjectId.text().strip()
        if not project_id:
            show_message_box('提示', '项目id不能为空')
            return
        if not self.username_password:
            show_message_box('提示', '请先登录')
            return
        if self.query_worker is not None and self.query_worker.isRunning():
            return

        self.ui_components.GetConfigButton.setEnabled(False)
        self.query_worker = FormalConfigQueryWorker(
            project_id,
            self.username_password['user'],
            self.username_password['pwd'],
            self,
        )
        self.query_worker.succeeded.connect(self.show_config)
        self.query_worker.failed.connect(self.show_query_error)
        self.query_worker.finished.connect(self.finish_query)
        self.query_worker.start()

    def show_config(self, config_list):
        """执行 show_config 对应的业务逻辑。"""
        if not config_list or not isinstance(config_list[0], dict):
            self.ui_components.ConfigOutput.setPlainText('')
            return

        params = config_list[0].get('params', '')
        if isinstance(params, str):
            try:
                params = json.loads(params)
            except json.JSONDecodeError:
                pass

        output_text = (
            params
            if isinstance(params, str)
            else json.dumps(params, ensure_ascii=False, indent=2)
        )
        self.ui_components.ConfigOutput.setPlainText(output_text)

    def show_query_error(self, error_text):
        """执行 show_query_error 对应的业务逻辑。"""
        show_message_box('获取配置失败', error_text)

    def finish_query(self):
        """执行 finish_query 对应的业务逻辑。"""
        self.ui_components.GetConfigButton.setEnabled(True)
        self.query_worker = None


# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

import sys
import requests
import LoginFrame
from PyQt5.QtWidgets import QApplication, QWidget, QMessageBox, QLineEdit
from PyQt5.QtCore import QEvent, pyqtSignal
from PyQt5.QtGui import QPalette
import qtawesome as qta
import base64
import json
import UrlConfig
from PyQt5.QtCore import QSettings

from AppIcon import app_icon
from AppIdentity import APP_STORAGE_NAME, set_windows_taskbar_identity
from ToolboxPages import arrange_login


class LoginWindow(QWidget):
    """LoginWindow 的业务处理类。"""
    login_signal = pyqtSignal(str, str)

    def __init__(self, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super(LoginWindow, self).__init__(parent)
        self.setWindowIcon(app_icon())
        self.retranslateUi = lambda form: LoginFrame.Ui_Form.retranslateUi(self, form)
        LoginFrame.Ui_Form.setupUi(self, self)
        self.EyeButton.setCheckable(True)
        self.EyeButton.toggled.connect(self.toggle_password_visibility)
        self.toggle_password_visibility(False)
        self.LoginPush.clicked.connect(self.push_data)
        self.data = []

        self.load_saved_credentials()
        arrange_login(self)

    def toggle_password_visibility(self, checked):
        """执行 toggle_password_visibility 对应的业务逻辑。"""
        self.PassWord.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)
        self.update_password_icon()

    def update_password_icon(self):
        checked = self.EyeButton.isChecked()
        color = QApplication.palette().color(QPalette.ButtonText)
        icon = 'ei.eye-close' if checked else 'ei.eye-open'
        label = '隐藏密码' if checked else '查看密码'
        self.EyeButton.setIcon(qta.icon(icon, color=color))
        self.EyeButton.setToolTip(label)
        self.EyeButton.setAccessibleName(label)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.PaletteChange and hasattr(self, 'EyeButton'):
            self.update_password_icon()

    def push_data(self):
        """执行 push_data 对应的业务逻辑。"""
        user = self.UserName.text()
        pwd = self.PassWord.text()

        # Save credentials if checkbox is checked
        if self.RememberCheckBox.isChecked():
            self.save_credentials(user, pwd)

        try:
            login_url = f'{UrlConfig.ip}{UrlConfig.login}'
            login_info = {"uname": f"{user}", "pwd": f"{pwd}"}
            json_str = json.dumps(login_info, separators=(',', ':'))
            byte_data = json_str.encode('utf-8')
            base64_encoded = base64.b64encode(byte_data)
            encoded_str = base64_encoded.decode('utf-8')
            encoded_str = encoded_str.rstrip('=')  # 去掉Base64编码结果中的等号
            payload = f'value={encoded_str}&indexCode=bG9naW4%3D'
            headers = {'Content-Type': 'application/x-www-form-urlencoded'}
            response = requests.post(login_url, headers=headers, data=payload)

            if response.status_code == 200:
                if response.json()['msg'] == '账号或密码错误，请检查后重新输入！':
                    QMessageBox.warning(self, '登录失败', f"{response.json()['msg']}")
                    self.PassWord.clear()
                else:
                    self.login_signal.emit(user, pwd)
                    self.close()
            else:
                QMessageBox.warning(self, '登录失败', f'{response}')
                self.close()
        except Exception as e:
            QMessageBox.warning(self, '登录失败', str(e))

    def save_credentials(self, username, password):
        """执行 save_credentials 对应的业务逻辑。"""
        # Using QSettings to save credentials
        settings = QSettings(APP_STORAGE_NAME, "LoginSettings")
        settings.setValue("username", username)
        settings.setValue("password", password)

    def load_saved_credentials(self):
        """执行 load_saved_credentials 对应的业务逻辑。"""
        settings = QSettings(APP_STORAGE_NAME, "LoginSettings")
        saved_username = settings.value("username", "")
        saved_password = settings.value("password", "")

        if saved_username and saved_password:
            self.UserName.setText(saved_username)
            self.PassWord.setText(saved_password)
            self.RememberCheckBox.setChecked(True)


if __name__ == "__main__":
    from ToolboxTheme import apply_workbench_theme

    set_windows_taskbar_identity()
    app = QApplication(sys.argv)
    app.setWindowIcon(app_icon())
    apply_workbench_theme(app)
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec_())

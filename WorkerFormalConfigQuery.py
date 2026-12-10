# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import base64
import json

import requests
from PyQt5.QtCore import QThread, pyqtSignal

import UrlConfig


class FormalConfigQueryWorker(QThread):
    """FormalConfigQueryWorker 的业务处理类。"""
    succeeded = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, project_id, user, password, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.project_id = project_id
        self.user = user
        self.password = password

    def run(self):
        """执行后台任务的主流程。"""
        try:
            config_list = self.query_formal_config()
            self.succeeded.emit(config_list)
        except Exception as error:
            self.failed.emit(str(error))

    def query_formal_config(self):
        """执行 query_formal_config 对应的业务逻辑。"""
        token = self._login_for_token()
        request_url = f'{UrlConfig.new_ip}{UrlConfig.custom}'
        request_data = {
            'token': token,
            'appid': '',
            'cha': '',
            'prjid': self.project_id,
            'status': '',
            'params': '',
            'start': '0',
            'limit': '100',
            'indexCode': 'Q3VzdG9tUGFyYW1Db25maWdfRm9Nb3Zl',
        }
        response = requests.post(
            request_url,
            data=request_data,
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=20,
        )
        response.raise_for_status()
        response_data = response.json()
        if 'data' not in response_data:
            raise ValueError(f'获取正式配置失败：{response_data}')
        return response_data['data']

    def _login_for_token(self):
        """执行 _login_for_token 对应的业务逻辑。"""
        login_info = json.dumps(
            {'uname': self.user, 'pwd': self.password},
            separators=(',', ':'),
        )
        encoded_value = base64.b64encode(login_info.encode('utf-8')).decode('utf-8')
        payload = f'value={encoded_value.rstrip("=")}&indexCode=bG9naW4%3D'
        response = requests.post(
            f'{UrlConfig.ip}{UrlConfig.login}',
            data=payload,
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=20,
        )
        response.raise_for_status()
        response_data = response.json()
        token = response_data.get('token')
        if not token:
            raise ValueError(response_data.get('msg', '登录失败，未获取到 token'))
        return token

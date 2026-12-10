# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import json

import requests
from PyQt5.QtCore import QThread, pyqtSignal

from OnlineApi import Api_request


class WorkerDdkQuery(QThread):
    """WorkerDdkQuery 的业务处理类。"""
    succeeded = pyqtSignal(str)
    failed = pyqtSignal(str)
    warning = pyqtSignal(str)

    sign_token_url = 'http://dnsdk.vimedia.cn:8090/Auth/token?api_key=zhangjinming&api_secret=20200730'
    sign_info_url = 'http://dnsdk.vimedia.cn:8090/wbapi/GetProductSignInfo/v3?id={}'
    pid_info_url = 'http://dnsdk.vimedia.cn:8090/v5/FromConfigInfo?singleid={}'
    create_url = 'https://edc.vigame.cn:6115/mobile/dkSecretKey/add'
    request_url = 'https://edc.vigame.cn:6115/mobile/dkSecretKey/list'
    index_code = 'ZGtLZXlDb25maWdfRm9Nb3Zl'

    def __init__(self, user, password, project_id, dd_version, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.user = user
        self.password = password
        self.project_id = project_id
        self.dd_version = dd_version

    def run(self):
        """执行后台任务的主流程。"""
        try:
            token = Api_request(
                pid='', appid='', user=self.user, pwd=self.password
            ).login_token()
            if not token:
                raise ValueError('LOGIN_FAILED: token is empty')

            sha1, package_name, alias, keypass = self._get_sign_info()
            create_warning = self._create_ddk(token, sha1, package_name)
            if create_warning:
                self.warning.emit(create_warning)
            response = self._query_ddk(token, sha1)
            self.succeeded.emit(self._format_response(response, sha1, alias, keypass))
        except Exception as error:
            self.failed.emit(str(error))

    def _get_sign_info(self):
        """执行 _get_sign_info 对应的业务逻辑。"""
        token_response = requests.get(self.sign_token_url, timeout=20)
        token_response.raise_for_status()
        token_payload = token_response.json()
        sign_token = token_payload.get('token') if isinstance(token_payload, dict) else None
        if not sign_token:
            raise ValueError(self._debug_message(
                'SIGN_TOKEN_FAILED', self.sign_token_url, token_response, token_payload
            ))

        sign_url = self.sign_info_url.format(self.project_id)
        sign_response = requests.get(
            sign_url,
            headers={'Authorization': f'Bearer {sign_token}'},
            timeout=20,
        )
        sign_response.raise_for_status()
        sign_payload = sign_response.json()
        sha1_matches = self._find_values(sign_payload, {'SHA1', 'sha1'})
        sha1 = sha1_matches[0] if sha1_matches else None
        alias_matches = self._find_values(sign_payload, {'alias'})
        alias = next((str(value).strip() for value in alias_matches if str(value).strip()), '')
        keypass_matches = self._find_values(sign_payload, {'keypass'})
        keypass = next((str(value).strip() for value in keypass_matches if str(value).strip()), '')
        # print(f'SIGN_INFO_URL={sign_url}')
        # print(f'SIGN_INFO_STATUS={sign_response.status_code}')
        # print(f'SIGN_INFO_SHA1_MATCHES={sha1_matches!r}')
        # print(f'SIGN_INFO_RESPONSE={json.dumps(sign_payload, ensure_ascii=False)}')
        if not sha1:
            raise ValueError(self._debug_message(
                'SIGN_INFO_MISSING_SHA1', sign_url, sign_response, sign_payload
            ))

        package_url = self.pid_info_url.format(self.project_id)
        package_response = requests.get(package_url, timeout=20)
        package_response.raise_for_status()
        package_payload = package_response.json()
        package_matches = self._find_values(
            package_payload, {'packageName', 'package_name', 'package'}
        )
        package_name = next(
            (str(value).strip() for value in package_matches if str(value).strip()),
            None,
        )
        # print(f'PID_INFO_URL={package_url}')
        # print(f'PID_INFO_STATUS={package_response.status_code}')
        # print(f'PID_INFO_PACKAGE_MATCHES={package_matches!r}')
        # print(f'PID_INFO_PACKAGE_NAME={package_name!r}')
        # print(f'PID_INFO_RESPONSE={json.dumps(package_payload, ensure_ascii=False)}')
        if not package_name:
            raise ValueError(self._debug_message(
                'PID_INFO_MISSING_PACKAGE_NAME',
                package_url,
                package_response,
                package_payload,
            ))
        # print(f'DDK_INPUT_SHA1={sha1!r}')
        # print(f'DDK_INPUT_PACKAGE_NAME={package_name!r}')
        return str(sha1).strip(), package_name, alias, keypass

    def _create_ddk(self, token, sha1, package_name):
        """执行 _create_ddk 对应的业务逻辑。"""
        response = requests.post(
            self.create_url,
            headers=self._request_headers(),
            data={
                'ddVersion': self.dd_version,
                'sha1': sha1,
                'packageName': package_name,
                'token': token,
                'indexCode': self.index_code,
            },
            timeout=20,
        )
        response.raise_for_status()
        # print(f'DDK_CREATE_STATUS={response.status_code}')
        # print(f'DDK_CREATE_RESPONSE={response.text}')
        try:
            response_data = response.json()
        except ValueError:
            response_data = {}
        if isinstance(response_data, dict) and response_data.get('ret') not in (None, 1, '1', 200, '200'):
            message = str(response_data.get('msg') or response_data)
            if self._is_existing_secret_message(message):
                return message
            raise ValueError(f'CREATE_DDK_FAILED: {response_data}')
        return None

    @staticmethod
    def _is_existing_secret_message(message):
        """执行 _is_existing_secret_message 对应的业务逻辑。"""
        normalized = str(message).replace(' ', '').lower()
        return any(keyword in normalized for keyword in ('\u79d8\u94a5\u5df2\u5b58\u5728', '\u5bc6\u94a5\u5df2\u5b58\u5728', 'keyalreadyexists', 'secretkeyalreadyexists', 'alreadyexists'))

    def _query_ddk(self, token, sha1):
        """执行 _query_ddk 对应的业务逻辑。"""
        response = requests.post(
            self.request_url,
            headers=self._request_headers(),
            data={
                'start': '0',
                'limit': '100',
                'ddVersion': self.dd_version,
                'sha1': sha1,
                'token': token,
                'indexCode': self.index_code,
            },
            timeout=20,
        )
        response.raise_for_status()
        # print(f'DDK_QUERY_STATUS={response.status_code}')
        # print(f'DDK_QUERY_RESPONSE={response.text}')
        return response

    @staticmethod
    def _first_record(payload):
        """执行 _first_record 对应的业务逻辑。"""
        if isinstance(payload, dict):
            data = payload.get('data')
            if isinstance(data, list) and data:
                return data[0] if isinstance(data[0], dict) else {}
            if isinstance(data, dict):
                nested = data.get('list')
                if isinstance(nested, list) and nested:
                    return nested[0] if isinstance(nested[0], dict) else {}
                return data
            return payload
        if isinstance(payload, list) and payload and isinstance(payload[0], dict):
            return payload[0]
        return {}

    @staticmethod
    def _get_value(record, names):
        """执行 _get_value 对应的业务逻辑。"""
        if not isinstance(record, dict):
            return None
        for name in names:
            value = record.get(name)
            if value not in (None, ""):
                return value
        return None

    @staticmethod
    def _first_value(payload, names):
        """执行 _first_value 对应的业务逻辑。"""
        values = WorkerDdkQuery._find_values(payload, set(names))
        return values[0] if values else None

    @staticmethod
    def _find_values(value, names):
        """执行 _find_values 对应的业务逻辑。"""
        found = []
        if isinstance(value, dict):
            for key, nested in value.items():
                if key in names and nested not in (None, ""):
                    found.append(nested)
                found.extend(WorkerDdkQuery._find_values(nested, names))
        elif isinstance(value, list):
            for nested in value:
                found.extend(WorkerDdkQuery._find_values(nested, names))
        return found

    @staticmethod
    def _debug_message(label, url, response, payload):
        """执行 _debug_message 对应的业务逻辑。"""
        status = getattr(response, 'status_code', 'unknown')
        body = json.dumps(payload, ensure_ascii=False, indent=2)
        message = f'{label}\nURL={url}\nSTATUS={status}\nRESPONSE={body}'
        # print(message)
        return message

    @staticmethod
    def _request_headers():
        """执行 _request_headers 对应的业务逻辑。"""
        return {
            'accept': '*/*',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://edc.vigame.cn',
            'referer': 'https://edc.vigame.cn/',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36',
        }

    @staticmethod
    def _format_response(response, sha1, alias='', keypass=''):
        """执行 _format_response 对应的业务逻辑。"""
        try:
            response_data = response.json()
        except ValueError:
            return response.text
        if isinstance(response_data, dict):
            WorkerDdkQuery._inject_metadata(response_data.get('data'), sha1, alias, keypass)
        return json.dumps(response_data, ensure_ascii=False, indent=2)

    @staticmethod
    def _inject_metadata(value, sha1, alias, keypass):
        """执行 _inject_metadata 对应的业务逻辑。"""
        if isinstance(value, list):
            for item in value:
                WorkerDdkQuery._inject_metadata(item, sha1, alias, keypass)
        elif isinstance(value, dict):
            value.setdefault('sha1', sha1)
            value.setdefault('alias', alias)
            value.setdefault('keypass', keypass)
            for nested_value in value.values():
                if isinstance(nested_value, (list, dict)):
                    WorkerDdkQuery._inject_metadata(nested_value, sha1, alias, keypass)









# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal
from OnlineApi import Api_request
import json
import re


class WorkerCustomApiAddMain(QThread):
    """
    在线配置--自定义参数配置的新建操作
    """
    CustomAddInfo = pyqtSignal(str)
    CustomAddRefreshInfo = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        # 通过调用父类构造函数并设置初始计数值来初始化工作线程
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        Info = self.queue.get()
        user = Info['user']
        pwd = Info['pwd']
        pid = Info['pid']
        appid = pid[:5]
        params = Info['params']
        # 只在 custom_info 里有 guiyin_token 时才加
        guiyin_token_value = Info.get('guiyin_token')
        if guiyin_token_value:
            params['ol_attrb_sdk_type'] = guiyin_token_value
        country = Info['country']
        json_str = json.dumps(params, ensure_ascii=False)
        pattern = r'\(([A-Z]{2})\)'  # 匹配两个大写字母的国家代码

        match = re.search(pattern, country)
        country_code = None
        if match:
            country_code = match.group(1)  # 获取括号内的内容
        try:
            if country_code is not None:

                Custom_add_api = Api_request(pid=pid, appid=appid, user=user, pwd=pwd).custom_add_main(json_str,
                                                                                                       ruleType="1",
                                                                                                       country=country_code)
                print(json_str)
                if Custom_add_api['msg'] == '操作成功':
                    self.CustomAddInfo.emit(f'{pid}自定义参数配置成功')
                else:
                    self.CustomAddInfo.emit(f'{pid}自定义参数项目id层级配置失败，{Custom_add_api}')
            else:
                Custom_add_api = Api_request(pid=pid, appid=appid, user=user, pwd=pwd).custom_add_main(json_str,
                                                                                                       ruleType="0",
                                                                                                       country="")
                if Custom_add_api['msg'] == '操作成功':
                    self.CustomAddInfo.emit(f'{pid}自定义参数配置成功')
                else:
                    self.CustomAddInfo.emit(f'{pid}自定义参数项目id层级配置失败，{Custom_add_api}')
        except Exception as e:
            self.CustomAddInfo.emit(f'{e}')
        try:
            Custom_Overseas_refresh_api = Api_request(pid, appid, user=user, pwd=pwd).custom_Overseas_refresh_main()
            if Custom_Overseas_refresh_api:
                self.CustomAddRefreshInfo.emit('自定义参数项目id层级刷新海外缓存成功--第一次')
                Custom_Overseas_refresh_api = Api_request(pid, appid, user=user, pwd=pwd).custom_Overseas_refresh_main()
                if Custom_Overseas_refresh_api:
                    self.CustomAddRefreshInfo.emit('自定义参数项目id层级刷新海外缓存成功--第二次')
                else:
                    self.CustomAddRefreshInfo.emit(
                        '自定义参数项目id层级刷新海外缓存失败，请到中台配置页面手动刷新缓存--第二次')
            else:
                self.CustomAddRefreshInfo.emit(
                    '自定义参数项目id层级刷新海外缓存失败，请到中台配置页面手动刷新缓存--第一次')
        except Exception as ex:
            self.CustomAddRefreshInfo.emit(f'{ex}')
# print(Info)

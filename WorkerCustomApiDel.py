# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal
from OnlineApi import Api_request


class WorkerCustomApiDelMain(QThread):
    """
    在线配置--自定义参数配置的删除操作
    """
    CustomDelInfo = pyqtSignal(str)
    CustomDelRefreshInfo = pyqtSignal(str)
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
        try:
            Custom_select_api = Api_request(pid=pid, appid=appid, user=user, pwd=pwd).custom_select_main()
            if len(Custom_select_api) == 0:
                self.CustomDelInfo.emit(f'{pid}不存在自定义参数配置，无配置可删除，请核实')
            else:
                Custom_del_api = Api_request(pid=pid, appid=appid, user=user, pwd=pwd).custom_del_main()
                if Custom_del_api['msg'] == '操作成功':
                    self.CustomDelInfo.emit(f'{pid}自定义参数配置删除成功')
                else:
                    self.CustomDelInfo.emit(f'{pid}自定义参数配置失败，{Custom_del_api}')
        except Exception as e:
            self.CustomDelInfo.emit(f'{e}')
        try:
            # Custom_refresh_api = Api_request(pid=pid, appid=appid, user=user, pwd=pwd).custom_refresh_main()
            # if Custom_refresh_api:
            #     self.CustomDelRefreshInfo.emit('自定义参数刷新国内缓存成功')
            # else:
            #     self.CustomDelRefreshInfo.emit('自定义参数刷新国内缓存失败，请到中台配置页面手动刷新缓存')
            Custom_Overseas_refresh_api = Api_request(pid, appid, user=user, pwd=pwd).custom_Overseas_refresh_main()
            if Custom_Overseas_refresh_api:
                self.CustomDelRefreshInfo.emit('自定义参数刷新海外缓存成功--第一次')
                if Custom_Overseas_refresh_api:
                    self.CustomDelRefreshInfo.emit('自定义参数刷新海外缓存成功--第二次')
                else:
                    self.CustomDelRefreshInfo.emit('自定义参数刷新海外缓存失败，请到中台配置页面手动刷新缓存--第一次')
            else:
                self.CustomDelRefreshInfo.emit('自定义参数刷新海外缓存失败，请到中台配置页面手动刷新缓存--第二次')
        except Exception as ex:
            self.CustomDelRefreshInfo.emit(f'{ex}')

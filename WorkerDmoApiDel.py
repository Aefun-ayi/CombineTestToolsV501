# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal
from OnlineApi import Api_request


class WorkerDmoApiDelMain(QThread):
    """
    在线配置--D模配置的删除操作
    """
    DmoDelInfo = pyqtSignal(str)
    DmoDelRefreshInfo = pyqtSignal(str)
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
            Dmo_del_api = Api_request(pid=pid, appid=appid, user=user, pwd=pwd).Dmo_del_main()
            if Dmo_del_api['msg'] == '操作成功!':
                self.DmoDelInfo.emit('D模项目id层级配置删除成功')
            else:
                self.DmoDelInfo.emit(f'D模项目id层级配置失败，{Dmo_del_api}')
        except Exception as e:
            self.DmoDelInfo.emit(f'{e}')
        try:
            Dmo_refresh_api = Api_request(pid=pid, appid=appid, user=user, pwd=pwd).Dmo_refresh_main()
            if Dmo_refresh_api:
                self.DmoDelRefreshInfo.emit('D模项目id层级刷新缓存成功')
            else:
                self.DmoDelRefreshInfo.emit('D模项目id层级刷新缓存失败，请到中台配置页面手动刷新缓存')
        except Exception as ex:
            self.DmoDelRefreshInfo.emit(f'{ex}')

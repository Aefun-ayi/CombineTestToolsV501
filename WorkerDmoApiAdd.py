# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal
from OnlineApi import Api_request


class WorkerDmoApiAddMain(QThread):
    """
    在线配置--D模配置配置的新建操作
    """
    DmoAddInfo = pyqtSignal(str)
    DmoAddRefreshInfo = pyqtSignal(str)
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
        atTime = Info['atTime']     # D模配置自动激活时间延长时间 单位s
        rate = Info['rate']    # D模配置激活比例  百分比
        try:
            Dmo_add_api = Api_request(pid=pid, appid=appid, user=user, pwd=pwd).Dmo_add_main(atTime=atTime, rate=rate)

            if Dmo_add_api['msg'] == '操作成功!':
                self.DmoAddInfo.emit('D模项目id层级配置成功')
            else:
                self.DmoAddInfo.emit(f'D模项目id层级配置失败，{Dmo_add_api}')
        except Exception as e:
            self.DmoAddInfo.emit(f'{e}')
        try:
            Dmo_refresh_api = Api_request(pid, appid, user=user, pwd=pwd).Dmo_refresh_main()
            if Dmo_refresh_api:
                self.DmoAddRefreshInfo.emit('D模项目id层级刷新缓存成功')
            else:
                self.DmoAddRefreshInfo.emit('D模项目id层级刷新缓存失败，请到中台配置页面手动刷新缓存')
        except Exception as ex:
            self.DmoAddRefreshInfo.emit(f'{ex}')
        # print(Info)

# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

from PyQt5.QtCore import QThread, pyqtSignal
from OnlineApi import Api_request


class WorkerV2ApiAddMain(QThread):
    """
    在线配置--V2锁屏配置的新建操作
    """
    V2AddInfo = pyqtSignal(str)
    V2AddRefreshInfo = pyqtSignal(str)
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
        firstLock = Info['firstLock']  # 首次触发时间
        nqDt = Info['nqDt']  # 自然量延时
        taFd = Info['taFd']  # 定时弹窗首次触发延时
        lockSwitch = Info['lockSwitch']  # 锁屏新闻开关 1开0关
        unLockSwitch = Info['unLockSwitch']  # 解锁后弹窗开关 1开0关
        ul_fas = Info['ul_fas']  # 解锁后广告强弹开关 1开0关
        unLockInterval = Info['unLockInterval']  # 解锁后弹窗频次 单位s
        homeSwitch = Info['homeSwitch']  # home键弹窗开关 1开0关
        h_fas = Info['h_fas']  # home弹窗广告强弹开关 1开0关
        homeInterval = Info['homeInterval']  # home弹窗频次 单位s
        homeAuto = Info['homeAuto']  # home弹窗自动点击间隔 单位s 实际为所有应外弹窗的自动点击间隔
        dianLiangSwitch = Info['dianLiangSwitch']  # 电量弹窗开关 1开0关
        bat_fas = Info['bat_fas']  # 电量弹窗广告强弹开关 1开0关
        chongdianSwitch = Info['chongdianSwitch']  # 充电弹窗开关 1开0关
        power_fas = Info['power_fas']  # 充电弹窗广告强弹开关 1开0关
        wifiSwitch = Info['wifiSwitch']  # wifi弹窗开关 1开0关
        wf_fas = Info['wf_fas']  # wifi弹窗广告强弹开关 1开0关
        taSw = Info['taSw']  # 定时弹窗开关 1开0关
        ta_fas = Info['ta_fas']  # 定时弹窗广告强弹开关 1开0关
        taIt = Info['taIt']  # 定时弹窗频次 单位s
        taAdIt = Info['taAdIt']  # 定时弹窗前的广告预请求 单位s
        try:
            V2_add_api = Api_request(pid=pid, appid=appid, user=user, pwd=pwd).V2_add_main(firstLock, nqDt, taFd, unLockSwitch, lockSwitch,
                                                                      ul_fas, unLockInterval, homeSwitch,
                                                                      h_fas,
                                                                      homeInterval, homeAuto, dianLiangSwitch, bat_fas,
                                                                      chongdianSwitch, power_fas, wifiSwitch, wf_fas, taSw,
                                                                      ta_fas, taIt, taAdIt)
            if V2_add_api['msg'] == '操作成功!':
                self.V2AddInfo.emit('V2锁屏项目id层级配置成功')
            else:
                self.V2AddInfo.emit(f'V2锁屏项目id层级配置失败，{V2_add_api}')
        except Exception as e:
            self.V2AddInfo.emit(f'{e}')
        try:
            V2_refresh_api = Api_request(pid, appid, user=user, pwd=pwd).V2_refresh_main()
            if V2_refresh_api:
                self.V2AddRefreshInfo.emit('V2锁屏项目id层级刷新缓存成功')
            else:
                self.V2AddRefreshInfo.emit('V2锁屏项目id层级刷新缓存失败，请到中台配置页面手动刷新缓存')
        except Exception as ex:
            self.V2AddRefreshInfo.emit(f'{ex}')

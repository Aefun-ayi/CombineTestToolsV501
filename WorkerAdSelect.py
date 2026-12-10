# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import requests
from PyQt5.QtCore import QThread, pyqtSignal, QMutex
import AdConfig

class WorkerAdSelect(QThread):
    """WorkerAdSelect 的业务处理类。"""
    AllGroup = pyqtSignal(str)
    SplashName = pyqtSignal(str)
    MsgName = pyqtSignal(str)
    PlaqueName = pyqtSignal(str)
    VideoName = pyqtSignal(str)
    SplashSources = pyqtSignal(str)
    MsgSources = pyqtSignal(str)
    PlaqueSources = pyqtSignal(str)
    VideoSources = pyqtSignal(str)
    ErrorMsg = pyqtSignal(str)

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        # 通过调用父类构造函数并设置初始计数值来初始化工作线程
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        appInfo = self.queue.get()
        pid = appInfo['pid']
        chan = appInfo['chan']
        try:
            ad_names = AdConfig.AdNameCfg(appid=pid[:5], pid=pid, chan=chan)
            if len(ad_names['msg']) == 0:
                self.MsgName.emit('信息流广告位配置为空')
            else:
                for i in ad_names['msg']:
                    self.MsgName.emit(i)
            if len(ad_names['splash']) == 0:
                self.SplashName.emit('开屏广告位配置为空')
            else:
                for i in ad_names['splash']:
                    self.SplashName.emit(i)
            if len(ad_names['plaque']) == 0:
                self.PlaqueName.emit('插屏广告位配置为空')
            else:
                for i in ad_names['plaque']:
                    self.PlaqueName.emit(i)
            if len(ad_names['video']) == 0:
                self.VideoName.emit('视频广告位配置为空')
            else:
                for i in ad_names['video']:
                    self.VideoName.emit(i)
            group_info = AdConfig.AdGroupCfg(appid=pid[:5], pid=pid, chan=chan)

            if len(group_info['group']) == 0:
                self.AllGroup.emit('广告策略配置为空')
            else:
                for i in group_info['group']:
                    self.AllGroup.emit(i)
            ad_sources = AdConfig.AdSourcesCfg(appid=pid[:5], pid=pid, chan=chan)
            if len(ad_sources['msg']) == 0:
                self.MsgSources.emit('信息流广告源配置为空')
            else:
                for i in ad_sources['msg']:
                    self.MsgSources.emit(i)
            if len(ad_sources['splash']) == 0:
                self.SplashSources.emit('开屏广告源配置为空')
            else:
                for i in ad_sources['splash']:
                    self.SplashSources.emit(i)
            if len(ad_sources['plaque']) == 0:
                self.PlaqueSources.emit('插屏广告源配置为空')

            else:
                for i in ad_sources['plaque']:
                    self.PlaqueSources.emit(i)
            if len(ad_sources['video']) == 0:
                self.VideoSources.emit('视频广告源配置为空')

            else:
                for i in ad_sources['video']:
                    self.VideoSources.emit(i)
        except Exception as e:
            self.ErrorMsg.emit(str(e))

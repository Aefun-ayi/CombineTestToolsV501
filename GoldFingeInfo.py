# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

from PyQt5.QtCore import Qt, QThread, pyqtSignal
import sys
import subprocess

# 要检查的属性列表
ADB_PROPERTIES = {
    "debug.privacy": "fuck_door_888",
    "debug.gg": "gg_body_123",
    "debug.gg_time": "gg_time_123",
    "debug.ddv.dev": "1",
    "debug.ddv.dbgapp": "1",
    "debug.ddv.proxy": "1",
    "debug.ddv.vp": "1"
}


class AdbCheckThread(QThread):
    """AdbCheckThread 的业务处理类。"""
    finished_signal = pyqtSignal(dict)  # 返回 {属性名: 值}

    def __init__(self, queue):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.queue = queue

    def run(self):
        """执行后台任务的主流程。"""
        results = {}
        devices_id = self.queue.get()
        for prop, expected in ADB_PROPERTIES.items():
            try:
                process = subprocess.Popen(
                    ["adb", "-s", devices_id, "shell", "getprop", prop],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                    text=True
                )

                try:
                    stdout, stderr = process.communicate(timeout=2)
                    raw_value = stdout.strip()

                    # 判断逻辑
                    if raw_value:  # 如果有返回值
                        matched = (raw_value == expected) if expected else bool(raw_value)
                        results[prop] = matched
                    else:
                        results[prop] = False
                except subprocess.TimeoutExpired:
                    process.kill()
                    results[prop] = False

            except Exception as e:
                results[prop] = False

        self.finished_signal.emit(results)

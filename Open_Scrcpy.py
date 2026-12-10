# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import subprocess

def start_scrcpy(path, serial=None):
    """执行 start_scrcpy 对应的业务逻辑。"""
    # 构建命令行参数列表
    cmd = [f"{path}"]
    if serial:
        cmd.extend(["--serial", serial])

    # 启动scrcpy命令，不弹出终端窗口
    subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
#
# if __name__ == "__main__":
#     # 指定要投屏的设备序列号
#     device_serial = "000002f5f68e712e"
#
#     # 启动投屏
#     start_scrcpy(path='D:\CombineTestToolsApplication\scrcpy',serial=device_serial)
#

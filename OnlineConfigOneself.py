# -*- coding: utf-8 -*-
"""配置处理模块，负责读取、转换或维护相关配置。"""

from OnlineConfig import OnlineCfg


def OnlineConfigOneself(appid, cha, pid):
    """执行 OnlineConfigOneself 对应的业务逻辑。"""
    API = OnlineCfg(appid, cha, pid)
    # print(API)
    OnlineCfgLog = []
    if len(API.audit()) < 1 or API.audit()[0]['app_audit'] == 0:
        OnlineCfgLog.append("审核关闭")
        if API.v2()['status']:
            if API.v2()['status'] == '1':
                OnlineCfgLog.append("V2锁屏开关：打开")
                if API.v2()['lockSwitch'] == '1':
                    OnlineCfgLog.append("锁屏新闻开关：打开")
                elif API.v2()['lockSwitch'] == '0':
                    OnlineCfgLog.append("锁屏新闻开关：关闭")
                else:
                    OnlineCfgLog.append("找不到锁屏新闻配置")

                if API.v2()['unLockSwitch'] == '1':
                    OnlineCfgLog.append("解锁后弹窗开关：打开")
                    OnlineCfgLog.append(f"解锁后弹窗频次：{API.v2()['unLockInterval']}")
                elif API.v2()['unLockSwitch'] == '0':
                    OnlineCfgLog.append("解锁后弹窗开关：关闭")
                else:
                    OnlineCfgLog.append("找不到解锁后弹窗配置")

                if API.v2()['homeSwitch'] == '1':
                    OnlineCfgLog.append("home键弹窗开关：打开")
                    OnlineCfgLog.append(f"home键弹窗频次：{API.v2()['homeInterval']}")
                elif API.v2()['homeSwitch'] == '0':
                    OnlineCfgLog.append("home键弹窗开关：关闭")
                else:
                    OnlineCfgLog.append("找不到home键弹窗配置")

                if API.v2()['dianLiangSwitch'] == '1':
                    OnlineCfgLog.append("电量场景开关：打开")
                elif API.v2()['dianLiangSwitch'] == '0':
                    OnlineCfgLog.append("电量场景开关：关闭")
                else:
                    OnlineCfgLog.append("找不到电量场景配置")

                if API.v2()['chongdianSwitch'] == '1':
                    OnlineCfgLog.append("充电场景开关：打开")
                elif API.v2()['chongdianSwitch'] == '0':
                    OnlineCfgLog.append("充电场景开关：关闭")
                else:
                    OnlineCfgLog.append("找不到充电场景配置")

                if API.v2()['taSw'] == '1':
                    OnlineCfgLog.append("定时弹窗场景开关：打开")
                    OnlineCfgLog.append(f"定时弹窗频次：{API.v2()['taIt']}")
                elif API.v2()['taSw'] == '0':
                    OnlineCfgLog.append("定时弹窗场景开关：关闭")
                else:
                    OnlineCfgLog.append("找不到定时弹窗配置")
            if API.v2()['nqDt'] == '0':
                OnlineCfgLog.append(f"自然量延时{API.v2()['nqDt']}秒")
            else:
                OnlineCfgLog.append(f"自然量延时{API.v2()['nqDt']}秒")
            if '4403' in API.v2()['city']:
                OnlineCfgLog.append("V2锁屏在线配置已屏蔽深圳")
            else:
                OnlineCfgLog.append("V2锁屏在线配置未屏蔽深圳")
        elif API.v2()['status'] == '0':
            OnlineCfgLog.append("V2锁屏开关：关闭")

        elif not API.v2()['status']:
            OnlineCfgLog.append('v2锁屏配置为空')

        # if len(API.v3fk()['list']) < 1:
        #     OnlineCfgLog.append(f"v3风控配置为空：{API.v3fk()['list']}，默认打开")
        # else:
        #     print(API.v3fk())
        #     if API.v3fk()['enable'] == '0':
        #         OnlineCfgLog.append("v3风控关闭")
        #     else:
        #         OnlineCfgLog.append("v3风控打开")
        # print(API.custom())
        if '查询不到渠道层级和项目id层级的配置' in API.custom():
            OnlineCfgLog.append(f"{API.custom()}")
        else:
            OnlineCfgLog.append(f"自定义参数配置：{API.custom()['params']}")

        try:
            if '查询不到渠道层级和项目id层级的配置' in API.dmo():
                OnlineCfgLog.append(f"{API.dmo()}")
            elif 'd_status' in API.dmo():
                if API.dmo()['d_status'] == '1':
                    OnlineCfgLog.append("D模式配置开关：打开")
                    OnlineCfgLog.append(f"D模式上报比例：{API.dmo()['d_rate']}")
                    OnlineCfgLog.append(f"D模式延时时间：{API.dmo()['d_atTime']}")
                elif API.dmo()['d_status'] == '0':
                    OnlineCfgLog.append("D模式配置开关：关闭")
                else:
                    OnlineCfgLog.append("D模式配置为空")
            else:
                OnlineCfgLog.append("D模式配置为空")
        except:
            OnlineCfgLog.append('D模参数有误，请手动检查')
    else:
        OnlineCfgLog.append("审核打开")
        if len(API.first()['list']) < 1:
            OnlineCfgLog.append(f"合规化配置为空：{API.first()['list']}，默认关闭")
        else:
            if API.first()['list'][0]['audit'] == '0':
                OnlineCfgLog.append("合规化关闭")
            else:
                OnlineCfgLog.append("合规化打开")
    return OnlineCfgLog

# print(OnlineConfigOneself(appid='38726', cha='csj', pid='38726001'))

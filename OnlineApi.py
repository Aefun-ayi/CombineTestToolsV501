# -*- coding: utf-8 -*-
"""在线配置服务模块，负责接口调用与数据处理。"""

import base64
import json

import UrlConfig
import os
import requests
import OnlineApiData
import urllib.parse


class Api_request():
    """
  在线配置的请求
    """

    def __init__(self, pid, appid, user, pwd):
        """初始化对象的运行状态和依赖项。"""
        self.ip = UrlConfig.ip
        self.new_ip = UrlConfig.new_ip
        self.V2 = UrlConfig.V2_add_or_del
        self.custom = UrlConfig.custom_add_or_del
        self.Dmo = UrlConfig.Dmo_add_or_del
        self.V2_refresh = UrlConfig.V2_refresh
        self.refresh = UrlConfig.refresh
        self.login = UrlConfig.login
        self.Dmo_select = UrlConfig.dmo
        self.custom_select = UrlConfig.custom
        self.country_path = UrlConfig.country_list
        self.pid = pid
        self.appid = appid
        self.V2_select = UrlConfig.v2
        self.Overseas_refresh = UrlConfig.Overseas_refresh
        self.user = user
        self.pwd = pwd

    def login_token(self):
        """执行 login_token 对应的业务逻辑。"""
        login_url = f'{self.ip}{self.login}'
        login_info = {"uname": f"{self.user}", "pwd": f"{self.pwd}"}
        json_str = json.dumps(login_info, separators=(',', ':'))
        byte_data = json_str.encode('utf-8')
        base64_encoded = base64.b64encode(byte_data)
        # 将Base64编码的字节数据转换为字符串
        encoded_str = base64_encoded.decode('utf-8')
        # 去掉Base64编码结果中的等号
        encoded_str = encoded_str.rstrip('=')
        payload = f'value={encoded_str}&indexCode=bG9naW4%3D'
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        response = requests.request("POST", login_url, headers=headers, data=payload)

        # print(login.json().get("token"))
        return response.json().get("token")

    def V2_add_main(self, firstLock, nqDt, taFd, unLockSwitch, lockSwitch, ul_fas, unLockInterval, homeSwitch,
                    h_fas,
                    homeInterval, homeAuto, dianLiangSwitch, bat_fas, chongdianSwitch, power_fas, wifiSwitch, wf_fas,
                    taSw,
                    ta_fas, taIt, taAdIt):
        """提交 V2 线上配置并返回接口响应。"""
        url = self.ip + self.V2
        datas = OnlineApiData.V2_datas(token=self.login_token(), appid=self.appid, pid=self.pid,
                                       firstLock=firstLock, nqDt=nqDt, taFd=taFd,
                                       lockSwitch=lockSwitch, unLockSwitch=unLockSwitch,
                                       ul_fas=ul_fas, unLockInterval=unLockInterval,
                                       homeSwitch=homeSwitch,
                                       h_fas=h_fas, homeInterval=homeInterval, homeAuto=homeAuto,
                                       dianLiangSwitch=dianLiangSwitch, bat_fas=bat_fas,
                                       chongdianSwitch=chongdianSwitch,
                                       power_fas=power_fas, wifiSwitch=wifiSwitch, wf_fas=wf_fas,
                                       taSw=taSw, ta_fas=ta_fas, taIt=taIt, taAdIt=taAdIt)
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        # print(res.json())
        return res.json()

    def V2_refresh_main(self):
        """执行 V2_refresh_main 对应的业务逻辑。"""
        url = self.V2_refresh
        datas = {"token": f"{self.login_token()}",
                 "indexCode": "VjJMb2NrQ29uZmlnX0ZvTW92ZQ=="}
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        print(res.text)
        if res.text == 'ok':
            return True
        else:
            return False

    def V2_select_main(self):
        """执行 V2_select_main 对应的业务逻辑。"""
        url = self.ip + self.V2_select
        datas = {"token": f"{self.login_token()}",
                 "start": "0",
                 "limit": "100",
                 "appid": f"{self.appid}",
                 "cha": "",
                 "prjid": f"{self.pid}",
                 "buy_id": "",
                 "buy_act": "",
                 "status": "1",
                 "indexCode": "VjJMb2NrQ29uZmlnX0ZvTW92ZQ=="}
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        # print(res.json())
        return res.json()['data'][0]

    def V2_del_main(self):
        """执行 V2_del_main 对应的业务逻辑。"""
        url = self.ip + self.V2
        datas = self.V2_select_main()
        datas.update({"handle": "del", "token": f"{self.login_token()}", "indexCode": "VjJMb2NrQ29uZmlnX0ZvTW92ZQ=="})
        # print(datas)
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        # print(res.json())
        return res.json()

    def Dmo_add_main(self, rate, atTime):
        """执行 Dmo_add_main 对应的业务逻辑。"""
        url = self.ip + self.Dmo
        datas = {"token": f"{self.login_token()}",
                 "appid": f"{self.appid}",
                 "cha": "",
                 "prjid": f"{self.pid}",
                 "rate": f"{rate}",
                 "atTime": f"{atTime}",
                 "mode": "",
                 "cityStatus": "1",
                 "city": "all",
                 "sfCtr": "",
                 "scit": "600",
                 "status": "1",
                 "scheduleReport": "[{\"startHour\":0,\"endHour\":23,\"reportRate\":100}]",
                 "handle": "add",
                 "indexCode": "Y2xlYW5ETW9kZWxDb25maWdfRm9Nb3Zl"}
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        print(res.json())
        return res.json()

    def Dmo_select_main(self):
        """执行 Dmo_select_main 对应的业务逻辑。"""
        url = self.ip + self.Dmo_select
        datas = {"token": f"{self.login_token()}",
                 "appid": "",
                 "cha": "",
                 "prjid": f"{self.pid}",
                 "status": "",
                 "limit": "100",
                 "start": "0",
                 "indexCode": "Y2xlYW5ETW9kZWxDb25maWdfRm9Nb3Zl"}
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        # print(res.json())
        return res.json()['data'][0]

    def Dmo_del_main(self):
        """执行 Dmo_del_main 对应的业务逻辑。"""
        url = self.ip + self.Dmo
        datas = self.Dmo_select_main()
        datas.update({"status$$copy": "true",
                      "handle": "del",
                      "token": f"{self.login_token()}",
                      "indexCode": "Y2xlYW5ETW9kZWxDb25maWdfRm9Nb3Zl"})
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        print(res.json())
        return res.json()

    def Dmo_refresh_main(self):
        """执行 Dmo_refresh_main 对应的业务逻辑。"""
        url = self.ip + self.refresh
        datas = {"mapid": "20",
                 "indexCode": "Y2xlYW5ETW9kZWxDb25maWdfRm9Nb3Zl"}
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        if res.text == 'ok':
            return True
        else:
            return False

    def get_country_list(self):
        """执行 get_country_list 对应的业务逻辑。"""
        url = self.new_ip + self.country_path
        datas = {
            "token": f"{self.login_token()}",
            "indexCode": "Q3VzdG9tUGFyYW1Db25maWdfRm9Nb3Zl"
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        response = requests.request("POST", url, headers=headers, data=datas)
        print(response.json()['data']['list'])
        return response.json()['data']['list']

    def custom_Overseas_refresh_main(self):
        """执行 custom_Overseas_refresh_main 对应的业务逻辑。"""
        url = self.ip + self.Overseas_refresh
        datas = {
            "mapid": "5",
            "indexCode": "Q3VzdG9tUGFyYW1Db25maWdfRm9Nb3Zl"
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        try:
            res = requests.post(url, data=datas, headers=headers)
            if res.text.strip().lower() == 'ok':
                return True
            else:
                return False
        except requests.exceptions.Timeout:
            return False
        except requests.exceptions.RequestException as e:
            return False

    def custom_add_main(self, params, country, ruleType):
        """执行 custom_add_main 对应的业务逻辑。"""
        url = self.new_ip + self.custom
        datas = OnlineApiData.custom_add_payload(token=self.login_token(), appid=self.appid, params=params,
                                                 pid=self.pid, ruleType=ruleType, country=country)
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        print(res.json())
        return res.json()

    def custom_select_main(self):
        """执行 custom_select_main 对应的业务逻辑。"""
        url = self.new_ip + self.custom_select
        datas = {"token": f"{self.login_token()}",
                 "appid": "",
                 "cha": "",
                 "prjid": f"{self.pid}",
                 "status": "",
                 "params": "",
                 "start": "0",
                 "limit": "100",
                 "indexCode": "Q3VzdG9tUGFyYW1Db25maWdfRm9Nb3Zl"}
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        # print(res.json())
        return res.json()['data']

    def custom_del_main(self):
        """执行 custom_del_main 对应的业务逻辑。"""
        url = self.new_ip + self.custom
        datas = {"id": f"{self.custom_select_main()[0]['id']}",
                 "prjid": f"{self.pid}",
                 "appid": f"{self.appid}",
                 "ruleType":f"{self.custom_select_main()[0]['ruleType']}",
                 "country":f"{self.custom_select_main()[0]['country']}",
                 "cha": "",
                 "handle": "del",
                 "token": f"{self.login_token()}",
                 "indexCode": "Q3VzdG9tUGFyYW1Db25maWdfRm9Nb3Zl"}
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        return res.json()

    def custom_refresh_main(self):
        """执行 custom_refresh_main 对应的业务逻辑。"""
        url = self.new_ip + self.refresh
        datas = {"token": f"{self.login_token()}",
                 "mapid": "5",
                 "indexCode": "Q3VzdG9tUGFyYW1Db25maWdfRm9Nb3Zl"}
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        res = requests.post(url, data=datas, headers=headers)
        if res.text == 'ok':
            return True
        else:
            return False


#
if __name__ == "__main__":
    pid = '41533006'
    appid = pid[:5]
    #     firstLock = '0'  # 首次触发时间
    #     nqDt = '0'  # 自然量延时
    #     taFd = '0'  # 定时弹窗首次触发延时
    #     lockSwitch = '1'  # 锁屏新闻开关 1开0关
    #     unLockSwitch = '1'  # 解锁后弹窗开关 1开0关
    #     ul_fas = '1'  # 解锁后广告强弹开关 1开0关
    #     unLockInterval = '90'  # 解锁后弹窗频次 单位s
    #     homeSwitch = '1'  # home键弹窗开关 1开0关
    #     h_fas = '1'  # home弹窗广告强弹开关 1开0关
    #     homeInterval = '60'  # home弹窗频次 单位s
    #     homeAuto = '3'  # home弹窗自动点击间隔 单位s 实际为所有应外弹窗的自动点击间隔
    #     dianLiangSwitch = '1'  # 电量弹窗开关 1开0关
    #     bat_fas = '1'  # 电量弹窗广告强弹开关 1开0关
    #     chongdianSwitch = '1'  # 充电弹窗开关 1开0关
    #     power_fas = '1'  # 充电弹窗广告强弹开关 1开0关
    #     wifiSwitch = '1'  # wifi弹窗开关 1开0关
    #     wf_fas = '1'  # wifi弹窗广告强弹开关 1开0关
    #     taSw = '1'  # 定时弹窗开关 1开0关
    #     ta_fas = '1'  # 定时弹窗广告强弹开关 1开0关
    #     taIt = '120'  # 定时弹窗频次 单位s
    #     taAdIt = '10'  # 定时弹窗前的广告预请求 单位s
    #     atTime = '10'  # D模配置自动激活时间延长时间 单位s
    #     rate = '100'  # D模配置激活比例  百分比
    #     params = {
    #         "vivo_setWallpaper_type": "3",
    #         "track_rate": "100",
    #         "min_detect_creating": "3",
    #         "low_created_percent": "1.1",
    #         "quick_app_daily": "3",
    #         "open_quick_enable": "1",
    #         "quick_app_path": "hap://app/com.fyyd.rpk?book_id=1000123&QUICK_APP_ST_CHANNEL=vivo_39880&platform=vivo&adv_id=vivo&projectid=__PROJECT_ID__&promotionid=__PROMOTION_ID__&creativetype=__CTYPE__&clickid=__CLICKID__"
    #     }
    a = Api_request(
        pid=pid, appid=appid,
        user=os.environ["ONLINE_API_USERNAME"], pwd=os.environ["ONLINE_API_PASSWORD"],
    )
    #     print(a.custom_select_main())
    # print(a.custom_Overseas_refresh_main())
    # a.V2_lock()
    # time.sleep(3)
    # print(a.V2_refresh_main())
    # a.V2_select_main()
    # a.V2_del_main()
    # a.Dmo_add_main()
    # a.Dmo_select_main()
    # a.Dmo_del_main()
    # a.custom_add_main()
    # a.custom_select_main()
    # a.custom_del_main()
    # print(a.custom_refresh_main())
    # print(a.Dmo_refresh_main())
    a.get_country_list()

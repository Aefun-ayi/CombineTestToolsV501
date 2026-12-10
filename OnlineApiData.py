# -*- coding: utf-8 -*-
"""在线配置服务模块，负责接口调用与数据处理。"""

import urllib.parse


def V2_datas(token, appid, pid, firstLock, nqDt, taFd, unLockSwitch, lockSwitch, ul_fas, unLockInterval, homeSwitch,
             h_fas,
             homeInterval, homeAuto, dianLiangSwitch, bat_fas, chongdianSwitch, power_fas, wifiSwitch, wf_fas, taSw,
             ta_fas, taIt, taAdIt):
    """构建 V2 线上配置接口所需的请求参数。"""
    payload = {
        "token": f"{token}",
        "lockStyle": "news_100,card_0,outNews_0",
        "appid": f"{appid}",
        "cha": " ",
        "prjid": f"{pid}",
        "buy_id": "",
        "buy_act": "",
        "status": "1",
        "firstLock": f"{firstLock}",
        "firstLockNew": "0",
        "firstUnLock": "0",
        "firstHome": "0",
        "taFd": f"{taFd}",
        "nqDt": f"{nqDt}",
        "ipShield": "1",
        "markShield": "1",
        "dayTotalNum": "50",
        "lockTotalNum": "50",
        "unlockTotalNum": "50",
        "homeNum": "50",
        "taNum": "50",
        "openLifeTime": "0",
        "showSettingPage": "0",
        "cityStatus": "0",
        "city": "4201,1100",
        "lockStatus": "1",
        "lockCity": "all",
        "unLockStatus": "1",
        "unLockCity": "all",
        "homeStatus": "1",
        "homeCity": "all",
        "taSta": "1",
        "taCity": "all",
        "lockSwitch": f"{lockSwitch}",
        "outNewsSw": "0",
        "unLockSwitch": f"{unLockSwitch}",
        "ul_fas": f"{ul_fas}",
        "unLockInterval": f"{unLockInterval}",
        "unLockStyle": "[{\"path\":[\"pop#1\",\"ldyBefore#plaque\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"win\",\"deeplink\":\"\",\"per\":\"70\",\"close\":\"0\"},{\"path\":[\"pop#1\",\"ldyBefore#video\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"win\",\"deeplink\":\"\",\"per\":\"30\",\"close\":\"0\"}]",
        "homeSwitch": f"{homeSwitch}",
        "h_fas": f"{h_fas}",
        "homeInterval": f"{homeInterval}",
        "homeAuto": f"{homeAuto}",
        "ldyAuto": "10000",
        "homeStyle": "[{\"path\":[\"pop#1\",\"ldyBefore#plaque\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"win\",\"deeplink\":\"\",\"per\":\"70\",\"close\":\"0\"},{\"path\":[\"pop#1\",\"ldyBefore#video\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"win\",\"deeplink\":\"\",\"per\":\"30\",\"close\":\"0\"}]",
        "dianLiangSwitch": f"{dianLiangSwitch}",
        "bat_fas": f"{bat_fas}",
        "dianLiangPer": "80#60#40#20",
        "dianLiangModel": "1",
        "ejectInterval": "120",
        "dianLiangStyle": "[{\"path\":[\"pop#1\",\"ldyBefore#plaque\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"dianLiang\",\"deeplink\":\"\",\"per\":\"100\",\"close\":\"0\"}]",
        "chongdianSwitch": f"{chongdianSwitch}",
        "power_fas": f"{power_fas}",
        "chongdianStyle": "[{\"path\":[\"pop#1\",\"ldyBefore#plaque\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"chongdian\",\"deeplink\":\"\",\"per\":\"100\",\"close\":\"0\"}]",
        "wifiSwitch": f"{wifiSwitch}",
        "wf_fas": f"{wf_fas}",
        "wifiStyle": "[{\"path\":[\"pop#1\",\"ldyBefore#plaque\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"wifi\",\"deeplink\":\"\",\"per\":\"100\",\"close\":\"0\"}]",
        "taSw": f"{taSw}",
        "ta_fas": f"{ta_fas}",
        "taSt": "00:00:00",
        "taEt": "00:00:00",
        "taIt": f"{taIt}",
        "taAdIt": f"{taAdIt}",
        "taSty": "[{\"path\":[\"pop#1\",\"ldyBefore#plaque\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"win\",\"deeplink\":\"\",\"per\":\"70\",\"close\":\"0\"},{\"path\":[\"pop#1\",\"ldyBefore#video\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"win\",\"deeplink\":\"\",\"per\":\"30\",\"close\":\"0\"}]",
        "highSw": "1",
        "highAdFas": "0",
        "minInterval": "",
        "maxInterval": "600",
        "highAdStyle": "[{\"path\":[\"pop#1\",\"ldyBefore#plaque\",\"ldy#1\",\"\"],\"xIconZoom\":\"100\",\"style\":\"type_high_clean_dialog\",\"deeplink\":\"\",\"per\":\"100\",\"close\":\"0\"}]",
        "pSw": "0",
        "pFas": "0",
        "pSt": "",
        "pEt": "",
        "pIt": "0",
        "taPointStyle": "[]",
        "wkStatus": "1",
        "wkPakList": "[]",
        "wkInterval": "300",
        "wkCity": "all",
        "handle": "add",
        "indexCode": "VjJMb2NrQ29uZmlnX0ZvTW92ZQ=="
    }

    return payload


def custom_add_payload(token, params, pid, appid, ruleType, country):
    """执行 custom_add_payload 对应的业务逻辑。"""
    encoded_payload = urllib.parse.quote(params)
    payload = f'token={token}&params={encoded_payload}&prjid={pid}&appid={appid}&ruleType={ruleType}&country={country}&cha=&status=1&handle=add&indexCode=Q3VzdG9tUGFyYW1Db25maWdfRm9Nb3Zl'
    encoded_payload = urllib.parse.quote(payload)
    print(payload)
    return payload

# print(custom_add_payloabd())

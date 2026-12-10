# -*- coding: utf-8 -*-
"""配置处理模块，负责读取、转换或维护相关配置。"""

import base64
import requests


def get_encoded_payload(appid, chan, pid, sid):
    """执行 get_encoded_payload 对应的业务逻辑。"""
    # 构建要发送的数据
    payload = {
        "buy_id": "default",
        "imei": "658992ce-34ad-45f6-965c-ecec952a4294",
        "pid": pid,
        "sid": sid,
        "lsn": "85202900",
        "appid": appid,
        "isNewUser": "1",
        "brand": "HUAWEI",
        "os_version": "ele-al00 10.1.0.162(c00e160r2p11)",
        "debug": "1",
        "oaid": "658992ce-34ad-45f6-965c-ecec952a4294",
        "cha_id": chan,
        "buy_act": "default",
        "os": "EmotionUI_12.0.0"
    }
    # 将数据编码为utf-8格式的字符串
    s = str(payload).encode("utf-8")
    # 使用base64编码
    code = base64.b64encode(s).decode("utf-8")
    return code


def fetch_config(appid, chan, pid, sids):
    """执行 fetch_config 对应的业务逻辑。"""
    # 存储配置信息的列表
    configs = []
    for sid in sids:
        # 获取编码后的数据
        code = get_encoded_payload(appid, chan, pid, sid)
        # 构建请求url
        url = f'https://cfg.vigame.cn/v14/extend?value={code}'
        print(url)
        # 发送请求
        response = requests.get(url)
        # 将响应的json数据添加到配置列表中
        configs.append(response.json())
    return configs


def parse_strategies(connect):
    """执行 parse_strategies 对应的业务逻辑。"""
    # 解析策略
    strategies = connect.get("strategys", [])
    ad_positions = connect.get("adPositions", [])
    return strategies, ad_positions


def group_strategies_by_type(strategies, ad_positions):
    """执行 group_strategies_by_type 对应的业务逻辑。"""
    # 将策略根据类型分组
    msg_config = []
    video_config = []
    plaque_config = []
    splash_config = []

    for strategy in strategies:
        for ad_position in ad_positions:
            if strategy['name'] in ad_position['strategys']:
                if 'msg' in ad_position['strategys']:
                    msg_config.append(ad_position['name'])
                if 'video' in ad_position['strategys']:
                    video_config.append(ad_position['name'])
                if 'plaque' in ad_position['strategys']:
                    plaque_config.append(ad_position['name'])
                if 'splash' in ad_position['strategys']:
                    splash_config.append(ad_position['name'])
    return splash_config, msg_config, plaque_config, video_config


def AdNameCfg(appid, chan, pid):
    """执行 AdNameCfg 对应的业务逻辑。"""
    # 获取配置信息
    sids = ['all', '1066A_A', '1066B_B', '1066C_C']
    configs = fetch_config(appid, chan, pid, sids)
    ad_names={'splash':[],'msg':[],'plaque':[],'video':[]}

    for connect in configs:
        strategies, ad_positions = parse_strategies(connect)
        splash, msg, plaque, video = group_strategies_by_type(strategies, ad_positions)
        ad_names['splash'].extend(splash)
        ad_names['msg'].extend(msg)
        ad_names['plaque'].extend(plaque)
        ad_names['video'].extend(video)

    return ad_names


def group_sids_by_type(strategies):
    """执行 group_sids_by_type 对应的业务逻辑。"""
    # 将策略根据广告位类型分组

    msg_sid = []
    video_sid = []
    plaque_sid = []
    splash_sid = []

    for strategy in strategies:
        for sid in strategy['sids']:
            if '_msg' in sid:
                msg_sid.append(sid)
            if '_video' in sid:
                video_sid.append(sid)
            if '_plaque' in sid:
                plaque_sid.append(sid)
            if '_splash' in sid:
                splash_sid.append(sid)

    return splash_sid, msg_sid, plaque_sid, video_sid


def AdSourcesCfg(appid, chan, pid):
    """执行 AdSourcesCfg 对应的业务逻辑。"""
    # 获取配置信息
    sids = ['all', '1066A_A', '1066B_B', '1066C_C']
    configs = fetch_config(appid, chan, pid, sids)
    ad_sources = {'splash': [], 'msg': [], 'plaque': [], 'video': []}

    for connect in configs:
        strategies, _ = parse_strategies(connect)
        splash, msg, plaque, video = group_sids_by_type(strategies)
        ad_sources['splash'].extend(splash)
        ad_sources['msg'].extend(msg)
        ad_sources['plaque'].extend(plaque)
        ad_sources['video'].extend(video)

    return ad_sources


def group_strategies_by_sid(ad_group, stra_name):
    """执行 group_strategies_by_sid 对应的业务逻辑。"""
    # 将策略根据广告位分组
    a_group = []
    b_group = []
    c_group = []
    all_group = []

    for strategy in stra_name:
        if "1066C_C" in ad_group:
            c_group.append(strategy['strategy'])
        if "1066B_B" in ad_group:
            b_group.append(strategy['strategy'])
        if "1066A_A" in ad_group:
            a_group.append(strategy['strategy'])
        if "all" in ad_group:
            all_group.append(strategy['strategy'])

    return all_group, a_group, b_group, c_group


def AdGroupCfg(appid, chan, pid):
    """执行 AdGroupCfg 对应的业务逻辑。"""
    # 获取配置信息
    sids = ['all', '1066A_A', '1066B_B', '1066C_C']
    configs = fetch_config(appid, chan, pid, sids)
    group_info = {'group':[]}


    for connect in configs:
        ad_group = connect['sid']
        stra_name = connect['strategys']
        all_g, a_g, b_g, c_g = group_strategies_by_sid(ad_group, stra_name)
        group_info['group'].extend(all_g)


    return group_info

# appid = '98765'
# pid = '987654321'
# chan = 'csj'
# a = AdGroupCfg(appid=appid, pid=pid, chan=chan)
# print(a)

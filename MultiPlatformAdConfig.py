# -*- coding: utf-8 -*-
"""配置处理模块，负责读取、转换或维护相关配置。"""

import re
from MapAndAes import map_json_keys
import requests
import json
import base64
import urllib.parse


def get_ad_info(url, payload, request_ip):
    """执行 get_ad_info 对应的业务逻辑。"""
    headers = {
        'X-Forwarded-For': f"{request_ip}",
        'Content-Type': 'application/json'
    }
    print(headers)
    # 使用json.dumps确保正确的JSON格式
    if isinstance(payload, dict):
        payload_str = json.dumps(payload)
    else:
        payload_str = payload

    response = requests.request("POST", url, headers=headers, data=payload_str)
    return response.json()['data']


def OldVigame(num):
    """执行 OldVigame 对应的业务逻辑。"""
    old_url = f'http://dnsdk.vimedia.cn:8090/v5/FromConfigInfo?singleid={num}'
    res = requests.get(old_url)
    # print(res.json())
    return res.json()


def guiyin_info(turl_campaign_name, network):
    """执行 guiyin_info 对应的业务逻辑。"""
    info = {
        "turl_campaign_name": f"{turl_campaign_name}",
        "channel_name": f"{network}"
    }
    encode_info = base64.b64encode(
        json.dumps(info, ensure_ascii=False).encode('utf-8')
    ).decode('utf-8')  # 转换为字符串
    return encode_info


def get_new_server_info(response_data, network, turl_campaign_name, install_time, fw_ver='3'):
    """
    从接口返回的数据中提取指定字段

    Args:
        response_data: 接口返回的完整数据

    Returns:
        dict: 包含指定字段的字典
    """
    try:
        # 提取基础字段
        data = response_data["data"]
        channel_tag = data.get("channelTag", "")
        app_id = data.get("appid", "")
        pj_id = data.get("pjId", "")

        # 构建返回字典
        result = {
            "cha": channel_tag,
            "apid": app_id,
            "pid": pj_id,
            "attribution": guiyin_info(turl_campaign_name, network),
            "fw": '3',
            "install_time": install_time,
            "fw_ver": fw_ver
        }

        return result

    except KeyError as e:
        print(f"数据格式错误，缺少字段: {e}")
        return {}
    except Exception as e:
        print(f"处理数据时发生错误: {e}")
        return {}


def get_new_host(response_data):
    """
    从接口返回的数据中提取指定字段

    Args:
        response_data: 接口返回的完整数据

    Returns:
        dict: 包含指定字段的字典
    """
    try:
        # 提取基础字段
        data = response_data["data"]
        # 从 moduleData 中提取域名
        module_data = data.get("moduleData", "")
        domain = None
        # 使用正则表达式匹配 new_host 后面的域名
        pattern = r"new_host;([^;#]+)"
        match = re.search(pattern, module_data)
        if match:
            domain = match.group(1)
        # 构建返回字典
        result = {
            "path1": domain
        }

        return result

    except KeyError as e:
        print(f"数据格式错误，缺少字段: {e}")
        return {}
    except Exception as e:
        print(f"处理数据时发生错误: {e}")
        return {}


# # 测试代码
# if __name__ == "__main__":
#     b = OldVigame('43000002')
#     # print("执行成功！返回数据:")
#     # print(b)
#     network = "applovin"
#     #
#     data = get_new_server_info(response_data=b, network=network)
#     mapped_json, key_mapping = map_json_keys(data, data['apid'])
#     #
#     url = f"https://{get_new_host(b)['path1']}/enclose"
#
#     print("请求数据:", mapped_json)
#     print("请求URL:", url)
#
#     result = get_ad_info(url=url, payload=mapped_json)
#     print(result)
#     try:
#         # Base64解码
#         decoded_bytes = base64.b64decode(result)
#         decoded_str = decoded_bytes.decode('utf-8')
#         # 解析为JSON对象
#         decoded_json = json.loads(decoded_str)
#         # print("\n格式化后的JSON:")
#         # print(json.dumps(decoded_json, indent=2, ensure_ascii=False))
#         # 提取平台信息
#         platforms = decoded_json.get("platforms", [])
#         media_platform = decoded_json.get("media_platform", "")
#
#         print("\n📱 平台信息:")
#         for platform in platforms:
#             print(f"   平台名称: {platform.get('platform_name', '')}")
#             print(f"   App ID: {platform.get('appid', '')}")
#             print(f"   App Key: {platform.get('ak', '')}")
#             print(f"   投放平台: {media_platform}")
#
#         # 按广告类型分类space_id
#         spaces = decoded_json.get("spaces", [])
#         ad_type_mapping = {}
#
#         for space in spaces:
#             ad_type = space.get("ad_type", "")
#             space_id = space.get("space_id", "")
#             rid_info = space.get("rid", [{}])[0].get("rid_id", "") if space.get("rid") else ""
#             ctl_info = space.get("ctl", {})
#
#             if ad_type not in ad_type_mapping:
#                 ad_type_mapping[ad_type] = []
#
#             ad_type_mapping[ad_type].append({
#                 "space_id": space_id,
#                 "rid": rid_info,
#                 "control": ctl_info
#             })
#
#         print(f"\n🎯 按广告类型分类:")
#         for ad_type, spaces_list in ad_type_mapping.items():
#             print(f"\n   {ad_type} 广告:")
#             for space_info in spaces_list:
#                 control_info = space_info["control"]
#                 if control_info:  # 如果有控制信息
#                     print(f"     Space ID: {space_info['space_id']}")
#                     # print(f"     版位ID: {space_info['rid']}\n")
#                     # print(f"     最大展示: {control_info.get('ccount', 'N/A')}次")
#                     # print(f"     间隔: {control_info.get('sswait', 'N/A')}ms")
#                 else:
#                     print(f"     Space ID: {space_info['space_id']}")
#                     # print(f"     版位ID: {space_info['rid']}")
#
#         # 统计信息
#         print(f"\n📊 统计信息:")
#         print(f"   总广告位数量: {len(spaces)}")
#         for ad_type, spaces_list in ad_type_mapping.items():
#             print(f"   {ad_type}广告数量: {len(spaces_list)}")
#
#     except Exception as e:
#         print(f"解码失败: {e}")

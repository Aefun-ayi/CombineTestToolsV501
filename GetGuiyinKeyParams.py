# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import json


def find_adjust_token(data, target_key='ADJUST_TOKEN'):
    """
    递归查找JSON数据中ADJUST_TOKEN对应的值
    """
    if isinstance(data, dict):
        # 如果当前层级是字典，检查是否有ADJUST_TOKEN键
        for key, value in data.items():
            if key == target_key:
                return value
            # 递归查找子层级
            result = find_adjust_token(value, target_key)
            if result is not None:
                return result
    elif isinstance(data, list):
        # 如果当前层级是列表，遍历每个元素
        for item in data:
            result = find_adjust_token(item, target_key)
            if result is not None:
                return result
    return None

def extract_adjust_token_from_string(json_string):
    """
    从JSON字符串中提取ADJUST_TOKEN
    """
    try:
        data = json.loads(json_string)
        return find_adjust_token(data)
    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {e}")
        return None

def extract_adjust_token_from_dict(data_dict):
    """
    从Python字典中提取ADJUST_TOKEN
    """
    return find_adjust_token(data_dict)

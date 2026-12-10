# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import hashlib
import secrets


KEY_SIZE = 16
HEADER_SIZE = 8


def generate_key(seed):
    """执行 generate_key 对应的业务逻辑。"""
    digest = hashlib.md5(seed.encode("utf-8")).digest()
    return bytes(digest[index] ^ digest[index + 8] for index in range(KEY_SIZE))


def encode(raw_data, key=None):
    """执行 encode 对应的业务逻辑。"""
    if isinstance(raw_data, str):
        raw_data = raw_data.encode("utf-8")
    if key is None:
        key = secrets.token_bytes(KEY_SIZE)
    if len(key) != KEY_SIZE:
        raise ValueError("Mush key must be exactly 16 bytes")

    result = bytearray(len(raw_data) + KEY_SIZE)
    result[:HEADER_SIZE] = key[:HEADER_SIZE]
    result[-HEADER_SIZE:] = key[HEADER_SIZE:]
    for index, value in enumerate(raw_data):
        result[index + HEADER_SIZE] = value ^ key[index % KEY_SIZE]
    return bytes(result)


def decode(raw_data):
    """执行 decode 对应的业务逻辑。"""
    if len(raw_data) < KEY_SIZE:
        raise ValueError("Mush data must be at least 16 bytes")

    key = raw_data[:HEADER_SIZE] + raw_data[-HEADER_SIZE:]
    content = raw_data[HEADER_SIZE:-HEADER_SIZE]
    return bytes(
        value ^ key[index % KEY_SIZE]
        for index, value in enumerate(content)
    )

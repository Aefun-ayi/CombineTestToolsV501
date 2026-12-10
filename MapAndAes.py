# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import json
import hashlib
import base64

import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import binascii
from collections import defaultdict


class KeymapsRule1:
    """KeymapsRule1 的业务处理类。"""

    @staticmethod
    def seed(pkg):
        """生成种子字符串"""
        return hashlib.md5(pkg.encode('utf-8')).hexdigest()

    @staticmethod
    def map_key_rule1(key, seed_hash):
        """
        规则1的键映射
        """
        # 计算 MD5(key + seed_hash)
        data = (key + seed_hash).encode('utf-8')
        md5_result = hashlib.md5(data).digest()

        # Base64编码
        r1 = base64.b64encode(md5_result).decode('utf-8')

        # 提取字母字符
        first_n = 4
        sb = []
        skipped = 0

        for c in r1:
            if ('a' <= c <= 'z') or ('A' <= c <= 'Z'):
                if len(sb) < first_n + skipped:
                    sb.append(c)
                else:
                    break
            elif len(sb) < first_n:
                skipped += 1

        return ''.join(sb).lower()


    @staticmethod
    def _map_key(digest, first_n):
        """执行 _map_key 对应的业务逻辑。"""
        r1 = base64.b64encode(digest).decode('ascii')
        result = []
        skipped = 0
        for char in r1:
            if char.isascii() and char.isalpha():
                if len(result) < first_n + skipped:
                    result.append(char)
                else:
                    break
            elif len(result) < first_n:
                skipped += 1
        return ''.join(result).lower()

    @staticmethod
    def map_key_rule2(key, seed_hash):
        """\u89c4\u52192\uff1aSHA-256 + Base64 + \u5b57\u6bcd\u63d0\u53d6\u3002"""
        digest = hashlib.sha256((key + seed_hash).encode('utf-8')).digest()
        return KeymapsRule1._map_key(digest, 6)

    @staticmethod
    def map_key(key, seed_hash, rule_version=1):
        """执行 map_key 对应的业务逻辑。"""
        if rule_version == 1:
            return KeymapsRule1.map_key_rule1(key, seed_hash)
        if rule_version == 2:
            return KeymapsRule1.map_key_rule2(key, seed_hash)
        raise ValueError(f'\u4e0d\u652f\u6301\u7684\u6620\u5c04\u89c4\u5219\u7248\u672c: {rule_version}')

    @staticmethod
    def hash_int1(value):
        """执行 hash_int1 对应的业务逻辑。"""
        digest = hashlib.md5(value.encode('utf-8')).digest()
        result = bytes([
            (digest[0] ^ digest[4] ^ digest[8] ^ digest[12]) & 0x7f,
            digest[1] ^ digest[5] ^ digest[9] ^ digest[13],
            digest[2] ^ digest[6] ^ digest[10] ^ digest[14],
            digest[3] ^ digest[7] ^ digest[11] ^ digest[15],
        ])
        return int.from_bytes(result, byteorder='big', signed=False)

    @staticmethod
    def validate_seed(key, value, origin_key, rule_version):
        """执行 validate_seed 对应的业务逻辑。"""
        if not key or not value:
            return None
        mapped = KeymapsRule1.map_key(origin_key, KeymapsRule1.seed(value), rule_version)
        return value if mapped == key else None


class SeedKeymapSet:
    """\u7f13\u5b58\u540c\u4e00\u4e2a seed \u548c\u89c4\u5219\u7248\u672c\u4e0b\u7684\u6b63\u53cd\u5411\u6620\u5c04\u7ed3\u679c\u3002"""

    def __init__(self, seed, rule_version=1):
        """初始化对象的运行状态和依赖项。"""
        self.seed = seed
        self.rule_version = rule_version
        self.keymaps = {}
        self.reverse_keymaps = {}
        self.maps_count = defaultdict(int)

    def map_key_with_rule(self, key):
        """执行 map_key_with_rule 对应的业务逻辑。"""
        if key not in self.keymaps:
            mapped = KeymapsRule1.map_key(key, self.seed, self.rule_version)
            self.keymaps[key] = mapped
            self.reverse_keymaps[mapped] = key
            self.maps_count[mapped] += 1
        return self.keymaps[key]

    def convert_reverse_key_rule1(self, obfuscated_key):
        """执行 convert_reverse_key_rule1 对应的业务逻辑。"""
        return self.reverse_keymaps.get(obfuscated_key, '')

    def statistic_duplicated_keys(self):
        """执行 statistic_duplicated_keys 对应的业务逻辑。"""
        duplicate_values = {value for value, count in self.maps_count.items() if count > 1}
        return {
            value: [key for key, mapped in self.keymaps.items() if mapped == value]
            for value in duplicate_values
        }


class AESCrypto:
    """AESCrypto 的业务处理类。"""
    def __init__(self, key, iv):
        """
        AES加密工具类

        Args:
            key: 密钥字符串
            iv: 初始化向量字符串
        """
        # 将密钥和IV转换为16字节（128位）
        self.key = self._ensure_16_bytes(key)
        self.iv = self._ensure_16_bytes(iv)

    def _ensure_16_bytes(self, data):
        """确保数据为16字节"""
        if isinstance(data, str):
            data = data.encode('utf-8')

        # 如果长度不足16字节，用0填充
        if len(data) < 16:
            return data.ljust(16, b'\0')
        # 如果超过16字节，截取前16字节
        elif len(data) > 16:
            return data[:16]
        return data

    def encrypt(self, plaintext):
        """
        AES CBC模式加密，使用PKCS7填充

        Args:
            plaintext: 明文字符串或字节

        Returns:
            base64编码的加密结果
        """
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')

        # 创建AES cipher对象
        cipher = AES.new(self.key, AES.MODE_CBC, self.iv)

        # PKCS7填充并加密
        padded_data = pad(plaintext, AES.block_size)
        encrypted_data = cipher.encrypt(padded_data)

        # Base64编码
        return base64.b64encode(encrypted_data).decode('utf-8')

    def decrypt(self, ciphertext):
        """
        AES CBC模式解密

        Args:
            ciphertext: base64编码的密文字符串

        Returns:
            解密后的明文字符串
        """
        # Base64解码
        encrypted_data = base64.b64decode(ciphertext)

        # 创建AES cipher对象
        cipher = AES.new(self.key, AES.MODE_CBC, self.iv)

        # 解密并去除填充
        decrypted_data = cipher.decrypt(encrypted_data)
        unpadded_data = unpad(decrypted_data, AES.block_size)

        return unpadded_data.decode('utf-8')


def map_json_keys(json_data, seed_key, rule_version=1):
    """
    映射JSON中的所有键

    Args:
        json_data: JSON字符串或字典
        seed_key: 种子键

    Returns:
        映射后的字典
    """
    if isinstance(json_data, str):
        data = json.loads(json_data)
    else:
        data = json_data

    # 生成种子哈希
    seed_hash = KeymapsRule1.seed(seed_key)
    # print(f"种子键: {seed_key}")
    # print(f"种子哈希: {seed_hash}")

    result = {}
    key_mapping = {}

    for original_key, value in data.items():
        mapped_key = KeymapsRule1.map_key(original_key, seed_hash, rule_version)
        result[mapped_key] = value
        key_mapping[original_key] = mapped_key

    return result, key_mapping


def download_file(url: str, timeout=10) -> list[str]:
    """下载文件并按行返回 key 列表"""
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    return [line.strip() for line in resp.text.splitlines() if line.strip()]


def merge_and_map(urls: list[str], seed_key: str, rule_version=1, timeout=10) -> dict:
    """合并去重 -> 映射 -> 返回 {原始: 映射} 表"""
    all_keys = set()
    for url in urls:
        keys = download_file(url, timeout=timeout)
        all_keys.update(keys)

    seed_hash = KeymapsRule1.seed(seed_key)
    key_mapping = {}
    for k in all_keys:
        mk = KeymapsRule1.map_key(k, seed_hash, rule_version)
        key_mapping[k] = mk

    return key_mapping


def reverse_mapped_json_with_table(mapped_json, mapping_table):
    """反向映射：用接口映射表反查原文 key"""
    reverse_mapping = {v: k for k, v in mapping_table.items()}
    original_json = {}
    for mapped_key, value in mapped_json.items():
        if mapped_key in reverse_mapping:
            original_json[reverse_mapping[mapped_key]] = value
        else:
            original_json[f"UNKNOWN_{mapped_key}"] = value
    return original_json


def encrypt_json_data(json_data, key, iv):
    """
    加密JSON数据

    Args:
        json_data: 要加密的JSON数据（字典）
        key: 加密密钥
        iv: 初始化向量

    Returns:
        加密后的base64字符串
    """
    # 创建AES加密器
    crypto = AESCrypto(key, iv)

    # # 将JSON转换为字符串
    json_str = json.dumps(json_data, ensure_ascii=False)

    # 加密
    encrypted_data = crypto.encrypt(json_str)

    return encrypted_data

def encrypt_str(json_data, key, iv):
    """
    加密JSON数据

    Args:
        json_data: 要加密的JSON数据（字典）
        key: 加密密钥
        iv: 初始化向量

    Returns:
        加密后的base64字符串
    """
    # 创建AES加密器
    crypto = AESCrypto(key, iv)

    # 加密
    encrypted_data = crypto.encrypt(json_data)

    return encrypted_data

# def main():
#     # 输入数据
#     seed_key = "41349"
#     aes_key = "41349_google0000"
#     aes_iv = "41349_google0000"
#
#     # 修复JSON字符串中的转义问题
#     json_str = '''{"top_inside_time":"300","top_re_mode":"2","top_load_stg":"2","ol_adjust_active_init":"1","xm_tech2_enable":"1","top_bid_wait":"15","top_ul_intv":"60","top_act_report_pkg":"1111","track_auto_true":"1","top_finish_ad":"1","risk_adjust_timeout":"60","rk_key_secure_dy":"20","rk_app_black_list":"[\\"com.github.uiautomator\\"]","dd_st_adj_ogc_delay":"180","ol_datax_fail10":"10","rk_app_num_dy":"3","rk_ol_my_app_pkgs":"[\\"com.netflix.mediaclient\\"]","top_iaa_ta_intv":"30","nqdt":"0","top_out_true":"1","dd_st_enable":"1","dd_st_adj_empty_delay":"180","top_ta_enable":"1","rk_screen_recording_dy":"1200","top_iaa_ta_enable":"1","top_app_id":"8628780","track_init_delay":"60","ol_datax_fail3":"3","rk_install_origin_list":"{\\"transsion\\":[\\"com.transsnet.store\\"]}","ol_track_rate_tag":"1","top_ta_intv":"60","top_iaa_ad_pos":"eyJwbGF0Zm9ybXMiOlt7InBsYXRmb3JtX25hbWUiOiJtYXgiLCJhcHBpZCI6ImNvbS5maWxlLnJlY292ZXJ5LnNkaGF5LmFuZHJvaWQiLCJhayI6Ik9jY0dkN1I3YlRXNTNhaEVIZFUxSTE5Y3l6Q2VNNldtazcxTUZTVHJ4X3ctYWNEc0ZodFRpMTllLU1JTFNwNkJ4OFhBYjAwV194VlpYa1BvUEhLN0lVIn1dLCJleHQiOnsic3BhY2VfcmVxdWVzdF9pZCI6IjE3NTAyMTQ2ODQifSwic3BhY2VzIjpbeyJzcGFjZV9pZCI6IjIzMDAwMDE0IiwiYWRfdHlwZSI6InBsYXF1ZSIsInJpZCI6W3sicmlkX2lkIjoiZjlhNjY5NTE0MzJiZDkwMiJ9XX0seyJzcGFjZV9pZCI6IjIzMDAwMDE2IiwiYWRfdHlpeZSI6InBsYXF1ZSIsInRlZCI6W3sicmlkX2lkIjoiZjlhNjY5NTE0MzJiZDkwMiJ9XX0seyJzcGFjZV9pZCI6IjExMDAwMDA0IiwiYWRfdHlwZSI6InZpZGVvIiwicmlkIjpbeyJyaWRfaWQiOiIzOTI1MTljZTM5Y2Y1NzJmIn1dfV19==","top_in_true":"1","rk_usb_block":"0","top_ad_platform":"0","dd_st_delay":"60","ol_auto_delay":"30","top_click_limit":"65","top_ad_pos":"[ { \\"placeId\\": \\"982075453\\", \\"f\\": 1 ,\\"per\\": 0,\\"st\\": 6000} ,{ \\"placeId\\": \\"982075431\\", \\"f\\": 2 ,\\"per\\": 0,\\"st\\": 6000}]","top_play_cd_time":"10","top_revenue_day_set":"10,20","ol_auto_tag":"1","top_app_key":"adabe29ea37f07193a164605835c46e69","xm_force_new":"1","top_ul_enable":"1","top_ext_load":"1"}'''
#
#     # 映射处理
#     mapped_json, key_mapping = map_json_keys(json_str, seed_key)
#
#     print("\n映射后的JSON:")
#     print(json.dumps(mapped_json, indent=2, ensure_ascii=False))
#
#     # AES加密处理
#     print("\n=== AES加密处理 ===")
#     print(f"加密密钥: {aes_key}")
#     print(f"初始化向量: {aes_iv}")
#
#     # 加密映射后的JSON数据
#     encrypted_data = encrypt_json_data(mapped_json, aes_key, aes_iv)
#
#     print(f"\n加密后的数据 (base64):")
#     print(encrypted_data)
#
#     # 解密验证
#     print("\n=== 解密验证 ===")
#     try:
#         crypto = AESCrypto(aes_key, aes_iv)
#         decrypted_data = crypto.decrypt(encrypted_data)
#         decrypted_json = json.loads(decrypted_data)
#         print(decrypted_json)
#         print("解密成功！解密后的数据与原始数据一致。")
#
#     except Exception as e:
#         print(f"解密失败: {e}")
#
#
# if __name__ == "__main__":
#     main()

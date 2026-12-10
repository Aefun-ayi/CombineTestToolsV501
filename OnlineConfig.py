# -*- coding: utf-8 -*-
"""配置处理模块，负责读取、转换或维护相关配置。"""

import UrlConfig
import requests


class OnlineCfg():
    """OnlineCfg 的业务处理类。"""
    def __init__(self, appid, cha, pid):
        """初始化对象的运行状态和依赖项。"""
        self.ip = UrlConfig.ip
        self.login_cfg = UrlConfig.login
        self.v2_cfg = UrlConfig.v2
        self.v3fk_cfg = UrlConfig.v3fk
        self.audit_cfg = UrlConfig.audit
        self.custom_cfg = UrlConfig.custom
        self.first_cfg = UrlConfig.first
        self.dmo_cfg = UrlConfig.dmo
        self.jh_cfg = UrlConfig.jh
        self.blackCfg = UrlConfig.blackcfg
        self.appid = appid
        self.pid = pid
        self.cha = cha

    def login(self):
        """执行 login 对应的业务逻辑。"""
        url = f'{self.ip}{self.login_cfg}'
        head = {'value': 'eyJ1bmFtZSI6InBhbmppYW53ZWkiLCJwd2QiOiJwYW5qaWFud2VpIn0=',
                'indexCode': 'bG9naW4='}
        response = requests.post(url, head)
        tokenzhi = response.json().get('token')
        return tokenzhi

    def v2_cha(self):
        """执行 v2_cha 对应的业务逻辑。"""
        # v2锁屏配置接口 渠道层级
        v2url = f'{self.ip}{self.v2_cfg}'
        head2 = {'token': f'{self.login()}',
                 'start': '0',
                 'limit': '100',
                 'appid': f'{self.appid}',
                 'cha': f'{self.cha}',
                 'prjid': '',
                 'buy_id': '',
                 'buy_act': '',
                 'status': '1',
                 'indexCode': 'VjJMb2NrQ29uZmlnX0ZvTW92ZQ%3D%3D'}
        response1 = requests.post(v2url, head2)
        v2_collect = response1.json()['data']
        return v2_collect

    def v2_pid(self):
        """执行 v2_pid 对应的业务逻辑。"""
        # v2锁屏配置接口 项目id层级
        v2url = f'{self.ip}{self.v2_cfg}'
        head2 = {'token': f'{self.login()}',
                 'start': '0',
                 'limit': '100',
                 'appid': f'{self.appid}',
                 'cha': '',
                 'prjid': f'{self.pid}',
                 'buy_id': '',
                 'buy_act': '',
                 'status': '1',
                 'indexCode': 'VjJMb2NrQ29uZmlnX0ZvTW92ZQ%3D%3D'}

        response1 = requests.post(v2url, head2)
        v2_collect = response1.json()['data']
        return v2_collect

    def v2(self):
        """执行 v2 对应的业务逻辑。"""
        if len(self.v2_pid()) < 1 and len(self.v2_cha()) < 1:
            return 'V2锁屏配置查询不到渠道层级和项目id层级的配置'
        else:
            if len(self.v2_pid()) < 1:
                # print(self.v2_cha())
                return self.v2_cha()[0]
            else:
                return self.v2_pid()[0]

    def audit(self):
        """执行 audit 对应的业务逻辑。"""
        # 审核接口
        audit_url = f'{self.ip}{self.audit_cfg}'
        audithead = {'token': f'{self.login()}',
                     'appid': f"{self.appid}",
                     'cha_id': '',
                     'prjid': f'{self.pid}',
                     'note': '',
                     'limit': '100',
                     'start': '0',
                     'indexCode': 'bW9iaWxlU3ViQ2hhbm5lbENvbmZpZ19Gb01vdmU%3D'}
        audit_response = requests.post(audit_url, audithead)
        return audit_response.json()['data']

    def custom_cha(self):
        """执行 custom_cha 对应的业务逻辑。"""
        # 自定义参数  渠道层级
        custom_url = f'{self.ip}{self.custom_cfg}'
        custom_head = {'start': '0',
                       'limit': '100',
                       'appid': f'{self.appid}',
                       'cha': f'{self.cha}',
                       'prjid': f'',
                       'status': '',
                       'params': '',
                       'token': f'{self.login()}',
                       'indexCode': 'Q3VzdG9tUGFyYW1Db25maWdfRm9Nb3Zl'}
        custom_res = requests.post(custom_url, custom_head)
        custom_collect = custom_res.json()['data']
        return custom_collect

    def custom_pid(self):
        """执行 custom_pid 对应的业务逻辑。"""
        # 自定义参数  项目id层级
        custom_url = f'{self.ip}{self.custom_cfg}'
        custom_head = {'start': '0',
                       'limit': '100',
                       'appid': f'{self.appid}',
                       'cha': f'',
                       'prjid': f'{self.pid}',
                       'status': '1',
                       'params': '',
                       'token': f'{self.login()}',
                       'indexCode': 'Q3VzdG9tUGFyYW1Db25maWdfRm9Nb3Zl'}
        custom_res = requests.post(custom_url, custom_head)
        custom_collect = custom_res.json()['data']
        return custom_collect

    def custom(self):
        """执行 custom 对应的业务逻辑。"""
        if len(self.custom_cha()) < 1 and len(self.custom_pid()) < 1:
            return '自定义参数配置查询不到渠道层级和项目id层级的配置'
        else:
            if len(self.custom_pid()) < 1:
                return self.custom_cha()[0]
            else:
                return self.custom_pid()[0]

    def first(self):
        """执行 first 对应的业务逻辑。"""
        # 超前参数配置接口
        first_url = f'{self.ip}{self.first_cfg}'
        first_head = {'token': f'{self.login()}',
                      'appid': f'{self.appid}',
                      'cha': '',
                      'prjid': f'{self.pid}',
                      'status': '',
                      'pageNum': '1',
                      'pageSize': '100',
                      'indexCode': 'cHJvTGVhZGluZ1BhcmFtZXRlckNvbmZpZw%3D%3D'}
        first_response = requests.post(first_url, first_head)
        return first_response.json()['data']

    def dmo_cha(self):
        """执行 dmo_cha 对应的业务逻辑。"""
        # D模接口  渠道层级
        dmo_url = f'{self.ip}{self.dmo_cfg}'
        dmo_head = {'appid': f'{self.appid}',
                    'cha': f'{self.cha}',
                    'prjid': f'{self.pid}',
                    'limit': "100",
                    'start': "0",
                    'token': f'{self.login()}'}
        dmo_res = requests.post(dmo_url, dmo_head)
        dmo_collect = dmo_res.json()['data']
        return dmo_collect


    def dmo_pid(self):
        """执行 dmo_pid 对应的业务逻辑。"""
        # D模接口  项目id层级
        dmo_url = f'{self.ip}{self.dmo_cfg}'
        dmo_head = {'appid': f'{self.appid}',
                    'cha': f'{self.cha}',
                    'prjid': f'{self.pid}',
                    'limit': "100",
                    'start': "0",
                    'token': f'{self.login()}'}
        dmo_res = requests.post(dmo_url, dmo_head)
        dmo_collect = dmo_res.json()['data']
        return dmo_collect

    def dmo(self):
        """执行 dmo 对应的业务逻辑。"""
        if len(self.dmo_pid()) < 1 and len(self.dmo_cha()) < 1:
            return 'D模配置查询不到渠道层级和项目id层级的配置'
        else:
            if len(self.dmo_pid()) < 1:
                return self.dmo_cha()
            else:
                return self.dmo_pid()




# if __name__ == '__main__':
#     a = OnlineCfg('40212', 'op', '40212005')
#     # a.custom()
#     # print(a.custom())
#     # print(a.login())
#     # a.jh()
#     # print(a.jh())
#     # print(a.v2_cha())
#     # print(a.v2_pid())
#     print(a.v2())
#


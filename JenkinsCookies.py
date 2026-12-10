# -*- coding: utf-8 -*-
"""Jenkins 平台交互模块，负责构建任务或产物相关操作。"""

import os
import re
import requests
from UrlConfig import jenkins_ip
def get_session_cookies():
    """执行 get_session_cookies 对应的业务逻辑。"""
    # 使用 Session 来保持会话
    session = requests.Session()

    url = f"{jenkins_ip}j_acegi_security_check"

    username = os.environ.get("JENKINS_LOGIN_USERNAME")
    password = os.environ.get("JENKINS_LOGIN_PASSWORD")
    if not username or not password:
        raise RuntimeError("Set JENKINS_LOGIN_USERNAME and JENKINS_LOGIN_PASSWORD before using Jenkins login.")

    payload = {
        "j_username": username,
        "j_password": password,
        'from': '/',
        'Submit': '登录',
        'remember_me': 'on',
    }
    headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Cache-Control': 'max-age=0',
        'Connection': 'keep-alive',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Origin': f'{jenkins_ip}',
        'Referer': f'{jenkins_ip}loginError',
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'PostmanRuntime/7.28.4'
    }

    # 禁用自动重定向以手动检查每个响应
    login_cookie = os.environ.get("JENKINS_LOGIN_COOKIE")
    if login_cookie:
        headers["Cookie"] = login_cookie

    response = session.post(url, headers=headers, data=payload, allow_redirects=False)
    # print(response.status_code)

    # 正则表达式提取JSESSIONID和ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE
    pattern = r"(JSESSIONID\.[^;]+)=([^;]+);|ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE=([^;]+);"

    # 使用findall匹配所有的cookie值
    matches = re.findall(pattern, response.headers['Set-Cookie'])

    # 解析 JSESSIONID 和 ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE
    jsessionid_value = matches[0][1] if matches[0][1] else matches[1][2]
    remember_me_cookie_value = matches[1][2] if matches[1][2] else matches[0][1]

    return {
        "JSESSIONID": jsessionid_value,
        "ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE": remember_me_cookie_value
    }




# # 调用函数并打印结果
# cookies = get_session_cookies()
# print("JSESSIONID value:", cookies["JSESSIONID"])
# print("ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE value:", cookies["ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE"])

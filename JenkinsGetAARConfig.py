# -*- coding: utf-8 -*-
"""Jenkins 平台交互模块，负责构建任务或产物相关操作。"""

import os
import requests
from requests.auth import HTTPBasicAuth

JENKINS_BASE_URL = "http://dnci2.redash.eu.org:18082/"
JENKINS_API_TOKEN = os.environ.get("JENKINS_API_TOKEN", "")


def get_jenkins_crumb():
    """执行 get_jenkins_crumb 对应的业务逻辑。"""
    username = os.environ.get("JENKINS_API_USERNAME", 'aefun')
    api_token = JENKINS_API_TOKEN
    url = f'{JENKINS_BASE_URL}crumbIssuer/api/json'
    try:
        response = requests.get(url, auth=HTTPBasicAuth(username, api_token))
        response.raise_for_status()

        crumb = response.json().get('crumb', None)
        if crumb is None:
            # print("找不到crumb")
            return None

        return crumb
    except requests.exceptions.RequestException as e:
        # print(f"获取crumb错误: {e}")
        return None


def fetch_depend_aars(project, num):
    """执行 fetch_depend_aars 对应的业务逻辑。"""
    # resp = requests.get(url, timeout=30)
    ip = f"{JENKINS_BASE_URL}job/"
    url = f"{ip}{project}/{num}/consoleText"
    username = os.environ.get("JENKINS_API_USERNAME", 'aefun')
    api_token = JENKINS_API_TOKEN
    resp = requests.get(url, auth=HTTPBasicAuth(username, api_token))
    resp.raise_for_status()

    result = []
    for line in resp.text.splitlines():
        line = line.strip()
        if line.startswith("depend aar -->"):
            result.append(line)
    return result

#
if __name__ == "__main__":
    pro = 'ai_apk_build_2'
    num = '690'
    depend_aars = fetch_depend_aars(project=pro, num=num)

    print("提取到的依赖 AAR：")
    for aar in depend_aars:
        print(aar)

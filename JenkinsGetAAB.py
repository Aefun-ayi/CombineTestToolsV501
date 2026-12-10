# -*- coding: utf-8 -*-
"""Jenkins 平台交互模块，负责构建任务或产物相关操作。"""

import json
import os
import re
import subprocess
from JenkinsCookies import get_session_cookies
import requests
from bs4 import BeautifulSoup
from FindPathForTools import find_java_path, find_aab_file_path
from UrlConfig import jenkins_ip

def get_aab(build_project, apk_id):
    """执行 get_aab 对应的业务逻辑。"""
    url = f"{jenkins_ip}job/{build_project}/{apk_id}/"

    headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Cache-Control': 'max-age=0',
        'Connection': 'keep-alive',
        'Cookie': f"jenkins-timestamper-offset=-28800000; jenkins-timestamper=system; jenkins-timestamper-local=true; screenResolution=1920x1080; ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE={get_session_cookies()['ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE']}; JSESSIONID.4c1a8041={get_session_cookies()['JSESSIONID']}",
        'Referer': f'{jenkins_ip}job/battery_AAR_single_simple/250/',
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0'
    }

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    file_urls = {
        "aab_url": [],
        "aab_names": [],
        "aab_url_release": [],
        "aab_names_release": [],
    }
    links = soup.find_all('a', href=True)

    for link in links:
        href = link['href']
        if '.aab' in href and 'duplicated' in href and '/*' not in href:
            file_urls["aab_url"].append(href)
            file_name_with_ext = os.path.basename(href)
            file_name, _ = os.path.splitext(file_name_with_ext)  # 分离文件名和扩展名
            file_urls["aab_names"].append(file_name)

    file_urls["aab_url"] = [url + apk for apk in file_urls["aab_url"]]

    for link1 in links:
        href = link1['href']
        if '.aab' in href and 'app-release' in href and '/*' not in href:
            file_urls["aab_url_release"].append(href)
            file_name_with_ext = os.path.basename(href)
            file_name, _ = os.path.splitext(file_name_with_ext)  # 分离文件名和扩展名
            file_urls["aab_names_release"].append(file_name)

    file_urls["aab_url_release"] = [url + apk for apk in file_urls["aab_url_release"]]

    print(file_urls)
    return file_urls


def get_orderId(build_project, apk_id):
    """执行 get_orderId 对应的业务逻辑。"""
    url = f"{jenkins_ip}job/{build_project}/{apk_id}/parameters/"

    headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Cache-Control': 'max-age=0',
        'Connection': 'keep-alive',
        'Cookie': f"jenkins-timestamper-offset=-28800000; jenkins-timestamper=system; jenkins-timestamper-local=true; screenResolution=1920x1080; ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE={get_session_cookies()['ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE']}; JSESSIONID.4c1a8041={get_session_cookies()['JSESSIONID']}",
        'Referer': f'{jenkins_ip}job/battery_AAR_single_simple/250/',
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0'
    }

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    # 提取textarea中的内容
    textarea_content = soup.find('textarea', {'name': 'value'}).text

    match = re.search(r'"singleid"\s*:\s*"([^"]+)"', textarea_content)
    if match:
        singleid = match.group(1)
        print(singleid)
        return singleid
    else:
        print("singleid_wb not found")
        return None

def get_singlelId(build_project, apk_id):
    """执行 get_singlelId 对应的业务逻辑。"""
    url = f"{jenkins_ip}job/{build_project}/{apk_id}/parameters/"

    headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Cache-Control': 'max-age=0',
        'Connection': 'keep-alive',
        'Cookie': f"jenkins-timestamper-offset=-28800000; jenkins-timestamper=system; jenkins-timestamper-local=true; screenResolution=1920x1080; ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE={get_session_cookies()['ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE']}; JSESSIONID.4c1a8041={get_session_cookies()['JSESSIONID']}",
        'Referer': f'{jenkins_ip}job/battery_AAR_single_simple/250/',
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0'
    }

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    # 提取textarea中的内容
    textarea_content = soup.find('textarea', {'name': 'value'}).text
    print(textarea_content)
    # 使用正则表达式匹配 singleid_wb 的值
    match = re.search(r'"singleid_wb"\s*:\s*"([^"]+)"', textarea_content)
    if match:
        singleid = match.group(1)
        print(singleid)
        return singleid
    else:
        print("singleid_wb not found")
        return None

def download_file(url, save_path):
    """执行 download_file 对应的业务逻辑。"""
    try:
        headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
            'Cache-Control': 'max-age=0',
            'Connection': 'keep-alive',
            'Cookie': f"jenkins-timestamper-offset=-28800000; jenkins-timestamper=system; jenkins-timestamper-local=true; screenResolution=1920x1080; ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE={get_session_cookies()['ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE']}; JSESSIONID.4c1a8041={get_session_cookies()['JSESSIONID']}",
            'Referer': f'{jenkins_ip}job/battery_AAR_single_simple/250/',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0'
        }
        response = requests.get(url, headers=headers, stream=True)
        response.raise_for_status()  # Check if the request was successful

        # Open the file in write-binary mode
        with open(save_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)

        print(f"下载 {save_path} 成功")
        return save_path  # Return the file path after downloading

    except requests.exceptions.RequestException as e:
        print(f"下载错误 {url}: {e}")
        return None


def get_order_parameters(singleid):
    """执行 get_order_parameters 对应的业务逻辑。"""
    url = f'https://sunny.careduka.com/admin-api/work_order/app_detail/{singleid}'
    print(url)
    res = requests.get(url)
    print(res.json())
    keyFile = res.json()['data']['files']
    keyFileUrl = []
    for i in keyFile:
        if i['type'] == 'sign_file':
            keyFileUrl.append(i['url'])

    parameters = {
        'alias': res.json()['data']['sign_alias'],
        'alias_password': res.json()['data']['sign_alias_password'],
        'password': res.json()['data']['sign_password'],
        'key_store': keyFileUrl[0]
    }
    return parameters

def get_single_parameters(singleid):
    """执行 get_single_parameters 对应的业务逻辑。"""
    url_token = 'http://dnsdk.vimedia.cn:8090/Auth/token?api_key=zhangjinming&api_secret=20200730'
    r = requests.get(url_token)
    # print(r.json())
    old_url = f'http://dnsdk.vimedia.cn:8090/wbapi/GetProductSignInfo/v3?id={singleid}'

    headers = {
        'Authorization': f'Bearer {r.json()["token"]}'  # Add Authorization header with Bearer token
    }

    res = requests.get(old_url, headers=headers)

    parameters = {
        'alias': res.json()['data'][0]['alias'],
        'alias_password': res.json()['data'][0]['keypass'],
        'password': res.json()['data'][0]['storepass'],
        'key_store': res.json()['data'][0]['fitebyte']
    }
    return parameters

def AabToApk(alias, alias_password, password, key_store, aab_names, aab_file, bundletool_file):
    """执行 AabToApk 对应的业务逻辑。"""
    if isinstance(aab_names, list):
        aab_names = aab_names[0]

    if isinstance(aab_file, list):
        aab_file = aab_file[0]

    aab_names = os.path.normpath(aab_names)
    aab_file = os.path.normpath(aab_file)
    bundletool_file = os.path.normpath(bundletool_file)
    key_store = os.path.normpath(key_store)

    command = [
        fr"{find_java_path()}",
        "-jar",
        bundletool_file,
        "build-apks",
        "--mode=universal",
        f"--bundle={aab_file}",
        fr"--output={find_aab_file_path()}/{aab_names}.apks",
        f"--ks={key_store}",
        f"--ks-pass=pass:{password}",
        f"--ks-key-alias={alias}",
        f"--key-pass=pass:{alias_password}"
    ]
    print(command)
    try:
        process = subprocess.run(
            command,
            capture_output=True, text=True, check=True,
            creationflags=subprocess.CREATE_NO_WINDOW  # 隐藏终端窗口
        )

        # print(f"命令执行成功: {process.stdout}")
        return f"{find_aab_file_path()}/{aab_names}.apks"
    except subprocess.CalledProcessError as e:
        print(f"命令执行错误: {e.stderr}")
        return f"命令执行错误: {e.stderr}"
    except Exception as e:
        print(f"命令错误: {str(e)}")
        return f"命令错误: {str(e)}"


#
# a = get_single_parameters(40945006)
# print(a)

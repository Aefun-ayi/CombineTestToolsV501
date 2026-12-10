# -*- coding: utf-8 -*-
"""Jenkins 平台交互模块，负责构建任务或产物相关操作。"""

from urllib.parse import quote, unquote
import os
import requests
from requests.auth import HTTPBasicAuth
from UrlConfig import jenkins_ip
from JenkinsCookies import get_session_cookies
from FindPathForTools import find_JsonFilesTemp_path


def get_jenkins_crumb():
    """执行 get_jenkins_crumb 对应的业务逻辑。"""
    username = os.environ.get("JENKINS_API_USERNAME", 'aefun')
    api_token = os.environ.get("JENKINS_API_TOKEN", "")
    url = f'{jenkins_ip}crumbIssuer/api/json'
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

def get_all_project(base_url=jenkins_ip, api_token=None):
    """执行 get_all_project 对应的业务逻辑。"""
    url = f'{base_url.rstrip("/")}/api/json'
    username = os.environ.get("JENKINS_API_USERNAME", 'aefun')
    if api_token is None:
        api_token = os.environ.get("JENKINS_API_TOKEN", "")
    project_list = []

    res = requests.get(url, auth=HTTPBasicAuth(username, api_token))
    res.raise_for_status()
    for i in res.json()['jobs']:
        project_list.append(i['name'])
    return project_list



def for_api_token_get_params(build_type, build_name, build_id):
    """获取母包链接的所有参数"""
    url = f'{jenkins_ip}view/{build_type}/job/{build_name}/{build_id}/api/json'
    username = os.environ.get("JENKINS_API_USERNAME", 'aefun')
    api_token = os.environ.get("JENKINS_API_TOKEN", "")
    response = requests.get(url, auth=HTTPBasicAuth(username, api_token))

    res = response.json()['actions']
    parameters = []
    for i in res:
        if 'parameters' in i:
            parameters.extend(i['parameters'])

    parameters_dict = {}
    for param in parameters:
        name = param.get('name')  # 获取 'name' 键的值
        value = param.get('value')  # 获取 'value' 键的值

        # 如果没有 'value' 键，则跳过
        if value is None:
            continue

        # 判断 LIBS_AD_MD 和 LIBS_NG_MD
        if name in ['LIBS_AD_MD', 'LIBS_NG_MD']:
            # 将 value 按照逗号分割并转化为列表
            parameters_dict[name] = value.split(',')
        else:
            # 直接存储其他参数
            parameters_dict[name] = value
    return parameters_dict


def build_jenkins_apk(build_type, build_name, build_id):
    """发起构建请求"""
    crumb = get_jenkins_crumb()
    if not crumb:
        return False
    url = f"{jenkins_ip}view/{build_type}/job/{build_name}/buildWithParameters"

    heads = {
        "Jenkins-Crumb": crumb
    }
    form_data = for_api_token_get_params(build_type=build_type, build_name=build_name, build_id=build_id)

    # ================= JSON 文件 =================
    json_files = json_type(build_type=build_type, build_name=build_name, build_id=build_id)
    saved_files = []
    for i in json_files:
        result = upload_json_file(json_type=i, build_name=build_name, build_id=build_id)
        if result:
            saved_files.append(result)

    # ================= 图片文件 =================
    image_files = image_type(build_type=build_type, build_name=build_name, build_id=build_id)
    saved_images = []
    for i in image_files:
        result = upload_image_file(image_type=i, build_name=build_name, build_id=build_id)
        if result:
            saved_images.append(result)

    files = {}
    # 处理 JSON 文件
    for files_dict in saved_files:
        for files_key in files_dict:
            if files_dict[files_key]:
                decoded_file_key = unquote(files_key)
                files[f"{decoded_file_key}.json"] = (
                    files_dict[files_key],
                    open(files_dict[files_key], 'r', encoding='utf-8'),
                    'application/json'
                )
    # 处理 图片文件
    for img_dict in saved_images:
        for img_key in img_dict:
            if img_dict[img_key]:
                decoded_img_key = unquote(img_key)
                files[f"{decoded_img_key}.png"] = (
                    img_dict[img_key],
                    open(img_dict[img_key], 'rb'),
                    'image/png'
                )

    response = requests.post(
        url,
        params=form_data,
        headers=heads,
        files=files,
        auth=HTTPBasicAuth(os.environ.get("JENKINS_API_USERNAME", 'aefun'), os.environ.get("JENKINS_API_TOKEN", ""))
    )

    return response.status_code



def next_jenkins_apk_num(build_type, build_name):
    """获取最大值的母包编号"""
    url = f'{jenkins_ip}view/{build_type}/job/{build_name}/api/json'
    username = os.environ.get("JENKINS_API_USERNAME", 'aefun')
    api_token = os.environ.get("JENKINS_API_TOKEN", "")
    response = requests.get(url, auth=HTTPBasicAuth(username, api_token))
    next_build_number = response.json()['nextBuildNumber']
    return next_build_number


def upload_json_file(json_type, build_name, build_id):
    """下载json文件"""
    encoded_json_type = quote(json_type, safe='')  # 确保斜杠也被编码

    # 使用编码后的 json_type 构建 URL
    url = f"{jenkins_ip}job/{build_name}/{build_id}/parameters/parameter/{encoded_json_type}.json/{encoded_json_type}.json"
    # print(url)

    payload = {}
    headers = {
        'Accept': 'application/json',
        'Connection': 'keep-alive',
        'Cookie': f"ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE={get_session_cookies()['ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE']}; JSESSIONID={get_session_cookies()['JSESSIONID']}",
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
    }

    response = requests.get(url, headers=headers, data=payload)

    try:
        if response.status_code == 403 or response.status_code == 404:
            pass
        else:
            # 检查响应内容是否为空
            if response.text.strip():
                json_data = response.json()  # 如果是 JSON 格式
                # 保存路径
                file_name = fr"{find_JsonFilesTemp_path()}\{encoded_json_type}_{build_name}_{build_id}.json"
                with open(file_name, 'w', encoding='utf-8') as file:
                    file.write(response.text)
                return {encoded_json_type: file_name}  # 返回字典，包含 json_type 和文件路径
            else:
                return {}  # 返回空字典表示没有内容
    except ValueError:
        return {}  # 返回空字典


def upload_image_file(image_type, build_name, build_id):
    """下载图片文件"""
    encoded_image_type = quote(image_type, safe='')  # 确保斜杠也被编码

    url = f"{jenkins_ip}job/{build_name}/{build_id}/parameters/parameter/{encoded_image_type}.png/{encoded_image_type}.png"
    # print(url)

    headers = {
        'Accept': 'application/json',
        'Connection': 'keep-alive',
        'Cookie': f"ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE={get_session_cookies()['ACEGI_SECURITY_HASHED_REMEMBER_ME_COOKIE']}; JSESSIONID={get_session_cookies()['JSESSIONID']}",
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
    }

    response = requests.get(url, headers=headers, stream=True)

    try:
        if response.status_code in [403, 404]:
            return {}
        else:
            if response.content:  # 有图片数据
                file_name = fr"{find_JsonFilesTemp_path()}\{encoded_image_type}_{build_name}_{build_id}.png"
                with open(file_name, 'wb') as file:
                    file.write(response.content)
                return {encoded_image_type: file_name}
            else:
                return {}
    except Exception:
        return {}


def image_type(build_type, build_name, build_id):
    """获取jenkins上传的图片文件的类型"""
    url = f'{jenkins_ip}view/{build_type}/job/{build_name}/{build_id}/api/json'
    username = os.environ.get("JENKINS_API_USERNAME", 'aefun')
    api_token = os.environ.get("JENKINS_API_TOKEN", "")
    response = requests.get(url, auth=HTTPBasicAuth(username, api_token))
    res = response.json()['actions']
    parameters = []
    for i in res:
        if 'parameters' in i:
            parameters.extend(i['parameters'])

    image_files_list = []
    for img_file in parameters:
        if img_file['_class'] == 'hudson.model.FileParameterValue' and img_file['name'].endswith(".png"):
            image_files_list.append(img_file['name'])

    result = [s.split(".png")[0] for s in image_files_list]
    return result


def json_type(build_type, build_name, build_id):
    """获取jenkins上传的json文件的类型"""
    url = f'{jenkins_ip}view/{build_type}/job/{build_name}/{build_id}/api/json'
    username = os.environ.get("JENKINS_API_USERNAME", 'aefun')
    api_token = os.environ.get("JENKINS_API_TOKEN", "")
    response = requests.get(url, auth=HTTPBasicAuth(username, api_token))
    res = response.json()['actions']
    parameters = []
    for i in res:
        if 'parameters' in i:
            parameters.extend(i['parameters'])
    json_files_list = []
    for json_file in parameters:
        if json_file['_class'] == 'hudson.model.FileParameterValue':
            json_files_list.append(json_file['name'])
    result = [s.split(".json")[0] for s in json_files_list]

    # print(result)
    return result


# a = get_all_project()
# print(a)
# for i in a:
#     print(i['name'])
# build_type = '所有'
# build_name = 'ai_apk_build'
# apk_id = 78
# print(build_jenkins_apk(build_type,build_name,apk_id))
# print(for_api_token_get_params(build_type,build_name,apk_id)['TAB_JSON'])
# json_type = 'app/agconnect-services'
# a = json_type(build_type=build_type, build_name=build_name, build_id=apk_id)
# 用来保存成功上传的文件路径
# saved_files = []
# for i in a:
#     result = upload_json_file(json_type=i, build_name=build_name, build_id=apk_id)
#     if result:
#         saved_files.append(result)
#         print(result)
#     else:
#         print(f"未能成功上传文件: {i}")
# print("成功保存的文件路径:", saved_files)
# for ii in saved_files:
#     print(ii)
#     for iii in ii:
#         print(iii)
# a = for_api_token_get_params(build_type=build_type, build_name=build_name, build_id=apk_id)
# print(a)

# -*- coding: utf-8 -*-
"""Jenkins 平台交互模块，负责构建任务或产物相关操作。"""

import os
import tarfile
import requests
from bs4 import BeautifulSoup
from JenkinsCookies import get_session_cookies
from UrlConfig import jenkins_ip


def get_file_urls(build_project, apk_id):
    """执行 get_file_urls 对应的业务逻辑。"""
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
        "APK": [],
        "Mapping": []
    }

    links = soup.find_all('a', href=True)

    for link in links:
        href = link['href']
        if '.apk' in href and '/*' not in href:
            file_urls["APK"].append(href)
        if 'mapping.tar.gz' in href and '/*' not in href:
            file_urls["Mapping"].append(href)

    file_urls["APK"] = [url + apk for apk in file_urls["APK"]]
    file_urls["Mapping"] = [url + mapping for mapping in file_urls["Mapping"]]

    return file_urls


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
        response.raise_for_status()  # 检查请求是否成功

        # 开始调下载写入
        with open(save_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)

        print(f"下载 {save_path} 成功")
        return save_path  # 返回下载路径

    except requests.exceptions.RequestException as e:
        print(f"下载错误 {url}: {e}")
        return None


def extract_tar_gz(tar_gz_path, extract_path):
    """执行 extract_tar_gz 对应的业务逻辑。"""
    try:
        with tarfile.open(tar_gz_path, 'r:gz') as tar:
            tar.extractall(path=extract_path)
            print(f"解压文件： {tar_gz_path} 到 {extract_path}")
        return extract_path  # 返回解压的路径
    except tarfile.TarError as e:
        print(f"解压错误 {tar_gz_path}: {e}")
        return None



def main(name, pro_id):
    """执行 main 对应的业务逻辑。"""
    # name = 'battery_AAR_single_simple'
    # id = '251'

    file_urls = get_file_urls(build_project=name, apk_id=pro_id)

    download_folder = r'D:\Obs'

    os.makedirs(download_folder, exist_ok=True)

    downloaded_files = {
        "APK": [],
        "Mapping": [],
        "Dri": r'D:\Obs'
    }

    for apk_url in file_urls.get("APK", []):
        apk_filename = apk_url.split("/")[-1]
        apk_save_path = os.path.join(download_folder, apk_filename)
        downloaded_apk = download_file(apk_url, apk_save_path)
        if downloaded_apk:
            downloaded_files["APK"].append(downloaded_apk)

    for mapping_url in file_urls.get("Mapping", []):
        mapping_filename = mapping_url.split("/")[-1]
        mapping_save_path = os.path.join(download_folder, mapping_filename)
        downloaded_mapping = download_file(mapping_url, mapping_save_path)
        if downloaded_mapping:
            mapping_text = os.path.join(download_folder, 'mapping.txt')
            downloaded_files["Mapping"].append(mapping_text)

            extract_tar_gz(downloaded_mapping, download_folder)

    return downloaded_files


# if __name__ == "__main__":
#     downloaded_files = main()
    # print("Downloaded files:", downloaded_files)

# -*- coding: utf-8 -*-
"""后台工作线程模块，封装异步执行的设备或平台操作。"""

import os
from PyQt5.QtCore import QThread, pyqtSignal
import shutil
from JenkinsGetAAB import get_aab, get_singlelId, get_single_parameters, download_file, AabToApk
from FindPathForTools import find_bundletool_path, find_aab_file_path, find_aab_to_apk_outFloder_path
import zipfile
import time
import base64


class AABToAPKWorkerOld(QThread):
    """AABToAPKWorkerOld 的业务处理类。"""
    output_signal = pyqtSignal(str)
    finished_signal = pyqtSignal()

    def __init__(self, queue, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.queue = queue
        self.dri_path = find_aab_to_apk_outFloder_path()

    def run(self):
        """执行后台任务的主流程。"""
        buildInfo = self.queue.get()
        build_names = buildInfo['build_name']
        build_id = buildInfo['build_id']
        self.clear_directory(find_aab_file_path())
        self.clear_directory(find_aab_to_apk_outFloder_path())

        aab_info = get_aab(build_project=build_names, apk_id=build_id)
        order_info = get_single_parameters(get_singlelId(build_project=build_names, apk_id=build_id))
        downloaded_files = {
            'aab_file': [],
            'key_file': []
        }
        download_folder = find_aab_file_path()
        for apk_url in aab_info.get("aab_url", []):
            apk_filename = apk_url.split("/")[-1]  # Extract file name from URL
            apk_save_path = os.path.join(download_folder, apk_filename)
            downloaded_apk = download_file(apk_url, apk_save_path)
            if downloaded_apk:
                downloaded_files["aab_file"].append(downloaded_apk)
                self.output_signal.emit(f"下载{downloaded_files['aab_file'][0]}成功！")
        key_url = order_info.get("key_store")
        keystore_bytes = base64.b64decode(key_url)
        with open(f"{download_folder}/test.keystore", "wb") as keystore_file:
            keystore_file.write(keystore_bytes)
            downloaded_files["key_file"].append(fr"{download_folder}\test.keystore")
            self.output_signal.emit(f"下载{downloaded_files['key_file'][0]}成功！")

        sign_alias = order_info['alias']
        sign_alias_password = order_info['alias_password']
        sign_password = order_info['password']
        aab_name = aab_info['aab_names']
        bundletool_file = find_bundletool_path()
        aab_file = downloaded_files['aab_file'][0]
        key_store = downloaded_files['key_file'][0]
        try:
            aab_to_apks = AabToApk(alias=sign_alias, alias_password=sign_alias_password, password=sign_password,
                                key_store=key_store, aab_names=aab_name, aab_file=aab_file,
                                bundletool_file=bundletool_file)
            self.output_signal.emit(f"aab文件：{downloaded_files['aab_file'][0]}转apks文件：{aab_to_apks}")
            time.sleep(1)
            print(find_aab_to_apk_outFloder_path())

            self.process_apks_file(aab_to_apks, find_aab_to_apk_outFloder_path())
            self.finished_signal.emit()
        except Exception as e:
            self.output_signal.emit(str(e))
            self.finished_signal.emit()


    def process_apks_file(self, file_path, extract_dir):
        """执行 process_apks_file 对应的业务逻辑。"""
    # 获取文件路径和目录
        base_dir = os.path.dirname(file_path)
        zip_path = file_path.replace('.apks', '.zip')

        # 重命名为 .zip
        os.rename(file_path, zip_path)
        self.output_signal.emit(f"已将文件重命名为: {zip_path}")

        # 确保解压目录存在
        os.makedirs(extract_dir, exist_ok=True)

        # 解压文件
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
            self.output_signal.emit(f"已解压文件到: {extract_dir}")


    def clear_directory(self, path):
        """执行 clear_directory 对应的业务逻辑。"""
        if os.path.exists(path):
            for filename in os.listdir(path):
                file_path = os.path.join(path, filename)
                try:
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                    self.output_signal.emit(f"已清理  {file_path}")
                except Exception as e:
                    self.output_signal.emit(f"删除失败 {file_path}: {e}")
        else:
            self.output_signal.emit(f"文件夹： {path} 不存在")

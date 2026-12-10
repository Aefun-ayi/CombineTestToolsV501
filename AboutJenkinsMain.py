# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

import subprocess
import traceback
from queue import Queue
from bs4 import BeautifulSoup
import bs4.element
import bs4.builder
import bs4.builder._htmlparser
import lxml
import lxml.etree
from JenkinsReBuildProject import build_jenkins_apk, next_jenkins_apk_num, get_all_project
from JenkinsGetAARConfig import JENKINS_BASE_URL, JENKINS_API_TOKEN, fetch_depend_aars
from PyQt5.QtGui import QColor, QTextCharFormat, QTextCursor
from PyQt5.QtWidgets import QWidget, QListView, QApplication, QTextEdit
import ExtractSettingInfo
from AboutJenkinsFrame import Ui_Form
from FindPathForTools import find_settinginfo_path
from GetThemeColor import get_primary_color_from_theme
from JenkinsObsApk import VMProtectWorker
from WorkerAABToAPK import AABToAPKWorker
from WorkerAABToAPKOld import AABToAPKWorkerOld


class AboutJenkinsController(QWidget):
    """AboutJenkinsController 的业务处理类。"""
    def __init__(self):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.ui = Ui_Form()
        self.ui.setupUi(self)

        # Initialize settings and styles
        self.load_settings()
        self.setup_styles()
        self.all_items = []
        self.setup_connections()

    def load_settings(self):
        """Load settings and populate UI components"""
        settings = ExtractSettingInfo.extract_settings(find_settinginfo_path())
        self.obs_check_box_list = settings['checkbox_info'].info

        # Populate combo boxes
        for combo, items in [
            (self.ui.BuildName, self.obs_check_box_list['obs']),
            (self.ui.AABBuildProject, self.obs_check_box_list['aab']),
            (self.ui.AABBuildProjectOld, self.obs_check_box_list['aab']),
        ]:
            combo.addItems(items)

    def setup_styles(self):
        """Setup styles for UI components"""
        color = self.obs_check_box_list['color']
        style_color = get_primary_color_from_theme(f'{color}.xml')
        for combo in [
            self.ui.ReBuildName,
            self.ui.ReBuildType,
            self.ui.BuildName,
            self.ui.AABBuildProjectOld,
            self.ui.JenkinsGetAARInfoProject,
            self.ui.AABBuildProject
        ]:
            combo.setView(QListView())
        # Common styles
        combo_style = f"""
            QComboBox {{
                border-radius: 20px;
                font: 18pt "微软雅黑";
                color: {style_color};
            }}
            QComboBox QAbstractItemView {{
                font: 18pt "微软雅黑";
                color: {style_color};
                background-color: #000000;
            }}
            QComboBox QAbstractItemView::item:selected {{
        background-color: #3C3F41
        }}
        """

        lineedit_style = f"""
            QLineEdit {{
                border-radius: 10px;
                font: 14pt "微软雅黑";
                color: {style_color};
                background-color: #333333;
                border: 2px solid #555555;
                padding: 5px;
            }}
            QLineEdit:focus {{
                border: 2px solid {style_color};
            }}
        """

        # Apply styles
        for combo in [
            self.ui.ReBuildName,
            self.ui.ReBuildType,
            self.ui.BuildName,
            self.ui.AABBuildProjectOld,
            self.ui.JenkinsGetAARInfoProject,
            self.ui.AABBuildProject
        ]:
            combo.setStyleSheet(combo_style)

        for line_edit in [
            self.ui.AABBuildId,
            self.ui.AABBuildIdOld,
            self.ui.BuildId
        ]:
            line_edit.setStyleSheet(lineedit_style)

        placeholder_lineedit_style = lineedit_style + (
            "QLineEdit::placeholder { color: #919314; }"
        )
        for line_edit in [
            self.ui.FilterReBuildName,
            self.ui.JenkinsGetAARInfoNum,
            self.ui.ReBuildId
        ]:
            line_edit.setStyleSheet(placeholder_lineedit_style)

    def setup_connections(self):
        """执行 setup_connections 对应的业务逻辑。"""
        # 加固混淆页面
        self.ui.ObsMsgs.setReadOnly(True)
        self.ui.ObsApk.clicked.connect(self.StartVmProtect)
        self.ObsQueue = Queue()

        # aab转apk页面
        self.ui.AABToApk.clicked.connect(self.AABtoAPKMain)
        self.AABToApkQueue = Queue()
        self.ui.ClearAABtoAPKInfo.clicked.connect(self.ClearAABtoAPKMsg)
        self.ui.AABToApkOld.clicked.connect(self.AABtoAPKOld)
        self.AABToApkQueueOld = Queue()
        self.ui.ClearAABtoAPKInfoOld.clicked.connect(self.ClearAABtoAPKMsgOld)

        # 一键重打页面
        self.ui.ReBuildId.setPlaceholderText("输入母包编号")
        self.ui.FilterReBuildName.setPlaceholderText("搜索工程名称")
        self.ui.FilterReBuildName.textChanged.connect(self.RebuildNameOnTextChanged)
        self.ui.ReBuildStart.clicked.connect(self.RebuildProjectStart)
        self.ui.RefreshReBuildProjects.clicked.connect(self.RefreshJenkinsProjects)

        # 提取aar版本号页面
        self.ui.JenkinsGetAARInfoNum.setPlaceholderText("输入母包编号")
        self.ui.JenkinsGetAARInfoButton.clicked.connect(self.JenkinsGetAARInfoButtonMain)
        self.ui.JenkinsCopyAARInfo.clicked.connect(self.JenkinsCopyAARInfoMain)
        self.ui.JenkinsCleanAARInfo.clicked.connect(self.JenkinsCleanAARInfoMain)
        self.ui.RefreshAARProjects.clicked.connect(self.RefreshJenkinsProjects)
        self.ui.FindAARInfo.setPlaceholderText("输入关键字实时搜索...")
        self.ui.FindAARInfo.setStyleSheet(
            self.ui.FindAARInfo.styleSheet()
            + "QLineEdit { color: white; }"
            + "QLineEdit::placeholder { color: #919314; }"
        )
        self._aar_search_matches = []
        self._aar_search_index = -1
        self.ui.FindAARInfo.textChanged.connect(self._update_aar_search)
        self.ui.FindAARInfo.returnPressed.connect(self._find_next_aar_search_match)
        self.ui.JenkinsAARInfoBox.textChanged.connect(self._update_aar_search)



    def StartVmProtect(self):
        """执行 StartVmProtect 对应的业务逻辑。"""
        build_name = self.ui.BuildName.currentText()
        build_id = self.ui.BuildId.text()
        build_list = {"build_name": build_name, "build_id": build_id}
        self.ObsQueue.put(build_list)
        self.ui.ObsApk.setEnabled(False)
        self.worker = VMProtectWorker(queue=self.ObsQueue)
        self.worker.output_signal.connect(self.UpdateOutput)
        self.worker.error_signal.connect(self.UpdateOutput)
        self.worker.finished_signal.connect(self.OnProcessFinished)
        self.worker.start()

    def UpdateOutput(self, text):
        """执行 UpdateOutput 对应的业务逻辑。"""
        self.ui.ObsMsgs.append(text)

    def OnProcessFinished(self):
        """执行 OnProcessFinished 对应的业务逻辑。"""
        self.ui.ObsMsgs.append("加固完成")
        self.ui.ObsApk.setEnabled(True)
        subprocess.Popen(['explorer', self.worker.dri_path.replace('/', '\\')])

    def AABtoAPKMain(self):
        """执行 AABtoAPKMain 对应的业务逻辑。"""
        try:
            build_name = self.ui.AABBuildProject.currentText()
            build_id = self.ui.AABBuildId.text()
            build_info = {"build_name": build_name, "build_id": build_id}
            self.AABToApkQueue.put(build_info)
            self.AABToApkworker = AABToAPKWorker(queue=self.AABToApkQueue)
            self.AABToApkworker.output_signal.connect(self.UpdateAABToAPKOutput)
            self.AABToApkworker.finished_signal.connect(self.AABToAPKFinished)
            self.AABToApkworker.start()

        except Exception as e:
            error_message = traceback.format_exc()
            self.ui.AABToApkInfo.append(str(error_message))

    def UpdateAABToAPKOutput(self, text):
        """执行 UpdateAABToAPKOutput 对应的业务逻辑。"""
        self.ui.AABToApkInfo.append(text)

    def AABToAPKFinished(self):
        """执行 AABToAPKFinished 对应的业务逻辑。"""
        self.ui.AABToApkInfo.append("命令执行结束！")
        subprocess.Popen(['explorer', self.AABToApkworker.dri_path.replace('/', '\\')])

    def ClearAABtoAPKMsg(self):
        """执行 ClearAABtoAPKMsg 对应的业务逻辑。"""
        self.ui.AABToApkInfo.clear()

    def AABtoAPKOld(self):
        """执行 AABtoAPKOld 对应的业务逻辑。"""
        try:
            build_name = self.ui.AABBuildProjectOld.currentText()
            build_id = self.ui.AABBuildIdOld.text()
            build_info = {"build_name": build_name, "build_id": build_id}
            self.AABToApkQueueOld.put(build_info)
            self.AABToApkworkerOld = AABToAPKWorkerOld(queue=self.AABToApkQueueOld)
            self.AABToApkworkerOld.output_signal.connect(self.UpdateAABToAPKOutputOld)
            self.AABToApkworkerOld.finished_signal.connect(self.AABToAPKFinishedOld)
            self.AABToApkworkerOld.start()
        except Exception as e:
            error_message = traceback.format_exc()
            self.ui.AABToApkInfo.append(str(error_message))

    def UpdateAABToAPKOutputOld(self, text):
        """执行 UpdateAABToAPKOutputOld 对应的业务逻辑。"""
        self.ui.AABToApkInfoOld.append(text)

    def AABToAPKFinishedOld(self):
        """执行 AABToAPKFinishedOld 对应的业务逻辑。"""
        self.ui.AABToApkInfoOld.append("命令执行结束！")
        subprocess.Popen(['explorer', self.AABToApkworkerOld.dri_path.replace('/', '\\')])

    def ClearAABtoAPKMsgOld(self):
        """执行 ClearAABtoAPKMsgOld 对应的业务逻辑。"""
        self.ui.AABToApkInfoOld.clear()

    def RefreshJenkinsProjects(self):
        """执行 RefreshJenkinsProjects 对应的业务逻辑。"""
        is_aar = self.sender() == self.ui.RefreshAARProjects
        button = self.ui.RefreshAARProjects if is_aar else self.ui.RefreshReBuildProjects
        combo = self.ui.JenkinsGetAARInfoProject if is_aar else self.ui.ReBuildName
        output = self.ui.JenkinsAARInfoBox if is_aar else self.ui.ReBuildMsgBox
        button.setEnabled(False)
        try:
            projects = (
                get_all_project(JENKINS_BASE_URL, api_token=JENKINS_API_TOKEN)
                if is_aar else get_all_project()
            )
            if not is_aar:
                self.all_items = projects
            current_text = combo.currentText()
            combo.clear()
            combo.addItems(projects)
            index = combo.findText(current_text)
            if index >= 0:
                combo.setCurrentIndex(index)
        except Exception as error:
            output.append(f'刷新工程列表失败：{error}')
        finally:
            button.setEnabled(True)
    def RebuildNameOnTextChanged(self):
        """执行 RebuildNameOnTextChanged 对应的业务逻辑。"""
        # 获取输入框的文本并进行小写转换，支持模糊查询
        query_text = self.ui.FilterReBuildName.text().lower()

        # 使用列表推导式进行模糊查询，匹配输入框中的内容
        matched_items = [item for item in self.all_items if query_text in item.lower()]

        # 清空ComboBox并重新添加匹配的项目
        self.ui.ReBuildName.clear()

        # 如果有匹配项，添加匹配项，否则恢复原始选项
        if matched_items:
            self.ui.ReBuildName.addItems(matched_items)
        else:
            self.ui.ReBuildName.addItems(self.all_items)

    def RebuildProjectStart(self):
        """执行 RebuildProjectStart 对应的业务逻辑。"""
        build_type = self.ui.ReBuildType.currentText()
        build_name = self.ui.ReBuildName.currentText()
        build_id = self.ui.ReBuildId.text()
        try:
            response = build_jenkins_apk(build_type, build_name, build_id)
            if response == 201:
                self.ui.ReBuildMsgBox.append('请求码：201，发起成功，转至jenkins查看新包构建')
                next_build_num = next_jenkins_apk_num(build_type=build_type, build_name=build_name)
                self.ui.ReBuildMsgBox.append(f'新构建jenkins母包编号：{next_build_num}，检查是否一致')
            else:
                self.ui.ReBuildMsgBox.append(f'请求码：{response}，异常')
        except Exception as e:
            self.ui.ReBuildMsgBox.setText(f'执行异常：{e}')

    def JenkinsGetAARInfoButtonMain(self):
        """执行 JenkinsGetAARInfoButtonMain 对应的业务逻辑。"""
        name = self.ui.JenkinsGetAARInfoProject.currentText()
        num = self.ui.JenkinsGetAARInfoNum.text()
        aar_info = fetch_depend_aars(project=name, num=num)
        for aar in aar_info:
            self.ui.JenkinsAARInfoBox.append(aar)

    def _update_aar_search(self):
        """实时搜索提取结果，保持与 MUSH 解析页相同的匹配规则。"""
        keyword = self.ui.FindAARInfo.text()
        document = self.ui.JenkinsAARInfoBox.document()
        matches = []
        if keyword:
            start = QTextCursor(document)
            while True:
                match = document.find(keyword, start)
                if match.isNull():
                    break
                matches.append(match)
                start = QTextCursor(match)
                start.setPosition(match.selectionEnd())
        self._aar_search_matches = matches
        self._aar_search_index = 0 if matches else -1
        self._show_aar_search_matches()

    def _find_next_aar_search_match(self):
        """回车跳转到下一处匹配，并在末尾循环。"""
        if not self._aar_search_matches:
            self._update_aar_search()
            return
        self._aar_search_index = (self._aar_search_index + 1) % len(self._aar_search_matches)
        self._show_aar_search_matches()

    def _show_aar_search_matches(self):
        """高亮全部匹配项，突出当前项并显示计数。"""
        output = self.ui.JenkinsAARInfoBox
        matches = self._aar_search_matches
        current_index = self._aar_search_index
        normal_format = QTextCharFormat()
        normal_format.setBackground(QColor("#FFD700"))
        normal_format.setForeground(QColor("#000000"))
        current_format = QTextCharFormat()
        current_format.setBackground(QColor("#FF8C00"))
        current_format.setForeground(QColor("#000000"))
        selections = []
        for index, cursor in enumerate(matches):
            selection = QTextEdit.ExtraSelection()
            selection.cursor = cursor
            selection.format = current_format if index == current_index else normal_format
            selections.append(selection)
        output.setExtraSelections(selections)
        if matches:
            output.setTextCursor(matches[current_index])
            output.ensureCursorVisible()
            count_text = f"{current_index + 1}/{len(matches)}"
        else:
            count_text = "0/0"
        self.ui.AARSearchCount.setText(count_text)

    def JenkinsCopyAARInfoMain(self):
        """执行 JenkinsCopyAARInfoMain 对应的业务逻辑。"""
        # 获取 QTextBrowser 的文本
        text = self.ui.JenkinsAARInfoBox.toPlainText()

        # 复制到剪贴板
        clipboard = QApplication.clipboard()
        clipboard.setText(text)

    def JenkinsCleanAARInfoMain(self):
        """执行 JenkinsCleanAARInfoMain 对应的业务逻辑。"""
        self.ui.JenkinsAARInfoBox.clear()

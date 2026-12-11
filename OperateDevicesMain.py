# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

import os
import subprocess
from PyQt5.QtCore import QEvent, QTimer, Qt, QSize, QDateTime, QSignalBlocker, pyqtSignal
from PyQt5.QtGui import QCursor, QPalette
from PyQt5.QtWidgets import QWidget, QTableWidget, QPushButton, QHBoxLayout, QTableWidgetItem, QHeaderView, \
    QAbstractItemView, QSizePolicy, QApplication, QListView, QComboBox, QCheckBox
import ExtractSettingInfo
from FindPathForTools import find_settinginfo_path
from GetThemeColor import get_primary_color_from_theme
from OperateDevicesFrame import Ui_Form
from LoadingWindows import LoadingDialog  # 导入 LoadingDialog 类
from ShowMsgBox import show_message_box
from EventHandler import QEventHandler
from queue import Queue
from WorkerGetAppName import WorkerGetAppName
import qtawesome as qta
from PyQt5 import QtCore
from DevicesInfo import get_connected_device_models
import PhoneKeys
from WorkerPathForStopApp import WorkerPathForStopAppMain
from WorkerPathForUninstallApp import WorkerPathForUninstallAppMain
from WorkerTestToolsInstall import WorkerTestToolsInstallMain
from WorkerCheckProcess import WorkerCheckProcessMain
from WorkerStopApp import WorkerStopAppMain
from WorkerStartApp import WorkerStartAppMain
from WorkerUninstallApp import WorkerUninstallAppMain
from WorkerClearApp import WorkerClearAppMain
from WorkerDebugApp import WorkerDebugAppMain
from WorkerGBA import WorkerGBAMain
from WorkerDebugInstall import WorkerDebugInstallMain
from WorkerPathForStartApp import WorkerPathForStartAppMain
from WorkerMaiLiang import WorkerMaiLiangAppMain
from GoldFingeInfo import AdbCheckThread
from WorkerCloseCharge import WorkerCloseChargeMain
from WorkerCloseWifi import WorkerCloseWifiMain
from WorkerOpenWifi import WorkerOpenWifiMain
from WorkerOpenScrcpy import WorkerOpenScrcpyMain
from ToastTips import ToastLabel
from WorkerTableInstallApk import InstallApkThread
from WorkerExportApk import WorkerExportApkMain
from ScreenRecorder import ScreenRecorder
from SaveDeviceLog import save_device_log


class OperateDevicesController(QWidget):
    """OperateDevicesController 的业务处理类。"""
    devices_refreshed = pyqtSignal()

    def __init__(self):
        """初始化对象的运行状态和依赖项。"""
        super().__init__()
        self.loadingDialog = LoadingDialog(self)

        self.ui_components = Ui_Form()
        self.ui_components.setupUi(self)  # 直接设置UI到当前widget
        self.setup_connections()
        self.screen_video_path = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')['screen_video'].path
        self.logcat_path = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')['logcat_path'].path
        self.checkInfo = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')['checkbox_info'].info
        # 启动刷新写入模拟来源列表
        self.RefreshDemoList()
        self.ui_components.DebugInstallApp.setEnabled(self.ui_components.DemoInstall.currentText() == '不模拟来源')
        self.ui_components.DemoInstall.currentTextChanged.connect(self.HandleComBoxChange)
        # 设置不可编辑
        self.ui_components.AppList.setEditTriggers(QTableWidget.NoEditTriggers)

        # 设置操作设备按钮大小, ico
        self.ui_components.PhoneHomeButton.setGeometry(20, 20, 20, 20)
        self.ui_components.PhoneHomeButton.setIcon(qta.icon('mdi.home-outline', color='white'))
        self.ui_components.PhoneHomeButton.setIconSize(QtCore.QSize(20, 20))
        self.ui_components.PhonePoweroffButton.setGeometry(20, 20, 20, 20)
        self.ui_components.PhonePoweroffButton.setIcon(qta.icon('fa5s.power-off', color='white'))
        self.ui_components.PhonePoweroffButton.setIconSize(QtCore.QSize(20, 20))
        self.ui_components.PhoneRestart.setGeometry(20, 20, 20, 20)
        self.ui_components.PhoneRestart.setIcon(qta.icon('mdi.restart', color='red'))
        self.ui_components.PhoneRestart.setIconSize(QtCore.QSize(20, 20))
        self.ui_components.PhoneBackButoon.setGeometry(20, 20, 20, 20)
        self.ui_components.PhoneBackButoon.setIcon(qta.icon('mdi6.arrow-u-left-top-bold', color='white'))
        self.ui_components.PhoneBackButoon.setIconSize(QtCore.QSize(20, 20))
        self.ui_components.CloseWifi.setGeometry(20, 20, 20, 20)
        self.ui_components.CloseWifi.setIcon(qta.icon('mdi.wifi-off', color='white'))
        self.ui_components.CloseWifi.setIconSize(QtCore.QSize(20, 20))
        self.ui_components.OpenWifi.setGeometry(20, 20, 20, 20)
        self.ui_components.OpenWifi.setIcon(qta.icon('mdi.wifi', color='white'))
        self.ui_components.OpenWifi.setIconSize(QtCore.QSize(20, 20))
        self.ui_components.CloseCharge.setGeometry(20, 20, 20, 20)
        self.ui_components.CloseCharge.setIcon(qta.icon('mdi6.battery-off-outline', color='white'))
        self.ui_components.CloseCharge.setIconSize(QtCore.QSize(20, 20))
        self.ui_components.GBA.setGeometry(20, 20, 20, 20)
        self.ui_components.GBA.setIcon(qta.icon('fa5s.fingerprint', color='white'))
        self.ui_components.GBA.setIconSize(QtCore.QSize(20, 20))

        color = ExtractSettingInfo.extract_settings(f'{find_settinginfo_path()}')['checkbox_info'].info
        colors = color['color']
        style_color = get_primary_color_from_theme(f'{colors}.xml')
        self.ui_components.DemoInstall.setView(QListView())
        self.ui_components.DevicesList.setView(QListView())

        combobox_style = f"""
            QComboBox {{
                border-radius: 20px;
                font: 12pt "微软雅黑";
                color: {style_color};
            }}
            /* 设置下拉列表的样式 */
            QComboBox QAbstractItemView {{
                font: 10pt "微软雅黑";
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
                        /* 焦点状态仅改变边框，不影响文字颜色 */
                        QLineEdit:focus {{
                            border: 2px solid {style_color};
                        }}
                        QLineEdit::placeholder {{
                            color: #919314;
                        }}
        """

        self.ui_components.DemoInstall.setStyleSheet(combobox_style)
        self.ui_components.DevicesList.setStyleSheet(combobox_style)
        self.ui_components.SelectAppList.setStyleSheet(lineedit_style)
        self.ui_components.TestToolsPathText.setStyleSheet(lineedit_style)


    def setup_connections(self):
        """执行 setup_connections 对应的业务逻辑。"""

        # 连接双击信号到槽函数
        self.ui_components.AppList.cellDoubleClicked.connect(self.copyToClipboard)

        # 设置表格接受拖放
        self.ui_components.AppList.setAcceptDrops(True)
        self.ui_components.AppList.dragEnterEvent = self.dragEnterEvent
        self.ui_components.AppList.dragMoveEvent = self.dragMoveEvent
        self.ui_components.AppList.dropEvent = self.dropEvent

        # 刷新应用列表
        self.RefreshAppListQueue = Queue()
        self.RefreshAppListThread = WorkerGetAppName(self.RefreshAppListQueue)
        self.ui_components.RefreshAppList.clicked.connect(self.RefreshAppListMain)
        self.RefreshAppListThread.PackageNames.connect(self.TableData)

        # 搜索应用
        self.ui_components.SelectAppList.setPlaceholderText("搜索应用，输入名称或包名")
        self.filter_timer = QTimer(self)
        self.filter_timer.setSingleShot(True)  # 只触发一次
        self.filter_timer.timeout.connect(self.FilterTable)
        self.ui_components.SelectAppList.textChanged.connect(self.on_text_changed)
        self.ui_components.DevicesList.currentIndexChanged.connect(self.DevicesChange)

        # 设置提示文字，并把输入框解放出来可接收文件
        TestApkPath = self.ui_components.TestToolsPathText.installEventFilter(
            QEventHandler(self.ui_components.TestToolsPathText))
        self.ui_components.TestToolsPathText.setPlaceholderText("拖入apk生成路径或复制apk路径后开始操作")

        # 选择设备的刷新按钮点击连接
        self.ui_components.DevicesRefresh.clicked.connect(self.DeviceRefresh)
        self.InstallQueue = Queue()
        self.InstallThread = WorkerTestToolsInstallMain(self.InstallQueue)
        self.ui_components.InstallApp.clicked.connect(self.InstallAppMain)
        self.InstallThread.InstallInfo.connect(self.ErrorMsgTips)
        self.InstallThread.ErrorMsg.connect(self.ErrorMsgTips)
        self.DebugInstallQueue = Queue()
        self.DebugInstallThread = WorkerDebugInstallMain(self.DebugInstallQueue)
        self.ui_components.DebugInstallApp.clicked.connect(self.DebugInstallAppMain)
        self.DebugInstallThread.PutFile.connect(self.DomeDebugInfo)
        self.uninstalling_packages = set()
        self.uninstall_workers = {}
        self.export_workers = {}
        self.drag_install_queue = []
        self.drag_install_running = False
        self.drag_install_worker = None
        self.current_drag_install_path = ""
        self.PathStartAppQueue = Queue()
        self.PathStartAppThread = WorkerPathForStartAppMain(self.PathStartAppQueue)
        self.PathStartAppThread.ErrorMsg.connect(self.ErrorMsgTips)
        self.ui_components.StartApp.clicked.connect(self.PathForStartAppMain)
        self.PathStopAppQueue = Queue()
        self.PathStopAppThread = WorkerPathForStopAppMain(self.PathStopAppQueue)
        self.PathStopAppThread.ErrorMsg.connect(self.ErrorMsgTips)
        self.ui_components.StopApp.clicked.connect(self.PathForStopAppMain)
        self.CheckProcessQueue = Queue()
        self.CheckProcessThread = WorkerCheckProcessMain(self.CheckProcessQueue)
        self.CheckProcessThread.ProcessInfo.connect(self.CheckProcessUpdate)
        self.ui_components.ClearProcessText.clicked.connect(self.CheckProcessClear)
        self.ui_components.CheckAppProcess.clicked.connect(self.CheckProcessMain)
        self.PathUninstallAppQueue = Queue()
        self.PathUninstallAppThread = WorkerPathForUninstallAppMain(self.PathUninstallAppQueue)
        self.PathUninstallAppThread.ErrorMsg.connect(self.ErrorMsgTips)
        self.ui_components.UnInstallApp.clicked.connect(self.PathForUninstallAppMain)
        self.StartAppQueue = Queue()
        self.StartAppThread = WorkerStartAppMain(self.StartAppQueue)
        self.StartAppThread.ErrorMsg.connect(self.ErrorMsgTips)
        self.StopAppQueue = Queue()
        self.StopAppThread = WorkerStopAppMain(self.StopAppQueue)
        self.UninstallAppQueue = Queue()
        self.UninstallAppThread = WorkerUninstallAppMain(self.UninstallAppQueue)
        self.UninstallAppThread.unintallMsg.connect(self.UninstalledRefreshApp)
        self.ClearAppQueue = Queue()
        self.ClearAppThread = WorkerClearAppMain(self.ClearAppQueue)
        self.ui_components.ClearPathText.clicked.connect(self.ClearPathMain)
        self.DebugAppQueue = Queue()
        self.DebugAppThread = WorkerDebugAppMain(self.DebugAppQueue)
        self.DebugAppThread.DebugInfo.connect(self.ErrorMsgTips)
        self.MaiLiangAppQueue = Queue()
        self.MaiLiangAppThread = WorkerMaiLiangAppMain(self.MaiLiangAppQueue)
        self.MaiLiangAppThread.DebugInfo.connect(self.ErrorMsgTips)
        self.GBAQueue = Queue()
        self.GBAThread = WorkerGBAMain(self.GBAQueue)
        self.ui_components.GBA.clicked.connect(self.GBAMsgBox)
        self.recorder = None
        self.ui_components.StartRecordingButton.clicked.connect(self.StartRecordingMain)
        self.ui_components.StopRecordingButton.clicked.connect(self.StopRecordingMain)
        self.ui_components.StopRecordingButton.setEnabled(False)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.UpdateDurationMain)
        self.GoldFingelQueue = Queue()
        self.GoldFingelThread = AdbCheckThread(self.GoldFingelQueue)
        self.GoldFingelThread.finished_signal.connect(self.RefreshDeviceGoldfingeMsg)
        self.ui_components.RefreshDeviceGoldfingeInfo.clicked.connect(self.RefreshDeviceGoldfingeInfoMain)
        self.ui_components.OpenDebug.clicked.connect(self.PathForDebugAppMain)
        # 保存缓存区日志
        self.ui_components.SaveCacheLogcat.clicked.connect(self.SaveLogcatFlie)
        # 启动时自动刷新一次设备信息填充至DevicesList
        self.DeviceRefresh(notify=False)
        # 设备操作
        self.CloseChargeQueue = Queue()
        self.CloseChargeThread = WorkerCloseChargeMain(self.CloseChargeQueue)
        self.ui_components.CloseCharge.clicked.connect(self.CloseChargeClick)
        self.CloseWifiQueue = Queue()
        self.CloseWifiThread = WorkerCloseWifiMain(self.CloseWifiQueue)
        self.ui_components.CloseWifi.clicked.connect(self.CloseWifiClick)
        self.OpenWifiQueue = Queue()
        self.OpenWifiThread = WorkerOpenWifiMain(self.OpenWifiQueue)
        self.ui_components.OpenWifi.clicked.connect(self.OpenWifiClick)
        self.OpenScrcpyQueue = Queue()
        self.OpenScrcpyThread = WorkerOpenScrcpyMain(self.OpenScrcpyQueue)
        self.OpenScrcpyThread.ScrcpyInfo.connect(self.ErrorMsgTips)
        self.ui_components.OpenScrcpy.clicked.connect(self.OpenScrcpyClick)
        self.ui_components.PhoneRestart.installEventFilter(self)
        self.ui_components.PhoneHomeButton.clicked.connect(self.PhoneHomeButtonMain)
        self.ui_components.PhonePoweroffButton.clicked.connect(self.PhonePoweroffButtonMain)
        self.ui_components.PhoneBackButoon.clicked.connect(self.PhoneBackButoonMain)

    def RefreshDemoList(self):
        """执行 RefreshDemoList 对应的业务逻辑。"""
        demoList = self.checkInfo['demoList']
        for i in demoList:
            self.ui_components.DemoInstall.addItem(i)

    def HandleComBoxChange(self,text):
        """执行 HandleComBoxChange 对应的业务逻辑。"""
        print(text)
        self.ui_components.DebugInstallApp.setEnabled(text == '不模拟来源')

    def ErrorMsgTips(self, text):
        """执行 ErrorMsgTips 对应的业务逻辑。"""
        self.show_toast(str(text))
        self.loadingDialog.close()

    def DevicesChange(self):
        """执行 DevicesChange 对应的业务逻辑。"""
        if self.ui_components.DevicesList.currentText() == '':
            pass
        else:
            self.RefreshAppListMain()

    def DeviceRefresh(self, *, notify=True):
        """Reload devices and select the previous device or the first available one."""
        devices = self.ui_components.DevicesList
        previous_serial = self.devices_info()
        self.device_list_available = False
        try:
            with QSignalBlocker(devices):
                devices.clear()
                items = [str(device) for device in get_connected_device_models()]
                devices.addItems(items)
                if items:
                    selected = next((index for index, item in enumerate(items)
                                     if item.rpartition('/')[2] == previous_serial), 0)
                    devices.setCurrentIndex(selected)
            self.device_list_available = True
            self.DevicesChange()
        except Exception as exc:
            if notify:
                show_message_box('提示', str(exc))
        finally:
            self.devices_refreshed.emit()

    def devices_info(self):
        """执行 devices_info 对应的业务逻辑。"""
        devices_id = self.ui_components.DevicesList.currentText()
        phone_id = devices_id.split("/")[-1]
        return phone_id

    def CloseChargeClick(self):
        """执行 CloseChargeClick 对应的业务逻辑。"""
        try:
            devicesid = self.devices_info()
            self.CloseChargeQueue.put(devicesid)
            self.CloseChargeThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def CloseWifiClick(self):
        """执行 CloseWifiClick 对应的业务逻辑。"""
        try:
            devicesid = self.devices_info()
            self.CloseWifiQueue.put(devicesid)
            self.CloseWifiThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def OpenWifiClick(self):
        """执行 OpenWifiClick 对应的业务逻辑。"""
        try:
            devicesid = self.devices_info()
            self.OpenWifiQueue.put(devicesid)
            self.OpenWifiThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def OpenScrcpyClick(self):
        """执行 OpenScrcpyClick 对应的业务逻辑。"""
        try:
            info = {}
            info['id'] = self.devices_info()
            self.OpenScrcpyQueue.put(info)
            self.OpenScrcpyThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def eventFilter(self, source, event):
        """过滤并处理目标对象的界面事件。"""
        if event.type() == QEvent.MouseButtonDblClick and source is self.ui_components.PhoneRestart:
            self.PhoneRestartMain()
            return True
        return super(OperateDevicesController, self).eventFilter(source, event)

    def PhoneRestartMain(self):
        """执行 PhoneRestartMain 对应的业务逻辑。"""
        PhoneKeys.reboot_device(self.devices_info())

    def PhoneBackButoonMain(self):
        """执行 PhoneBackButoonMain 对应的业务逻辑。"""
        PhoneKeys.press_back(self.devices_info())

    def PhonePoweroffButtonMain(self):
        """执行 PhonePoweroffButtonMain 对应的业务逻辑。"""
        PhoneKeys.press_power(self.devices_info())

    def PhoneHomeButtonMain(self):
        """执行 PhoneHomeButtonMain 对应的业务逻辑。"""
        PhoneKeys.press_home(self.devices_info())

    def RefreshDeviceGoldfingeInfoMain(self):
        """执行 RefreshDeviceGoldfingeInfoMain 对应的业务逻辑。"""
        devices_info = self.devices_info()
        self.GoldFingelQueue.put(devices_info)
        self.GoldFingelThread.start()

    def RefreshDeviceGoldfingeMsg(self, text):
        """执行 RefreshDeviceGoldfingeMsg 对应的业务逻辑。"""
        def set_status(widget, enabled, partial=False):
            """执行 set_status 对应的业务逻辑。"""
            if enabled:
                widget.setText('已开启')
                widget.setProperty('deviceStatus', 'enabled')
            elif partial:
                widget.setText('未完全开启')
                widget.setProperty('deviceStatus', 'partial')
            else:
                widget.setText('未开启')
                widget.setProperty('deviceStatus', 'disabled')
            widget.style().unpolish(widget)
            widget.style().polish(widget)
            widget.update()

        set_status(self.ui_components.fuck_door, text.get('debug.privacy', False))
        set_status(self.ui_components.gg_body, text.get('debug.gg', False))
        set_status(self.ui_components.gg_time, text.get('debug.gg_time', False))
        ddv_enabled = text.get('debug.ddv.dev', False) and text.get('debug.ddv.dbgapp', False) and text.get('debug.ddv.proxy', False) and text.get('debug.ddv.vp', False)
        ddv_partial = text.get('debug.ddv.dev', False) or text.get('debug.ddv.dbgapp', False) or text.get('debug.ddv.proxy', False) or text.get('debug.ddv.vp', False)
        set_status(self.ui_components.debug_dev, ddv_enabled, ddv_partial)

    def dragEnterEvent(self, event):
        """执行 dragEnterEvent 对应的业务逻辑。"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super(QTableWidget, self.ui_components.AppList).dragEnterEvent(event)

    def dragMoveEvent(self, event):
        """执行 dragMoveEvent 对应的业务逻辑。"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super(QTableWidget, self.ui_components.AppList).dragMoveEvent(event)

    def dropEvent(self, event):
        """执行 dropEvent 对应的业务逻辑。"""
        if event.mimeData().hasUrls():
            apk_paths = []
            for url in event.mimeData().urls():
                file_path = url.toLocalFile()
                if file_path.endswith('.apk'):
                    apk_paths.append(file_path)
            if apk_paths:
                event.acceptProposedAction()
                self._queue_drag_install(apk_paths)
                return
        super(QTableWidget, self.ui_components.AppList).dropEvent(event)

    def _queue_drag_install(self, apk_paths):
        """执行 _queue_drag_install 对应的业务逻辑。"""
        self.drag_install_queue.extend(apk_paths)
        if not self.drag_install_running:
            self.loadingDialog.show()
            self._start_next_drag_install()

    def _start_next_drag_install(self):
        """执行 _start_next_drag_install 对应的业务逻辑。"""
        if not self.drag_install_queue:
            self.drag_install_running = False
            self.drag_install_worker = None
            self.current_drag_install_path = ""
            self.loadingDialog.close()
            self.RefreshAppListMain()
            return

        self.drag_install_running = True
        self.current_drag_install_path = self.drag_install_queue.pop(0)
        devices = self.devices_info()
        self.drag_install_worker = InstallApkThread(devices, self.current_drag_install_path, self)
        self.drag_install_worker.installFinished.connect(self._on_drag_install_finished)
        self.drag_install_worker.finished.connect(self._cleanup_drag_install_worker)
        self.drag_install_worker.start()

    def _cleanup_drag_install_worker(self):
        """执行 _cleanup_drag_install_worker 对应的业务逻辑。"""
        self.drag_install_worker = None

    def _on_drag_install_finished(self, success, msg):
        """执行 _on_drag_install_finished 对应的业务逻辑。"""
        current_file = self.current_drag_install_path
        if success:
            self.show_toast(f'安装完成：{os.path.basename(current_file)}')
        else:
            show_message_box("错误", f"{os.path.basename(current_file)}\n{msg}")
        self._start_next_drag_install()

    def show_toast(self, message):
        """执行 show_toast 对应的业务逻辑。"""
        toast = ToastLabel(message, self)
        pos = self.ui_components.AppList.viewport().mapFromGlobal(QCursor.pos())
        pos.setY(pos.y() - 30)  # 向上偏移
        toast.show_at(self.ui_components.AppList.viewport().mapToGlobal(pos))

    def hide_toast(self):
        """执行 hide_toast 对应的业务逻辑。"""
        self.toast_label.setVisible(False)

    def RefreshAppListMain(self):
        """执行 RefreshAppListMain 对应的业务逻辑。"""
        devicesid = self.devices_info()
        self.RefreshAppListQueue.put(devicesid)
        self.loadingDialog.show()
        self.RefreshAppListThread.start()

    def TableData(self, data):
        """执行 TableData 对应的业务逻辑。"""
        self.table_data = data
        self.RefreshGetAppList(self.table_data)

    def RefreshGetAppList(self, text):
        """ 刷新并更新表格数据 """
        self.ui_components.AppList.setSelectionMode(QAbstractItemView.NoSelection)  # 禁止选中
        self.ui_components.AppList.setEditTriggers(QAbstractItemView.NoEditTriggers)  # 禁止编辑
        self.ui_components.AppList.setFocusPolicy(Qt.NoFocus)  # 禁用焦点效果

        # 确保所有数据恢复并显示
        self.ui_components.PhoneName.setText('设备：' + self.ui_components.DevicesList.currentText())

        # 清空表格内容
        self.ui_components.AppList.setRowCount(0)

        # 设置表格列宽
        self.ui_components.AppList.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)  # 自动拉伸第一列
        self.ui_components.AppList.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)  # 自动拉伸第二列
        self.ui_components.AppList.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)  # 根据内容调整第三列

        # 设置行高度
        for row in range(len(text)):
            self.ui_components.AppList.insertRow(row)  # 插入一行
            self.ui_components.AppList.setRowHeight(row, 30)  # 设置每行高度

        # 填充数据
        for row, app_info in enumerate(text):
            app_name_item = QTableWidgetItem(app_info['appnames'])
            package_name_item = QTableWidgetItem(app_info['pack'])
            app_name_item.setTextAlignment(Qt.AlignCenter)
            package_name_item.setTextAlignment(Qt.AlignCenter)

            # 添加到表格
            self.ui_components.AppList.setItem(row, 0, app_name_item)
            self.ui_components.AppList.setItem(row, 1, package_name_item)
            # 设置按钮存放的位置
            button_widget = QWidget()
            button_layout = QHBoxLayout(button_widget)
            button_layout.setContentsMargins(0, 0, 0, 0)
            button_layout.setSpacing(1)
            # 定义按钮
            start_button = QPushButton("启动")
            stop_button = QPushButton("停止")
            query_button = QPushButton("查询")
            clear_button = QPushButton("清除")
            export_button = QPushButton("导出")
            uninstall_button = QPushButton("卸载")
            # 设置按钮的最小尺寸
            button_size = QSize(20, 20)
            start_button.setMinimumSize(button_size)
            stop_button.setMinimumSize(button_size)
            query_button.setMinimumSize(button_size)
            clear_button.setMinimumSize(button_size)
            export_button.setMinimumSize(button_size)
            uninstall_button.setMinimumSize(button_size)
            # 设置按钮的大小策略
            start_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            stop_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            query_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            clear_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            export_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            uninstall_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            # 鎶婅嚜定义按钮鍔犲叆瀛樻斁浣嶇疆
            button_layout.addWidget(start_button)
            button_layout.addWidget(stop_button)
            button_layout.addWidget(query_button)
            button_layout.addWidget(clear_button)
            button_layout.addWidget(export_button)
            button_layout.addWidget(uninstall_button)
            # 鎶婅嚜定义按钮璁剧疆鐐瑰嚮杩炴帴绾跨▼
            start_button.clicked.connect(
                lambda _, acn=app_info["main_activity"], pkg=app_info["pack"]: self.execute_adb_command("start", pkg,
                                                                                                        acn))
            stop_button.clicked.connect(
                lambda _, acn=app_info["main_activity"], pkg=app_info["pack"]: self.execute_adb_command("stop", pkg,
                                                                                                        acn))
            query_button.clicked.connect(
                lambda _, acn=app_info["main_activity"], pkg=app_info["pack"]: self.execute_adb_command("query", pkg,
                                                                                                        acn))
            uninstall_button.clicked.connect(
                lambda _, acn=app_info["main_activity"], pkg=app_info["pack"]: self.execute_adb_command("uninstall",
                                                                                                        pkg, acn))
            clear_button.clicked.connect(
                lambda _, acn=app_info["main_activity"], pkg=app_info["pack"]: self.execute_adb_command("clear", pkg,
                                                                                                        acn))
            export_button.clicked.connect(
                lambda _, pkg=app_info["pack"]: self.ExportAppMain(pkg))
            # 设置按钮添加的区域
            button_widget.setLayout(button_layout)
            self.ui_components.AppList.setCellWidget(row, 2, button_widget)

        self.loadingDialog.close()
        self.FilterTable()

    def execute_adb_command(self, operation, package_name, activity_name):
        """执行 execute_adb_command 对应的业务逻辑。"""
        if operation == 'start':
            self.StartAppMain(package_name, activity_name)
        if operation == 'stop':
            self.StopAppMain(package_name)
        if operation == 'query':
            self.queryProcess(package_name)
        if operation == 'clear':
            self.ClearAppMain(package_name)
        if operation == 'debug':
            self.DebugAppMain(package_name)
        if operation == 'mailiang':
            self.MailiangAppMain(package_name)
        if operation == 'uninstall':
            self.UninstallAppMain(package_name)

    def on_text_changed(self):
        """重置定时器，防止频繁触发搜索"""
        self.filter_timer.stop()  # 停止正在运行的定时器
        self.filter_timer.start(300)  # 300毫秒后触发过滤

    def FilterTable(self):
        """执行 FilterTable 对应的业务逻辑。"""
        try:
            search_text = self.ui_components.SelectAppList.text().lower()
            if search_text == '':
                pass
            else:
                for row in range(self.ui_components.AppList.rowCount()):
                    appname_item = self.ui_components.AppList.item(row, 0)
                    pack_item = self.ui_components.AppList.item(row, 1)
                    if appname_item and pack_item:
                        is_visible = (search_text in appname_item.text().lower() or
                                      search_text in pack_item.text().lower())
                        self.ui_components.AppList.setRowHidden(row, not is_visible)
        except:
            pass

    def queryProcess(self, packageName):
        """执行 queryProcess 对应的业务逻辑。"""
        # 在这里执行查询进程的逻辑
        try:
            devices_info = self.devices_info()
            # checkinfo = f"{packageName}&{devices_info}"
            checkinfo = {'path': packageName, 'devices_info': devices_info}
            self.CheckProcessQueue.put(checkinfo)
            self.CheckProcessThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def copyToClipboard(self, row, column):
        """执行 copyToClipboard 对应的业务逻辑。"""
        item = self.ui_components.AppList.item(row, column)
        if item:
            text = item.text()
            QApplication.clipboard().setText(text)
            self.show_toast(f"复制成功: {text}")

    def StartAppMain(self, packageName, activity_name):
        """执行 StartAppMain 对应的业务逻辑。"""
        try:
            devices_info = self.devices_info()
            startinfo = {'path': packageName, 'devices_info': devices_info, 'activity_name': activity_name}
            self.StartAppQueue.put(startinfo)
            self.StartAppThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def StopAppMain(self, packageName):
        """执行 StopAppMain 对应的业务逻辑。"""
        try:
            devices_info = self.devices_info()
            stopinfo = {'path': packageName, 'devices_info': devices_info}
            self.StopAppQueue.put(stopinfo)
            self.StopAppThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def ClearAppMain(self, packageName):
        """执行 ClearAppMain 对应的业务逻辑。"""
        try:
            devices_info = self.devices_info()
            clearinfo = {'packageName': packageName, 'devices_info': devices_info}
            self.ClearAppQueue.put(clearinfo)
            self.ClearAppThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def DebugAppMain(self, packageName):
        """执行 DebugAppMain 对应的业务逻辑。"""
        try:
            devices_info = self.devices_info()
            debuginfo = {'path': packageName, 'devices_info': devices_info}
            self.DebugAppQueue.put(debuginfo)
            self.DebugAppThread.start()
        except Exception as e:
            show_message_box('提示', str(e))


    def PathForDebugAppMain(self):
        """执行 PathForDebugAppMain 对应的业务逻辑。"""
        try:
            path = self.ui_components.TestToolsPathText.text()
            devices_info = self.devices_info()
            debuginfo = {'path': path, 'devices_info': devices_info}
            self.DebugAppQueue.put(debuginfo)
            self.DebugAppThread.start()
        except Exception as e:
            show_message_box('提示', str(e))


    def MailiangAppMain(self, packageName):
        """执行 MailiangAppMain 对应的业务逻辑。"""
        try:
            devices_info = self.devices_info()
            debuginfo = {'path': packageName, 'devices_info': devices_info}
            self.MaiLiangAppQueue.put(debuginfo)
            self.MaiLiangAppThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def UninstallAppMain(self, packageName):
        """执行 UninstallAppMain 对应的业务逻辑。"""
        try:
            devices_info = self.devices_info()
            if packageName in self.uninstalling_packages:
                self.show_toast(f'{packageName} 正在卸载中')
                return
            uninstall_queue = Queue()
            uninstall_queue.put({'path': packageName, 'devices_info': devices_info})
            uninstall_worker = WorkerUninstallAppMain(uninstall_queue)
            self.uninstalling_packages.add(packageName)
            self.uninstall_workers[packageName] = uninstall_worker
            uninstall_worker.unintallMsg.connect(
                lambda text, pkg=packageName: self._handle_uninstall_result(pkg, text))
            uninstall_worker.finished.connect(
                lambda pkg=packageName: self._cleanup_uninstall_worker(pkg))
            uninstall_worker.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def _handle_uninstall_result(self, package_name, text):
        """执行 _handle_uninstall_result 对应的业务逻辑。"""
        if 'Error:' in text:
            show_message_box('卸载失败', text)
        else:
            self.show_toast(f'{package_name} 卸载完成')
        self.RefreshAppListMain()

    def _cleanup_uninstall_worker(self, package_name):
        """执行 _cleanup_uninstall_worker 对应的业务逻辑。"""
        self.uninstalling_packages.discard(package_name)
        self.uninstall_workers.pop(package_name, None)

    def ExportAppMain(self, packageName):
        """执行 ExportAppMain 对应的业务逻辑。"""
        try:
            current_worker = self.export_workers.get(packageName)
            if current_worker is not None and current_worker.isRunning():
                return

            devices_info = self.devices_info()
            export_worker = WorkerExportApkMain(devices_info, packageName, self)
            self.export_workers[packageName] = export_worker
            export_worker.ExportInfo.connect(
                lambda info, pkg=packageName: self._handle_export_result(pkg, info))
            export_worker.finished.connect(
                lambda pkg=packageName: self.export_workers.pop(pkg, None))
            self.loadingDialog.show()
            export_worker.start()
        except Exception as e:
            show_message_box('提示', str(e))
            self.loadingDialog.close()

    def _handle_export_result(self, package_name, info):
        """执行 _handle_export_result 对应的业务逻辑。"""
        self.loadingDialog.close()
        if info.get('success'):
            self.show_toast(info.get('message', f'{package_name} 导出成功'))
            open_path = info.get('open_path')
            if open_path:
                self.open_folder(open_path)
        else:
            show_message_box('导出失败', info.get('message', f'{package_name} 导出失败'))

    def InstallAppMain(self):
        """执行 InstallAppMain 对应的业务逻辑。"""
        try:
            demo = self.ui_components.DemoInstall.currentText()
            path = self.ui_components.TestToolsPathText.text()
            devices_info = self.devices_info()
            TestInfo = {
                "path": path,
                "devices_info": devices_info,
                "demo": demo
            }
            self.InstallQueue.put(TestInfo)
            self.loadingDialog.show()
            self.InstallThread.start()
        except Exception as e:
            show_message_box('提示', str(e))
            self.loadingDialog.close()  # 关闭loading动画

    def DebugInstallAppMain(self):
        """执行 DebugInstallAppMain 对应的业务逻辑。"""
        try:
            path = self.ui_components.TestToolsPathText.text()
            devices_info = self.devices_info()
            TestInfo = {"path": path, "devices_info": devices_info}
            self.DebugInstallQueue.put(TestInfo)
            self.loadingDialog.show()
            self.DebugInstallThread.start()
        except Exception as e:
            show_message_box('提示', str(e))
            self.loadingDialog.close()  # 关闭loading动画

    def DomeDebugInfo(self, text):
        """执行 DomeDebugInfo 对应的业务逻辑。"""
        self.loadingDialog.close()  # 关闭loading动画
        self.RefreshAppListMain()
        self.show_toast(str(text))

    def PathForStartAppMain(self):
        """执行 PathForStartAppMain 对应的业务逻辑。"""
        try:
            path = self.ui_components.TestToolsPathText.text()
            devices_info = self.devices_info()
            startinfo = {"path": path, "devices_info": devices_info}
            self.PathStartAppQueue.put(startinfo)
            self.PathStartAppThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def PathForStopAppMain(self):
        """执行 PathForStopAppMain 对应的业务逻辑。"""
        try:
            path = self.ui_components.TestToolsPathText.text()
            devices_info = self.devices_info()
            stopinfo = {'path': path, 'devices_info': devices_info}
            self.PathStopAppQueue.put(stopinfo)
            self.PathStopAppThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def CheckProcessUpdate(self, text):
        """执行 CheckProcessUpdate 对应的业务逻辑。"""
        self.ui_components.ProcessText.append(text)

    def CheckProcessClear(self):
        """执行 CheckProcessClear 对应的业务逻辑。"""
        self.ui_components.ProcessText.clear()

    def CheckProcessMain(self):
        """执行 CheckProcessMain 对应的业务逻辑。"""
        try:
            path = self.ui_components.TestToolsPathText.text()
            devices_info = self.devices_info()
            checkinfo = {'path': path, 'devices_info': devices_info}
            self.CheckProcessQueue.put(checkinfo)
            self.CheckProcessThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def PathForUninstallAppMain(self):
        """执行 PathForUninstallAppMain 对应的业务逻辑。"""
        try:
            path = self.ui_components.TestToolsPathText.text()
            devices_info = self.devices_info()
            uninstallinfo = {'path': path, 'devices_info': devices_info}
            self.PathUninstallAppQueue.put(uninstallinfo)
            self.PathUninstallAppThread.start()
        except Exception as e:
            show_message_box('提示', str(e))

    def UninstalledRefreshApp(self):
        """执行 UninstalledRefreshApp 对应的业务逻辑。"""
        # self.RefreshAppListMain()
        self.loadingDialog.close()

    def ClearPathMain(self):
        """执行 ClearPathMain 对应的业务逻辑。"""
        self.ui_components.TestToolsPathText.clear()

    def GBAMsgBox(self):
        """执行 GBAMsgBox 对应的业务逻辑。"""
        try:
            devices_info = self.devices_info()
            self.GBAQueue.put(devices_info)
            self.GBAThread.start()
            show_message_box('金手指', '金手指开关已打开，启动应用开始验证')
        except Exception as e:
            show_message_box('提示', str(e))

    def StartRecordingMain(self):
        """执行 StartRecordingMain 对应的业务逻辑。"""
        device_id = self.devices_info()
        self.recorder = ScreenRecorder(device_id, self.screen_video_path)
        self.recorder.start_recording()
        self.start_time = QDateTime.currentDateTime()
        self.timer.start(1000)

        self.ui_components.StartRecordingButton.setEnabled(False)
        self.ui_components.StopRecordingButton.setEnabled(True)

    def StopRecordingMain(self):
        """执行 StopRecordingMain 对应的业务逻辑。"""
        if self.recorder:
            success, record_start_time = self.recorder.stop_recording()
            self.timer.stop()
            if success:
                self.open_folder(self.screen_video_path)
            else:
                show_message_box('录屏失败', '录制失败或文件为空')
            self.ui_components.StartRecordingButton.setEnabled(True)
            self.ui_components.StopRecordingButton.setEnabled(False)
            self.ui_components.RecordingTime.setText('录制时长: 00:00:00')

    def UpdateDurationMain(self):
        """执行 UpdateDurationMain 对应的业务逻辑。"""
        elapsed = self.start_time.secsTo(QDateTime.currentDateTime())
        hours, remainder = divmod(elapsed, 3600)
        minutes, seconds = divmod(remainder, 60)
        self.ui_components.RecordingTime.setText(f'录制时长: {hours:02}:{minutes:02}:{seconds:02}')

    def open_folder(self, folder_path):
        """执行 open_folder 对应的业务逻辑。"""
        subprocess.Popen(['explorer', folder_path.replace('/', '\\')])

    def SaveLogcatFlie(self):
        """执行 SaveLogcatFlie 对应的业务逻辑。"""
        save_device_log(self.logcat_path)


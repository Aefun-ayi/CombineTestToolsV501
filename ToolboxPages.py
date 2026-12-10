"""Arrange existing device and settings controls in the workbench tabs."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication, QComboBox, QLabel, QLineEdit, QPlainTextEdit, QPushButton,
    QSizePolicy, QTabWidget, QTextEdit, QWidget,
)

from ToolboxShell import box, frame, label


def row(layout, *widgets):
    line = box(horizontal=True)
    for widget in widgets:
        expands = isinstance(widget, (QComboBox, QLineEdit))
        horizontal = QSizePolicy.Expanding if expands else QSizePolicy.Minimum
        widget.setSizePolicy(horizontal, QSizePolicy.Fixed)
        line.addWidget(widget, int(expands))
    layout.addLayout(line)


def section(layout, title, stretch=0):
    card = frame('panel')
    layout.addWidget(card, stretch)
    content = box(card, margin=12)
    if title:
        content.addWidget(label(title, size=11, bold=True))
    return content


def new_tab(tabs, title):
    widget = QWidget()
    tabs.addTab(widget, title)
    return box(widget, margin=10, spacing=10)


def prepare_page(index, page):
    if index == 0:
        arrange_devices(page)
    if index == 1:
        tabs = page.ui_components.tabWidget_2
        ads_index = tabs.indexOf(page.ui_components.tab_4)
        if ads_index >= 0:
            tabs.tabBar().moveTab(ads_index, 0)
            tabs.setTabText(0, '广告配置')
            tabs.setCurrentIndex(0)
    if index == 7:
        arrange_settings(page)
    # Designer/controller styles for the old dark theme would otherwise take
    # precedence over the new palette, including yellow and white input text.
    for field_type in (QLineEdit, QComboBox, QTextEdit, QPlainTextEdit):
        for field in page.findChildren(field_type):
            field.setStyleSheet('')
    if index == 5:
        ui = page.ui_components
        for field in (ui.ProjectId, ui.SearchInput):
            field.setPalette(QApplication.palette('QLineEdit'))
        ui.GetConfigButton.setProperty('look', 'primary')
    for tabs in page.findChildren(QTabWidget):
        # Remove the old centered-tab styles from the Designer forms.
        tabs.setStyleSheet('')
        tabs.setUsesScrollButtons(True)


def arrange_devices(page):
    ui = page.ui_components
    layout = page.layout()
    while layout.count():
        layout.takeAt(0)
    for action in page.findChildren(QPushButton):
        action.setStyleSheet('')
        action.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
    for caption in page.findChildren(QLabel):
        caption.setStyleSheet('')
        caption.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
    # The old form's horizontal layout hosts the new vertical work area.
    content = box()
    layout.addLayout(content)
    layout.setContentsMargins(0, 0, 0, 0)
    devices = section(content, None)
    for combo in (ui.DevicesList, ui.DemoInstall):
        combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        combo.setMinimumContentsLength(12)
    row(devices, label('当前设备', 'muted'), ui.DevicesList, ui.DevicesRefresh)
    ui.DevicesList.setPlaceholderText('未连接设备')
    tabs = QTabWidget()
    content.addWidget(tabs, 1)

    install = new_tab(tabs, '装包与应用')
    panels = box(horizontal=True, spacing=10)
    install.addLayout(panels, 1)
    operation = box(spacing=10)
    panels.addLayout(operation, 4)
    applications = box(spacing=10)
    panels.addLayout(applications, 7)
    actions = section(operation, 'APK 安装')
    actions.setSpacing(6)
    row(actions, ui.TestToolsPathText, ui.ClearPathText)
    ui.DebugInstallApp.setText('Debug 安装')
    ui.OpenDebug.setText('打开调试')
    ui.pushButton.setText('模拟买量')
    actions.addWidget(ui.DemoInstall)
    row(actions, ui.InstallApp, ui.DebugInstallApp, ui.OpenDebug)
    row(actions, ui.StartApp, ui.StopApp, ui.pushButton)
    row(actions, ui.CheckAppProcess, ui.UnInstallApp)
    ui.InstallApp.setProperty('look', 'primary')

    apps = section(applications, None, 1)
    ui.label.setText('应用列表')
    ui.PhoneName.setWordWrap(True)
    ui.RefreshAppList.setText('刷新应用')
    ui.RefreshAppList.setMinimumHeight(0)
    row(apps, ui.label, ui.SelectAppList, ui.RefreshAppList)
    apps.addWidget(ui.PhoneName)
    ui.AppList.setMinimumHeight(142)
    ui.AppList.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
    apps.addWidget(ui.AppList, 1)

    output = section(operation, None, 1)
    ui.label_31.setText('进程信息')
    row(output, ui.label_31, ui.ClearProcessText)
    ui.ProcessText.setMinimumHeight(52)
    ui.ProcessText.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
    output.addWidget(ui.ProcessText, 1)

    control = new_tab(tabs, '设备操作')
    shortcuts = section(control, '真机调试')
    shortcuts.addWidget(ui.OpenScrcpy)
    ui.OpenScrcpy.setProperty('look', 'primary')
    for name in ('PhoneRestart', 'PhoneBackButoon', 'PhonePoweroffButton', 'PhoneHomeButton',
                 'CloseCharge', 'GBA', 'OpenWifi', 'CloseWifi'):
        action = getattr(ui, name)
        action.setProperty('look', 'iconButton')
        if not action.accessibleName():
            action.setAccessibleName(action.toolTip() or name)
    row(shortcuts, ui.PhoneRestart, ui.PhoneBackButoon, ui.PhonePoweroffButton, ui.PhoneHomeButton)
    row(shortcuts, ui.CloseCharge, ui.GBA, ui.OpenWifi, ui.CloseWifi)
    fingers = section(control, None)
    ui.RefreshDeviceGoldfingeInfo.setText('刷新状态')
    row(fingers, ui.label_18, ui.RefreshDeviceGoldfingeInfo)
    for caption, value in ((ui.label_20, ui.gg_body), (ui.label_19, ui.debug_dev),
                           (ui.label_22, ui.fuck_door), (ui.label_2, ui.gg_time)):
        row(fingers, caption, value)
    control.addStretch(1)

    capture = new_tab(tabs, '录屏与日志')
    recording = section(capture, '屏幕录制')
    ui.StartRecordingButton.setProperty('look', 'primary')
    row(recording, ui.RecordingTime, ui.StartRecordingButton, ui.StopRecordingButton)
    log = section(capture, '设备日志')
    log.addWidget(ui.SaveCacheLogcat, 0, Qt.AlignLeft)
    capture.addStretch(1)


def arrange_settings(page):
    ui = page.ui_components
    layout = page.layout()
    while layout.count():
        layout.takeAt(0)
    layout.setContentsMargins(0, 0, 0, 0)
    tabs = QTabWidget()
    layout.addWidget(tabs, 1)

    paths = new_tab(tabs, '路径设置')
    storage = section(paths, '保存位置')
    for caption, editor in ((ui.label_2, ui.ScreenImgPath), (ui.label, ui.ScreenVideoPath),
                            (ui.label_19, ui.LogcatPath), (ui.label_18, ui.ApkStrongePath)):
        caption.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        editor.setFixedHeight(40)
        storage.addWidget(caption)
        storage.addWidget(editor)
    paths.addStretch(1)

    options = new_tab(tabs, '测试选项')
    testing = section(options, None, 1)
    ui.TestOlineInfoTime.setFixedHeight(40)
    testing.addWidget(ui.label_9)
    testing.addWidget(ui.TestOlineInfoTime)
    for caption, editor in ((ui.label_6, ui.GbaInfo), (ui.label_5, ui.CheckBoxParmas)):
        editor.setMinimumHeight(112)
        testing.addWidget(caption)
        testing.addWidget(editor, 1)

    footer = box(horizontal=True)
    footer.addWidget(ui.label_4, 1)
    ui.label_4.setText('保存后需重启工具箱生效')
    ui.label_4.setProperty('look', 'muted')
    ui.ConfirmChange.setStyleSheet('')
    ui.CallOff.setStyleSheet('')
    ui.ConfirmChange.setProperty('look', 'primary')
    footer.addWidget(ui.ConfirmChange)
    footer.addWidget(ui.CallOff)
    layout.addLayout(footer)

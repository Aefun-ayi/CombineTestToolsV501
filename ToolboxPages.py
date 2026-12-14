"""Lay out existing form controls without reconnecting their business signals."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QBoxLayout, QComboBox, QHeaderView, QLabel, QLineEdit, QPushButton,
    QSizePolicy, QSplitter, QTabBar, QTabWidget, QWidget,
)

from AppIdentity import APP_NAME
from ToolboxIllustration import MascotIllustration
from ToolboxShell import box, frame, label


class EqualWidthTabBar(QTabBar):
    def tabSizeHint(self, index):
        size = super().tabSizeHint(index)
        # The expanding bar shares spare space equally when all tabs start at the same width.
        size.setWidth(100)
        return size


class FullWidthTabs(QTabWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        bar = EqualWidthTabBar(self)
        bar.setProperty('fillTabs', True)
        self.setTabBar(bar)
        self.setDocumentMode(True)  # Qt lays the bar out across the full tab widget.
        bar.setDrawBase(False)
        bar.setExpanding(True)
        bar.setElideMode(Qt.ElideRight)


def row(layout, *widgets):
    line = box(horizontal=True)
    for widget in widgets:
        expands = isinstance(widget, (QComboBox, QLineEdit))
        horizontal = QSizePolicy.Expanding if expands else QSizePolicy.Minimum
        widget.setSizePolicy(horizontal, QSizePolicy.Fixed)
        line.addWidget(widget, int(expands))
    layout.addLayout(line)


def section(layout, title, stretch=0, *, kind='panel'):
    card = frame(kind)
    layout.addWidget(card, stretch)
    content = box(card, margin=12)
    if title:
        content.addWidget(label(title, size=11, bold=True))
    return content


def new_tab(tabs, title):
    widget = QWidget()
    tabs.addTab(widget, title)
    return box(widget, margin=10, spacing=10)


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
    # Keep device selection above the tabbed work area.
    content = box()
    layout.addLayout(content)
    layout.setContentsMargins(0, 0, 0, 0)
    header = frame('actionBar')
    header.setParent(page)
    devices = box(header, margin=9)
    for combo in (ui.DevicesList, ui.DemoInstall):
        combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        combo.setMinimumContentsLength(12)
    ui.DevicesList.setPlaceholderText('未连接设备')
    ui.OpenScrcpy.setProperty('look', 'primary')
    row(devices, label('当前设备', 'muted'), ui.DevicesList, ui.DevicesRefresh, ui.OpenScrcpy)
    tabs = FullWidthTabs()
    content.addWidget(tabs, 1)

    install = new_tab(tabs, '装包与应用')
    panels = QSplitter(Qt.Horizontal)
    panels.setObjectName('installPanels')
    panels.setHandleWidth(12)
    panels.setChildrenCollapsible(False)
    install.addWidget(panels, 1)

    operation_column = QWidget()
    operation = box(operation_column, spacing=10)
    panels.addWidget(operation_column)
    application_column = QWidget()
    applications = box(application_column)
    panels.addWidget(application_column)
    panels.setStretchFactor(0, 1)
    panels.setStretchFactor(1, 1)
    panels.setSizes([400, 600])
    panels.handle(1).setToolTip('按住左右拖动，调整两栏宽度')
    actions = section(operation, '安装 APK', kind='surface')
    actions.setSpacing(6)
    row(actions, ui.TestToolsPathText, ui.ClearPathText)
    ui.DebugInstallApp.setText('Debug 安装')
    ui.OpenDebug.setText('打开调试')
    ui.pushButton.setText('模拟买量')
    actions.addWidget(ui.DemoInstall)
    row(actions, ui.InstallApp, ui.DebugInstallApp, ui.OpenDebug)
    app_actions = section(operation, '选中应用', kind='surface')
    row(app_actions, ui.StartApp, ui.StopApp, ui.pushButton)
    row(app_actions, ui.CheckAppProcess, ui.UnInstallApp)
    ui.InstallApp.setProperty('look', 'primary')

    apps = section(applications, None, 1, kind='surface')
    ui.label.setText('应用列表')
    ui.PhoneName.setWordWrap(True)
    ui.RefreshAppList.setText('刷新应用')
    ui.RefreshAppList.setMinimumHeight(0)
    row(apps, ui.label, ui.SelectAppList, ui.RefreshAppList)
    apps.addWidget(ui.PhoneName)
    columns = ui.AppList.horizontalHeader()
    columns.setSectionResizeMode(0, QHeaderView.Stretch)
    columns.setSectionResizeMode(1, QHeaderView.Stretch)
    columns.setSectionResizeMode(2, QHeaderView.ResizeToContents)
    ui.AppList.setMinimumHeight(142)
    ui.AppList.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
    apps.addWidget(ui.AppList, 1)

    output = section(operation, None, kind='surface')
    ui.label_31.setText('进程信息')
    output_toolbar = box(horizontal=True)
    output_toolbar.addWidget(ui.label_31, 1)
    output_toolbar.addWidget(ui.ClearProcessText)
    output.addLayout(output_toolbar)
    ui.ProcessText.setMinimumHeight(58)
    ui.ProcessText.setMaximumHeight(130)
    ui.ProcessText.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
    output.addWidget(ui.ProcessText, 1)

    control = new_tab(tabs, '设备操作')
    console = box(horizontal=True, spacing=12)
    control.addLayout(console)
    shortcuts = section(console, '快捷指令', 1, kind='surface')
    command_icons = (
        (ui.PhoneRestart, 'mdi.restart'), (ui.PhoneBackButoon, 'mdi6.arrow-u-left-top-bold'),
        (ui.PhonePoweroffButton, 'fa5s.power-off'), (ui.PhoneHomeButton, 'mdi.home-outline'),
        (ui.CloseCharge, 'mdi.battery-off-outline'), (ui.GBA, 'fa5s.wrench'),
        (ui.OpenWifi, 'mdi.wifi'), (ui.CloseWifi, 'mdi.wifi-off'),
    )
    for action, icon in command_icons:
        action.setProperty('symbolName', icon)
        action.setMinimumWidth(36)
        if not action.accessibleName():
            action.setAccessibleName(action.toolTip() or action.objectName())
    row(shortcuts, ui.PhoneRestart, ui.PhoneBackButoon, ui.PhonePoweroffButton, ui.PhoneHomeButton)
    row(shortcuts, ui.CloseCharge, ui.GBA, ui.OpenWifi, ui.CloseWifi)
    fingers = section(console, None, 1)
    ui.RefreshDeviceGoldfingeInfo.setText('刷新状态')
    fingers.addWidget(ui.label_18)
    for caption, value in ((ui.label_20, ui.gg_body), (ui.label_19, ui.debug_dev),
                           (ui.label_22, ui.fuck_door), (ui.label_2, ui.gg_time)):
        row(fingers, caption, value)
    ui.RefreshDeviceGoldfingeInfo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
    fingers.addWidget(ui.RefreshDeviceGoldfingeInfo)
    control.addStretch(1)

    capture = new_tab(tabs, '录屏与日志')
    timeline = box(horizontal=True, spacing=12)
    capture.addLayout(timeline)
    recording = section(timeline, '屏幕录制', 2, kind='surface')
    ui.StartRecordingButton.setProperty('look', 'primary')
    row(recording, ui.RecordingTime, ui.StartRecordingButton, ui.StopRecordingButton)
    log = section(timeline, '设备日志', 1)
    log.addWidget(ui.SaveCacheLogcat, 0, Qt.AlignLeft)
    capture.addStretch(1)
    return header


def arrange_settings(page):
    ui = page.ui_components
    layout = page.layout()
    while layout.count():
        layout.takeAt(0)
    layout.setContentsMargins(0, 0, 0, 0)
    tabs = FullWidthTabs()
    layout.addWidget(tabs, 1)

    paths = new_tab(tabs, '路径设置')
    for fields in (((ui.label_2, ui.ScreenImgPath), (ui.label, ui.ScreenVideoPath)),
                   ((ui.label_19, ui.LogcatPath), (ui.label_18, ui.ApkStrongePath))):
        band = box(horizontal=True, spacing=12)
        paths.addLayout(band)
        for caption, path_input in fields:
            card = section(band, None, 1, kind='surface')
            path_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            path_input.setFixedHeight(42)
            field(card, caption, path_input)
    paths.addStretch(1)

    options = new_tab(tabs, '测试选项')
    timing = section(options, None, kind='actionBar')
    ui.TestOlineInfoTime.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
    ui.TestOlineInfoTime.setFixedHeight(38)
    row(timing, ui.label_9, ui.TestOlineInfoTime)
    advanced = box(horizontal=True, spacing=12)
    options.addLayout(advanced, 1)
    for caption, editor in ((ui.label_6, ui.GbaInfo), (ui.label_5, ui.CheckBoxParmas)):
        column = section(advanced, None, 1)
        column.addWidget(caption)
        column.addWidget(editor, 1)

    footer_bar = frame('actionBar')
    footer = box(footer_bar, horizontal=True, margin=8)
    footer.addWidget(ui.label_4, 1)
    ui.label_4.setText('保存后需重启工具箱生效')
    ui.label_4.setProperty('look', 'muted')
    ui.ConfirmChange.setStyleSheet('')
    ui.CallOff.setStyleSheet('')
    ui.ConfirmChange.setProperty('look', 'primary')
    footer.addWidget(ui.ConfirmChange)
    footer.addWidget(ui.CallOff)
    layout.addWidget(footer_bar)


def reset_layout(layout):
    """Remove positions and spacers while keeping the form's widgets alive."""
    while layout.count():
        item = layout.takeAt(0)
        child = item.layout()
        if child is not None:
            reset_layout(child)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(12)
    return layout


def workspace_pair(widget):
    outer = reset_layout(widget.layout())
    split = box(horizontal=True, spacing=12)
    outer.addLayout(split, 1)
    return split


def field(layout, caption, widget):
    if isinstance(caption, str):
        caption = label(caption, 'muted')
    caption.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    caption.setWordWrap(True)
    layout.addWidget(caption)
    layout.addWidget(widget)


def editor(layout, caption, widget, *toolbar, minimum=102):
    if caption:
        if isinstance(caption, str):
            caption = label(caption, bold=True)
        caption.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        caption.setWordWrap(True)
        layout.addWidget(caption)
    if toolbar:
        row(layout, *toolbar)
    widget.setMinimumHeight(minimum)
    layout.addWidget(widget, 1)


def primary(*actions):
    for action in actions:
        action.setProperty('look', 'primary')


def query_column(split, title, weight=0):
    rail = frame('surface')
    if not weight:
        rail.setFixedWidth(200)
    split.addWidget(rail, weight)
    content = box(rail, margin=12, spacing=9)
    content.addWidget(label(title, bold=True))
    return content


def arrange_formal(page):
    ui = page.ui_components
    split = workspace_pair(page)
    filters = query_column(split, '验收项目')
    field(filters, ui.projectIdLabel, ui.ProjectId)
    filters.addWidget(ui.GetConfigButton)
    filters.addWidget(ui.LoginButton)
    filters.addStretch(1)
    result = section(split, None, 1, kind='surface')
    result.addWidget(ui.outputLabel)
    row(result, ui.searchLabel, ui.SearchInput)
    editor(result, None, ui.ConfigOutput, minimum=240)
    primary(ui.GetConfigButton)


def arrange_build(page):
    ui = page.ui
    tabs = ui.tabWidget_9
    for hidden_page in (ui.tab_9, ui.tab_7, ui.tab_13):
        tabs.removeTab(tabs.indexOf(hidden_page))
    tabs.setCurrentWidget(ui.tab)
    tabs.tabBar().hide()
    layout = reset_layout(ui.tab.layout())
    ui.tab.setObjectName('buildWorkspace')
    ui.label.setProperty('look', 'resultTitle')
    ui.RefreshAARProjects.setMinimumSize(0, 0)
    source = section(layout, None, kind='actionBar')
    ui.JenkinsGetAARInfoProject.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    ui.JenkinsGetAARInfoProject.setMinimumContentsLength(12)
    row(source, label('项目'), ui.JenkinsGetAARInfoProject, ui.RefreshAARProjects,
        label('母包编号'), ui.JenkinsGetAARInfoNum, ui.JenkinsGetAARInfoButton)
    result = section(layout, None, 1, kind='surface')
    result.addWidget(ui.label)
    row(result, ui.FindAARInfo, ui.AARSearchCount, ui.JenkinsCopyAARInfo, ui.JenkinsCleanAARInfo)
    editor(result, None, ui.JenkinsAARInfoBox, minimum=260)
    primary(ui.JenkinsGetAARInfoButton)


def arrange_parsing(page):
    ui = page.ui_components
    outer = reset_layout(page.layout())
    project = section(outer, None, kind='actionBar')
    row(project, ui.label_8, ui.ParsingPid)
    outer.addWidget(ui.tabWidget, 1)
    for tab, caption in ((ui.tab, 'Firebase'), (ui.tab_3, '明文映射'),
                         (ui.MushTab, 'MUSH'), (ui.tab_2, 'AES')):
        ui.tabWidget.setTabText(ui.tabWidget.indexOf(tab), caption)

    split = workspace_pair(ui.tab)
    raw = section(split, '配置来源', 1, kind='surface')
    row(raw, ui.GetCustomInfo, ui.CustomInfoForMapAndAes)
    ui.CustomInfoForMapAndAes.setText('转换映射与 AES 加密')
    editor(raw, ui.label_3, ui.CustomInfo, ui.FindCustomInfo, ui.CustomInfoSearchCount)
    results = box(spacing=12)
    split.addLayout(results, 1)
    editor(section(results, None, 1), ui.label, ui.MapJson)
    editor(section(results, None, 1), ui.label_2, ui.AesCode)
    primary(ui.GetCustomInfo)

    editors = (
        (ui.tab_3, (ui.MapRuleV1, ui.MapRuleV2, ui.TextForMap, ui.MapForText),
         ui.label_6, ui.InputText, ui.FormatJsonForInputMap,
         ui.label_7, ui.ShowText, ui.FindMapKey, ui.MapSearchCount, ui.FormatJsonForShowMap),
        (ui.MushTab, (ui.MushEncode, ui.MushDecode, ui.MushRiskControl),
         ui.mushInputLabel, ui.MushInput, ui.MushFormatInputJson,
         ui.mushOutputLabel, ui.MushOutput, ui.FindMush, ui.MushSearchCount, ui.MushFormatJson),
        (ui.tab_2, (ui.aesEncode, ui.aesDecode),
         ui.label_4, ui.ToAesText, ui.FormatJsonForAesEncode,
         ui.label_5, ui.ForAesText, ui.FindAesKey, ui.AesSearchCount, ui.FormatJsonForAesDecode),
    )
    ui.label_6.setText('原始 JSON')
    ui.label_7.setText('映射结果')
    ui.label_4.setText('输入内容')
    ui.label_5.setText('处理结果')
    ui.mushInputLabel.setText('MUSH 输入')
    ui.mushOutputLabel.setText('解析结果')
    for tab, actions, left, input_edit, format_input, right, output_edit, search, count, format_output in editors:
        layout = reset_layout(tab.layout())
        layout.setDirection(QBoxLayout.TopToBottom)
        row(section(layout, '转换方式', kind='actionBar'), *actions)
        split = box(horizontal=True, spacing=12)
        layout.addLayout(split, 1)
        source = section(split, None, 1, kind='surface')
        input_toolbar = box(horizontal=True)
        input_toolbar.addWidget(left, 1)
        input_toolbar.addWidget(format_input)
        source.addLayout(input_toolbar)
        # Match both panes' editor baselines, including the output search row.
        source.addSpacing(search.sizeHint().height())
        editor(source, None, input_edit, minimum=180)
        output = section(split, None, 1, kind='surface')
        output_toolbar = box(horizontal=True)
        output_toolbar.addWidget(right, 1)
        output_toolbar.addWidget(format_output)
        output.addLayout(output_toolbar)
        editor(output, None, output_edit, search, count, minimum=180)


def arrange_utilities(page):
    ui = page.ui_components
    ui.tabWidget_10.setTabPosition(QTabWidget.North)
    for tab, caption, text, create, open_folder, clear in (
        (ui.tab_5, '国内目录', ui.CreateDirText, ui.CreateDir, ui.OpenKeepApkDir, ui.CreateClear),
        (ui.tab, '海外目录', ui.CreateDirTextOva, ui.CreateDirOva, ui.OpenKeepApkDirOva, ui.CreateClearOva),
    ):
        layout = reset_layout(tab.layout())
        form = section(layout, caption, 1, kind='surface')
        actions = box(horizontal=True)
        form.addLayout(actions)
        actions.addWidget(create)
        actions.addWidget(open_folder)
        actions.addStretch(1)
        actions.addWidget(clear)
        editor(form, None, text, minimum=190)
        primary(create)

    layout = reset_layout(ui.tab_6.layout())
    split = box(horizontal=True, spacing=12)
    layout.addLayout(split, 1)
    editor(section(split, None, 1, kind='surface'), ui.label_21, ui.AText, minimum=200)
    editor(section(split, None, 1, kind='surface'), ui.label_23, ui.BText, minimum=200)
    row(section(layout, None, kind='actionBar'), ui.CompareText, ui.ClearText)
    primary(ui.CompareText)

    layout = reset_layout(ui.notificationConfigEncodingTab.layout())
    row(section(layout, None, kind='actionBar'), ui.ProcessNotificationConfig, ui.ClearNotificationConfig)
    primary(ui.ProcessNotificationConfig)
    for name, prefix in (('olNotifyB64Config', 'OlNotifyB64Config'),
                         ('olNotifyVideoCfg', 'OlNotifyVideoCfg'), ('olNotifyWebCfg', 'OlNotifyWebCfg')):
        split = box(horizontal=True, spacing=12)
        layout.addLayout(split, 1)
        for role in ('Input', 'Output'):
            editor(section(split, None, 1), getattr(ui, name + role + 'Label'),
                   getattr(ui, prefix + role), minimum=58)


def arrange_login(window):
    restyle(window)
    outer = reset_layout(window.layout())
    outer.setContentsMargins(14, 14, 14, 14)
    window.setWindowTitle(f'{APP_NAME} · 登录')
    layout = box(horizontal=True, spacing=12)
    outer.addLayout(layout, 1)

    intro = section(layout, None, kind='loginIntro')
    intro.setContentsMargins(20, 18, 20, 18)
    intro.addStretch(1)
    intro.addWidget(MascotIllustration(262, 153), 0, Qt.AlignHCenter)
    intro.addWidget(label(APP_NAME, 'heroText', size=15, bold=True), 0, Qt.AlignHCenter)
    intro.addStretch(1)

    form = section(layout, None, 1, kind='surface')
    form.setContentsMargins(20, 16, 20, 16)
    form.addStretch(1)
    form.addWidget(label('工作台登录', size=17, bold=True))
    window.label_3.setText('使用老中台账号登录')
    window.label_3.setProperty('look', 'muted')
    window.label_3.setAlignment(Qt.AlignLeft)
    form.addWidget(window.label_3)
    form.addSpacing(6)
    field(form, window.label, window.UserName)
    window.label_2.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    form.addWidget(window.label_2)
    row(form, window.PassWord, window.EyeButton)
    form.addWidget(window.RememberCheckBox)
    window.LoginPush.setText('登录')
    form.addWidget(window.LoginPush)
    form.addStretch(1)
    primary(window.LoginPush)
    window.resize(670, 355)


def arrange_online(page):
    ui = page.ui_components
    tabs = ui.tabWidget_2
    tabs.tabBar().moveTab(tabs.indexOf(ui.tab_4), 0)
    tabs.setTabText(0, '广告配置')
    tabs.setTabText(tabs.indexOf(ui.tab_19), '单项目参数')
    tabs.setCurrentIndex(0)

    split = workspace_pair(ui.tab_4)
    query = box(spacing=10)
    split.addLayout(query, 1)
    filters = section(query, None, kind='actionBar')
    field(filters, ui.label_4, ui.SelectPrid)
    field(filters, ui.label_5, ui.SelectChan)
    row(filters, ui.SelectAd, ui.ClearAdText)
    group = section(query, None, 1, kind='surface')
    ui.label_8.setText('全部分组')
    editor(group, ui.label_8, ui.AllGroupText, minimum=85)
    split.addWidget(ui.tabWidget_4, 3)
    primary(ui.SelectAd)
    for result, pairs in (
        (ui.tab_11, ((ui.label_11, ui.SplashCfgText), (ui.label_12, ui.MsgCfgText),
                     (ui.label_10, ui.PlaqueCfgText), (ui.label_13, ui.VideoCfgText))),
        (ui.tab_12, ((ui.label_15, ui.SplashSourceText), (ui.label_16, ui.MsgSourceText),
                     (ui.label_17, ui.PlaqueSourceText), (ui.label_14, ui.VideoSourceText))),
    ):
        result_layout = reset_layout(result.layout())
        grid = box(spacing=12)
        result_layout.addLayout(grid, 1)
        for (caption, _), name in zip(pairs, ('开屏', '信息流', '插屏', '视频')):
            caption.setText(name)
        for start in (0, 2):
            line = box(horizontal=True, spacing=12)
            grid.addLayout(line, 1)
            for caption, text in pairs[start:start + 2]:
                editor(section(line, None, 1), caption, text, minimum=78)

    layout = reset_layout(ui.tab_19.layout())
    filters = section(layout, None, kind='actionBar')
    row(filters, ui.label_26, ui.OneselfPid, ui.label_25, ui.Oneselfchan,
        ui.OneselfSelect, ui.OneselfClear)
    editor(section(layout, None, 1, kind='surface'), ui.label_27, ui.OneselfOnlineCfg, minimum=210)
    primary(ui.OneselfSelect)

    controls = page.mp_global_controls
    if controls:
        tab = controls['tab']
        tabs.setTabText(tabs.indexOf(tab), '多平台全局查询')
        result_scroll = tab.layout().itemAt(2).widget()
        # The original first row provides the two captions for the query form.
        toolbar = tab.layout().itemAt(0).layout()
        pid_caption, channel_caption = (toolbar.itemAt(i).widget() for i in (0, 2))
        result_caption = tab.layout().itemAt(1).widget()
        layout = reset_layout(tab.layout())
        query = section(layout, None, kind='actionBar')
        row(query, pid_caption, controls['pid'], channel_caption, controls['channel'],
            controls['select_button'], controls['clear_button'])
        result = section(layout, None, 1, kind='surface')
        result.addWidget(result_caption)
        result.addWidget(result_scroll, 1)
        primary(controls['select_button'])


def countdown(layout, clock, add, delete):
    clock.setMinimumSize(104, 34)
    clock.setSegmentStyle(clock.Flat)
    clock.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
    for action in (add, delete):
        action.setMinimumSize(0, 0)
    clock_row = box(horizontal=True)
    clock_row.addWidget(label('剩余时间', 'muted'))
    clock_row.addWidget(clock)
    clock_row.addStretch(1)
    clock_row.addWidget(add)
    clock_row.addWidget(delete)
    layout.addLayout(clock_row)
    primary(add)


def arrange_temporary(page):
    ui = page.ui_components
    root = reset_layout(page.layout())
    root.addWidget(ui.tabWidget_8, 1)
    ui.tabWidget_8.tabBar().hide()
    layout = reset_layout(ui.tab_3.layout())
    header = section(layout, None, kind='actionBar')
    row(header, ui.label_29, ui.TestApiPid)
    header_footer = box(horizontal=True)
    header.addLayout(header_footer)
    ui.LoginButton.setMinimumHeight(0)
    ui.label_28.setText('配置按设置中的时长生效，倒计时结束后自动删除。可提前删除，程序异常退出后需手动清理。')
    ui.label_28.setProperty('look', 'muted')
    ui.label_28.setAlignment(Qt.AlignLeft)
    ui.label_28.setWordWrap(True)
    header_footer.addWidget(ui.label_28, 1)
    header_footer.addWidget(ui.LoginButton)
    layout.addWidget(ui.tabWidget_7, 1)
    for tab, name in ((ui.tab_21, 'V2 锁屏'), (ui.tab_23, 'D 模式'), (ui.tab_22, '自定义参数')):
        ui.tabWidget_7.setTabText(ui.tabWidget_7.indexOf(tab), name)

    v2 = reset_layout(ui.tab_21.layout())
    countdown(section(v2, None, kind='actionBar'), ui.V2Time, ui.V2Add, ui.V2Del)
    controls = box(horizontal=True, spacing=8)
    v2.addLayout(controls)
    ui.V2HomeAuto222.setText('Home 弹窗自动点击间隔')
    timing = section(controls, '触发时间', 1, kind='surface')
    for caption, value in ((ui.label_34, ui.V2FirstLock), (ui.label_35, ui.V2Nqdt),
                           (ui.label_36, ui.V2Tafd), (ui.label_37, ui.V2UnLockInterval),
                           (ui.label_38, ui.V2HomeInterval), (ui.V2HomeAuto222, ui.V2HomeAuto),
                           (ui.label_41, ui.V2TaIt), (ui.label_42, ui.V2TaAdIt)):
        caption.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        caption.setWordWrap(True)
        row(timing, caption, value)
    switches = section(controls, '场景开关', 1, kind='surface')
    timing.setContentsMargins(6, 8, 6, 8)
    switches.setContentsMargins(6, 8, 6, 8)
    switches.addWidget(ui.V2LockSwitch)
    for group in ((ui.V2UnlockSwitch, ui.V2Ulfas),
                  (ui.V2HomeSwitch, ui.V2Hfas), (ui.V2DianliangSwitch, ui.V2Batfas),
                  (ui.V2ChongdianSwitch, ui.V2Powerfas), (ui.V2WifiSwitch, ui.V2Wffas),
                  (ui.V2TaSw, ui.V2Tafas)):
        row(switches, *group)
    switches.addStretch(1)
    v2.addStretch(1)

    dmo = reset_layout(ui.tab_23.layout())
    fields = box(horizontal=True, spacing=12)
    dmo.addLayout(fields)
    field(section(fields, None, 1), ui.label_58, ui.DmoRate)
    field(section(fields, None, 1), ui.label_57, ui.DmoAtTime)
    countdown(section(dmo, None, kind='actionBar'), ui.DmoTime, ui.DmoAdd, ui.DmoDel)
    dmo.addStretch(1)

    custom = reset_layout(ui.tab_22.layout())
    countdown(section(custom, None, kind='actionBar'), ui.CustomTime, ui.CustomAdd, ui.CustomDel)
    split = box(horizontal=True, spacing=12)
    custom.addLayout(split, 1)
    attribution = query_column(split, '归因参数', 1)
    attribution.addWidget(ui.label)
    row(attribution, ui.solar, ui.appsflyer, ui.adjust)
    attribution.addWidget(ui.CustomGuiyinKey)
    attribution.addWidget(ui.CustomGetGuiyinKey)
    attribution.addStretch(1)
    form = section(split, None, 2)
    editor(form, ui.label_60, ui.CustomParams, ui.CustomProject, ui.FindCountry, minimum=155)


def restyle(widget):
    # Clear Designer and controller visual overrides so both themes use the same palette.
    for control in widget.findChildren(QWidget):
        if control.styleSheet():
            control.setStyleSheet('')
        if isinstance(control, QPushButton):
            control.setCursor(Qt.PointingHandCursor)
        if isinstance(control, QTabWidget):
            control.setUsesScrollButtons(True)


def prepare_page(index, page):
    rearrange = (arrange_devices, arrange_online, arrange_temporary, arrange_build,
                 arrange_parsing, arrange_formal, arrange_utilities, arrange_settings)
    restyle(page)
    return rearrange[index](page)

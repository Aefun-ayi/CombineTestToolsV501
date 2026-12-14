"""Workspace navigation and module directory."""

from typing import NamedTuple

import qtawesome as qta
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QSizePolicy,
    QLabel, QPushButton, QScrollArea, QStackedWidget, QVBoxLayout, QWidget,
)

from ToolboxIllustration import MascotIllustration, MascotMark
from AppIdentity import APP_NAME, APP_VERSION
from ToolboxTheme import theme_color


class Module(NamedTuple):
    name: str
    category: int
    icon: str
    description: str
    action: str


# Keys match the controller routes in CombineTestToolsMain.
MODULES = {
    0: Module('安卓设备控制', 1, 'mdi.cellphone',
              '连接真机，在一处完成装包、应用管理、投屏和取证。', '打开工作台'),
    1: Module('在线配置查询', 2, 'fa5s.search',
              '查询广告位、广告源及线上参数，按归因和地区验证配置。', '查询配置'),
    2: Module('新增测试配置', 2, 'fa5s.sliders-h',
              '管理 V2 锁屏、D 模式和自定义参数，支持定时清理。', '配置测试'),
    3: Module('Jenkins 相关', 3, 'fa5s.box',
              '按母包编号提取模块版本信息，核对新旧中台的 AAR 版本。', '查询模块版本'),
    4: Module('加密解密配置', 4, 'fa5s.key',
              '生成 Firebase 配置，转换配置映射，处理 MUSH 与 AES。', '解析配置'),
    5: Module('正式配置验收', 2, 'fa5s.shield-alt',
              '按项目 ID 获取正式参数，搜索关键字段并逐项核对。', '查看正式配置'),
    6: Module('其他工具', 4, 'fa5s.wrench',
              '创建测试目录、比对文本，或对通知 JSON 进行编码。', '打开工具'),
    7: Module('设置', 4, 'fa5s.cog',
              '设置录屏、日志和 APK 的保存位置，调整测试配置时长。', '修改设置'),
}


def label(text='', look='', size=None, bold=False, wrap=False):
    widget = QLabel(text)
    widget.setTextFormat(Qt.PlainText)
    widget.setProperty('look', look)
    widget.setWordWrap(wrap)
    if size or bold:
        font = QFont(widget.font())
        if size:
            font.setPointSize(size)
        font.setBold(bold)
        widget.setFont(font)
    return widget


def button(text, activate=None, look='', icon=None):
    widget = QPushButton(text)
    widget.setProperty('look', look)
    widget.setCursor(Qt.PointingHandCursor)
    if icon:
        widget.setProperty('symbolName', icon)
    if activate:
        widget.clicked.connect(activate)
    return widget


def frame(name):
    widget = QFrame()
    widget.setObjectName(name)
    return widget


def box(widget=None, horizontal=False, margin=0, spacing=8):
    layout_type = QHBoxLayout if horizontal else QVBoxLayout
    layout = layout_type(widget) if widget is not None else layout_type()
    layout.setContentsMargins(margin, margin, margin, margin)
    layout.setSpacing(spacing)
    return layout


def symbol(icon, size=42):
    widget = label(look='icon')
    widget.setFixedSize(size, size)
    widget.setAlignment(Qt.AlignCenter)
    widget.setProperty('symbolName', icon)
    return widget


class ToolboxShell(QWidget):
    open_module = pyqtSignal(int, int)

    def __init__(self):
        super().__init__()
        self.theme = 'light'
        self.setObjectName('workspace')
        root = box(self, spacing=0)
        root.addWidget(self._build_masthead())
        root.addWidget(self._build_navigation())
        self.surfaces = QStackedWidget()
        root.addWidget(self.surfaces, 1)
        self.surfaces.addWidget(self._build_home())
        self.surfaces.addWidget(self._build_workbench())
        self.show_home()

    def _route(self, index, tab=-1):
        return lambda: self.open_module.emit(index, tab)

    def _build_masthead(self):
        masthead = frame('masthead')
        row = box(masthead, horizontal=True, spacing=10)
        row.setContentsMargins(24, 10, 24, 10)
        row.addWidget(MascotMark(35))
        row.addWidget(label(APP_NAME, 'wordmark', size=15, bold=True))
        row.addStretch(1)
        row.addWidget(label(f'v{APP_VERSION}', 'version'))
        self.theme_toggle = button('深色模式', look='themeSwitch', icon='fa5s.moon')
        self.theme_toggle.setToolTip('切换界面主题')
        row.addWidget(self.theme_toggle)
        return masthead

    def _build_navigation(self):
        navigation = frame('navigation')
        row = box(navigation, horizontal=True, spacing=3)
        row.setContentsMargins(23, 0, 23, 0)
        self.nav_group = QButtonGroup(self)
        home = button('总览', self.show_home, 'navigation')
        home.setCheckable(True)
        self.nav_group.addButton(home, -2)
        row.addWidget(home)
        routes = ((0, '安卓设备'), (1, '在线查询'), (2, '测试配置'), (3, 'Jenkins'),
                  (4, '配置解析'), (5, '正式验收'), (6, '其他工具'), (7, '设置'))
        for index, title in routes:
            entry = button(title, self._route(index), 'navigation')
            entry.setToolTip(MODULES[index].name)
            entry.setCheckable(True)
            self.nav_group.addButton(entry, index)
            row.addWidget(entry)
        row.addStretch(1)
        return navigation

    def _build_home(self):
        self.home_scroll = QScrollArea()
        self.home_scroll.setObjectName('homeScroll')
        self.home_scroll.setWidgetResizable(True)
        body = QWidget()
        body.setObjectName('homeBody')
        self.home_scroll.setWidget(body)
        layout = box(body, margin=24, spacing=16)
        layout.addWidget(self._build_hero())

        layout.addWidget(label('工具目录', size=14, bold=True))
        grid = QGridLayout()
        grid.setSpacing(12)
        for position, index in enumerate(MODULES):
            grid.addWidget(self._module_entry(index, MODULES[index]), position // 4, position % 4)
        for column in range(4):
            grid.setColumnStretch(column, 1)
        layout.addLayout(grid)
        layout.addStretch(1)
        return self.home_scroll

    def _build_hero(self):
        hero = frame('hero')
        composition = box(hero, horizontal=True, spacing=16)
        composition.setContentsMargins(29, 12, 22, 12)
        summary = box(spacing=8)
        summary.addWidget(label('真机测试工作站', 'heroText', size=28, bold=True))
        summary.addWidget(label('连接安卓设备，开始装包、投屏与日志采集。', 'heroMuted', wrap=True))
        summary.addSpacing(8)
        connection = box(horizontal=True)
        self.device_count = label('正在读取设备…', 'deviceBadge')
        self.device_name = label(look='heroMuted', wrap=True)
        self.device_name.hide()
        self.device_count.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        connection.addWidget(self.device_count)
        connection.addWidget(self.device_name, 1)
        connection.addStretch(1)
        summary.addLayout(connection)
        summary.addWidget(button('打开安卓设备工作台  →', self._route(0), 'hero'), 0, Qt.AlignLeft)
        composition.addLayout(summary, 1)
        composition.addWidget(MascotIllustration(386, 216))
        return hero

    def _module_entry(self, index, module):
        entry = frame('moduleEntry')
        tile = box(entry, margin=12, spacing=7)
        top = box(horizontal=True, spacing=8)
        icon = symbol(module.icon, 34)
        if module.category in (1, 3):
            icon.setProperty('look', 'warmIcon')
        top.addWidget(icon)
        top.addWidget(label(module.name, bold=True, wrap=True), 1)
        tile.addLayout(top)
        description = label(module.description, 'muted', wrap=True)
        description.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        tile.addWidget(description, 1)
        action = button(f'{module.action}  →', self._route(index), 'link')
        action.setAccessibleName(module.name + '：' + module.action)
        tile.addWidget(action, 0, Qt.AlignLeft)
        return entry

    def _build_workbench(self):
        self.workbench = QWidget()
        root = box(self.workbench, spacing=10)
        root.setContentsMargins(24, 14, 24, 16)
        heading = frame('toolHeading')
        row = box(heading, horizontal=True, spacing=12)
        row.setContentsMargins(13, 10, 13, 10)
        self.page_icon = symbol(MODULES[0].icon, 36)
        row.addWidget(self.page_icon)
        self.page_title = label(size=15, bold=True)
        row.addWidget(self.page_title)
        self.page_description = label(look='muted', wrap=True)
        row.addWidget(self.page_description, 1)
        root.addWidget(heading)
        self.stacked = QStackedWidget()
        root.addWidget(self.stacked, 1)
        self.loading = frame('panel')
        status = box(self.loading, margin=20)
        self.status_label = label(look='muted', wrap=True)
        self.retry = button('重新加载', look='link')
        self.retry.clicked.connect(self._retry_current)
        status.addWidget(self.status_label)
        status.addWidget(self.retry, 0, Qt.AlignLeft)
        status.addStretch(1)
        self.stacked.addWidget(self.loading)
        return self.workbench

    def update_theme(self, mode):
        self.theme = mode
        self.theme_toggle.setText('浅色模式' if mode == 'dark' else '深色模式')
        self.theme_toggle.setProperty('symbolName', 'fa5s.sun' if mode == 'dark' else 'fa5s.moon')
        self._update_icons(self)

    def _update_icon(self, widget):
        icon_name = widget.property('symbolName')
        if icon_name:
            role = 'warm_ink' if widget.property('look') == 'warmIcon' else 'accent'
            icon = qta.icon(icon_name, color=theme_color(role, self.theme))
            if isinstance(widget, QLabel):
                widget.setPixmap(icon.pixmap(17, 17))
            else:
                widget.setIcon(icon)

    def _update_icons(self, parent):
        for widget in parent.findChildren(QWidget):
            self._update_icon(widget)

    def _retry_current(self):
        self.open_module.emit(self.nav_group.checkedId(), -1)

    def show_home(self):
        self.surfaces.setCurrentWidget(self.home_scroll)
        self.home_scroll.verticalScrollBar().setValue(0)
        self.nav_group.button(-2).setChecked(True)

    def show_module(self, index):
        module = MODULES[index]
        self.page_icon.setProperty('symbolName', module.icon)
        self._update_icon(self.page_icon)
        self.page_title.setText(module.name)
        self.page_description.setText(module.description)
        self.nav_group.button(index).setChecked(True)
        self.surfaces.setCurrentWidget(self.workbench)

    def set_devices(self, available, count=0, name=''):
        self.device_count.setText(f'已连接 {count} 台设备' if available and count else
                                  '未连接设备' if available else '设备列表不可用')
        self.device_name.setText(f'当前设备 · {name}' if name else '')
        self.device_name.setVisible(bool(name))

    def add_page(self, page, *, header=None):
        panel = QWidget()
        layout = box(panel, spacing=10)
        if header is not None:
            layout.addWidget(header)
        scroll = QScrollArea()
        scroll.setObjectName('toolScroll')
        scroll.setWidgetResizable(True)
        scroll.setWidget(page)
        layout.addWidget(scroll, 1)
        self.stacked.addWidget(panel)
        self._update_icons(panel)
        return panel

    def show_status(self, error=False):
        self.status_label.setText('页面加载失败，请检查安装资源与配置后重试。详细错误已记录到启动日志。'
                                  if error else '正在加载工具…')
        self.retry.setVisible(error)
        self.stacked.setCurrentWidget(self.loading)

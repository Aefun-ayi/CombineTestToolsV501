"""Native PyQt5 gallery and navigation for the QA toolbox."""

import base64
from typing import NamedTuple

import qtawesome as qta
from PyQt5.QtCore import QRect, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QPainter, QPixmap
from PyQt5.QtWidgets import (
    QButtonGroup, QFrame, QGraphicsDropShadowEffect, QGridLayout, QHBoxLayout,
    QLabel, QPushButton, QScrollArea, QSizePolicy, QStackedWidget, QVBoxLayout, QWidget,
)

from AppIcon import app_icon
from AppIdentity import APP_NAME, APP_VERSION
from ToolboxMascot import MASCOT_JPEG
from ToolboxTheme import NAVY, theme_color


class Module(NamedTuple):
    name: str
    category: int
    icon: str
    tint: str
    badge: str
    description: str
    tags: str
    action: str


# Keys match the controller routes in CombineTestToolsMain.
MODULES = {
    0: Module('安卓设备控制', 1, 'mdi.cellphone', 'tape', 'ADB · scrcpy',
              '连接真机，在一处完成装包、应用管理、投屏和取证。', 'APK 安装　投屏　录屏日志', '打开工作台'),
    1: Module('在线配置查询', 2, 'fa5s.search', 'blue', '项目配置',
              '查询广告位、广告源及线上参数，按归因和地区验证配置。', '广告配置　多平台查询', '查询配置'),
    2: Module('新增测试配置', 2, 'fa5s.sliders-h', 'tape', '临时配置',
              '管理 V2 锁屏、D 模式和自定义参数，支持定时清理。', 'V2 锁屏　D 模式　自定义参数', '配置测试'),
    3: Module('Jenkins 相关', 3, 'fa5s.box', 'pink', '构建产物',
              '按母包编号提取模块版本信息，核对新旧中台的 AAR 版本。', '母包编号　AAR 版本', '查询模块版本'),
    5: Module('正式配置验收', 2, 'fa5s.shield-alt', 'blue', '正式配置',
              '按项目 ID 获取正式参数，搜索关键字段并逐项核对。', '项目查询　关键词高亮', '查看正式配置'),
    4: Module('加密解密配置', 4, 'fa5s.key', 'tape', '配置解析',
              '生成 Firebase 配置，转换配置映射，处理 MUSH 与 AES。', 'Firebase　字段映射　MUSH　AES', '解析配置'),
    6: Module('其他工具', 4, 'fa5s.wrench', 'pink', '本地工具',
              '创建测试目录、比对文本，或对通知 JSON 进行编码。', '目录创建　文本比对　Base64', '打开工具'),
    7: Module('设置', 4, 'fa5s.cog', '', '个人偏好',
              '设置录屏、日志和 APK 的保存位置，调整测试配置时长。', '文件路径　定时清理', '修改设置'),
}
CATEGORIES = ('全部', '真机调试', '配置与验收', '构建与产物', '实用工具')
BRAND_ICON = 'mdi.cat'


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


def frame(name, tint='', shadow=False):
    widget = QFrame()
    widget.setObjectName(name)
    widget.setProperty('tint', tint)
    if shadow:
        effect = QGraphicsDropShadowEffect(widget)
        effect.setBlurRadius(17)
        effect.setOffset(0, 4)
        effect.setColor(QColor(38, 60, 96, 35))
        widget.setGraphicsEffect(effect)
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


class Polaroid(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName('polaroid')
        self.setAccessibleName('测试搭档 · 小花')
        self.image = QPixmap()
        self.image.loadFromData(base64.b64decode(MASCOT_JPEG), 'JPEG')
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(236)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        painter.translate(self.width() / 2, self.height() / 2)
        painter.rotate(1.9)
        height = min(self.height() - 29, int((self.width() - 33) * 0.77) + 60)
        width = min(self.width() - 28, int((height - 53) * 1.35) + 20)
        x, y = -width // 2, -height // 2
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor('#dfe8f4'))
        painter.drawRoundedRect(x + 2, y + 6, width, height, 16, 16)
        painter.setBrush(QColor('#ffffff'))
        painter.setPen(QColor('#dbe5f2'))
        painter.drawRoundedRect(x, y, width, height, 16, 16)
        if not self.image.isNull():
            image_height = height - 55
            image_width = width - 20
            image = self.image.scaled(image_width, image_height, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            sx, sy = (image.width() - image_width) // 2, (image.height() - image_height) // 2
            painter.drawPixmap(x + 10, y + 10, image, sx, sy, image_width, image_height)
        font = painter.font()
        font.setPointSize(10)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(NAVY))
        painter.drawText(x + 13, y + height - 24, '测试搭档 · 小花')
        font.setPointSize(8)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QColor('#596e8d'))
        painter.drawText(x + 13, y + height - 10, '安卓设备测试')
        stamp = QRect(x + width - 63, y + height - 33, 51, 19)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor('#e6f3ed'))
        painter.drawRoundedRect(stamp, 8, 8)
        painter.setPen(QColor('#2b624e'))
        painter.drawText(stamp, Qt.AlignCenter, '待命中')
        for tx, angle, color in ((x + 17, -10, '#efcfd4'), (x + width - 71, 8, '#d8e5f6')):
            painter.save()
            painter.translate(tx, y - 5)
            painter.rotate(angle)
            painter.setBrush(QColor(color))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(0, 0, 52, 13, 3, 3)
            painter.restore()


class ToolboxShell(QWidget):
    open_module = pyqtSignal(int, int)

    def __init__(self):
        super().__init__()
        root = box(self, margin=16, spacing=12)
        root.addWidget(self._build_top_bar())
        self.surfaces = QStackedWidget()
        root.addWidget(self.surfaces, 1)
        self.surfaces.addWidget(self._build_home())
        self.surfaces.addWidget(self._build_workbench())
        self.filter_group.button(0).setChecked(True)
        self._filter(0)
        self.show_home()

    def _build_top_bar(self):
        bar = frame('topBar', shadow=True)
        row = box(bar, horizontal=True, margin=8)
        brand = label()
        brand.setFixedSize(36, 36)
        brand.setAlignment(Qt.AlignCenter)
        brand.setPixmap(app_icon().pixmap(34, 34))
        row.addWidget(brand)
        row.addWidget(button(f'{APP_NAME}  v{APP_VERSION}', self.show_home, 'brand'))
        row.addStretch(1)
        self.top_links = {}
        destinations = [(-1, '首页', self.show_home), (-2, '功能画廊', self.show_gallery)]
        destinations.extend((index, name, self._route(index)) for index, name in (
            (0, '安卓设备'), (1, '在线配置'), (3, '构建产物'),
            (5, '正式验收'), (7, '设置'),
        ))
        self.top_group = QButtonGroup(self)
        for index, name, activate in destinations:
            item = button(name, activate, 'nav')
            item.setCheckable(True)
            self.top_group.addButton(item)
            self.top_links[index] = item
            row.addWidget(item)
        self.theme_toggle = button('切换暗色', look='nav')
        self.theme_toggle.setToolTip('切换界面主题')
        row.addWidget(self.theme_toggle)
        return bar

    def update_theme(self, mode):
        self.theme = mode
        self.theme_toggle.setText('切换亮色' if mode == 'dark' else '切换暗色')
        for widget in self.findChildren(QWidget):
            if widget.property('symbolName'):
                self._update_icon(widget)

    def _update_icon(self, widget):
        icon = qta.icon(widget.property('symbolName'), color=theme_color('text', self.theme))
        if isinstance(widget, QLabel):
            widget.setPixmap(icon.pixmap(widget.width() // 2, widget.height() // 2))
        else:
            widget.setIcon(icon)

    def _route(self, index, tab=-1):
        return lambda: self.open_module.emit(index, tab)

    def _build_home(self):
        self.home_scroll = QScrollArea()
        self.home_scroll.setObjectName('homeScroll')
        self.home_scroll.setWidgetResizable(True)
        self.home_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.home_body = QWidget()
        self.home_body.setObjectName('homeBody')
        self.home_scroll.setWidget(self.home_body)
        layout = box(self.home_body, margin=12, spacing=18)
        hero = QHBoxLayout()
        hero.setSpacing(15)
        hero.addWidget(self._build_intro(), 11)
        hero.addWidget(Polaroid(), 10)
        hero.addWidget(self._build_archive(), 10)
        layout.addLayout(hero)
        divider = frame('divider')
        divider.setFixedHeight(2)
        layout.addWidget(divider)
        self.gallery = QWidget()
        layout.addWidget(self.gallery)
        gallery = box(self.gallery, spacing=12)
        toolbar = box(horizontal=True, spacing=6)
        toolbar.addWidget(label('功能画廊', size=20, bold=True))
        toolbar.addWidget(label(f'{len(MODULES)} 个模块', 'badge', 9))
        toolbar.addStretch(1)
        self.filter_group = QButtonGroup(self)
        for index, name in enumerate(CATEGORIES):
            count = sum(index in (0, module.category) for module in MODULES.values())
            control = button(f'{name}  {count}', look='filter')
            control.setCheckable(True)
            self.filter_group.addButton(control, index)
            toolbar.addWidget(control)
        self.filter_group.buttonClicked[int].connect(self._filter)
        gallery.addLayout(toolbar)
        self.grid = QGridLayout()
        self.grid.setContentsMargins(0, 0, 0, 6)
        self.grid.setSpacing(12)
        gallery.addLayout(self.grid)
        self.cards = {index: self._build_module_card(index, module) for index, module in MODULES.items()}
        layout.addStretch(1)
        return self.home_scroll

    def _build_intro(self):
        widget = QWidget()
        layout = box(widget, spacing=8)
        layout.addStretch(1)
        layout.addWidget(label('ANDROID QA  ·  测试工作台', 'badge', 9, True), 0, Qt.AlignLeft)
        layout.addWidget(label('把安卓测试\n收进一个工具箱', size=27, bold=True))
        layout.addWidget(label('从装包、投屏到录屏取证，从查询广告到核对正式配置。常用测试工具，都在同一个工作台。', 'muted', wrap=True))
        layout.addWidget(label('连接设备   →   安装验证   →   留存日志', 'muted', 9, wrap=True))
        actions = box(horizontal=True, spacing=6)
        actions.addWidget(button('打开设备工作台 →', self._route(0), 'hero'))
        actions.addWidget(button('浏览功能', self.show_gallery))
        actions.addStretch(1)
        layout.addLayout(actions)
        layout.addStretch(1)
        return widget

    def _build_archive(self):
        widget = frame('card', shadow=True)
        layout = box(widget, margin=14, spacing=8)
        heading = box(horizontal=True)
        heading.addWidget(label('设备状态卡', size=15, bold=True))
        heading.addStretch(1)
        heading.addWidget(label('ADB', 'badge', 9, True))
        layout.addLayout(heading)
        self.device_count = label('正在读取设备…', 'muted')
        self.device_name = label('—', wrap=True)
        for title, value in (('设备连接', self.device_count), ('目标设备', self.device_name)):
            row = box(horizontal=True)
            row.addWidget(label(title, 'muted', 9))
            row.addWidget(value, 1)
            layout.addLayout(row)
        layout.addStretch(1)
        layout.addWidget(label('常用入口', 'muted', 9, True))
        actions = box(horizontal=True, spacing=4)
        for text, index, tab in (('APK 安装', 0, 0), ('录屏与日志', 0, 2), ('查广告配置', 1, 0)):
            actions.addWidget(button(text, self._route(index, tab)))
        layout.addLayout(actions)
        actions = box(horizontal=True, spacing=4)
        actions.addWidget(button('查看设备 ↗', self._route(0)))
        actions.addWidget(button('保存位置', self._route(7, 0)))
        actions.addStretch(1)
        layout.addLayout(actions)
        return widget

    def set_devices(self, available, count=0, selected=''):
        self.device_count.setText(f'{count} 台已连接' if count else ('未连接设备' if available else '设备列表不可用'))
        self.device_name.setText(selected.partition('/')[0].strip() or '—')
        self.device_name.setToolTip(selected)

    def _build_module_card(self, index, module):
        widget = frame('card', module.tint, shadow=True)
        layout = box(widget, margin=13, spacing=7)
        header = box(horizontal=True)
        header.addWidget(symbol(module.icon))
        header.addStretch(1)
        header.addWidget(label(module.badge, 'green' if index == 0 else 'pink' if index in (2, 6) else 'badge', 9))
        layout.addLayout(header)
        layout.addWidget(label(module.name, size=14, bold=True))
        description = label(module.description, 'muted', 10, wrap=True)
        description.setMinimumHeight(42)
        layout.addWidget(description)
        tags = box(horizontal=True, spacing=3)
        for text in module.tags.split('　'):
            tag = label(text, 'tag', 8)
            tags.addWidget(tag)
        tags.addStretch(1)
        layout.addLayout(tags)
        layout.addStretch(1)
        footer = box(horizontal=True, spacing=0)
        footer.addWidget(label(CATEGORIES[module.category], 'muted', 9))
        footer.addStretch(1)
        activate = button(f'{module.action} ↗', self._route(index), 'link')
        activate.setAccessibleName(f'{module.name} · {module.action}')
        footer.addWidget(activate)
        layout.addLayout(footer)
        return widget

    def _filter(self, category):
        while self.grid.count():
            self.grid.takeAt(0).widget().hide()
        columns = 4 if self.width() >= 1120 else 2
        for col in range(4):
            self.grid.setColumnStretch(col, int(col < columns))
        indices = [i for i, module in MODULES.items() if category in (0, module.category)]
        for position, index in enumerate(indices):
            card = self.cards[index]
            self.grid.addWidget(card, position // columns, position % columns)
            card.show()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if (event.oldSize().width() < 1120) != (event.size().width() < 1120):
            self._filter(self.filter_group.checkedId())

    def _build_workbench(self):
        self.workbench = QWidget()
        self.workbench.setObjectName('workArea')
        root = box(self.workbench, horizontal=True, spacing=12)
        rail = frame('rail', shadow=True)
        rail.setFixedWidth(174)
        items = box(rail, margin=8, spacing=3)
        items.addWidget(button('返回功能画廊', self.show_gallery, 'rail', 'fa5s.arrow-left'))
        items.addSpacing(7)
        self.rail_group = QButtonGroup(self)
        for index, module in MODULES.items():
            entry = button(module.name, self._route(index), 'rail', module.icon)
            entry.setCheckable(True)
            self.rail_group.addButton(entry, index)
            items.addWidget(entry)
        items.addStretch(1)
        root.addWidget(rail)
        work = box(spacing=12)
        root.addLayout(work, 1)
        header = frame('pageHeading')
        row = box(header, horizontal=True, margin=12, spacing=12)
        self.page_icon = symbol(BRAND_ICON)
        row.addWidget(self.page_icon)
        titles = box(spacing=2)
        self.page_title = label(size=18, bold=True)
        self.page_description = label(look='muted', wrap=True)
        titles.addWidget(self.page_title)
        titles.addWidget(self.page_description)
        row.addLayout(titles, 1)
        work.addWidget(header)
        self.stacked = QStackedWidget()
        work.addWidget(self.stacked, 1)
        self.loading = frame('panel')
        status = box(self.loading, margin=16)
        self.status_label = label(look='muted', wrap=True)
        self.retry = button('重新加载', look='link')
        self.retry.clicked.connect(self._retry_current)
        status.addWidget(self.status_label)
        status.addWidget(self.retry, 0, Qt.AlignLeft)
        status.addStretch(1)
        self.stacked.addWidget(self.loading)
        return self.workbench

    def _retry_current(self):
        self.open_module.emit(self.rail_group.checkedId(), -1)

    def _select_top(self, index):
        item = self.top_links.get(index)
        if item is not None:
            item.setChecked(True)
        else:
            self.top_group.setExclusive(False)
            for link in self.top_links.values():
                link.setChecked(False)
            self.top_group.setExclusive(True)

    def show_home(self):
        self.surfaces.setCurrentWidget(self.home_scroll)
        self.home_scroll.verticalScrollBar().setValue(0)
        self._select_top(-1)

    def show_gallery(self):
        self.surfaces.setCurrentWidget(self.home_scroll)
        self.home_scroll.ensureWidgetVisible(self.gallery, 0, 0)
        self.home_scroll.verticalScrollBar().setValue(self.gallery.y() - 8)
        self._select_top(-2)

    def show_module(self, index):
        module = MODULES[index]
        self.page_icon.setProperty('symbolName', module.icon)
        self._update_icon(self.page_icon)
        self.page_title.setText(module.name)
        self.page_description.setText(module.description)
        self.rail_group.button(index).setChecked(True)
        self._select_top(index)
        self.surfaces.setCurrentWidget(self.workbench)

    def add_page(self, page, *, header=None):
        panel = frame('panel')
        layout = box(panel, margin=10)
        if header is not None:
            layout.addWidget(header)
        scroll = QScrollArea()
        scroll.setObjectName('toolScroll')
        scroll.setWidgetResizable(True)
        scroll.setWidget(page)
        scroll.viewport().setAutoFillBackground(False)
        layout.addWidget(scroll, 1)
        self.stacked.addWidget(panel)
        return panel

    def show_status(self, error=False):
        self.status_label.setText('页面加载失败，请检查安装资源与配置后重试。详细错误已记录到启动日志。' if error else '正在加载工具…')
        self.retry.setVisible(error)
        self.stacked.setCurrentWidget(self.loading)

# -*- coding: utf-8 -*-
"""Application entry point and routing for the native Qt toolbox."""

import importlib
import os
import sys
import traceback

from PyQt5.QtCore import QObject, QSettings, QThread, QTimer, pyqtSignal
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox, QTabWidget

from AppIcon import app_icon
from AppIdentity import APP_NAME, APP_STORAGE_NAME, APP_VERSION, set_windows_taskbar_identity
from ToolboxPages import prepare_page
from ToolboxShell import MODULES, ToolboxShell
from ToolboxTheme import apply_workbench_theme


PAGE_IMPORTS = {
    1: ('OnlineSelectMain', 'OnlineSelectController'),
    2: ('AddOnlineConfigMain', 'AddOnlineConfigController'),
    3: ('AboutJenkinsMain', 'AboutJenkinsController'),
    4: ('ConfigurationParsingMain', 'ConfigurationParsingController'),
    5: ('FormalConfigAcceptanceMain', 'FormalConfigAcceptanceController'),
    6: ('ExclusiveAefunMain', 'ExclusiveAefunController'),
    7: ('SettingConfigMain', 'SettingConfigController'),
}


class ModulePreloadWorker(QObject):
    module_ready = pyqtSignal(int, object)
    finished = pyqtSignal()

    def run(self):
        for index, (module_name, _) in PAGE_IMPORTS.items():
            if QThread.currentThread().isInterruptionRequested():
                break
            try:
                importlib.import_module(module_name)
                error_text = None
            except Exception:
                error_text = traceback.format_exc()
            self.module_ready.emit(index, error_text)
        self.finished.emit()


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.pages = {}
        self.page_panels = {}
        self.page_errors = set()
        self.ready_pages = {0}
        self.pending_route = None
        self.preload_thread = None
        self.preload_worker = None
        self.closing = False

        prefs = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')),
                             APP_STORAGE_NAME, 'ui.ini')
        self.ui_settings = QSettings(prefs, QSettings.IniFormat, self)
        saved_theme = self.ui_settings.value('appearance/theme', 'light')
        self.theme = 'dark' if saved_theme == 'dark' else 'light'
        apply_workbench_theme(QApplication.instance(), self.theme)
        self.setWindowTitle(f'{APP_NAME} v{APP_VERSION}')
        self.setWindowIcon(app_icon())
        self.setMinimumSize(920, 560)
        self.resize(1280, 820)
        self.shell = ToolboxShell()
        self.setCentralWidget(self.shell)
        self._update_theme_controls()
        self.shell.theme_toggle.clicked.connect(self._toggle_theme)
        self.shell.open_module.connect(self._show_page)
        self.shell.surfaces.currentChanged.connect(self._on_surface_changed)

        self.create_timer = QTimer(self)
        self.create_timer.setSingleShot(True)
        self.create_timer.timeout.connect(self._create_next_page)
        QTimer.singleShot(0, self._start_module_preload)

    def _update_theme_controls(self):
        self.shell.update_theme(self.theme)

    def _toggle_theme(self):
        self.theme = 'light' if self.theme == 'dark' else 'dark'
        apply_workbench_theme(QApplication.instance(), self.theme)
        self._update_theme_controls()
        self.ui_settings.setValue('appearance/theme', self.theme)
        self.ui_settings.sync()

    def _start_module_preload(self):
        if self.closing:
            return
        self.preload_thread = QThread(self)
        self.preload_worker = ModulePreloadWorker()
        self.preload_worker.moveToThread(self.preload_thread)
        self.preload_thread.started.connect(self.preload_worker.run)
        self.preload_worker.module_ready.connect(self._on_module_ready)
        self.preload_worker.finished.connect(self.preload_thread.quit)
        self.preload_worker.finished.connect(self.preload_worker.deleteLater)
        self.preload_thread.finished.connect(self._on_preload_thread_finished)
        self.preload_thread.finished.connect(self.preload_thread.deleteLater)
        self.preload_thread.start()
        self._schedule_page_creation()

    def _on_module_ready(self, index, error_text):
        if self.closing:
            return
        if error_text:
            self._handle_page_error(index, error_text)
        else:
            self.ready_pages.add(index)
            self._schedule_page_creation()

    def _on_preload_thread_finished(self):
        self.preload_worker = None
        self.preload_thread = None

    def _schedule_page_creation(self):
        if self.ready_pages and not self.closing and not self.create_timer.isActive():
            self.create_timer.start(0)

    def _create_next_page(self):
        if not self.ready_pages or self.closing:
            return
        requested = self.pending_route[0] if self.pending_route else None
        if requested in self.ready_pages:
            index = requested
        else:
            index = min(self.ready_pages)
        self.ready_pages.remove(index)
        if index not in self.pages:
            self._create_page(index)
        self._schedule_page_creation()

    def _create_page(self, index):
        try:
            if index == 0:
                from OperateDevicesMain import OperateDevicesController

                page = OperateDevicesController()
            else:
                module_name, class_name = PAGE_IMPORTS[index]
                page_class = getattr(importlib.import_module(module_name), class_name)
                page = page_class()
            header = prepare_page(index, page)
            self.page_panels[index] = self.shell.add_page(page, header=header)
        except Exception:
            self._handle_page_error(index, traceback.format_exc())
            return

        self.pages[index] = page
        self.page_errors.discard(index)
        if index == 0:
            page.devices_refreshed.connect(self._update_devices)
            page.ui_components.DevicesList.currentIndexChanged.connect(self._update_devices)
            self._update_devices()
        if self.pending_route and self.pending_route[0] == index:
            self._activate_page(*self.pending_route)

    def _handle_page_error(self, index, error_text):
        self.page_errors.add(index)
        try:
            write_startup_error_log(f'页面 {index} 加载失败：\n{error_text}')
        except OSError:
            print(error_text, file=sys.stderr)
        if index == 0:
            self.shell.set_devices(False)
        if self.pending_route and self.pending_route[0] == index:
            self.shell.show_status(error=True)

    def _update_devices(self):
        page = self.pages[0]
        devices = page.ui_components.DevicesList
        self.shell.set_devices(page.device_list_available, devices.count(), devices.currentText())

    def _on_surface_changed(self):
        if self.shell.surfaces.currentWidget() == self.shell.home_scroll:
            self.pending_route = None

    def _show_page(self, index, tab=-1):
        if index not in MODULES:
            return
        self.pending_route = None
        self.shell.show_module(index)
        if index in self.pages:
            self._activate_page(index, tab)
            return
        self.pending_route = (index, tab)
        self.shell.show_status()
        if index in self.page_errors:
            self.ready_pages.add(index)
        self._schedule_page_creation()

    def _activate_page(self, index, tab):
        self.pending_route = None
        self.shell.stacked.setCurrentWidget(self.page_panels[index])
        if tab >= 0:
            tabs = self.pages[index].findChild(QTabWidget)
            if tabs is not None and tab < tabs.count():
                tabs.setCurrentIndex(tab)

    def closeEvent(self, event):
        self.closing = True
        self.create_timer.stop()
        if self.preload_thread is not None and self.preload_thread.isRunning():
            self.preload_thread.requestInterruption()
            self.preload_thread.quit()
            self.preload_thread.wait()
        super().closeEvent(event)


def write_startup_error_log(error_text):
    """执行 write_startup_error_log 对应的业务逻辑。"""
    log_dir = os.path.join(
        os.environ.get('LOCALAPPDATA', os.getcwd()), APP_NAME
    )
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, 'startup_error.log')
    with open(log_path, 'a', encoding='utf-8') as file:
        file.write(error_text)
        file.write('\n\n')
    return log_path


def handle_uncaught_exception(exc_type, exc_value, exc_traceback):
    """执行 handle_uncaught_exception 对应的业务逻辑。"""
    error_text = ''.join(
        traceback.format_exception(exc_type, exc_value, exc_traceback)
    )
    write_startup_error_log(error_text)
    sys.__excepthook__(exc_type, exc_value, exc_traceback)


if __name__ == '__main__':
    sys.excepthook = handle_uncaught_exception
    try:
        set_windows_taskbar_identity()
        app = QApplication(sys.argv)
        app.setApplicationName(APP_NAME)
        app.setApplicationVersion(APP_VERSION)
        app.setWindowIcon(app_icon())
    except Exception:
        log_path = write_startup_error_log(traceback.format_exc())
        try:
            QMessageBox.critical(
                None, '启动失败', f'程序启动失败，错误日志已保存到：\n{log_path}'
            )
        except Exception:
            pass
        raise

    try:
        main_window = MainWindow()
        main_window.show()
        sys.exit(app.exec_())
    except Exception:
        log_path = write_startup_error_log(traceback.format_exc())
        try:
            QMessageBox.critical(
                None, '启动失败', f'程序启动失败，错误日志已保存到：\n{log_path}'
            )
        except Exception:
            pass
        raise

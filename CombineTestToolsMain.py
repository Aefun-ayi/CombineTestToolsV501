# -*- coding: utf-8 -*-
"""Qt 界面业务模块，负责窗口交互和业务流程控制。"""

import importlib
import os
import sys
import traceback

import ExtractSettingInfo
from PyQt5.QtCore import QObject, QThread, Qt, QTimer, pyqtSignal
from PyQt5.QtWidgets import QMainWindow, QApplication, QMessageBox
import CombineTestToolsFrame
from FindPathForTools import find_settinginfo_path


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
    """ModulePreloadWorker 的业务处理类。"""
    module_ready = pyqtSignal(int, object)
    finished = pyqtSignal()

    def run(self):
        """执行后台任务的主流程。"""
        for index, (module_name, class_name) in PAGE_IMPORTS.items():
            try:
                importlib.import_module(module_name)
                error_text = None
            except Exception:
                error_text = traceback.format_exc()
            self.module_ready.emit(index, error_text)
        self.finished.emit()


class MainWindow(QMainWindow):
    """MainWindow 的业务处理类。"""
    def __init__(self, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.ui = CombineTestToolsFrame.Ui_MainWindow()
        self.ui.setupUi(self)
        self.toolBar = self.ui.toolBar
        self.stackedWidget = self.ui.stackedWidget
        self.action_online = self.ui.action_online
        self.action_jenkins = self.ui.action_jenkins
        self.action_encode = self.ui.action_encode
        self.action_android = self.ui.action_android
        self.action_add_test_info = self.ui.action_add_test_info
        self.action_formal_config_acceptance = self.ui.action_formal_config_acceptance
        self.action_other = self.ui.action_other
        self.action_setting = self.ui.action_setting
        self.pages = {index: None for index in range(len(PAGE_IMPORTS) + 1)}
        self.page_errors = {}
        self.page_creation_in_progress = set()
        self.page_creation_attempted = set()
        self.pending_page_index = None
        self.preload_results = {}
        self.preload_thread = None
        self.preload_worker = None

        self._setup_toolbar()
        self._apply_theme()
        self._create_android_page()
        self._create_sidebar()
        self.stackedWidget.setCurrentIndex(0)
        QTimer.singleShot(0, self._start_module_preload)

    def _setup_toolbar(self):
        """执行 _setup_toolbar 对应的业务逻辑。"""
        import qtawesome as qta

        self.toolBar.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.action_online.setIcon(qta.icon('mdi.search-web', color='white'))
        self.action_jenkins.setIcon(qta.icon('fa5b.jenkins', color='white'))
        self.action_encode.setIcon(qta.icon('mdi6.translate-variant', color='white'))
        self.action_android.setIcon(qta.icon('fa5b.android', color='white'))
        self.action_add_test_info.setIcon(qta.icon('ri.add-circle-line', color='white'))
        self.action_formal_config_acceptance.setIcon(qta.icon('fa5.registered', color='white'))
        self.action_other.setIcon(qta.icon('mdi.stretch-to-page-outline', color='white'))
        self.action_setting.setIcon(qta.icon('msc.settings-gear', color='white'))
        self.setWindowIcon(qta.icon('fa5s.toolbox', color='black'))

    def _apply_theme(self):
        """执行 _apply_theme 对应的业务逻辑。"""
        from qt_material import apply_stylesheet

        color = ExtractSettingInfo.extract_settings(
            f'{find_settinginfo_path()}'
        )['checkbox_info'].info
        apply_stylesheet(QApplication.instance(), theme=f"{color['color']}.xml")

    def _create_android_page(self):
        """执行 _create_android_page 对应的业务逻辑。"""
        from OperateDevicesMain import OperateDevicesController

        self.android_devices_page = OperateDevicesController()
        self.pages[0] = self.android_devices_page
        self.stackedWidget.addWidget(self.android_devices_page)

    def _start_module_preload(self):
        """执行 _start_module_preload 对应的业务逻辑。"""
        self.preload_thread = QThread(self)
        self.preload_worker = ModulePreloadWorker()
        self.preload_worker.moveToThread(self.preload_thread)
        self.preload_thread.started.connect(self.preload_worker.run)
        self.preload_worker.module_ready.connect(self._on_module_ready)
        self.preload_worker.finished.connect(self._on_module_preload_finished)
        self.preload_worker.finished.connect(self.preload_thread.quit)
        self.preload_worker.finished.connect(self.preload_worker.deleteLater)
        self.preload_thread.finished.connect(self._on_preload_thread_finished)
        self.preload_thread.finished.connect(self.preload_thread.deleteLater)
        self.preload_thread.start()

    def _on_module_ready(self, index, error_text):
        """执行 _on_module_ready 对应的业务逻辑。"""
        self.preload_results[index] = error_text
        if error_text:
            self.page_errors[index] = error_text
            self.page_creation_attempted.add(index)
            self._finish_pending_page(index)
            return
        self._schedule_next_page_creation()

    def _on_module_preload_finished(self):
        """执行 _on_module_preload_finished 对应的业务逻辑。"""
        self._schedule_next_page_creation()

    def _on_preload_thread_finished(self):
        """执行 _on_preload_thread_finished 对应的业务逻辑。"""
        self.preload_worker = None
        self.preload_thread = None

    def _schedule_next_page_creation(self):
        """执行 _schedule_next_page_creation 对应的业务逻辑。"""
        for index in PAGE_IMPORTS:
            if (index in self.preload_results
                    and self.preload_results[index] is None
                    and self.pages[index] is None
                    and index not in self.page_creation_in_progress
                    and index not in self.page_creation_attempted):
                QTimer.singleShot(
                    0, lambda page_index=index: self._create_page(page_index)
                )
                return
    def _create_page(self, index):
        """执行 _create_page 对应的业务逻辑。"""
        if index not in PAGE_IMPORTS or self.pages[index] is not None:
            self._finish_pending_page(index)
            self._schedule_next_page_creation()
            return
        if index in self.page_creation_in_progress:
            return

        self.page_creation_in_progress.add(index)
        self.page_creation_attempted.add(index)
        module_name, class_name = PAGE_IMPORTS[index]
        try:
            module = importlib.import_module(module_name)
            page_class = getattr(module, class_name)
            page = page_class()
            self.pages[index] = page
            self.stackedWidget.addWidget(page)
            self.page_errors.pop(index, None)
        except Exception:
            error_text = self.preload_results.get(index) or traceback.format_exc()
            self.page_errors[index] = error_text
            self._write_page_error(index, error_text)
        finally:
            self.page_creation_in_progress.discard(index)

            self._finish_pending_page(index)
            self._schedule_next_page_creation()

    def _finish_pending_page(self, index):
        """执行 _finish_pending_page 对应的业务逻辑。"""
        if self.pending_page_index != index or self.pages[index] is None:
            return
        self.stackedWidget.setCurrentWidget(self.pages[index])
        self.pending_page_index = None

    def _show_page(self, index):
        """执行 _show_page 对应的业务逻辑。"""
        if index == 0:
            self.stackedWidget.setCurrentWidget(self.pages[0])
            return
        if self.pages[index] is not None:
            self.stackedWidget.setCurrentWidget(self.pages[index])
            return
        self.pending_page_index = index
        if index in self.page_creation_in_progress:
            return
        if index not in self.preload_results and self.preload_thread is not None:
            return
        if index in self.page_errors:
            self.page_creation_attempted.discard(index)
        self._create_page(index)
        if index in self.page_errors:
            QMessageBox.warning(
                self,
                '页面加载失败',
                '页面加载失败，错误已记录到启动日志。请检查配置后重试。',
            )

    def _create_sidebar(self):
        """执行 _create_sidebar 对应的业务逻辑。"""
        self.action_android.triggered.connect(lambda: self._show_page(0))
        self.action_online.triggered.connect(lambda: self._show_page(1))
        self.action_add_test_info.triggered.connect(lambda: self._show_page(2))
        self.action_jenkins.triggered.connect(lambda: self._show_page(3))
        self.action_encode.triggered.connect(lambda: self._show_page(4))
        self.action_formal_config_acceptance.triggered.connect(lambda: self._show_page(5))
        self.action_other.triggered.connect(lambda: self._show_page(6))
        self.action_setting.triggered.connect(lambda: self._show_page(7))

    def closeEvent(self, event):
        """处理窗口关闭事件并释放相关资源。"""
        if self.preload_thread is not None and self.preload_thread.isRunning():
            self.preload_thread.quit()
            self.preload_thread.wait()
        super().closeEvent(event)
    def _write_page_error(self, index, error_text):
        """执行 _write_page_error 对应的业务逻辑。"""
        write_startup_error_log(
            f'页面 {index} 加载失败：\n{error_text}'
        )


def write_startup_error_log(error_text):
    """执行 write_startup_error_log 对应的业务逻辑。"""
    log_dir = os.path.join(
        os.environ.get('LOCALAPPDATA', os.getcwd()), 'CombineTestTools'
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
        app = QApplication(sys.argv)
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

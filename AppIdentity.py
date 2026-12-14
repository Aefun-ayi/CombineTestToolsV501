"""Identity for the side-by-side Windows edition defined in installer.iss."""

import sys


APP_NAME = "NewTestTools"
# Persisted identifiers are independent of the display name.
APP_STORAGE_NAME = "NewTestTools"
APP_USER_MODEL_ID = f"Aefun.{APP_NAME}"
APP_VERSION = "5.0"
APP_REGISTRY_KEY = rf"Software\{APP_STORAGE_NAME}"


def set_windows_taskbar_identity():
    """Match the installer shortcuts before creating any windows."""
    if sys.platform == 'win32':
        from ctypes import windll, wintypes

        set_app_id = windll.shell32.SetCurrentProcessExplicitAppUserModelID
        set_app_id.argtypes = (wintypes.LPCWSTR,)
        set_app_id.restype = wintypes.LONG
        set_app_id(APP_USER_MODEL_ID)

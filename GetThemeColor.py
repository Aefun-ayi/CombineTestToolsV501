# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import importlib.util
import os


def get_primary_color_from_theme(theme_name):
    """从 qt_material 主题文件中提取主色。"""
    qt_material_spec = importlib.util.find_spec("qt_material")
    if qt_material_spec is None or not qt_material_spec.origin:
        return "#FFFF00"

    theme_dir = os.path.join(os.path.dirname(qt_material_spec.origin), "themes")
    theme_file = os.path.join(theme_dir, theme_name)

    if not os.path.exists(theme_file):
        return "#FFFF00"

    from xml.etree import ElementTree as ET

    tree = ET.parse(theme_file)
    root = tree.getroot()

    primary_color = root.find(".//color[@name='primaryColor']")
    if primary_color is not None and primary_color.text:
        return primary_color.text.strip()
    return "#FFFF00"

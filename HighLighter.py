# -*- coding: utf-8 -*-
"""组合测试工具的功能模块。"""

import re

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QSyntaxHighlighter, QTextCharFormat


class Highlighter(QSyntaxHighlighter):
    """Highlighter 的业务处理类。"""
    def __init__(self, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.keyword = ''
        self.format = QTextCharFormat()
        self.format.setBackground(QColor('yellow'))
        self.format.setForeground(QColor('black'))

    def setKeyword(self, word):
        """执行 setKeyword 对应的业务逻辑。"""
        self.keyword = word
        self.rehighlight()

    def highlightBlock(self, text):
        """执行 highlightBlock 对应的业务逻辑。"""
        if not self.keyword:
            return
        for match in re.finditer(re.escape(self.keyword), text, re.IGNORECASE):
            self.setFormat(match.start(), match.end() - match.start(), self.format)


class TextDiffHighlighter(QSyntaxHighlighter):
    """TextDiffHighlighter 的业务处理类。"""
    def __init__(self, parent=None):
        """初始化对象的运行状态和依赖项。"""
        super().__init__(parent)
        self.diff_ranges = []
        self.diff_format = QTextCharFormat()
        self.diff_format.setBackground(QColor('#ff4d4f'))
        self.diff_format.setForeground(QColor('black'))

    def setDiffRanges(self, ranges):
        """执行 setDiffRanges 对应的业务逻辑。"""
        self.diff_ranges = list(ranges or [])
        self.rehighlight()

    def clearDiffRanges(self):
        """执行 clearDiffRanges 对应的业务逻辑。"""
        self.diff_ranges = []
        self.rehighlight()

    def highlightBlock(self, text):
        """执行 highlightBlock 对应的业务逻辑。"""
        block_start = self.currentBlock().position()
        block_end = block_start + len(text)
        for start, end in self.diff_ranges:
            overlap_start = max(start, block_start)
            overlap_end = min(end, block_end)
            if overlap_start < overlap_end:
                self.setFormat(
                    overlap_start - block_start,
                    overlap_end - overlap_start,
                    self.diff_format,
                )

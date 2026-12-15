"""Shared theme artwork and app icon for the Qt workspace."""

from base64 import b64decode
from functools import lru_cache

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QImage, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import QFrame, QWidget

from ToolboxMascot import GARDEN_JPEG, RAIN_JPEG
from ToolboxTheme import current_workbench_theme


MARK_SIZE = 96
ICON_SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)


def path_from(points):
    path = QPainterPath(QPointF(*points[0]))
    for point in points[1:]:
        if len(point) == 6:
            path.cubicTo(*point)
        else:
            path.lineTo(*point)
    return path


def shape(painter, points, fill):
    path = path_from(points)
    path.closeSubpath()
    painter.fillPath(path, QColor(fill) if isinstance(fill, str) else fill)
    return path


def ellipse(painter, rect, fill):
    path = QPainterPath()
    path.addEllipse(QRectF(*rect))
    painter.fillPath(path, QColor(fill) if isinstance(fill, str) else fill)


def rounded(painter, rect, radius, fill):
    path = QPainterPath()
    path.addRoundedRect(QRectF(*rect), radius, radius)
    painter.fillPath(path, QColor(fill) if isinstance(fill, str) else fill)


def stroke(painter, points, color, width):
    pen = QPen(QColor(color), width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    painter.strokePath(path_from(points), pen)


def gradient(start, end, *colors):
    paint = QLinearGradient(*start, *end)
    for index, color in enumerate(colors):
        paint.setColorAt(index / (len(colors) - 1), QColor(color))
    return paint


def draw_mark(painter, detailed):
    # One app icon across both themes so the Windows shortcut stays recognizable.
    rounded(painter, (1, 1, 94, 94), 23, gradient((17, 3), (82, 94), '#e6edd0', '#a7bd9d', '#718d7d'))
    fur = gradient((30, 17), (79, 84), '#788e88', '#4d6360', '#374e4c')
    shape(painter, [(22, 36), (17, 24, 19, 13, 21, 10), (26, 8, 34, 23, 36, 29),
                    (42, 27, 51, 27, 59, 28), (62, 20, 69, 8, 73, 10),
                    (77, 11, 78, 26, 75, 37), (85, 47, 89, 60, 86, 70),
                    (82, 83, 66, 88, 48, 88), (31, 88, 14, 83, 11, 70),
                    (8, 58, 13, 45, 22, 36)], fur)
    shape(painter, [(19, 73), (21, 66, 35, 63, 48, 63), (64, 63, 77, 67, 81, 74),
                    (76, 83, 62, 87, 48, 87), (35, 87, 23, 83, 19, 73)], '#f1e7bd')
    for x in (33, 63):
        ellipse(painter, (x - 7, 43, 14, 14), '#fdf8e9')
        ellipse(painter, (x - 2, 47, 6, 6), '#243735')
    shape(painter, [(41, 53), (44, 49, 51, 49, 55, 53), (55, 55, 50, 57, 48, 57),
                    (45, 57, 41, 55, 41, 53)], '#263937')
    for sign in (-1, 1):
        inner_x, outer_x = 48 + 22 * sign, 48 + 36 * sign
        stroke(painter, [(inner_x, 55), (outer_x, 52)], '#263937', 2.1)
        stroke(painter, [(inner_x, 60), (outer_x, 62)], '#263937', 2.1)
    for x in (30, 46):
        stroke(painter, [(x - 4, 74), (x, 70), (x + 4, 74)], '#62766b', 2.9)

    painter.save()
    painter.translate(68, 73)
    painter.rotate(13)
    rounded(painter, (-2, -14, 21, 28), 4, '#2e4443')
    rounded(painter, (0, -12, 17, 24), 3, '#acc2a7')
    ellipse(painter, (2, -10, 5, 5), '#314e4d')
    if detailed:
        ellipse(painter, (8, -7, 4, 4), '#314e4d')
    ellipse(painter, (10, 3, 12, 9), '#4b635e')
    painter.restore()


def render_mark(size):
    """Render a transparent, pixel-sized icon for Qt and the Windows ICO."""
    image = QImage(size, size, QImage.Format_ARGB32_Premultiplied)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.scale(size / MARK_SIZE, size / MARK_SIZE)
    draw_mark(painter, detailed=size >= 32)
    painter.end()
    return image


class MascotMark(QWidget):
    def __init__(self, size=34):
        super().__init__()
        self.setFixedSize(size, size)

    def paintEvent(self, event):
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.scale(self.width() / MARK_SIZE, self.height() / MARK_SIZE)
            draw_mark(painter, detailed=self.width() * self.devicePixelRatioF() >= 32)


@lru_cache(maxsize=2)
def mascot_image(mode):
    data = RAIN_JPEG if mode == 'dark' else GARDEN_JPEG
    return QImage.fromData(b64decode(data), 'JPEG')


@lru_cache(maxsize=2)
def banner_art(mode):
    """Prepare a scene with a soft join into the forest behind the heading."""
    image = mascot_image(mode)
    if image.isNull():
        return QImage(), QImage()

    width, height = image.width(), image.height()
    if mode == 'dark':
        # The treetops above Totoro extend the rainy background across the title.
        scenery = image.copy(0, 0, width, round(height * .17))
        top, bottom = .155, .90
        feather_width = .23
    else:
        # Garden foliage, followed by the full chair and the flowers below it.
        scenery = image.copy(0, 0, round(width * .34), height)
        top, bottom = .12, .86
        feather_width = .46

    top_pixel = round(height * top)
    character = image.copy(0, top_pixel, width, round(height * bottom) - top_pixel)
    character = character.convertToFormat(QImage.Format_ARGB32_Premultiplied)
    with QPainter(character) as painter:
        fade = QLinearGradient(0, 0, width * feather_width, 0)
        fade.setColorAt(0, QColor(0, 0, 0, 0))
        fade.setColorAt(.24, QColor(0, 0, 0, 36))
        fade.setColorAt(.72, QColor(0, 0, 0, 201))
        fade.setColorAt(1, Qt.black)
        painter.setCompositionMode(QPainter.CompositionMode_DestinationIn)
        painter.fillRect(character.rect(), fade)
    return scenery, character


class MascotBanner(QFrame):
    """Paint the illustration behind the existing home banner controls."""

    def __init__(self):
        super().__init__()
        self.setObjectName('hero')
        self.setMinimumHeight(248)

    def paintEvent(self, event):
        mode = current_workbench_theme()
        scenery, character = banner_art(mode)
        with QPainter(self) as painter:
            painter.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
            bounds = QRectF(self.rect())
            outline = QPainterPath()
            outline.addRoundedRect(bounds, 20, 20)
            painter.setClipPath(outline)
            painter.fillRect(bounds, QColor('#172d2b'))
            if scenery.isNull():
                return

            # Keep the scenic layer filled edge to edge and anchor the clear art on the right.
            scale = max(bounds.width() / scenery.width(), bounds.height() / scenery.height())
            scene_height = bounds.height() / scale
            scene_width = bounds.width() / scale
            framing = QRectF((scenery.width() - scene_width) * .5,
                             (scenery.height() - scene_height) * .38, scene_width, scene_height)
            painter.drawImage(bounds, scenery, framing)
            character_width = bounds.height() * character.width() / character.height()
            character_rect = QRectF(bounds.width() - character_width, 0, character_width, bounds.height())
            painter.drawImage(character_rect, character)

            # Leave the character clear and maintain contrast all the way through the text area.
            shade = QLinearGradient(0, 0, bounds.width(), 0)
            shade.setColorAt(0, QColor(12, 29, 27, 239))
            shade.setColorAt(.37, QColor(12, 29, 27, 211))
            shade.setColorAt(.55, QColor(12, 29, 27, 159))
            shade.setColorAt(.76, QColor(12, 29, 27, 35))
            shade.setColorAt(1, QColor(12, 29, 27, 0))
            painter.fillRect(bounds, shade)


def draw_scene(painter, mode='light'):
    image = mascot_image(mode)
    if image.isNull():
        return
    # Fit the full illustration into the panel, retaining its original aspect ratio.
    scale = min(338 / image.width(), 188 / image.height())
    width, height = image.width() * scale, image.height() * scale
    target = QRectF((350 - width) / 2, (200 - height) / 2, width, height)
    painter.save()
    painter.setRenderHint(QPainter.SmoothPixmapTransform)
    painter.drawImage(target, image)
    painter.restore()


class MascotIllustration(QWidget):
    def __init__(self, width=350, height=192):
        super().__init__()
        self.setFixedSize(width, height)

    def paintEvent(self, event):
        with QPainter(self) as painter:
            scale = min(self.width() / 350, self.height() / 200)
            painter.translate((self.width() - 350 * scale) / 2, (self.height() - 200 * scale) / 2)
            painter.scale(scale, scale)
            draw_scene(painter, current_workbench_theme())

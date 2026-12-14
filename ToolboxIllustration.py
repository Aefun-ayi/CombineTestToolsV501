"""Shared panda artwork for the workspace, login and Windows app icon."""

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient
from PyQt5.QtWidgets import QWidget

from ToolboxTheme import current_workbench_theme


MARK_SIZE = 96
ICON_SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)
INK = '#27222b'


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


def glow(center, radius, *colors):
    paint = QRadialGradient(*center, radius)
    for index, color in enumerate(colors):
        paint.setColorAt(index / (len(colors) - 1), QColor(color))
    return paint


def draw_leaf(painter, x, y, angle, length, width):
    painter.save()
    painter.translate(x, y)
    painter.rotate(angle)
    shape(painter, [(0, 0), (length * .25, -width, length * .7, -width, length, 0),
                    (length * .65, width * .62, length * .28, width * .7, 0, 0)],
          gradient((0, -width), (length, width), '#d6e5a7', '#88a669', '#557746'))
    stroke(painter, [(2, 0), (length * .35, -1, length * .67, -1, length - 3, 0)], '#d5e3ab', .8)
    painter.restore()


def draw_leaf_cap(painter, detailed):
    if detailed:
        draw_leaf(painter, 124, 28, -56, 32, 6)
        draw_leaf(painter, 125, 28, -22, 36, 7)
        draw_leaf(painter, 73, 31, -147, 25, 6)
    shape(painter, [(58, 46), (71, 28, 95, 19, 104, 7), (112, 17, 122, 22, 137, 30),
                    (150, 37, 156, 43, 157, 49), (121, 53, 85, 52, 55, 54), (53, 51, 55, 48, 58, 46)],
          gradient((78, 14), (141, 55), '#edf3bd', '#bbc88e', '#78925f'))
    if detailed:
        for x, control in ((65, 73), (82, 92), (104, 105), (124, 117), (145, 139)):
            stroke(painter, [(105, 11), (control, 36, x + 3, 42, x, 49)], '#dce5b0', 1.1)
    shape(painter, [(56, 48), (88, 39, 122, 39, 154, 46), (160, 48, 161, 54, 155, 55),
                    (125, 48, 86, 48, 56, 56), (50, 56, 51, 50, 56, 48)],
          gradient((104, 41), (106, 55), '#e1ebb0', '#b4c585', '#718e5a'))


def draw_eye_patch(painter, detailed, gaze=(0, 0)):
    shape(painter, [(75, 74), (92, 74, 95, 93, 87, 113), (81, 130, 67, 137, 56, 129),
                    (38, 119, 47, 105, 54, 93), (61, 82, 67, 74, 75, 74)],
          glow((70, 83), 56, '#504647', '#302b30', '#211f27'))
    ellipse(painter, (64, 94, 24, 27), gradient((68, 94), (85, 120), '#fffefa', '#e9ddd7'))
    painter.save()
    painter.translate(*gaze)
    ellipse(painter, (68, 98, 17, 20), glow((78, 114), 16, '#866149', '#4c352e', '#251f25'))
    ellipse(painter, (71, 99, 12, 15), '#1e1a21')
    if detailed:
        ellipse(painter, (71.5, 100.5, 5, 5), '#fffdfa')
        ellipse(painter, (79.8, 110.5, 2.3, 2.3), '#e0c5ae')
    painter.restore()


def draw_head(painter, detailed, gaze=(0, 0)):
    for x in (14, 149):
        ellipse(painter, (x, 31, 48, 52), glow((x + 16, 44), 47, '#594d4d', '#322b30', '#26222a'))
        if detailed:
            ellipse(painter, (x + 8, 43, 33, 33), glow((x + 27, 61), 24, '#251f26', '#3c3239', '#665454'))

    shape(painter, [(105, 43), (142, 42, 167, 54, 181, 77), (196, 100, 201, 122, 188, 138),
                    (173, 156, 138, 163, 105, 163), (72, 163, 37, 156, 22, 138),
                    (9, 122, 14, 100, 29, 77), (43, 54, 68, 42, 105, 43)],
          glow((86, 70), 120, '#fffefa', '#fffaf5', '#f3e9e5', '#cbbdc6'))

    if detailed:
        for x in (49, 161):
            painter.save()
            painter.translate(x, 128)
            painter.scale(1, .78)
            ellipse(painter, (-22, -22, 44, 44), glow((0, 0), 22, QColor(237, 153, 166, 190),
                                                       QColor(247, 183, 192, 101), QColor(255, 203, 208, 0)))
            painter.restore()

    draw_eye_patch(painter, detailed, gaze)
    painter.save()
    painter.translate(210, 0)
    painter.scale(-1, 1)
    draw_eye_patch(painter, detailed, (-gaze[0], gaze[1]))
    painter.restore()

    shape(painter, [(92, 120), (93, 115, 101, 118, 105, 118), (109, 118, 117, 115, 118, 120),
                    (119, 124, 111, 127, 108, 130), (106, 132, 104, 132, 102, 130),
                    (99, 127, 91, 124, 92, 120)],
          gradient((102, 117), (107, 131), '#58494a', '#211d25'))
    stroke(painter, [(105, 129), (105, 136), (101, 141, 92, 141, 87, 135)], INK, 2.5)
    stroke(painter, [(105, 136), (109, 141, 118, 141, 123, 135)], INK, 2.5)
    draw_leaf_cap(painter, detailed)


def draw_mark(painter, detailed):
    rounded(painter, (1, 1, 94, 94), 23, gradient((18, 3), (78, 94), '#dbcdf5', '#b29add', '#8d72bd'))

    # Keep the tilted face and pink phone legible in a square taskbar icon.
    painter.save()
    painter.translate(44, 51)
    painter.rotate(-15)
    painter.scale(.42, .42)
    painter.translate(-105, -98)
    draw_head(painter, detailed, gaze=(2, 2))
    painter.restore()

    painter.save()
    painter.translate(72, 70)
    painter.rotate(-16)
    painter.scale(.38, .38)
    painter.translate(-103.5, -196)
    draw_phone(painter)
    painter.restore()

    shape(painter, [(58, 75), (60, 71, 65, 70, 69, 71), (74, 72, 76, 76, 73, 80),
                    (70, 84, 64, 86, 60, 84), (57, 82, 56, 78, 58, 75)],
          gradient((64, 71), (68, 84), '#5b4d50', '#393036'))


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


def draw_phone(painter):
    # The panda is looking at the screen, so the viewer sees the rear cameras.
    rounded(painter, (80, 161, 47, 70), 8, '#9b7d81')
    rounded(painter, (81, 162, 45, 68), 7, gradient((82, 163), (123, 229), '#fff2e8', '#efcfc7', '#d6a8ab'))
    rounded(painter, (83, 164, 41, 64), 6, gradient((87, 165), (123, 227), '#fff6ee', '#f2d5d1', '#e9bdc1'))
    rounded(painter, (84.5, 166, 17, 18.5), 5.2, '#c9a6a4')
    rounded(painter, (85, 166.5, 16, 17.5), 4.8, gradient((86, 166), (101, 184), '#fff7ef', '#edd6ce'))
    for y in (168, 175.5):
        ellipse(painter, (86.3, y, 7, 7), '#a08d8a')
        ellipse(painter, (87, y + .7, 5.6, 5.6), glow((89, y + 2.6), 4.5, '#41556a', '#272833', '#1f1c23'))
        ellipse(painter, (88.3, y + 1.7, 1.3, 1.3), '#a9bfca')
    ellipse(painter, (95.7, 172.2, 3.2, 3.2), '#fff2df')


def draw_reclining_panda(painter):
    # The far ankle is folded under the belly, with the near hip covering its root.
    shape(painter, [(212, 150), (223, 145, 236, 151, 244, 159), (249, 166, 245, 176, 233, 178),
                    (219, 182, 199, 180, 198, 172), (195, 165, 202, 154, 212, 150)],
          gradient((214, 148), (228, 180), '#453c3e', '#302a30'))

    # One rounded silhouette from the shoulder, along the back, and around the hip.
    torso = shape(painter, [(107, 129), (118, 105, 142, 96, 171, 98),
                            (193, 99, 207, 93, 228, 97), (254, 101, 270, 116, 274, 137),
                            (278, 156, 268, 171, 246, 176), (224, 181, 207, 174, 185, 173),
                            (157, 173, 143, 178, 126, 172), (109, 166, 99, 148, 107, 129)],
                  glow((191, 115), 94, '#fffef7', '#f8eee5', '#ded0d4', '#c4b2c0'))
    painter.save()
    painter.setClipPath(torso, Qt.IntersectClip)
    shape(painter, [(96, 123), (114, 102, 146, 93, 167, 97), (185, 104, 194, 120, 188, 140),
                    (185, 152, 170, 166, 163, 180), (137, 187, 108, 172, 97, 156),
                    (89, 145, 90, 131, 96, 123)],
          gradient((153, 96), (169, 172), '#52494a', '#3d353a', '#2c272e'))
    painter.restore()

    # A single folded thigh and ankle share the contour of the near hip.
    shape(painter, [(272, 128), (279, 140, 276, 153, 269, 161), (269, 169, 268, 175, 261, 178),
                    (253, 182, 239, 182, 231, 178), (226, 175, 225, 169, 230, 165),
                    (218, 162, 211, 154, 214, 144), (217, 132, 230, 127, 241, 130),
                    (249, 132, 255, 136, 261, 136), (266, 136, 269, 132, 272, 128)],
          gradient((232, 130), (252, 182), '#5a4e4f', '#41363d', '#2d282f'))
    stroke(painter, [(231, 165), (236, 161, 244, 161, 250, 164)], QColor(116, 96, 97, 138), 1)
    stroke(painter, [(234, 171), (233, 173, 234, 175, 236, 176)], '#806b6e', .9)
    stroke(painter, [(239, 170), (238, 172, 239, 174, 240, 175)], '#806b6e', .9)

    painter.save()
    painter.translate(111, 116)
    painter.rotate(-15)
    painter.scale(.66, .66)
    painter.translate(-105, -98)
    draw_head(painter, detailed=True, gaze=(2, 2))
    painter.restore()

    painter.save()
    painter.translate(160, 145)
    painter.rotate(-16)
    painter.scale(.64, .64)
    painter.translate(-103.5, -196)
    draw_phone(painter)
    painter.restore()

    # Rounded paw tips overlap the case; the upper foreleg folds out from the shoulder.
    shape(painter, [(178, 117), (190, 119, 194, 130, 190, 140), (187, 149, 178, 154, 172, 152),
                    (167, 151, 164, 148, 165, 144), (165, 140, 169, 137, 173, 135),
                    (177, 131, 173, 123, 178, 117)],
          gradient((183, 119), (172, 151), '#584c4d', '#45393f', '#312b32'))
    # The weight-bearing elbow and the paw form one shape beneath the cheek.
    shape(painter, [(104, 161), (116, 160, 126, 157, 136, 154), (145, 152, 151, 148, 157, 152),
                    (164, 157, 156, 166, 150, 169), (140, 175, 126, 179, 114, 175),
                    (106, 172, 102, 167, 104, 161)],
          gradient((141, 147), (124, 177), '#605153', '#44393e', '#2d282f'))
    stroke(painter, [(151, 154), (154, 155, 155, 157, 155, 158)], '#8b7375', .9)
    stroke(painter, [(167, 143), (169, 142, 171, 143, 172, 144)], '#8b7375', .9)


def draw_seated_panda(painter):
    # The panda sits on its haunches, with both shoulders tucked into the head.
    shape(painter, [(172, 100), (200, 100, 216, 113, 224, 136),
                    (235, 160, 219, 183, 172, 183), (125, 183, 109, 160, 120, 136),
                    (128, 113, 144, 100, 172, 100)],
          glow((164, 127), 71, '#fffef7', '#f8eee5', '#ded0d4', '#c4b2c0'))

    # Short, tucked feet follow the lower curve of the body.
    for mirrored in (False, True):
        painter.save()
        if mirrored:
            painter.translate(344, 0)
            painter.scale(-1, 1)
        shape(painter, [(139, 151), (147, 150, 153, 158, 155, 168),
                        (164, 173, 160, 181, 152, 184), (139, 189, 119, 185, 115, 176),
                        (111, 166, 126, 151, 139, 151)],
              gradient((133, 151), (136, 185), '#594c4e', '#44373e', '#2d282f'))
        stroke(painter, [(149, 174), (151, 176, 151, 179, 150, 181)], '#846e70', .9)
        painter.restore()

    painter.save()
    painter.translate(172, 75)
    painter.scale(.70, .70)
    painter.translate(-105, -98)
    draw_head(painter, detailed=True, gaze=(0, 2))
    painter.restore()

    painter.save()
    painter.translate(172, 139)
    painter.scale(.60, .60)
    painter.translate(-103.5, -196)
    draw_phone(painter)
    painter.restore()

    # The forelegs start at the shoulders and curve in to cup the phone.
    for mirrored in (False, True):
        painter.save()
        if mirrored:
            painter.translate(344, 0)
            painter.scale(-1, 1)
        shape(painter, [(128, 110), (133, 115, 143, 118, 151, 119),
                        (149, 127, 151, 135, 159, 137), (165, 138, 170, 142, 168, 148),
                        (166, 156, 153, 161, 143, 159), (129, 157, 120, 147, 119, 136),
                        (117, 126, 122, 116, 128, 110)],
              gradient((136, 111), (150, 160), '#55494c', '#493d43', '#312b32'))
        stroke(painter, [(162, 141), (164, 142, 165, 144, 165, 146)], '#8b7375', .9)
        painter.restore()


def draw_scene(painter, mode='light'):
    # Stretch the washes horizontally and let their alpha fall to zero within the canvas.
    for x, y, radius, height, center, middle in (
        (137, 89, 135, 80, QColor(255, 239, 202, 117), QColor(246, 228, 226, 40)),
        (228, 130, 119, 60, QColor(204, 221, 179, 94), QColor(208, 221, 185, 32)),
        (172, 164, 172, 36, QColor(179, 159, 215, 101), QColor(194, 177, 225, 34)),
    ):
        painter.save()
        painter.translate(x, y)
        painter.scale(1, height / radius)
        edge = QColor(middle)
        edge.setAlpha(0)
        ellipse(painter, (-radius, -radius, radius * 2, radius * 2), glow((0, 0), radius, center, middle, edge))
        painter.restore()

    stroke(painter, [(312, 94), (317, 70, 329, 41, 349, 16)], '#91a371', 1.6)
    for leaf in ((335, 34, 155, 46, 7), (327, 49, 133, 38, 6), (339, 29, 104, 36, 6),
                 (317, 74, -118, 26, 4.5), (25, 132, -119, 24, 4), (41, 147, -145, 18, 3),
                 (275, 85, -35, 18, 3.2), (306, 114, -41, 17, 3)):
        draw_leaf(painter, *leaf)

    painter.save()
    shadow_x, shadow_y = (188, 176) if mode == 'dark' else (172, 183)
    painter.translate(shadow_x, shadow_y)
    painter.scale(1, .13)
    ellipse(painter, (-139, -139, 278, 278), glow((0, 0), 139, QColor(64, 42, 80, 110),
                                                  QColor(64, 42, 80, 48), QColor(64, 42, 80, 0)))
    painter.restore()

    if mode == 'dark':
        draw_reclining_panda(painter)
    else:
        draw_seated_panda(painter)

    stroke(painter, [(22, 189), (32, 184, 44, 182, 58, 184)], '#859365', 1)
    for leaf in ((37, 184, -142, 24, 4.5), (44, 183, -88, 22, 4), (49, 184, -27, 18, 3.8),
                 (321, 183, -39, 21, 4), (312, 190, 12, 17, 3)):
        draw_leaf(painter, *leaf)


class MascotIllustration(QWidget):
    def __init__(self, width=350, height=192):
        super().__init__()
        self.setFixedSize(width, height)

    def paintEvent(self, event):
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            scale = min(self.width() / 350, self.height() / 200)
            painter.translate((self.width() - 350 * scale) / 2, (self.height() - 200 * scale) / 2)
            painter.scale(scale, scale)
            draw_scene(painter, current_workbench_theme())

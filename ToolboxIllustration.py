"""Resolution-independent artwork for the desktop workspace and login dialog."""

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt5.QtWidgets import QWidget


def ellipse(painter, x, y, width, height, color):
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(color))
    painter.drawEllipse(QRectF(x, y, width, height))


def rounded(painter, x, y, width, height, radius, color):
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(color))
    painter.drawRoundedRect(QRectF(x, y, width, height), radius, radius)


def stroke(painter, points, color, width):
    path = QPainterPath(QPointF(*points[0]))
    for point in points[1:]:
        if len(point) == 6:
            path.cubicTo(*point)
        else:
            path.lineTo(*point)
    painter.setBrush(Qt.NoBrush)
    painter.setPen(QPen(QColor(color), width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    painter.drawPath(path)


def shape(painter, points, color):
    path = QPainterPath(QPointF(*points[0]))
    for point in points[1:]:
        if len(point) == 6:
            path.cubicTo(*point)
        else:
            path.lineTo(*point)
    path.closeSubpath()
    painter.fillPath(path, QColor(color))


def draw_head(painter):
    ellipse(painter, 91, 48, 37, 40, '#6d3f2d')
    ellipse(painter, 205, 37, 34, 38, '#6d3f2d')
    ellipse(painter, 98, 55, 21, 23, '#dd996c')
    ellipse(painter, 211, 44, 20, 23, '#dd996c')
    ellipse(painter, 99, 33, 132, 111, '#814d36')
    ellipse(painter, 105, 34, 118, 96, '#a36646')
    ellipse(painter, 111, 53, 87, 58, '#aa6e4b')
    ellipse(painter, 111, 91, 108, 50, '#e9b98b')
    ellipse(painter, 117, 95, 54, 34, '#f7dbb3')
    ellipse(painter, 161, 91, 49, 34, '#f7dbb3')
    ellipse(painter, 127, 80, 9, 11, '#322822')
    ellipse(painter, 192, 75, 9, 11, '#322822')
    ellipse(painter, 130, 81, 3, 3, '#fff0da')
    ellipse(painter, 194, 76, 3, 3, '#fff0da')
    ellipse(painter, 115, 92, 13, 6, '#e69867')
    ellipse(painter, 203, 88, 13, 6, '#e69867')
    shape(painter, [(154, 98), (156, 92, 173, 91, 177, 96),
                    (178, 101, 170, 108, 165, 108), (160, 107, 153, 102, 154, 98)], '#453026')
    ellipse(painter, 158, 95, 8, 3, '#9b6850')
    stroke(painter, [(165, 108), (165, 117), (158, 121, 153, 119, 149, 115)], '#72452e', 2.4)
    stroke(painter, [(165, 117), (172, 121, 178, 117, 180, 113)], '#72452e', 2.4)
    for x, y in ((132, 111), (140, 107), (134, 117), (189, 105), (198, 106), (193, 112)):
        ellipse(painter, x, y, 2.4, 2.4, '#b8805d')


class OtterMark(QWidget):
    def __init__(self, size=34):
        super().__init__()
        self.setFixedSize(size, size)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.scale(self.width() / 44, self.height() / 44)
        rounded(painter, 0, 0, 44, 44, 13, '#f1b483')
        painter.translate(-27, -5)
        painter.scale(.3, .3)
        draw_head(painter)


class OtterIllustration(QWidget):
    def __init__(self, width=350, height=192):
        super().__init__()
        self.setFixedSize(width, height)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        scale = min(self.width() / 350, self.height() / 200)
        painter.translate((self.width() - 350 * scale) / 2, (self.height() - 200 * scale) / 2)
        painter.scale(scale, scale)
        ellipse(painter, 73, 10, 187, 184, '#31594c')
        ellipse(painter, 90, 13, 171, 158, '#3c6757')
        ellipse(painter, 72, 166, 219, 21, '#11392f')
        stroke(painter, [(30, 143), (83, 97, 252, 48, 326, 85),
                         (356, 118, 151, 185, 55, 167)], '#6d9785', 1.3)
        stroke(painter, [(292, 162), (299, 143, 304, 127, 311, 114)], '#93ad83', 2.1)
        shape(painter, [(300, 140), (287, 138, 284, 126, 285, 120),
                        (296, 122, 300, 131, 300, 140)], '#84a784')
        shape(painter, [(304, 133), (305, 121, 314, 114, 322, 113),
                        (322, 122, 315, 131, 304, 133)], '#c1bb87')
        for x, y, radius, color in ((60, 62, 8, '#ebb484'), (275, 42, 10, '#f5c999'),
                                    (314, 66, 5, '#a3c7ae'), (47, 107, 4, '#a3c7ae')):
            shape(painter, [(x, y-radius), (x+radius*.27, y-radius*.27), (x+radius, y),
                            (x+radius*.27, y+radius*.27), (x, y+radius),
                            (x-radius*.27, y+radius*.27), (x-radius, y),
                            (x-radius*.27, y-radius*.27)], color)
        # Tail, body and scarf are drawn behind the face and the phone.
        shape(painter, [(199, 172), (217, 181, 251, 178, 272, 156),
                        (271, 172, 247, 191, 207, 186), (197, 184)], '#774831')
        ellipse(painter, 118, 112, 106, 73, '#8f553a')
        ellipse(painter, 139, 119, 72, 65, '#d9a477')
        ellipse(painter, 115, 170, 47, 16, '#744531')
        ellipse(painter, 189, 170, 45, 16, '#744531')
        shape(painter, [(119, 127), (150, 142, 192, 137, 215, 122),
                        (221, 140, 180, 153, 129, 142), (122, 139)], '#e58a55')
        shape(painter, [(136, 134), (130, 150, 126, 158, 116, 166),
                        (131, 165, 143, 158, 151, 143)], '#eda06d')
        draw_head(painter)
        painter.save()
        painter.translate(195, 110)
        painter.rotate(13)
        rounded(painter, 0, 0, 48, 69, 9, '#12392f')
        rounded(painter, 4, 4, 40, 60, 6, '#b6dabe')
        rounded(painter, 15, 5, 18, 4, 2, '#12392f')
        ellipse(painter, 11, 20, 26, 26, '#e9f2d9')
        stroke(painter, [(17, 33), (22, 38), (31, 28)], '#235b48', 3)
        painter.restore()
        ellipse(painter, 180, 150, 28, 15, '#ba7950')
        ellipse(painter, 218, 145, 21, 14, '#936040')

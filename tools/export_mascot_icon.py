"""Regenerate the checked-in Windows icon: python -m tools.export_mascot_icon."""

from pathlib import Path
from struct import Struct

from PyQt5.QtCore import QByteArray, QBuffer, QIODevice
from PyQt5.QtGui import QImage

from ToolboxIllustration import ICON_SIZES, render_mark


HEADER = Struct('<HHH')
ENTRY = Struct('<BBBBHHII')
BITMAP_HEADER = Struct('<IiiHHIIiiII')


def encode_dib(image):
    size = image.width()
    # ICO bitmaps take bottom-up BGRA rows, followed by a 1-bit AND mask.
    bgra = image.convertToFormat(QImage.Format_RGBA8888).rgbSwapped()
    stride = bgra.bytesPerLine()
    pixels = bgra.constBits().asstring(stride * size)
    mask_stride = ((size + 31) // 32) * 4
    bitmap = bytearray()
    mask = bytearray(mask_stride * size)
    for row in range(size):
        start = (size - row - 1) * stride
        bitmap += pixels[start:start + stride]
        for column in range(size):
            if pixels[start + column * 4 + 3] == 0:
                mask[row * mask_stride + column // 8] |= 0x80 >> (column % 8)
    header = BITMAP_HEADER.pack(40, size, size * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    return header + bitmap + mask


def encode_png(image):
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.WriteOnly)
    if not image.save(buffer, 'PNG'):
        raise RuntimeError('Qt could not encode the 256px PNG frame')
    return bytes(data)


def main():
    directory = bytearray(HEADER.pack(0, 1, len(ICON_SIZES)))
    offset = HEADER.size + len(ICON_SIZES) * ENTRY.size
    images = bytearray()
    for size in ICON_SIZES:
        image = render_mark(size)
        pixels = encode_png(image) if size == 256 else encode_dib(image)
        dimension = 0 if size == 256 else size
        directory += ENTRY.pack(dimension, dimension, 0, 0, 1, 32, len(pixels), offset)
        images += pixels
        offset += len(pixels)
    target = Path(__file__).resolve().parents[1] / '工具箱.ico'
    target.write_bytes(directory + images)


if __name__ == '__main__':
    main()

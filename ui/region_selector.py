"""
Snipping Tool style region selector.

Takes a screenshot of the desktop,
shows it fullscreen, and allows the
user to drag-select a region.
"""

import cv2
import numpy as np
import mss

from PySide6.QtCore import Qt, QRect, QPoint, Signal
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPen,
    QPixmap,
    QImage,
)
from PySide6.QtWidgets import QWidget


class RegionSelector(QWidget):

    selection_finished = Signal(int, int, int, int)
    selection_cancelled = Signal()

    def __init__(self):
        super().__init__()

        self.begin = QPoint()
        self.end = QPoint()
        self.selecting = False

        self.background = self.capture_screen()

        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
        )

        self.setCursor(Qt.CrossCursor)

        self.showFullScreen()

    def capture_screen(self):

        with mss.mss() as sct:

            monitor = sct.monitors[1]

            screenshot = np.array(
                sct.grab(monitor)
            )

            screenshot = cv2.cvtColor(
                screenshot,
                cv2.COLOR_BGRA2RGB
            )

            h, w, ch = screenshot.shape

            image = QImage(
                screenshot.data,
                w,
                h,
                ch * w,
                QImage.Format_RGB888,
            )

            # Support high DPI displays
            dpr = self.devicePixelRatio()
            image.setDevicePixelRatio(dpr)

            return QPixmap.fromImage(image)

    def paintEvent(self, event):

        painter = QPainter(self)

        painter.drawPixmap(
            self.rect(),
            self.background
        )

        painter.fillRect(
            self.rect(),
            QColor(0, 0, 0, 90)
        )

        if self.selecting:

            rect = QRect(
                self.begin,
                self.end
            ).normalized()

            # Brighten selected area
            painter.drawPixmap(
                rect,
                self.background,
                rect
            )

            pen = QPen(
                QColor(0, 255, 0),
                2
            )

            painter.setPen(pen)

            painter.drawRect(rect)

            painter.setPen(Qt.white)

            painter.drawText(
                rect.topLeft() + QPoint(5, -5),
                f"{rect.width()} × {rect.height()}"
            )

    def mousePressEvent(self, event):

        if event.button() == Qt.LeftButton:

            self.begin = event.pos()
            self.end = event.pos()

            self.selecting = True

            self.update()

    def mouseMoveEvent(self, event):

        if self.selecting:

            self.end = event.pos()

            self.update()

    def mouseReleaseEvent(self, event):

        if event.button() == Qt.LeftButton:

            self.end = event.pos()

            rect = QRect(
                self.begin,
                self.end
            ).normalized()

            dpr = self.devicePixelRatio()

            self.selection_finished.emit(
                int(rect.left() * dpr),
                int(rect.top() * dpr),
                int(rect.width() * dpr),
                int(rect.height() * dpr),
            )

            self.close()

    def keyPressEvent(self, event):

        if event.key() == Qt.Key_Escape:
            self.selection_cancelled.emit()
            self.close()
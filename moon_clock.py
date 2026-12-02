import sys
import json
import os
import math
from datetime import datetime
from PyQt6.QtWidgets import QApplication, QWidget, QMenu
from PyQt6.QtCore import Qt, QTimer, QPoint, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath, QAction

CONFIG_FILE = "clock_config.json"

class MoonClock(QWidget):
    def __init__(self):
        super().__init__()
        self.config = self.load_config()
        self.drag_pos = None

        self.init_ui()
        
        # Timer para sa accurate real-time update (every 50ms para smooth)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)
        self.timer.start(50)

    def load_config(self):
        default_config = {
            "x": 500,
            "y": 200,
            "size": 260,
            "locked": False,
            "dark_ink": True,
            "on_top": False
        }
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    return {**default_config, **json.load(f)}
            except Exception:
                pass
        return default_config

    def save_config(self):
        self.config["x"] = self.x()
        self.config["y"] = self.y()
        self.config["size"] = self.width()
        with open(CONFIG_FILE, "w") as f:
            json.dump(self.config, f, indent=4)

    def init_ui(self):
        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
        if self.config["on_top"]:
            flags |= Qt.WindowType.WindowStaysOnTopHint
        else:
            flags |= Qt.WindowType.WindowStaysOnBottomHint

        self.setWindowFlags(flags)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        size = self.config["size"]
        self.setGeometry(self.config["x"], self.config["y"], size, size)
        self.setWindowTitle("Moon Clock Widget")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        side = min(self.width(), self.height())
        painter.translate(self.width() / 2, self.height() / 2)
        # Scale base sa 200x200 coordinate system
        painter.scale(side / 200.0, side / 200.0)

        # Kulay (Dark charcoal para sa maliwanag na buwan, o Light cream kung madilim)
        main_color = QColor("#181818") if self.config["dark_ink"] else QColor("#F5F5F0")
        second_color = QColor("#8B1E1E") if self.config["dark_ink"] else QColor("#D9534F")

        # 1. Iguhit ang Ticks (Base sa unang photo - walang white background)
        self.draw_dial_ticks(painter, main_color)

        # Kunin ang current system time
        now = datetime.now()
        second = now.second + now.microsecond / 1_000_000.0
        minute = now.minute + second / 60.0
        hour = (now.hour % 12) + minute / 60.0

        # 2. Iguhit ang Ornate Hour Hand (Base sa third photo)
        painter.save()
        painter.rotate(30.0 * hour)
        self.draw_ornate_hour_hand(painter, main_color)
        painter.restore()

        # 3. Iguhit ang Ornate Minute Hand (Base sa third photo)
        painter.save()
        painter.rotate(6.0 * minute)
        self.draw_ornate_minute_hand(painter, main_color)
        painter.restore()

        # 4. Iguhit ang Second Hand
        painter.save()
        painter.rotate(6.0 * second)
        self.draw_second_hand(painter, second_color)
        painter.restore()

        # 5. Center Pin
        painter.setPen(QPen(main_color, 1.5))
        painter.setBrush(QBrush(QColor("#EAEAEA") if self.config["dark_ink"] else QColor("#222222")))
        painter.drawEllipse(QPointF(0, 0), 3.2, 3.2)

    def draw_dial_ticks(self, painter, color):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(color))

        for i in range(60):
            painter.save()
            painter.rotate(i * 6.0)
            if i % 15 == 0:
                # 12, 3, 6, 9 o'clock teardrop/diamond markers gaya sa 1st photo
                path = QPainterPath()
                path.moveTo(0, -93)
                path.quadTo(2.6, -88, 0, -85)
                path.quadTo(-2.6, -88, 0, -93)
                painter.drawPath(path)
            else:
                # Regular minute ticks
                painter.drawRoundedRect(QRectF(-0.8, -93.0, 1.6, 6.5), 0.8, 0.8)
            painter.restore()

    def draw_ornate_hour_hand(self, painter, color):
        # Vintage filigree loop design gaya sa 3rd photo
        pen = QPen(color, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        # Main shaft at pointed tip
        painter.drawLine(QPointF(0, 10), QPointF(0, -52))
        
        # Ornate loops / scrollwork sa gitna ng hour hand
        path = QPainterPath()
        path.moveTo(0, -14)
        path.cubicTo(-10, -14, -10, -26, 0, -26)
        path.cubicTo(10, -26, 10, -14, 0, -14)
        
        # Upper smaller scroll
        path.moveTo(0, -26)
        path.cubicTo(-6, -26, -6, -34, 0, -34)
        path.cubicTo(6, -34, 6, -26, 0, -26)
        painter.drawPath(path)

        # Solid spear tip
        tip = QPainterPath()
        tip.moveTo(0, -55)
        tip.lineTo(-2.5, -42)
        tip.lineTo(2.5, -42)
        tip.closeSubpath()
        painter.setBrush(QBrush(color))
        painter.drawPath(tip)

    def draw_ornate_minute_hand(self, painter, color):
        # Mas mahabang vintage filigree hand gaya sa 3rd photo
        pen = QPen(color, 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        # Main shaft
        painter.drawLine(QPointF(0, 14), QPointF(0, -76))

        # Elongated teardrop filigree loop
        path = QPainterPath()
        path.moveTo(0, -18)
        path.cubicTo(-8, -24, -7, -42, 0, -46)
        path.cubicTo(7, -42, 8, -24, 0, -18)

        # Small inner curl
        path.moveTo(0, -46)
        path.cubicTo(-4.5, -48, -4.5, -55, 0, -57)
        path.cubicTo(4.5, -55, 4.5, -48, 0, -46)
        painter.drawPath(path)

        # Long slender tip
        tip = QPainterPath()
        tip.moveTo(0, -79)
        tip.lineTo(-2.0, -60)
        tip.lineTo(2.0, -60)
        tip.closeSubpath()
        painter.setBrush(QBrush(color))
        painter.drawPath(tip)

    def draw_second_hand(self, painter, color):
        pen = QPen(color, 1.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(0, 18), QPointF(0, -82))
        # Counterweight circle sa tail
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(0, 18), 1.8, 1.8)

    # --- Mouse Dragging & Resizing ---
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self.config["locked"]:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_pos and not self.config["locked"]:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = None
            self.save_config()

    def wheelEvent(self, event):
        if not self.config["locked"]:
            delta = 10 if event.angleDelta().y() > 0 else -10
            new_size = max(100, min(800, self.width() + delta))
            self.resize(new_size, new_size)
            self.save_config()

    # --- Right-Click Menu ---
    def contextMenuEvent(self, event):
        menu = QMenu(self)

        lock_action = QAction("Unlock Position" if self.config["locked"] else "Lock Position", self)
        lock_action.triggered.connect(self.toggle_lock)
        menu.addAction(lock_action)

        theme_action = QAction("Switch to Light Hands (For Dark Moon)" if self.config["dark_ink"] else "Switch to Dark Hands (For Bright Moon)", self)
        theme_action.triggered.connect(self.toggle_theme)
        menu.addAction(theme_action)

        top_action = QAction("Pin to Desktop (Bottom)" if self.config["on_top"] else "Always on Top", self)
        top_action.triggered.connect(self.toggle_on_top)
        menu.addAction(top_action)

        menu.addSeparator()
        exit_action = QAction("Exit Clock", self)
        exit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(exit_action)

        menu.exec(event.globalPos())

    def toggle_lock(self):
        self.config["locked"] = not self.config["locked"]
        self.save_config()

    def toggle_theme(self):
        self.config["dark_ink"] = not self.config["dark_ink"]
        self.save_config()
        self.update()

    def toggle_on_top(self):
        self.config["on_top"] = not self.config["on_top"]
        self.save_config()
        self.hide()
        self.init_ui()
        self.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    clock = MoonClock()
    clock.show()
    sys.exit(app.exec())
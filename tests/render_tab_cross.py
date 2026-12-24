# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Vixen420
"""Optional offscreen regression for the two tab effects. Run separately with Python 3 and PySide6."""

import os
from pathlib import Path
import sys
from types import SimpleNamespace

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["FREELAB_NO_AUTOSTART"] = "1"
from PySide6 import QtCore, QtGui

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "darkmode"))
import freelab_dark_mode as dm


class Effect(QtCore.QObject):
    """Supply a synthetic FontLab paint to the production effect, including a nonzero offset."""
    NoPad = 0

    def sourcePixmap(self, coordinates, offset, padding):
        offset.setX(4)
        return self.source


def render(kind, ratio, left, button, hot, held):
    tab = QtCore.QRect(left, 4, 80, 22)
    cursor = QtCore.QPoint(left + (13 if hot else 40), 15)
    bar = SimpleNamespace(tabsClosable=True, tabAt=lambda point: 0, tabRect=lambda index: tab,
                          mapFromGlobal=lambda pos: pos, inherits=lambda name: name == "QTabBar",
                          metaObject=lambda: SimpleNamespace(className=lambda: "YTabBar"),
                          parentWidget=lambda: SimpleNamespace(widget=lambda index: QtCore.QObject()))
    effect = dm._effect_classes()["map"]()
    effect.freelab_widget, effect.freelab_kind, effect.freelab_keep_tint = bar, kind, 0
    effect.setProperty(dm.DOCKING_CROSS_PROP, True)
    effect.source = QtGui.QPixmap(int(100 * ratio), int(32 * ratio))
    effect.source.setDevicePixelRatio(ratio)
    effect.source.fill(QtGui.QColor("#2d2d30"))
    painter = QtGui.QPainter(effect.source)
    try:
        painter.fillRect(tab, QtGui.QColor("#333435"))
        painter.fillRect(left, 25, 80, 1, QtGui.QColor("#7d7e7f"))
        painter.fillRect(left + 18, 10, 1, 10, QtGui.QColor("#dddddd"))
        if button:
            # The December 22 capture has a 12 px hover square centered five pixels left of the label.
            painter.fillRect(left + 2, 9, 12, 12, QtGui.QColor("#616263"))
            painter.setPen(QtGui.QColor("#959595"))
            painter.drawLine(left + 5, 11, left + 11, 18)
            painter.drawLine(left + 5, 18, left + 11, 11)
    finally:
        painter.end()
    output = QtGui.QPixmap(int(108 * ratio), int(32 * ratio))
    output.setDevicePixelRatio(ratio)
    output.fill(QtCore.Qt.transparent)
    painter = QtGui.QPainter(output)
    try:
        mouse.pos = lambda: cursor
        app.mouseButtons = lambda: int(held)
        effect.paint_mapped(painter)
    finally:
        painter.end()
    assert not dm._state()["errors"], dm._state()["errors"]
    return output.toImage()


if __name__ == "__main__":
    application = QtGui.QGuiApplication([])
    mouse, app = SimpleNamespace(), SimpleNamespace()
    gui = {"QGraphicsEffect": Effect, "QCursor": mouse}
    dm._gui = lambda name: gui[name] if name in gui else getattr(QtGui, name)
    qt = SimpleNamespace(LeftButton=1, LogicalCoordinates=0, NoPen=QtCore.Qt.NoPen)
    dm._core = lambda name: qt if name == "Qt" else getattr(QtCore, name)
    dm._qt = lambda: (SimpleNamespace(instance=lambda: app),)
    # Both sources already have the target palette. Keep the real clipping, caching, and compositing.
    dm._native = lambda: None
    dm.map_image = lambda image, *args: image
    dm.gray_cleartype_image = dm.defringe_image = lambda image: image
    comparisons = 0
    for kind in ("crosses", "island"):
        for ratio in (1, 1.25, 1.5, 2):
            for left in (8, -4):
                for hot, held in ((False, False), (True, False), (True, True)):
                    plain = render(kind, ratio, left, False, hot, held)
                    marked = render(kind, ratio, left, True, hot, held)
                    assert plain == marked, (kind, ratio, left, hot, held)
                    center = int((4 + left + 10) * ratio)
                    assert marked.pixelColor(center, int(15 * ratio)).red() >= (180 if hot else 115)
                    assert marked.pixelColor(center, int(25.5 * ratio)).red() == 125
                    first = int((4 + left + 18) * ratio + 0.5)
                    assert marked.pixelColor(first, int(15 * ratio)).red() == 221, (kind, ratio, left, hot, held)
                    comparisons += 1
    print("%d pairs rendered with and without FontLab's button, pixel-identical" % comparisons)

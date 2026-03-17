"""
Render playing‑card artwork for the HUD strip.

Detected labels like "3S" or "AH" are mapped to SVG files from the
52‑card deck on disk (see `config.CARDS_DIR`), rendered into Qt
pixmaps, and cached for reuse.
"""

import os

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer

import config

CARD_W = 80
CARD_H = 120

_pixmap_cache = {}

_RANK_ORDER = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
_SUIT_PREFIX = {"C": "c", "D": "d", "H": "h", "S": "s"}
_SUIT_QCOLOR = {
    "C": QColor(46, 125, 80),
    "S": QColor(21, 101, 192),
    "H": QColor(198, 80, 80),
    "D": QColor(230, 101, 0),
}

def _label_to_filename(label: str) -> str:
    """Convert a label like '3S' into a deck‑specific SVG filename."""
    if len(label) < 2:
        return "c01.svg"

    rank = label[:-1]
    suit = label[-1]

    try:
        rank_index = _RANK_ORDER.index(rank) + 1
    except ValueError:
        rank_index = 1

    suit_prefix = _SUIT_PREFIX.get(suit, "c")
    return f"{suit_prefix}{rank_index:02d}.svg"


def _make_fallback_pixmap(label: str) -> QPixmap:
    """Simple text‑based card used if the SVG asset is missing."""
    color = _SUIT_QCOLOR.get(label[-1], QColor(128, 128, 128))
    pm = QPixmap(CARD_W, CARD_H)
    pm.fill(QColor(30, 26, 40))
    p = QPainter(pm)
    p.setPen(color)
    p.drawRect(1, 1, CARD_W - 3, CARD_H - 3)
    p.setFont(QFont("Arial", 14, QFont.Weight.Bold))
    p.drawText(pm.rect(), Qt.AlignmentFlag.AlignCenter, label)
    p.end()
    return pm


def render_card_pixmap(label: str) -> QPixmap:
    """Return a `QPixmap` for the given card label, creating and caching it."""
    if label in _pixmap_cache:
        return _pixmap_cache[label]

    path = os.path.join(config.CARDS_DIR, _label_to_filename(label))
    if os.path.isfile(path):
        renderer = QSvgRenderer(path)
        if renderer.isValid():
            pm = QPixmap(CARD_W, CARD_H)
            pm.fill(Qt.GlobalColor.transparent)
            p = QPainter(pm)
            renderer.render(p)
            p.end()
            _pixmap_cache[label] = pm
            return pm

    pm = _make_fallback_pixmap(label)
    _pixmap_cache[label] = pm
    return pm

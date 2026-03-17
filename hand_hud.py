from PyQt6.QtGui import QColor

from card_assets import CARD_H, CARD_W, render_card_pixmap
from config import CARD_STICKY_FRAMES, CARD_VALUES

# Visual layout of the HUD card strip.
FADE_SPEED = 1.0
CARD_GAP = 10
TOP_MARGIN = 20

# Sort cards first by suit (S, H, C, D) then by rank.
_SUIT_ORDER = {"S": 0, "H": 1, "C": 2, "D": 3}


def _sort_key(label: str) -> tuple[int, int]:
    """Sorting key used to keep the HUD strip stable and readable."""
    return (_SUIT_ORDER.get(label[-1], 9), CARD_VALUES.get(label[:-1], 0))


class HandDisplay:
    """Tracks and paints a smoothed view of the detected hand."""

    def __init__(self) -> None:
        # Per‑card opacity and "miss" counters for fade‑out behaviour.
        self.card_opacities: dict[str, float] = {}
        self.card_miss_count: dict[str, int] = {}

    def update(self, detected_labels: list[str]) -> None:
        """Update internal state based on the latest frame's detected labels."""
        detected = set(detected_labels)

        # Fade in cards that are currently detected.
        for label in detected:
            if label not in self.card_opacities:
                self.card_opacities[label] = 0.0
            self.card_opacities[label] = min(
                1.0, self.card_opacities[label] + FADE_SPEED
            )
            self.card_miss_count[label] = 0

        # Fade out cards that have disappeared for a few frames.
        to_remove: list[str] = []
        for label in list(self.card_opacities):
            if label not in detected:
                self.card_miss_count[label] = self.card_miss_count.get(label, 0) + 1
                if self.card_miss_count[label] >= CARD_STICKY_FRAMES:
                    self.card_opacities[label] -= FADE_SPEED
                    if self.card_opacities[label] <= 0:
                        to_remove.append(label)

        for label in to_remove:
            del self.card_opacities[label]
            self.card_miss_count.pop(label, None)

    def paint(self, painter, frame_width: int) -> None:
        """Paint the HUD card strip using the current opacity map."""
        if not self.card_opacities:
            return

        sorted_labels = sorted(self.card_opacities, key=_sort_key)
        n = len(sorted_labels)
        total_w = n * CARD_W + (n - 1) * CARD_GAP
        start_x = max(0, (frame_width - total_w) // 2)
        y = TOP_MARGIN

        # Semi‑transparent background panel behind the cards.
        pad = 10
        painter.save()
        painter.setOpacity(0.7)
        painter.fillRect(
            start_x - pad,
            y - pad,
            total_w + pad * 2,
            CARD_H + pad * 2,
            QColor(20, 20, 30),
        )
        painter.restore()

        # Individual card sprites.
        for i, label in enumerate(sorted_labels):
            painter.save()
            painter.setOpacity(self.card_opacities[label])
            painter.drawPixmap(
                start_x + i * (CARD_W + CARD_GAP),
                y,
                render_card_pixmap(label),
            )
            painter.restore()

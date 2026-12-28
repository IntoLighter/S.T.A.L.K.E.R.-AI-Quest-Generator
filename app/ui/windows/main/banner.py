from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPaintEvent,
    QPixmap,
)
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from app.ui.utils.retranslate import RetranslateMixin
from app.utils.translation import ui


class WorkspaceBanner(RetranslateMixin, QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setFixedHeight(148)
        self.artwork = QPixmap(":/art/workspace-banner.jpg")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 0, 26, 0)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        title = QLabel("S.T.A.L.K.E.R.")
        title.setObjectName("bannerTitle")
        layout.addWidget(title)

        self.subtitle = QLabel()
        self.subtitle.setObjectName("bannerSubtitle")
        layout.addWidget(self.subtitle)
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.subtitle.setText(ui("AI Quest Generator"))

    def paintEvent(self, _event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )

        bounds = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        outline = QPainterPath()
        outline.addRoundedRect(bounds, 10, 10)
        painter.setClipPath(outline)
        painter.fillPath(outline, QColor("#252820"))

        if not self.artwork.isNull():
            art_bounds = bounds.adjusted(bounds.width() * 0.23, 0, 0, 0)
            source = QRectF(self.artwork.rect())
            source_height = source.width() * art_bounds.height() / art_bounds.width()
            source_width = source.height() * art_bounds.width() / art_bounds.height()
            crop = QRectF(
                0,
                0,
                min(source.width(), source_width),
                min(source.height(), source_height),
            )
            crop.moveCenter(source.center())
            painter.drawPixmap(art_bounds, self.artwork, crop)

        shade = QLinearGradient(bounds.topLeft(), bounds.topRight())
        shade.setColorAt(0, QColor("#252820"))
        shade.setColorAt(0.24, QColor("#252820"))
        shade.setColorAt(0.54, QColor(37, 40, 32, 126))
        shade.setColorAt(1, QColor(24, 27, 21, 14))
        painter.fillPath(outline, shade)
        painter.setClipping(False)
        painter.setPen(QColor("#4d5040"))
        painter.drawPath(outline)

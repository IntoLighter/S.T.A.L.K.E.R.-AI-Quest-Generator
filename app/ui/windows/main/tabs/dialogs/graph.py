from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QShowEvent,
    QWheelEvent,
)
from PySide6.QtWidgets import (
    QGraphicsPathItem,
    QGraphicsScene,
    QGraphicsView,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.generation.entities.dialogs import DialogPhrase, DialogSpeaker, PlannedDialog
from app.ui.dialog import BaseDialog
from app.utils.translation import ui

CARD_WIDTH = 260
COLUMN_GAP = 72
ROW_GAP = 24
PADDING = 12

MIN_SCALE = 0.1
MAX_SCALE = 3.0
ZOOM_FACTOR = 1.2
WHEEL_STEP = 120


class _GraphView(QGraphicsView):
    def __init__(self) -> None:
        super().__init__()
        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)

    def zoom(self, steps: float) -> None:
        scale = self.transform().m11()
        min_scale = min(MIN_SCALE, scale)
        factor = ZOOM_FACTOR**steps
        target = min(MAX_SCALE, max(min_scale, scale * factor))
        self.scale(target / scale, target / scale)

    def wheelEvent(self, event: QWheelEvent) -> None:
        self.zoom(event.angleDelta().y() / WHEEL_STEP)
        event.accept()

    def fit_graph(self) -> None:
        self.fitInView(self.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)
        if self.transform().m11() > 1:
            self.resetTransform()


class DialogGraph(BaseDialog):
    def __init__(
        self, planned: PlannedDialog, phrases: list[DialogPhrase], parent: QWidget
    ) -> None:
        super().__init__(parent)
        title = ui("Dialog graph")
        self.setWindowTitle(
            f"{title} - {planned.character_name} - {planned.scene.title}"
        )

        layout = QVBoxLayout(self)
        toolbar = QHBoxLayout()
        layout.addLayout(toolbar)
        self.view = _GraphView()
        layout.addWidget(self.view)

        toolbar.addWidget(QLabel(ui("Scroll to zoom, drag to pan.")))
        toolbar.addStretch()
        zoom_out = QPushButton("−")
        zoom_out.setAccessibleName(ui("Zoom out"))
        zoom_out.clicked.connect(lambda: self.view.zoom(-1))
        zoom_in = QPushButton("+")
        zoom_in.setAccessibleName(ui("Zoom in"))
        zoom_in.clicked.connect(lambda: self.view.zoom(1))
        fit = QPushButton(ui("Fit graph"))
        fit.clicked.connect(self.view.fit_graph)
        for button in (zoom_out, zoom_in, fit):
            toolbar.addWidget(button)

        self._build_tree(phrases, planned.character_name)

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        self.view.fit_graph()

    def _build_tree(self, phrases: list[DialogPhrase], character: str) -> None:
        nodes = {p.id: self._add_card(p, character) for p in phrases}
        heights: dict[str, float] = {}
        offsets: dict[str, float] = {}

        # The builder emits parents first. Measure each subtree from the leaves up.
        for phrase in reversed(phrases):
            replies = phrase.next_phrases
            span = sum(heights[key] for key in replies) + ROW_GAP * (len(replies) - 1)
            heights[phrase.id] = max(nodes[phrase.id].boundingRect().height(), span)
            offsets[phrase.id] = (heights[phrase.id] - span) / 2

        positions = {"0": (0.0, 0.0)}
        for phrase in phrases:
            key = phrase.id
            x, y = positions[key]
            node = nodes[key]
            center = y + heights[key] / 2
            node.setPos(x, center - node.boundingRect().height() / 2)
            child_y = y + offsets[key]
            for child in phrase.next_phrases:
                positions[child] = (x + CARD_WIDTH + COLUMN_GAP, child_y)
                child_y += heights[child] + ROW_GAP

        for phrase in phrases:
            for child in phrase.next_phrases:
                self._connect(nodes[phrase.id], nodes[child])

        bounds = self.view.scene().itemsBoundingRect()
        self.view.setSceneRect(bounds.adjusted(-24, -24, 24, 24))

    def _add_card(self, phrase: DialogPhrase, character: str) -> QGraphicsPathItem:
        player = phrase.speaker is DialogSpeaker.PLAYER
        speaker = ui("Player") if player else character
        palette = self.palette()
        dark = palette.base().color().lightness() < palette.text().color().lightness()
        if player:
            accent = QColor("#efbd73" if dark else "#92510b")
        else:
            accent = QColor("#8ecfbb" if dark else "#21695b")

        card = QGraphicsPathItem()
        scene = self.view.scene()
        scene.addItem(card)
        header = scene.addText(f"{speaker} - #{phrase.id}")
        font = header.font()
        font.setBold(True)
        header.setFont(font)
        header.setDefaultTextColor(accent)
        header.setPos(PADDING, PADDING)
        body = scene.addText(phrase.text)
        body.setDefaultTextColor(palette.text().color())

        for item in (header, body):
            item.setParentItem(card)
            item.document().setDocumentMargin(0)
            item.setTextWidth(CARD_WIDTH - 2 * PADDING)

        body.setPos(PADDING, header.y() + header.boundingRect().height() + 6)

        height = body.y() + body.boundingRect().height() + PADDING
        path = QPainterPath()
        path.addRoundedRect(QRectF(0, 0, CARD_WIDTH, height), 8, 8)
        card.setPath(path)
        card.setBrush(palette.button())
        card.setPen(QPen(accent, 1.5))
        return card

    def _connect(self, source: QGraphicsPathItem, target: QGraphicsPathItem) -> None:
        start = source.sceneBoundingRect().center() + QPointF(CARD_WIDTH / 2, 0)
        end = target.sceneBoundingRect().center() - QPointF(CARD_WIDTH / 2, 0)
        offset = QPointF(COLUMN_GAP / 2, 0)
        path = QPainterPath(start)
        path.cubicTo(start + offset, end - offset, end - QPointF(8, 0))
        pen = target.pen()
        scene = self.view.scene()
        scene.addPath(path, pen).setZValue(-1)
        arrow = QPolygonF([end, end - QPointF(9, 4), end - QPointF(9, -4)])
        scene.addPolygon(arrow, pen, pen.brush()).setZValue(-1)

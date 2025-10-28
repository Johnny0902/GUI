import sys
import numpy as np
from PyQt5 import QtWidgets
import pyqtgraph as pg
from scipy.interpolate import CubicHermiteSpline


class DraggablePoint(pg.ScatterPlotItem):
    def __init__(self, x, y, name, update_callback):
        super().__init__(
            x=[x], y=[y],
            size=15,
            brush=pg.mkBrush(0, 114, 189, 200),
            pen=pg.mkPen('w', width=1.5),
            symbol='o'
        )
        self.update_callback = update_callback
        self.dragging = False

    def mousePressEvent(self, event):
        if event.button() == 1:
            self.dragging = True
            event.accept()

    def mouseMoveEvent(self, event):
        if not self.dragging:
            event.ignore()
            return
        vb = self.getViewBox()
        if vb is None:
            return
        mouse_point = vb.mapSceneToView(event.scenePos())
        current_x = self.getData()[0][0]
        self.setData(x=[current_x], y=[mouse_point.y()])
        self.update_callback()
        event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == 1:
            self.dragging = False
            event.accept()


class GraphApp(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Time vs Theta - Points Are True Vertices")
        self.resize(800, 500)

        self.points = [
            #{'pos': [0, 0]},
            {'pos': [8, 0.2]},
            {'pos': [9, 0.3]},
            {'pos': [59, 0.25]},
            {'pos': [60, 0.25]},
        ]

        self.plot_widget = pg.PlotWidget()
        self.setCentralWidget(self.plot_widget)
        self.plot_widget.showGrid(x=True, y=True)
        self.plot_widget.setLabel('left', 'Theta')
        self.plot_widget.setLabel('bottom', 'Time')

        self.curve = self.plot_widget.plot([], [], pen=pg.mkPen((255, 255, 0), width=2))
        self.point_items = []
        self.add_points()
        self.update_curve()

    def add_points(self):
        for p in self.points:
            item = DraggablePoint(p['pos'][0], p['pos'][1], "", self.update_curve)
            self.plot_widget.addItem(item)
            self.point_items.append(item)

    def update_curve(self):
        xs = [p.getData()[0][0] for p in self.point_items]
        ys = [p.getData()[1][0] for p in self.point_items]
        xs, ys = zip(*sorted(zip(xs, ys), key=lambda t: t[0]))

        # Zero slope (flat tangent) at every vertex
        dydx = np.zeros_like(xs)

        spline = CubicHermiteSpline(xs, ys, dydx)
        x_new = np.linspace(min(xs), max(xs), 400)
        y_new = spline(x_new)
        self.curve.setData(x_new, y_new)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = GraphApp()
    win.show()
    sys.exit(app.exec_())

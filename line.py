import sys
from PyQt5 import QtWidgets
import pyqtgraph as pg


class DraggablePoint(pg.ScatterPlotItem):
    def __init__(self, x, y, name, update_callback):
        super().__init__(
            x=[x], y=[y],
            size=15,
            brush=pg.mkBrush(0, 114, 189, 200),
            pen=pg.mkPen('w', width=1.5),
            symbol='o'
        )
        self.point_name = name
        self.update_callback = update_callback
        self.dragging = False

    def mousePressEvent(self, event):
        if event.button() == 1:  # left mouse
            self.dragging = True
            event.accept()
        else:
            event.ignore()

    def mouseMoveEvent(self, event):
        if not self.dragging:
            event.ignore()
            return

        vb = self.getViewBox()
        if vb is None:
            return

        # Map scene position to plot coordinates
        mouse_point = vb.mapSceneToView(event.scenePos())

        # Keep x constant — only vertical movement
        current_x = self.getData()[0][0]
        self.setData(x=[current_x], y=[mouse_point.y()])

        # Update the line
        self.update_callback()
        event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == 1 and self.dragging:
            self.dragging = False
            event.accept()
        else:
            event.ignore()


class GraphApp(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Time vs Theta - Straight Line (Draggable Points)")
        self.resize(800, 500)

        # Initial points (time, theta)
        self.points = [
            {'name': 'stance flexion', 'pos': [8, 0.2]},
            {'name': 'stance extension', 'pos': [9, 0.3]},
            {'name': 'swing flexion', 'pos': [59, 0.25]},
            {'name': 'swing extension', 'pos': [60, 0.25]}
        ]

        # Set up the plot
        self.plot_widget = pg.PlotWidget()
        self.setCentralWidget(self.plot_widget)
        self.plot_widget.showGrid(x=True, y=True)
        self.plot_widget.setLabel('left', 'Theta')
        self.plot_widget.setLabel('bottom', 'Time')

        # Line connecting the points
        self.curve = self.plot_widget.plot([], [], pen=pg.mkPen((255, 255, 0), width=2))
        self.point_items = []

        self.add_points()
        self.update_curve()

    def add_points(self):
        for p in self.points:
            item = DraggablePoint(p['pos'][0], p['pos'][1], p['name'], self.update_curve)
            self.plot_widget.addItem(item)
            self.point_items.append(item)

    def update_curve(self):
        xs = [item.getData()[0][0] for item in self.point_items]
        ys = [item.getData()[1][0] for item in self.point_items]

        # Sort by x-value to maintain order
        xs, ys = zip(*sorted(zip(xs, ys), key=lambda t: t[0]))

        self.curve.setData(xs, ys)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = GraphApp()
    win.show()
    sys.exit(app.exec_())

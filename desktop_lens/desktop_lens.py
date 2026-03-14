import sys
import requests
import webbrowser
from PyQt5 import QtWidgets, QtCore, QtGui
from pynput import keyboard

# Using catbox.moe for temporary image hosting
CATBOX_API_URL = "https://catbox.moe/user/api.php"

class ScreenToLens(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.FramelessWindowHint | QtCore.Qt.Tool)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setCursor(QtCore.Qt.CrossCursor)
        self.original_pixmap = None
        self.begin_point = QtCore.QPoint()
        self.end_point = QtCore.QPoint()
        self.is_selecting = False

    def capture_screen(self):
        # Capture the entire virtual desktop to support multiple monitors
        desktop = QtWidgets.QApplication.desktop()
        rect = desktop.geometry()
        self.setGeometry(rect)
        screen = QtWidgets.QApplication.primaryScreen()
        self.original_pixmap = screen.grabWindow(desktop.winId(), rect.x(), rect.y(), rect.width(), rect.height())

    def paintEvent(self, event):
        if not self.original_pixmap:
            return
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.drawPixmap(self.rect(), self.original_pixmap)
        
        # Darken the screen
        overlay_color = QtGui.QColor(0, 0, 0, 120)
        painter.fillRect(self.rect(), overlay_color)
        
        # Draw instruction text
        painter.setPen(QtGui.QColor(255, 255, 255))
        font = QtGui.QFont("Segoe UI", 16)
        painter.setFont(font)
        text = "Select an area to search with Google Lens"
        
        text_rect = painter.fontMetrics().boundingRect(text)
        x = (self.width() - text_rect.width()) // 2
        y = 80 # A bit down from the top
        
        # Add a subtle background to the text for better readability
        padding = 10
        bg_rect = QtCore.QRect(x - padding, y - text_rect.height() - padding + 5, 
                               text_rect.width() + padding * 2, text_rect.height() + padding * 2)
        text_bg_color = QtGui.QColor(0, 0, 0, 150)
        
        # Draw rounded rectangle background
        path = QtGui.QPainterPath()
        path.addRoundedRect(QtCore.QRectF(bg_rect), 8, 8)
        painter.fillPath(path, text_bg_color)
        
        # Draw text
        painter.drawText(x, y, text)

        if self.is_selecting and not self.begin_point.isNull() and not self.end_point.isNull():
            selection_rect = QtCore.QRect(self.begin_point, self.end_point).normalized()
            # Clear darkness inside the selection to reveal original image
            painter.setCompositionMode(QtGui.QPainter.CompositionMode_Clear)
            painter.fillRect(selection_rect, QtCore.Qt.transparent)
            
            painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceOver)
            painter.drawPixmap(selection_rect, self.original_pixmap, selection_rect)

            # Draw white border corners (similar to Google Lens)
            pen = QtGui.QPen(QtGui.QColor(255, 255, 255), 4, QtCore.Qt.SolidLine)
            pen.setCapStyle(QtCore.Qt.RoundCap)
            painter.setPen(pen)
            
            l = selection_rect.left()
            r = selection_rect.right()
            t = selection_rect.top()
            b = selection_rect.bottom()
            
            # Draw corner brackets
            corner_length = min(20, selection_rect.width() // 4, selection_rect.height() // 4)
            if corner_length > 0:
                # Top left
                painter.drawLine(l, t, l + corner_length, t)
                painter.drawLine(l, t, l, t + corner_length)
                # Top right
                painter.drawLine(r, t, r - corner_length, t)
                painter.drawLine(r, t, r, t + corner_length)
                # Bottom left
                painter.drawLine(l, b, l + corner_length, b)
                painter.drawLine(l, b, l, b - corner_length)
                # Bottom right
                painter.drawLine(r, b, r - corner_length, b)
                painter.drawLine(r, b, r, b - corner_length)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.begin_point = event.pos()
            self.end_point = self.begin_point
            self.is_selecting = True
            self.update()
        elif event.button() == QtCore.Qt.RightButton:
            # Cancel selection on right click
            self.is_selecting = False
            self.hide()

    def mouseMoveEvent(self, event):
        if self.is_selecting:
            self.end_point = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.is_selecting = False
            selection_rect = QtCore.QRect(self.begin_point, self.end_point).normalized()
            self.hide()
            
            # Require a minimum size to avoid accidental clicks
            if selection_rect.width() > 10 and selection_rect.height() > 10:
                cropped_pixmap = self.original_pixmap.copy(selection_rect)
                self.process_image(cropped_pixmap)

    def keyPressEvent(self, event):
        if event.key() == QtCore.Qt.Key_Escape:
            self.hide()

    def process_image(self, pixmap):
        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
        try:
            byte_array = QtCore.QByteArray()
            buffer = QtCore.QBuffer(byte_array)
            buffer.open(QtCore.QIODevice.WriteOnly)
            pixmap.save(buffer, "PNG")
            image_bytes = buffer.data()
            
            print("Uploading image to catbox.moe...")
            files = {
                'reqtype': (None, 'fileupload'),
                'fileToUpload': ('image.png', image_bytes, 'image/png')
            }
            
            response = requests.post(CATBOX_API_URL, files=files, timeout=10)
            if response.status_code == 200:
                image_url = response.text.strip()
                print(f"Uploaded successfully: {image_url}")
                lens_url = f"https://lens.google.com/upload?ep=ccm&s=&url={image_url}"
                webbrowser.open(lens_url)
            else:
                print(f"Failed to upload. Status code: {response.status_code}")
        except Exception as e:
            print(f"Error during upload: {e}")
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()


class LensApp(QtWidgets.QApplication):
    show_overlay_signal = QtCore.pyqtSignal()

    def __init__(self, argv):
        super().__init__(argv)
        self.setQuitOnLastWindowClosed(False)
        self.overlay = None
        self.show_overlay_signal.connect(self.show_overlay)

    @QtCore.pyqtSlot()
    def show_overlay(self):
        if self.overlay is None:
            self.overlay = ScreenToLens()
        self.overlay.capture_screen()
        self.overlay.showFullScreen()
        self.overlay.activateWindow()

def main():
    app = LensApp(sys.argv)
    
    def on_activate():
        print("Hotkey pressed! Showing overlay...")
        app.show_overlay_signal.emit()

    hotkey_listener = keyboard.GlobalHotKeys({
        '<ctrl>+<shift>+l': on_activate
    })
    hotkey_listener.start()

    print("DesktopLens is running in the background.")
    print("Press Ctrl+Shift+L to capture and search with Google Lens.")
    print("Right-click or press Esc while selecting to cancel.")
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()

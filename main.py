import sys
import os
import traceback

# Add project root directory to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from src.ui.theme import DARK_STYLESHEET
from src.ui.main_window import MainWindow

def handle_exception(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    error_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    print(f"Unhandled Exception:\n{error_msg}", file=sys.stderr)

    # If QApplication is running, show a pop-up dialog
    app = QApplication.instance()
    if app:
        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Critical)
        msg_box.setWindowTitle("Application Error")
        msg_box.setText("An unexpected error occurred in Tiffin Hisab.")
        msg_box.setInformativeText(str(exc_value))
        msg_box.setDetailedText(error_msg)
        msg_box.exec()

def main():
    sys.excepthook = handle_exception

    app = QApplication(sys.argv)
    app.setApplicationName("Tiffin Hisab")
    app.setOrganizationName("Tiffin Hisab Desktop")

    # Apply Dark Theme Stylesheet
    app.setStyleSheet(DARK_STYLESHEET)

    # Set Window / App Icon
    icon_path = os.path.join(BASE_DIR, "assets", "app_icon.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()

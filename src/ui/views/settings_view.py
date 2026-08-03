from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QFrame, QMessageBox, QGroupBox
)
from PySide6.QtCore import Qt
from src.services.settings_service import SettingsService
from src.database.connection import get_default_db_path

class SettingsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Title
        title_lbl = QLabel("⚙️ Application Settings")
        title_lbl.setStyleSheet("font-size: 20px; font-weight: 800; color: #F8FAFC;")
        layout.addWidget(title_lbl)

        # Currency Setting Box
        curr_box = QGroupBox("Currency & Preferences")
        curr_layout = QVBoxLayout(curr_box)
        curr_layout.setSpacing(12)

        curr_layout.addWidget(QLabel("Currency Symbol:"))
        self.symbol_input = QLineEdit()
        self.symbol_input.setPlaceholderText("e.g. ₹ or Rs. or $")
        curr_layout.addWidget(self.symbol_input)

        save_curr_btn = QPushButton("Save Preferences")
        save_curr_btn.clicked.connect(self._on_save_currency)
        curr_layout.addWidget(save_curr_btn)

        layout.addWidget(curr_box)

        # Database Storage Info Box
        db_box = QGroupBox("Local Database Path")
        db_layout = QVBoxLayout(db_box)
        db_layout.setSpacing(10)

        db_path_str = get_default_db_path()
        self.db_path_label = QLabel(f"<b>Database File:</b><br><code style='color:#3B82F6;'>{db_path_str}</code>")
        self.db_path_label.setWordWrap(True)
        db_layout.addWidget(self.db_path_label)

        db_info_lbl = QLabel("• All data is stored 100% locally on your computer in SQLite.<br>• No internet connection is ever required.<br>• Uninstalling keeps your database safe in AppData unless manually deleted.")
        db_info_lbl.setStyleSheet("color: #94A3B8; font-size: 12px;")
        db_layout.addWidget(db_info_lbl)

        layout.addWidget(db_box)

        # Application Credits Box
        app_box = QGroupBox("About Tiffin Hisab")
        app_layout = QVBoxLayout(app_box)
        
        ver_info = QLabel("<b>Tiffin Hisab</b> v1.0.0<br>Built for Windows Desktop using Python 3.12, PySide6 Qt, SQLite & SQLAlchemy.")
        ver_info.setStyleSheet("color: #94A3B8; font-size: 13px;")
        app_layout.addWidget(ver_info)

        layout.addWidget(app_box)

        layout.addStretch()

    def refresh_data(self):
        curr = SettingsService.get_currency_symbol()
        self.symbol_input.setText(curr)
        self.db_path_label.setText(f"<b>Database File:</b><br><code style='color:#3B82F6;'>{get_default_db_path()}</code>")

    def _on_save_currency(self):
        sym = self.symbol_input.text().strip()
        if not sym:
            QMessageBox.warning(self, "Validation Error", "Currency symbol cannot be empty.")
            return

        SettingsService.set_currency_symbol(sym)
        QMessageBox.information(self, "Settings Saved", f"Currency symbol updated to '{sym}'.")

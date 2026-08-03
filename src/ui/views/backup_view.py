from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGroupBox, QFileDialog, QMessageBox, QFrame
)
from PySide6.QtCore import Qt
from src.services.backup_service import BackupService
from src.ui.components.confirm_dialog import ConfirmDialog
from src.database.connection import get_default_db_path

class BackupView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        title_lbl = QLabel("💾 Backup & Restore Database")
        title_lbl.setStyleSheet("font-size: 20px; font-weight: 800; color: #F8FAFC;")
        layout.addWidget(title_lbl)

        # Backup Box
        backup_box = QGroupBox("Backup Local Database")
        b_layout = QVBoxLayout(backup_box)
        b_layout.setSpacing(12)

        b_desc = QLabel("Export a copy of your SQLite database file to an external drive or folder for safekeeping.")
        b_desc.setStyleSheet("color: #94A3B8; font-size: 13px;")
        b_layout.addWidget(b_desc)

        backup_btn = QPushButton("💾  Create Database Backup")
        backup_btn.setCursor(Qt.PointingHandCursor)
        backup_btn.setStyleSheet("font-size: 14px; font-weight: 700; padding: 10px 16px;")
        backup_btn.clicked.connect(self._on_backup)
        b_layout.addWidget(backup_btn)

        layout.addWidget(backup_box)

        # Restore Box
        restore_box = QGroupBox("Restore Database from Backup")
        r_layout = QVBoxLayout(restore_box)
        r_layout.setSpacing(12)

        r_desc = QLabel("⚠️ Restoring a database file will overwrite all current entries and people data with the selected backup file.")
        r_desc.setStyleSheet("color: #EF4444; font-size: 13px; font-weight: 600;")
        r_layout.addWidget(r_desc)

        restore_btn = QPushButton("📂  Restore Database from File")
        restore_btn.setObjectName("btn_danger")
        restore_btn.setCursor(Qt.PointingHandCursor)
        restore_btn.setStyleSheet("font-size: 14px; font-weight: 700; padding: 10px 16px;")
        restore_btn.clicked.connect(self._on_restore)
        r_layout.addWidget(restore_btn)

        layout.addWidget(restore_box)

        layout.addStretch()

    def refresh_data(self):
        pass

    def _on_backup(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Database Backup",
            "TiffinHisab_Backup.db",
            "Database Backup Files (*.db *.bak);;All Files (*)"
        )
        if path:
            success, msg = BackupService.backup_database(path)
            if success:
                QMessageBox.information(self, "Backup Successful", msg)
            else:
                QMessageBox.critical(self, "Backup Failed", msg)

    def _on_restore(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Backup File to Restore",
            "",
            "Database Backup Files (*.db *.bak);;All Files (*)"
        )
        if path:
            confirm = ConfirmDialog(
                "Confirm Database Restore",
                f"Are you sure you want to replace your current database with:\n{path}?\n\nThis action cannot be undone!",
                is_danger=True,
                parent=self
            )
            if confirm.exec() == ConfirmDialog.Accepted:
                success, msg = BackupService.restore_database(path)
                if success:
                    QMessageBox.information(self, "Restore Successful", msg)
                else:
                    QMessageBox.critical(self, "Restore Failed", msg)

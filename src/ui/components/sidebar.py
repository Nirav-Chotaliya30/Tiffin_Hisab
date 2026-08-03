from PySide6.QtWidgets import QFrame, QVBoxLayout, QPushButton, QLabel, QHBoxLayout, QButtonGroup
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap, QIcon
import os

class Sidebar(QFrame):
    page_changed = Signal(int) # Emits index of page

    NAV_ITEMS = [
        ("Dashboard", "📊"),
        ("Manage People", "👥"),
        ("Add Daily Entry", "🍱"),
        ("History", "📜"),
        ("Person Summary", "👤"),
        ("Monthly Report", "📅"),
        ("Settlement", "💰"),
        ("Settings", "⚙️"),
        ("Backup & Restore", "💾"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(230)
        self.setStyleSheet("""
            Sidebar {
                background-color: #0B1120;
                border-right: 1px solid #1E293B;
            }
            QPushButton {
                background-color: transparent;
                color: #94A3B8;
                border: none;
                border-radius: 6px;
                padding: 12px 16px;
                font-size: 13px;
                font-weight: 600;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #1E293B;
                color: #F8FAFC;
            }
            QPushButton:checked {
                background-color: #2563EB;
                color: #FFFFFF;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 16, 12, 16)
        layout.setSpacing(6)

        # Brand header
        brand_box = QHBoxLayout()
        brand_box.setContentsMargins(6, 4, 6, 12)
        
        logo_label = QLabel("🍱")
        logo_label.setStyleSheet("font-size: 26px;")
        brand_box.addWidget(logo_label)

        title_box = QVBoxLayout()
        title_box.setSpacing(0)
        app_title = QLabel("Tiffin Hisab")
        app_title.setStyleSheet("color: #F8FAFC; font-size: 16px; font-weight: 800;")
        app_sub = QLabel("Daily Expense Manager")
        app_sub.setStyleSheet("color: #64748B; font-size: 11px; font-weight: 500;")
        title_box.addWidget(app_title)
        title_box.addWidget(app_sub)

        brand_box.addLayout(title_box)
        brand_box.addStretch()
        layout.addLayout(brand_box)

        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("background-color: #1E293B; max-height: 1px;")
        layout.addWidget(divider)
        layout.addSpacing(10)

        # Navigation buttons
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        self.buttons = []

        for idx, (name, icon) in enumerate(self.NAV_ITEMS):
            btn = QPushButton(f"{icon}  {name}")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            if idx == 0:
                btn.setChecked(True)

            self.button_group.addButton(btn, idx)
            self.buttons.append(btn)
            layout.addWidget(btn)

        self.button_group.idClicked.connect(self._on_btn_clicked)

        layout.addStretch()

        # Footer badge
        ver_label = QLabel("v1.0.0  •  Offline Ready")
        ver_label.setAlignment(Qt.AlignCenter)
        ver_label.setStyleSheet("color: #475569; font-size: 11px; font-weight: 500;")
        layout.addWidget(ver_label)

    def _on_btn_clicked(self, page_id: int):
        self.page_changed.emit(page_id)

    def set_active_page(self, index: int):
        if 0 <= index < len(self.buttons):
            self.buttons[index].setChecked(True)

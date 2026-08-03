from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, Signal, QDate

class HeaderBar(QFrame):
    refresh_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(64)
        self.setStyleSheet("""
            HeaderBar {
                background-color: #0B1120;
                border-bottom: 1px solid #1E293B;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)

        # Page Title Label
        self.title_label = QLabel("Dashboard")
        self.title_label.setStyleSheet("color: #F8FAFC; font-size: 20px; font-weight: 800;")
        layout.addWidget(self.title_label)

        layout.addStretch()

        # Date Display Badge
        curr_date_str = QDate.currentDate().toString("dd MMMM yyyy (ddd)")
        date_badge = QLabel(f"📅  {curr_date_str}")
        date_badge.setStyleSheet("""
            background-color: #1E293B;
            color: #E2E8F0;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 8px 14px;
            font-size: 13px;
            font-weight: 600;
        """)
        layout.addWidget(date_badge)

        # Refresh Button
        self.refresh_btn = QPushButton("🔄  Refresh (F5)")
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #1E293B;
                color: #38BDF8;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 8px 14px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2563EB;
                color: #FFFFFF;
                border-color: #3B82F6;
            }
        """)
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(lambda: self.refresh_requested.emit())
        layout.addWidget(self.refresh_btn)

    def set_title(self, title: str):
        self.title_label.setText(title)

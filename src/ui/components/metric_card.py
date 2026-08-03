from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QHBoxLayout
from PySide6.QtCore import Qt

class MetricCard(QFrame):
    def __init__(self, title: str, value: str, icon_str: str = "📊", accent_color: str = "#3B82F6", parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.StyledPanel)
        self.setStyleSheet(f"""
            MetricCard {{
                background-color: #1E293B;
                border: 1px solid #334155;
                border-left: 4px solid {accent_color};
                border-radius: 8px;
            }}
            MetricCard:hover {{
                border-color: {accent_color};
                background-color: #243044;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(6)

        # Top row: Icon + Title
        top_layout = QHBoxLayout()
        top_layout.setSpacing(8)

        icon_label = QLabel(icon_str)
        icon_label.setStyleSheet("font-size: 20px;")
        top_layout.addWidget(icon_label)

        title_label = QLabel(title)
        title_label.setStyleSheet("color: #94A3B8; font-size: 13px; font-weight: 600;")
        top_layout.addWidget(title_label)
        top_layout.addStretch()

        layout.addLayout(top_layout)

        # Value
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(f"color: #F8FAFC; font-size: 24px; font-weight: 700;")
        layout.addWidget(self.value_label)

    def set_value(self, new_value: str):
        self.value_label.setText(new_value)

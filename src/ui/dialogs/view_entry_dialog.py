from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt
from src.services.entry_service import EntryService
from src.utils.helpers import format_date

class ViewEntryDialog(QDialog):
    def __init__(self, entry_id: int, parent=None):
        super().__init__(parent)
        self.entry_id = entry_id
        self.setWindowTitle(f"Daily Entry Details - #{entry_id}")
        self.setFixedWidth(520)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        entry = EntryService.get_entry_by_id(entry_id)
        if not entry:
            layout.addWidget(QLabel("Entry not found."))
            return

        # Header info card
        card = QFrame()
        card.setStyleSheet("""
            background-color: #1E293B;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 12px;
        """)
        c_layout = QVBoxLayout(card)
        c_layout.setSpacing(6)

        date_str = format_date(entry.entry_date)
        total_bill = entry.total_food_bill + entry.chhas_amount

        c_layout.addWidget(QLabel(f"<b>Date:</b> {date_str}  |  <b>Tiffins:</b> {entry.num_tiffins}"))
        c_layout.addWidget(QLabel(f"<b>Food Bill:</b> ₹{entry.total_food_bill:.2f}  |  <b>Chhas:</b> ₹{entry.chhas_amount:.2f}"))
        c_layout.addWidget(QLabel(f"<b>Total Expense:</b> <span style='color:#3B82F6; font-size:15px; font-weight:bold;'>₹{total_bill:.2f}</span>"))
        if entry.notes:
            c_layout.addWidget(QLabel(f"<b>Notes:</b> {entry.notes}"))

        layout.addWidget(card)

        # Participants table header label
        layout.addWidget(QLabel(f"<b>Participants ({entry.num_participants} People):</b>"))

        # Table
        self.table = QTableWidget(len(entry.participants), 4)
        self.table.setHorizontalHeaderLabels(["Participant Name", "Food Share", "Chhas Share", "Total Share"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)

        for row_idx, p in enumerate(entry.participants):
            p_name = p.person.name if p.person else "Unknown"
            self.table.setItem(row_idx, 0, QTableWidgetItem(p_name))
            self.table.setItem(row_idx, 1, QTableWidgetItem(f"₹{p.food_share:.2f}"))
            self.table.setItem(row_idx, 2, QTableWidgetItem(f"₹{p.chhas_share:.2f}"))

            tot_item = QTableWidgetItem(f"₹{p.total_share:.2f}")
            tot_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 3, tot_item)

        layout.addWidget(self.table)

        # Close button
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = QPushButton("Close")
        close_btn.setObjectName("btn_secondary")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)

        layout.addLayout(btn_layout)

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QTableWidget, QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt, Signal
from src.ui.components.metric_card import MetricCard
from src.services.report_service import ReportService
from src.services.entry_service import EntryService
from src.utils.helpers import format_date

class DashboardView(QWidget):
    navigate_requested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Welcome / Banner
        banner = QFrame()
        banner.setStyleSheet("""
            background-color: #1E293B;
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 16px;
        """)
        b_layout = QHBoxLayout(banner)
        
        info_box = QVBoxLayout()
        info_box.setSpacing(4)
        welcome_lbl = QLabel("Welcome to Tiffin Hisab 👋")
        welcome_lbl.setStyleSheet("font-size: 20px; font-weight: 800; color: #F8FAFC;")
        sub_lbl = QLabel("Easily track, split, and settle daily tiffin & chhas expenses with friends.")
        sub_lbl.setStyleSheet("font-size: 13px; color: #94A3B8;")
        info_box.addWidget(welcome_lbl)
        info_box.addWidget(sub_lbl)
        b_layout.addLayout(info_box)
        b_layout.addStretch()

        quick_entry_btn = QPushButton("🍱  + Add Daily Entry")
        quick_entry_btn.setCursor(Qt.PointingHandCursor)
        quick_entry_btn.setStyleSheet("""
            background-color: #2563EB;
            color: #FFFFFF;
            font-weight: 700;
            padding: 10px 20px;
            font-size: 14px;
            border-radius: 8px;
        """)
        quick_entry_btn.clicked.connect(lambda: self.navigate_requested.emit(2)) # Navigate to Add Entry tab (idx 2)
        b_layout.addWidget(quick_entry_btn)

        layout.addWidget(banner)

        # Metric Cards Row
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(14)

        self.card_expense = MetricCard("THIS MONTH EXPENSE", "₹0.00", "💰", "#2563EB")
        self.card_tiffins = MetricCard("THIS MONTH TIFFINS", "0", "🍱", "#10B981")
        self.card_people = MetricCard("ACTIVE FRIENDS", "0", "👥", "#06B6D4")
        self.card_pending = MetricCard("PENDING SETTLEMENT", "₹0.00", "⏳", "#F59E0B")

        metrics_layout.addWidget(self.card_expense)
        metrics_layout.addWidget(self.card_tiffins)
        metrics_layout.addWidget(self.card_people)
        metrics_layout.addWidget(self.card_pending)

        layout.addLayout(metrics_layout)

        # Recent Activity Table Header
        recent_header = QHBoxLayout()
        r_title = QLabel("Recent Entries")
        r_title.setStyleSheet("font-size: 16px; font-weight: 700; color: #F8FAFC;")
        recent_header.addWidget(r_title)
        recent_header.addStretch()

        view_all_btn = QPushButton("View All History 📜")
        view_all_btn.setObjectName("btn_secondary")
        view_all_btn.setCursor(Qt.PointingHandCursor)
        view_all_btn.clicked.connect(lambda: self.navigate_requested.emit(3)) # History tab (idx 3)
        recent_header.addWidget(view_all_btn)

        layout.addLayout(recent_header)

        # Recent entries table
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["ID", "Date", "Tiffins", "Total Bill", "Participants", "Per Person Total"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

    def refresh_data(self):
        m = ReportService.get_dashboard_metrics()
        self.card_expense.set_value(f"₹{m['monthly_expense']:,.2f}")
        self.card_tiffins.set_value(str(m['monthly_tiffins']))
        self.card_people.set_value(str(m['active_people']))
        self.card_pending.set_value(f"₹{m['pending_settlement']:,.2f}")

        entries = EntryService.get_entries(limit=6)
        self.table.setRowCount(0)
        for row_idx, e in enumerate(entries):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(f"#{e.id}"))
            self.table.setItem(row_idx, 1, QTableWidgetItem(format_date(e.entry_date)))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(e.num_tiffins)))

            tot_bill = e.total_food_bill + e.chhas_amount
            self.table.setItem(row_idx, 3, QTableWidgetItem(f"₹{tot_bill:.2f}"))
            
            p_names = ", ".join([p.person.name for p in e.participants if p.person])
            self.table.setItem(row_idx, 4, QTableWidgetItem(p_names))

            per_p_item = QTableWidgetItem(f"₹{e.total_per_person:.2f}")
            per_p_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 5, per_p_item)

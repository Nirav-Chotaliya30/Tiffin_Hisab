from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog, QMessageBox, QFrame
)
from PySide6.QtCore import Qt
from src.services.people_service import PeopleService
from src.services.settlement_service import SettlementService
from src.ui.components.metric_card import MetricCard
from src.utils.excel_exporter import ExcelExporter
from src.utils.pdf_exporter import PDFExporter
from src.utils.helpers import format_date

class PersonSummaryView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Header Selector & Export Bar
        top_bar = QHBoxLayout()
        top_bar.setSpacing(12)

        top_bar.addWidget(QLabel("Select Person:"))
        self.person_combo = QComboBox()
        self.person_combo.currentIndexChanged.connect(self._on_person_selected)
        top_bar.addWidget(self.person_combo, stretch=2)

        top_bar.addStretch()

        pdf_btn = QPushButton("📄  Export PDF")
        pdf_btn.setObjectName("btn_secondary")
        pdf_btn.setCursor(Qt.PointingHandCursor)
        pdf_btn.clicked.connect(self._on_export_pdf)
        top_bar.addWidget(pdf_btn)

        excel_btn = QPushButton("📥  Export Excel")
        excel_btn.setCursor(Qt.PointingHandCursor)
        excel_btn.clicked.connect(self._on_export_excel)
        top_bar.addWidget(excel_btn)

        layout.addLayout(top_bar)

        # Summary Metric Cards
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(12)

        self.card_food = MetricCard("TOTAL FOOD SHARE", "₹0.00", "🍲", "#3B82F6")
        self.card_chhas = MetricCard("TOTAL CHHAS SHARE", "₹0.00", "🥛", "#06B6D4")
        self.card_total = MetricCard("GRAND TOTAL OWED", "₹0.00", "💰", "#F59E0B")
        self.card_balance = MetricCard("REMAINING BALANCE", "₹0.00", "⚖️", "#10B981")

        metrics_layout.addWidget(self.card_food)
        metrics_layout.addWidget(self.card_chhas)
        metrics_layout.addWidget(self.card_total)
        metrics_layout.addWidget(self.card_balance)

        layout.addLayout(metrics_layout)

        # Table Header
        layout.addWidget(QLabel("Participation Ledger History"))

        # Ledger Table
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            "Date", "Tiffins Count", "Food Share", "Chhas Share", "Total Share"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table)

        self.current_summary = {}

    def refresh_data(self):
        self.person_combo.blockSignals(True)
        self.person_combo.clear()
        people = PeopleService.get_all_people(include_disabled=True)
        for p in people:
            self.person_combo.addItem(f"{p.name} {'(Disabled)' if not p.is_active else ''}", p.id)
        self.person_combo.blockSignals(False)

        if people:
            self._on_person_selected()

    def _on_person_selected(self):
        person_id = self.person_combo.currentData()
        if not person_id:
            return

        self.current_summary = SettlementService.get_person_summary(person_id)
        s = self.current_summary

        self.card_food.set_value(f"₹{s.get('total_food', 0):,.2f}")
        self.card_chhas.set_value(f"₹{s.get('total_chhas', 0):,.2f}")
        self.card_total.set_value(f"₹{s.get('grand_total', 0):,.2f}")
        self.card_balance.set_value(f"₹{s.get('remaining_balance', 0):,.2f}")

        parts = s.get("participations", [])
        self.table.setRowCount(0)
        for row_idx, p in enumerate(parts):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(format_date(p["date"])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(p["num_tiffins"])))
            self.table.setItem(row_idx, 2, QTableWidgetItem(f"₹{p['food_share']:.2f}"))
            self.table.setItem(row_idx, 3, QTableWidgetItem(f"₹{p['chhas_share']:.2f}"))

            tot_item = QTableWidgetItem(f"₹{p['total_share']:.2f}")
            tot_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 4, tot_item)

    def _on_export_pdf(self):
        if not self.current_summary:
            return
        p_name = self.current_summary.get("person_name", "Person")
        default_file = f"Summary_{p_name.replace(' ', '_')}.pdf"
        path, _ = QFileDialog.getSaveFileName(self, "Export Person Summary PDF", default_file, "PDF Files (*.pdf)")
        if path:
            try:
                PDFExporter.export_person_summary_to_pdf(self.current_summary, path)
                QMessageBox.information(self, "Export Complete", f"Saved PDF to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", str(e))

    def _on_export_excel(self):
        if not self.current_summary:
            return
        p_name = self.current_summary.get("person_name", "Person")
        default_file = f"Summary_{p_name.replace(' ', '_')}.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "Export Person Summary Excel", default_file, "Excel Files (*.xlsx)")
        if path:
            try:
                ExcelExporter.export_person_summary_to_excel(self.current_summary, path)
                QMessageBox.information(self, "Export Complete", f"Saved Excel to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", str(e))

import calendar
from datetime import date
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSpinBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt
from src.services.report_service import ReportService
from src.ui.components.metric_card import MetricCard
from src.utils.excel_exporter import ExcelExporter
from src.utils.pdf_exporter import PDFExporter

class MonthlyReportView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Filters & Export Bar
        top_bar = QHBoxLayout()
        top_bar.setSpacing(12)

        top_bar.addWidget(QLabel("Month:"))
        self.month_combo = QComboBox()
        months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        for idx, m in enumerate(months, 1):
            self.month_combo.addItem(m, idx)

        # Default current month
        today = date.today()
        self.month_combo.setCurrentIndex(today.month - 1)
        self.month_combo.currentIndexChanged.connect(self._on_filter_changed)
        top_bar.addWidget(self.month_combo)

        top_bar.addWidget(QLabel("Year:"))
        self.year_spin = QSpinBox()
        self.year_spin.setRange(2020, 2100)
        self.year_spin.setValue(today.year)
        self.year_spin.valueChanged.connect(self._on_filter_changed)
        top_bar.addWidget(self.year_spin)

        top_bar.addStretch()

        pdf_btn = QPushButton("📄 Export PDF")
        pdf_btn.setObjectName("btn_secondary")
        pdf_btn.setCursor(Qt.PointingHandCursor)
        pdf_btn.clicked.connect(self._on_export_pdf)
        top_bar.addWidget(pdf_btn)

        excel_btn = QPushButton("📥 Export Excel")
        excel_btn.setCursor(Qt.PointingHandCursor)
        excel_btn.clicked.connect(self._on_export_excel)
        top_bar.addWidget(excel_btn)

        layout.addLayout(top_bar)

        # Metric Cards Row
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(12)

        self.card_total_exp = MetricCard("TOTAL EXPENSE", "₹0.00", "💰", "#2563EB")
        self.card_food_exp = MetricCard("FOOD EXPENSE", "₹0.00", "🍲", "#3B82F6")
        self.card_chhas_exp = MetricCard("CHHAS EXPENSE", "₹0.00", "🥛", "#06B6D4")
        self.card_avg_daily = MetricCard("DAILY AVG EXPENSE", "₹0.00", "📈", "#10B981")
        self.card_tiffins = MetricCard("TOTAL TIFFINS", "0", "🍱", "#F59E0B")

        metrics_layout.addWidget(self.card_total_exp)
        metrics_layout.addWidget(self.card_food_exp)
        metrics_layout.addWidget(self.card_chhas_exp)
        metrics_layout.addWidget(self.card_avg_daily)
        metrics_layout.addWidget(self.card_tiffins)

        layout.addLayout(metrics_layout)

        # Table Header
        layout.addWidget(QLabel("Person-Wise Cost Breakdown"))

        # Breakdown Table
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            "Person Name", "Days Attended", "Food Share", "Chhas Share", "Total Share"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table)

        self.current_report = {}

    def refresh_data(self):
        self._on_filter_changed()

    def _on_filter_changed(self):
        month = self.month_combo.currentData()
        year = self.year_spin.value()

        if not month or not year:
            return

        self.current_report = ReportService.get_monthly_report(month, year)
        r = self.current_report

        self.card_total_exp.set_value(f"₹{r['total_expense']:,.2f}")
        self.card_food_exp.set_value(f"₹{r['total_food']:,.2f}")
        self.card_chhas_exp.set_value(f"₹{r['total_chhas']:,.2f}")
        self.card_avg_daily.set_value(f"₹{r['avg_daily_expense']:,.2f}")
        self.card_tiffins.set_value(str(r['total_tiffins']))

        breakdown = r.get("person_breakdown", [])
        self.table.setRowCount(0)
        for row_idx, p in enumerate(breakdown):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(p["person_name"]))
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(p["days_attended"])))
            self.table.setItem(row_idx, 2, QTableWidgetItem(f"₹{p['food_share']:.2f}"))
            self.table.setItem(row_idx, 3, QTableWidgetItem(f"₹{p['chhas_share']:.2f}"))

            tot_item = QTableWidgetItem(f"₹{p['total_share']:.2f}")
            tot_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 4, tot_item)

    def _on_export_pdf(self):
        if not self.current_report:
            return
        m_name = self.current_report.get("month_name", "Report")
        year = self.current_report.get("year", 2026)
        path, _ = QFileDialog.getSaveFileName(self, "Export Monthly Report PDF", f"Report_{m_name}_{year}.pdf", "PDF Files (*.pdf)")
        if path:
            try:
                PDFExporter.export_monthly_report_to_pdf(self.current_report, path)
                QMessageBox.information(self, "Export Complete", f"Saved PDF to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", str(e))

    def _on_export_excel(self):
        if not self.current_report:
            return
        m_name = self.current_report.get("month_name", "Report")
        year = self.current_report.get("year", 2026)
        path, _ = QFileDialog.getSaveFileName(self, "Export Monthly Report Excel", f"Report_{m_name}_{year}.xlsx", "Excel Files (*.xlsx)")
        if path:
            try:
                ExcelExporter.export_monthly_report_to_excel(self.current_report, path)
                QMessageBox.information(self, "Export Complete", f"Saved Excel to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", str(e))

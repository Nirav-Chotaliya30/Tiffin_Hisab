from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFileDialog, QTabWidget
)
from PySide6.QtCore import Qt
from src.services.settlement_service import SettlementService
from src.ui.dialogs.payment_dialog import PaymentDialog
from src.ui.components.confirm_dialog import ConfirmDialog
from src.utils.excel_exporter import ExcelExporter
from src.utils.pdf_exporter import PDFExporter
from src.utils.helpers import format_date

class SettlementView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Header Actions Bar
        top_bar = QHBoxLayout()
        
        record_pay_btn = QPushButton("💵  + Record Payment")
        record_pay_btn.setObjectName("btn_success")
        record_pay_btn.setCursor(Qt.PointingHandCursor)
        record_pay_btn.setStyleSheet("font-size: 14px; font-weight: 700; padding: 10px 16px;")
        record_pay_btn.clicked.connect(self._on_record_payment)
        top_bar.addWidget(record_pay_btn)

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

        # Tab Widget: Balances Summary vs Payment History Log
        self.tabs = QTabWidget()

        # Tab 1: Balances Table
        self.balance_tab = QWidget()
        b_layout = QVBoxLayout(self.balance_tab)
        b_layout.setContentsMargins(10, 10, 10, 10)

        self.table_balances = QTableWidget(0, 7)
        self.table_balances.setHorizontalHeaderLabels([
            "Person Name", "Status", "Participations", "Total Food (₹)", "Total Chhas (₹)", "Total Owed (₹)", "Paid (₹)", "Remaining Balance (₹)"
        ])
        self.table_balances.setHorizontalHeaderLabels([
            "Person Name", "Status", "Total Owed", "Amount Paid", "Remaining Balance", "Action"
        ])
        self.table_balances.setColumnCount(6)
        self.table_balances.setHorizontalHeaderLabels([
            "Person Name", "Status", "Participations", "Total Owed", "Total Paid", "Remaining Balance"
        ])
        self.table_balances.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_balances.verticalHeader().setVisible(False)
        self.table_balances.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_balances.setAlternatingRowColors(True)

        b_layout.addWidget(self.table_balances)
        self.tabs.addTab(self.balance_tab, "⚖️ Person Balances")

        # Tab 2: Payment History Log
        self.payment_tab = QWidget()
        p_layout = QVBoxLayout(self.payment_tab)
        p_layout.setContentsMargins(10, 10, 10, 10)

        self.table_payments = QTableWidget(0, 6)
        self.table_payments.setHorizontalHeaderLabels([
            "ID", "Date", "Person Name", "Amount Paid", "Notes", "Action"
        ])
        self.table_payments.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_payments.verticalHeader().setVisible(False)
        self.table_payments.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_payments.setAlternatingRowColors(True)

        p_layout.addWidget(self.table_payments)
        self.tabs.addTab(self.payment_tab, "📜 Payment History Log")

        layout.addWidget(self.tabs)

        self.settlement_data = []

    def refresh_data(self):
        self.settlement_data = SettlementService.get_all_person_settlements()
        
        # Populate balances table
        self.table_balances.setRowCount(0)
        for row_idx, s in enumerate(self.settlement_data):
            self.table_balances.insertRow(row_idx)
            self.table_balances.setItem(row_idx, 0, QTableWidgetItem(s["person_name"]))
            
            st_item = QTableWidgetItem("Active" if s["is_active"] else "Disabled")
            st_item.setForeground(Qt.green if s["is_active"] else Qt.gray)
            self.table_balances.setItem(row_idx, 1, st_item)

            self.table_balances.setItem(row_idx, 2, QTableWidgetItem(str(s["participation_count"])))
            self.table_balances.setItem(row_idx, 3, QTableWidgetItem(f"₹{s['total_owed']:.2f}"))
            self.table_balances.setItem(row_idx, 4, QTableWidgetItem(f"₹{s['total_paid']:.2f}"))

            rem_item = QTableWidgetItem(f"₹{s['remaining_balance']:.2f}")
            rem_item.setTextAlignment(Qt.AlignCenter)
            if s["remaining_balance"] > 0:
                rem_item.setForeground(Qt.yellow)
            elif s["remaining_balance"] == 0:
                rem_item.setForeground(Qt.green)
            else:
                rem_item.setForeground(Qt.cyan)
            self.table_balances.setItem(row_idx, 5, rem_item)

        # Populate Payment History
        payments = SettlementService.get_payment_history()
        self.table_payments.setRowCount(0)
        for row_idx, pm in enumerate(payments):
            self.table_payments.insertRow(row_idx)
            self.table_payments.setItem(row_idx, 0, QTableWidgetItem(f"#{pm['id']}"))
            self.table_payments.setItem(row_idx, 1, QTableWidgetItem(format_date(pm["payment_date"])))
            self.table_payments.setItem(row_idx, 2, QTableWidgetItem(pm["person_name"]))

            amt_item = QTableWidgetItem(f"₹{pm['amount_paid']:.2f}")
            amt_item.setForeground(Qt.green)
            self.table_payments.setItem(row_idx, 3, amt_item)

            self.table_payments.setItem(row_idx, 4, QTableWidgetItem(pm["notes"] or "-"))

            del_btn = QPushButton("Delete")
            del_btn.setObjectName("btn_danger")
            del_btn.setStyleSheet("padding: 4px 8px; font-size: 11px;")
            del_btn.setCursor(Qt.PointingHandCursor)
            del_btn.clicked.connect(lambda _, pmid=pm["id"]: self._on_delete_payment(pmid))
            self.table_payments.setCellWidget(row_idx, 5, del_btn)

    def _on_record_payment(self):
        dlg = PaymentDialog(parent=self)
        if dlg.exec() == PaymentDialog.Accepted:
            self.refresh_data()

    def _on_delete_payment(self, payment_id: int):
        confirm = ConfirmDialog(
            "Delete Payment Record",
            f"Are you sure you want to delete payment receipt #{payment_id}?",
            is_danger=True,
            parent=self
        )
        if confirm.exec() == ConfirmDialog.Accepted:
            success, msg = SettlementService.delete_payment(payment_id)
            if success:
                QMessageBox.information(self, "Success", msg)
                self.refresh_data()
            else:
                QMessageBox.warning(self, "Error", msg)

    def _on_export_pdf(self):
        if not self.settlement_data:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Settlement PDF", "Settlement_Summary.pdf", "PDF Files (*.pdf)")
        if path:
            try:
                PDFExporter.export_settlements_to_pdf(self.settlement_data, path)
                QMessageBox.information(self, "Export Complete", f"Saved PDF to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", str(e))

    def _on_export_excel(self):
        if not self.settlement_data:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Settlement Excel", "Settlement_Summary.xlsx", "Excel Files (*.xlsx)")
        if path:
            try:
                ExcelExporter.export_settlements_to_excel(self.settlement_data, path)
                QMessageBox.information(self, "Export Complete", f"Saved Excel to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", str(e))

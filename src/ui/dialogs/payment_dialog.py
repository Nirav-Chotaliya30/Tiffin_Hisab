from datetime import date
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QDoubleSpinBox, QDateEdit, QLineEdit, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt, QDate
from src.services.people_service import PeopleService
from src.services.settlement_service import SettlementService

class PaymentDialog(QDialog):
    def __init__(self, person_id: int = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record Payment")
        self.setFixedWidth(400)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Person Selection
        layout.addWidget(QLabel("Select Person *"))
        self.person_combo = QComboBox()
        self.people = PeopleService.get_all_people(include_disabled=True)
        
        selected_idx = 0
        for idx, p in enumerate(self.people):
            self.person_combo.addItem(p.name, p.id)
            if person_id and p.id == person_id:
                selected_idx = idx

        self.person_combo.setCurrentIndex(selected_idx)
        layout.addWidget(self.person_combo)

        # Payment Date
        layout.addWidget(QLabel("Payment Date *"))
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setDisplayFormat("dd/MM/yyyy")
        layout.addWidget(self.date_input)

        # Amount Paid
        layout.addWidget(QLabel("Amount Paid (₹) *"))
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0.01, 1000000.0)
        self.amount_input.setSingleStep(50.0)
        self.amount_input.setDecimals(2)
        self.amount_input.setPrefix("₹ ")
        self.amount_input.setValue(100.0)
        layout.addWidget(self.amount_input)

        # Notes
        layout.addWidget(QLabel("Notes / Payment Method"))
        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("e.g. Cash / GPay / PhonePe")
        layout.addWidget(self.notes_input)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("btn_secondary")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)

        self.save_btn = QPushButton("Record Payment")
        self.save_btn.setObjectName("btn_success")
        self.save_btn.clicked.connect(self._on_save)
        btn_layout.addWidget(self.save_btn)

        layout.addLayout(btn_layout)

    def _on_save(self):
        person_id = self.person_combo.currentData()
        if not person_id:
            QMessageBox.warning(self, "Error", "Please select a person.")
            return

        p_date = self.date_input.date().toPython()
        amount = self.amount_input.value()
        notes = self.notes_input.text().strip()

        success, msg, _ = SettlementService.record_payment(person_id, p_date, amount, notes)
        if success:
            QMessageBox.information(self, "Success", msg)
            self.accept()
        else:
            QMessageBox.warning(self, "Error", msg)

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QDateEdit, QSpinBox, QDoubleSpinBox, QLineEdit, QCheckBox, QScrollArea, QWidget, QPushButton, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, QDate
from src.services.people_service import PeopleService
from src.services.entry_service import EntryService

class EntryEditDialog(QDialog):
    def __init__(self, entry_id: int, parent=None):
        super().__init__(parent)
        self.entry_id = entry_id
        self.setWindowTitle(f"Edit Daily Entry #{entry_id}")
        self.setFixedWidth(460)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        entry = EntryService.get_entry_by_id(entry_id)
        if not entry:
            layout.addWidget(QLabel("Entry not found."))
            return

        # Date
        layout.addWidget(QLabel("Date *"))
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate(entry.entry_date.year, entry.entry_date.month, entry.entry_date.day))
        self.date_input.setDisplayFormat("dd/MM/yyyy")
        layout.addWidget(self.date_input)

        # Tiffins Count
        layout.addWidget(QLabel("Number of Tiffins *"))
        self.tiffins_input = QSpinBox()
        self.tiffins_input.setRange(1, 100)
        self.tiffins_input.setValue(entry.num_tiffins)
        layout.addWidget(self.tiffins_input)

        # Food Bill
        layout.addWidget(QLabel("Total Food Bill (₹) *"))
        self.food_input = QDoubleSpinBox()
        self.food_input.setRange(0.0, 100000.0)
        self.food_input.setPrefix("₹ ")
        self.food_input.setValue(entry.total_food_bill)
        layout.addWidget(self.food_input)

        # Chhas Bill
        layout.addWidget(QLabel("Chhas Amount (₹)"))
        self.chhas_input = QDoubleSpinBox()
        self.chhas_input.setRange(0.0, 10000.0)
        self.chhas_input.setPrefix("₹ ")
        self.chhas_input.setValue(entry.chhas_amount)
        layout.addWidget(self.chhas_input)

        # Participants selection
        layout.addWidget(QLabel("Select Participants *"))
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(150)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)

        existing_pids = {p.person_id for p in entry.participants}
        people = PeopleService.get_all_people(include_disabled=True)

        self.checkboxes = []
        for p in people:
            cb = QCheckBox(p.name)
            cb.setProperty("person_id", p.id)
            if p.id in existing_pids:
                cb.setChecked(True)
            self.checkboxes.append(cb)
            scroll_layout.addWidget(cb)

        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        # Notes
        layout.addWidget(QLabel("Notes"))
        self.notes_input = QLineEdit()
        self.notes_input.setText(entry.notes or "")
        layout.addWidget(self.notes_input)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("btn_secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Update Entry")
        save_btn.clicked.connect(self._on_save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _on_save(self):
        selected_pids = [cb.property("person_id") for cb in self.checkboxes if cb.isChecked()]
        if not selected_pids:
            QMessageBox.warning(self, "Validation Error", "Please select at least one participant.")
            return

        p_date = self.date_input.date().toPython()
        tiffins = self.tiffins_input.value()
        food_bill = self.food_input.value()
        chhas = self.chhas_input.value()
        notes = self.notes_input.text().strip()

        success, msg = EntryService.update_entry(
            self.entry_id, p_date, tiffins, food_bill, chhas, selected_pids, notes
        )
        if success:
            QMessageBox.information(self, "Success", msg)
            self.accept()
        else:
            QMessageBox.warning(self, "Error", msg)
